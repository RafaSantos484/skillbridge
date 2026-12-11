import errno
import json
import os
import runpy
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

CLI = Path(__file__).resolve().parents[1] / "bin/skillbridge"
module = runpy.run_path(str(CLI))
Manager = module["Manager"]


class SkillBridgeTest(unittest.TestCase):
    def setUp(self):
        # The manager rejects group-writable directories, so fix the umask here.
        self.addCleanup(os.umask, os.umask(0o022))
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.home = root / "home"
        self.home.mkdir()
        self.source = root / "skills/demo"
        self.source.mkdir(parents=True)
        (self.source / "SKILL.md").write_text(
            "---\nname: demo\ndescription: Example skill\n---\n"
        )
        (self.source / "empty").mkdir()
        script = self.source / "script"
        script.write_bytes(b"\x00data")
        script.chmod(0o751)
        self.sources = {"demo": self.source}
        self.manager = Manager(self.home, self.sources)
        self.tree = self.manager.skills / "demo"
        self.link = self.manager.links / "demo"

    def run_cli(self, *args, check=True):
        return subprocess.run(
            [CLI, *args],
            env=dict(os.environ, HOME=str(self.home)),
            capture_output=True,
            text=True,
            check=check,
        )

    def apply(self, command):
        # Each invocation loads the manifest from disk.
        return Manager(self.home, self.sources).apply(command, "demo")

    def test_cli_discovery_and_argument_validation(self):
        self.assertIn("implement-and-review", self.run_cli("list").stdout)
        self.assertNotEqual(
            self.run_cli("install", "../bad", check=False).returncode, 0
        )
        self.assertIn("available", self.run_cli("status").stdout)
        self.assertEqual(list(self.home.iterdir()), [])
        self.run_cli("install", "implement-and-review")
        self.assertTrue(
            (self.manager.skills / "implement-and-review/reviewer.md").is_file()
        )
        self.run_cli("sync")
        self.run_cli("uninstall", "implement-and-review")

    def test_complete_install_and_noop(self):
        self.apply("install")
        for location in (self.tree, self.link):
            self.assertEqual((location / "script").read_bytes(), b"\x00data")
            self.assertEqual((location / "script").stat().st_mode & 0o777, 0o751)
            self.assertTrue((location / "empty").is_dir())
        self.assertEqual(Path(os.readlink(self.link)), self.tree)
        paths = (self.tree, self.link, self.manager.manifest)

        def writes():
            # Reads may update access times, so compare only signals of a write.
            return [
                (p.lstat().st_ino, p.lstat().st_mtime_ns, p.lstat().st_ctime_ns)
                for p in paths
            ], self.manager.manifest.read_bytes()

        before = writes()
        self.apply("install")
        self.apply("sync")
        self.assertEqual(before, writes())

    def test_sync_update_and_missing(self):
        self.apply("install")
        (self.source / "script").unlink()
        self.assertEqual(self.apply("status"), "outdated")
        self.apply("sync")
        self.assertFalse((self.link / "script").exists())
        shutil.rmtree(self.tree.parent)
        self.assertTrue(self.link.is_symlink())
        self.assertEqual(self.apply("status"), "missing")
        self.apply("sync")
        self.link.unlink()
        self.assertEqual(self.apply("status"), "missing link")
        self.apply("sync")
        self.assertEqual(self.apply("status"), "synchronized")

    def test_modified_tree_and_unmanaged_sibling(self):
        self.apply("install")
        other = self.tree.parent / "mine"
        other.mkdir()
        extra = self.tree / "mine"
        extra.write_text("local")
        self.assertEqual(self.apply("status"), "modified")
        for cmd in ("install", "sync", "uninstall"):
            with self.assertRaises(ValueError):
                self.apply(cmd)
        self.assertEqual(extra.read_text(), "local")
        extra.unlink()
        self.sources.clear()
        self.apply("uninstall")
        self.assertTrue(other.exists())
        self.assertFalse(os.path.lexists(self.link))
        self.assertFalse(self.tree.exists())

    def test_unmanaged_destinations(self):
        self.tree.mkdir(parents=True)
        with self.assertRaisesRegex(ValueError, "unmanaged"):
            self.apply("install")
        self.tree.rmdir()
        self.link.parent.mkdir(parents=True)
        self.link.symlink_to(self.tree)
        with self.assertRaisesRegex(ValueError, "unmanaged"):
            self.apply("install")
        self.assertTrue(self.link.is_symlink())
        self.assertFalse(self.tree.exists())

    def test_replaced_links_and_symlink_traversal(self):
        self.apply("install")
        self.link.unlink()
        self.link.symlink_to(self.home / "missing")
        with self.assertRaisesRegex(ValueError, "link conflict"):
            self.apply("uninstall")
        self.link.unlink()
        (self.tree / "unexpected").symlink_to(self.home)
        with self.assertRaisesRegex(ValueError, "modified"):
            self.apply("sync")

    def test_source_and_parent_links(self):
        (self.source / "escape").symlink_to(self.home)
        with self.assertRaisesRegex(ValueError, "unsupported file"):
            self.apply("install")
        self.assertFalse(self.tree.parent.exists())
        self.tree.parent.parent.mkdir()
        self.tree.parent.symlink_to(self.home)
        with self.assertRaisesRegex(ValueError, "real directory"):
            self.apply("sync")

    def test_corrupt_manifest(self):
        self.apply("install")
        manifest = self.manager.manifest
        good = json.loads(manifest.read_text())
        data = json.loads(manifest.read_text())
        data["skills"]["demo"]["path"] = str(self.home)
        cases = (
            (json.dumps(data), "invalid manifest entry: demo"),
            ("{", "Expecting property name"),
            ('{"format":1,"skills":{},"skills":{}}', "duplicate manifest key"),
            ('{"format":2,"skills":{}}', "invalid manifest format"),
        )
        for contents, message in cases:
            manifest.write_text(contents)
            with self.subTest(message), self.assertRaisesRegex(ValueError, message):
                self.apply("uninstall")
            self.assertTrue(self.tree.exists())
        manifest.write_text(json.dumps(good))
        manifest.chmod(0o666)
        with self.assertRaisesRegex(ValueError, "invalid manifest"):
            self.apply("status")

    def test_manifest_write_permission_failure(self):
        with patch("os.replace", side_effect=PermissionError), self.assertRaises(
            PermissionError
        ):
            self.apply("install")
        self.assertFalse(self.tree.exists())
        self.assertFalse(os.path.lexists(self.link))
        self.assertFalse(self.manager.manifest.exists())
        self.apply("install")

    def test_interrupted_publication(self):
        original = module["publish"]

        def fail_link(source, dest):
            if dest == self.link:
                raise PermissionError("denied")
            original(source, dest)

        with patch.dict(
            Manager.apply.__globals__, publish=fail_link
        ), self.assertRaises(PermissionError):
            self.apply("install")
        self.assertEqual(self.apply("status"), "missing link")
        self.apply("sync")
        self.assertEqual(self.apply("status"), "synchronized")

    def test_concurrent_install(self):
        cmd = [CLI, "install", "implement-and-review"]
        env = dict(os.environ, HOME=str(self.home))
        with subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE) as first:
            self.run_cli(*cmd[1:])
            self.assertEqual(first.wait(), 0)
        self.assertIn("synchronized", self.run_cli("status").stdout)

    def test_read_only_resources(self):
        (self.source / "empty").chmod(0o555)
        self.source.chmod(0o555)
        try:
            self.apply("install")
            self.assertEqual(self.apply("status"), "synchronized")
            self.apply("uninstall")
        finally:
            self.source.chmod(0o755)
            (self.source / "empty").chmod(0o755)

    @unittest.skipIf(os.geteuid() == 0, "root bypasses directory permissions")
    def test_destination_permission_denied(self):
        self.manager.links.mkdir(parents=True)
        self.manager.links.chmod(0o500)
        try:
            with self.assertRaises(PermissionError):
                self.apply("install")
            self.assertEqual(self.apply("status"), "available")
        finally:
            self.manager.links.chmod(0o700)
        self.apply("install")
        self.assertEqual(self.apply("status"), "synchronized")

    def test_missing_owner_marker(self):
        self.apply("install")
        os.removexattr(self.tree, "user.skillbridge")
        self.assertEqual(self.apply("status"), f"tree conflict ({self.tree})")
        with self.assertRaisesRegex(ValueError, "tree conflict"):
            self.apply("uninstall")
        self.assertTrue(self.tree.exists())

    def test_uninstall_retry_after_manifest_failure(self):
        self.apply("install")
        with patch("os.replace", side_effect=PermissionError), self.assertRaises(
            PermissionError
        ):
            self.apply("uninstall")
        self.assertEqual(self.apply("status"), "missing, missing link")
        self.apply("uninstall")
        self.assertEqual(self.apply("status"), "available")

    def test_failed_sync_keeps_previous_tree(self):
        self.apply("install")
        (self.source / "script").write_text("revision two")
        with patch("os.replace", side_effect=PermissionError), self.assertRaises(
            PermissionError
        ):
            self.apply("sync")
        self.assertEqual((self.link / "script").read_bytes(), b"\x00data")
        self.assertEqual(self.apply("status"), "outdated")
        self.apply("sync")
        self.assertEqual((self.link / "script").read_text(), "revision two")

    def test_process_exit_mid_publication(self):
        publish = module["publish"]

        def interrupt(source, destination):
            if destination == self.link:
                os._exit(19)
            publish(source, destination)

        child = os.fork()
        if child == 0:
            try:
                with patch.dict(Manager.apply.__globals__, publish=interrupt):
                    self.apply("install")
            finally:
                os._exit(1)
        _, status = os.waitpid(child, 0)
        self.assertEqual(os.WEXITSTATUS(status), 19)
        self.assertEqual(self.apply("status"), "missing link")
        self.apply("sync")
        self.assertEqual(self.apply("status"), "synchronized")

    @unittest.skipIf(os.geteuid() == 0, "root bypasses file permissions")
    def test_unreadable_installed_file_is_reported_per_skill(self):
        other = self.source.parent / "other"
        other.mkdir()
        (other / "SKILL.md").write_text("other")
        self.sources["other"] = other
        for name in ("demo", "other"):
            Manager(self.home, self.sources).apply("install", name)
        blocked = self.tree / "script"
        blocked.chmod(0)
        manager = Manager(self.home, self.sources)
        status = manager.apply("status", "demo")
        self.assertIn("modified", status)
        self.assertIn(str(blocked), status)
        self.assertEqual(manager.apply("status", "other"), "synchronized")
        for cmd in ("sync", "uninstall"):
            with self.assertRaisesRegex(ValueError, "modified"):
                self.apply(cmd)
        self.assertTrue(blocked.exists())
        self.assertEqual(manager.apply("uninstall", "other"), "uninstalled")
        self.assertIn("demo: modified", self.run_cli("status").stdout)

    def test_invalid_source_of_managed_skill(self):
        self.apply("install")
        (self.source / "escape").symlink_to(self.home)
        status = self.apply("status")
        self.assertIn("invalid source", status)
        self.assertIn(str(self.source), status)
        for cmd in ("install", "sync"):
            with self.assertRaisesRegex(ValueError, "invalid source"):
                self.apply(cmd)
        self.assertEqual((self.link / "script").read_bytes(), b"\x00data")
        self.apply("uninstall")
        self.assertFalse(self.tree.exists())

    def test_writable_directory_error_names_the_fix(self):
        self.apply("install")
        self.manager.links.parent.chmod(0o775)
        try:
            with self.assertRaisesRegex(
                ValueError, f"chmod go-w {self.manager.links.parent}"
            ):
                self.apply("status")
        finally:
            self.manager.links.parent.chmod(0o700)

    @unittest.skipIf(os.geteuid() == 0, "root bypasses directory permissions")
    def test_unreadable_skill_roots_do_not_hide_other_skills(self):
        checkout = self.source.parents[1] / "checkout"
        (checkout / "bin").mkdir(parents=True)
        shutil.copy(CLI, checkout / "bin/skillbridge")
        for name in ("aaa", "demo", "zzz"):
            (checkout / "skills" / name).mkdir(parents=True)
            (checkout / "skills" / name / "SKILL.md").write_text(name)
        cli = checkout / "bin/skillbridge"
        run = lambda *args, check=True: subprocess.run(
            [cli, *args],
            env=dict(os.environ, HOME=str(self.home)),
            capture_output=True,
            text=True,
            check=check,
        )
        run("install", "aaa")
        run("install", "demo")
        run("install", "zzz")
        installed = self.manager.skills / "demo"
        source = checkout / "skills/demo"
        try:
            installed.chmod(0)
            status = run("status", check=False)
            self.assertEqual(status.returncode, 0, status.stderr)
            self.assertIn(f"demo: modified (cannot read {installed}", status.stdout)
            self.assertIn("zzz: synchronized", status.stdout)
            with self.assertRaisesRegex(ValueError, "modified"):
                self.apply("uninstall")
            installed.chmod(0o755)
            source.chmod(0)
            status = run("status")
            self.assertIn(f"demo: invalid source (cannot read {source}", status.stdout)
            self.assertIn("zzz: synchronized", status.stdout)
            self.assertNotEqual(run("sync", "demo", check=False).returncode, 0)
            self.assertIn("demo: uninstalled", run("uninstall", "demo").stdout)
            self.assertFalse(installed.exists())
        finally:
            installed.chmod(0o755) if installed.exists() else None
            source.chmod(0o755)

    def test_ownership_survives_a_device_number_change(self):
        self.apply("install")
        real = Path.lstat

        class Renumbered:
            def __init__(self, st):
                self.st = st
                self.st_dev = st.st_dev + 1

            def __getattr__(self, name):
                return getattr(self.st, name)

        def renumbered(path, *args, **kwargs):
            return Renumbered(real(path, *args, **kwargs))

        with patch.object(Path, "lstat", renumbered):
            self.assertEqual(self.apply("status"), "synchronized")
            self.assertEqual(self.apply("sync"), "synchronized")
        replacement = self.tree.with_name("copy")
        shutil.copytree(self.tree, replacement)
        self.tree.rename(self.tree.with_name("aside"))
        replacement.rename(self.tree)
        self.assertEqual(self.apply("status"), f"tree conflict ({self.tree})")
        with self.assertRaisesRegex(ValueError, "tree conflict"):
            self.apply("uninstall")

    def test_bad_entries_in_skills_do_not_block_other_skills(self):
        checkout = self.source.parents[1] / "checkout"
        (checkout / "bin").mkdir(parents=True)
        shutil.copy(CLI, checkout / "bin/skillbridge")
        skills = checkout / "skills"
        shutil.copytree(self.source, skills / "demo")
        run = lambda *args: subprocess.run(
            [checkout / "bin/skillbridge", *args],
            env=dict(os.environ, HOME=str(self.home)),
            capture_output=True,
            text=True,
            check=True,
        )
        run("install", "demo")
        (skills / ".README.md.swp").write_text("editor")
        (skills / "README.md").write_text("index")
        (skills / "new-skill").mkdir()
        (skills / "My_Skill").mkdir()
        (skills / "stray.txt").write_text("not a skill")
        result = run("status")
        self.assertEqual(result.stdout, "demo: synchronized\n")
        self.assertIn("ignoring new-skill: missing regular SKILL.md", result.stderr)
        self.assertIn("ignoring My_Skill: invalid skill name", result.stderr)
        self.assertIn("ignoring stray.txt", result.stderr)
        self.assertNotIn(".README.md.swp", result.stderr)
        self.assertEqual(run("list").stdout, "demo\n")
        self.assertIn("demo: uninstalled", run("uninstall", "demo").stdout)

    def checkout(self, *names):
        checkout = self.source.parents[1] / "checkout"
        (checkout / "bin").mkdir(parents=True, exist_ok=True)
        shutil.copy(CLI, checkout / "bin/skillbridge")
        for name in names:
            (checkout / "skills" / name).mkdir(parents=True, exist_ok=True)
            (checkout / "skills" / name / "SKILL.md").write_text(name)

        def run(*args, check=True):
            return subprocess.run(
                [checkout / "bin/skillbridge", *args],
                env=dict(os.environ, HOME=str(self.home)),
                capture_output=True,
                text=True,
                check=check,
            )

        return checkout, run

    def test_bare_sync_continues_after_a_problem_skill(self):
        checkout, run = self.checkout("aaa", "bbb", "ccc")
        for name in ("aaa", "bbb", "ccc"):
            run("install", name)
        (self.manager.skills / "aaa/SKILL.md").write_text("my edit")
        (checkout / "skills/ccc/SKILL.md").write_text("new")
        result = run("sync", check=False)
        self.assertEqual(result.returncode, 1)
        self.assertIn("aaa: error (modified)", result.stdout)
        self.assertIn("bbb: synchronized", result.stdout)
        self.assertIn("ccc: synchronized", result.stdout)
        self.assertEqual((self.manager.skills / "ccc/SKILL.md").read_text(), "new")
        self.assertEqual((self.manager.skills / "aaa/SKILL.md").read_text(), "my edit")
        shutil.rmtree(checkout / "skills/aaa")
        (self.manager.skills / "aaa/SKILL.md").write_text("aaa")
        (checkout / "skills/bbb/SKILL.md").write_text("newer")
        result = run("sync", check=False)
        self.assertEqual(result.returncode, 1)
        self.assertIn("aaa: error (missing source)", result.stdout)
        self.assertEqual((self.manager.skills / "bbb/SKILL.md").read_text(), "newer")
        named = run("sync", "aaa", check=False)
        self.assertEqual(named.returncode, 1)
        self.assertIn("skillbridge: aaa: missing source", named.stderr)

    def test_manifest_records_revision_and_digest(self):
        snapshot = module["snapshot"]
        revisions = iter(["a" * 40, "b" * 40])
        with patch.dict(Manager.apply.__globals__, revision=lambda: next(revisions)):
            self.apply("install")
            record = json.loads(self.manager.manifest.read_text())["skills"]["demo"]
            self.assertEqual(record["revision"], "a" * 40)
            self.assertEqual(record["sha256"], snapshot(self.tree))
            self.assertEqual(record["sha256"], snapshot(self.source))
            self.apply("sync")
            self.assertEqual(
                json.loads(self.manager.manifest.read_text())["skills"]["demo"],
                record,
            )
            (self.source / "script").write_text("changed")
            self.apply("sync")
        updated = json.loads(self.manager.manifest.read_text())["skills"]["demo"]
        self.assertEqual(updated["revision"], "b" * 40)
        self.assertNotEqual(updated["sha256"], record["sha256"])
        self.assertEqual(updated["sha256"], snapshot(self.tree))
        self.assertEqual(updated["sha256"], snapshot(self.source))

    def test_manifest_revision_from_git_and_without_git(self):
        _, run = self.checkout("demo")
        run("install", "demo")
        record = json.loads(self.manager.manifest.read_text())["skills"]["demo"]
        self.assertIsNone(record["revision"])
        repo = CLI.parents[1]
        if not (repo / ".git").exists():
            self.skipTest("not a Git checkout")
        head = subprocess.run(
            ["git", "-C", repo, "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        self.apply("install")
        record = json.loads(self.manager.manifest.read_text())["skills"]["demo"]
        self.assertEqual(record["revision"], head)

    def test_write_permissions_of_others_are_not_installed(self):
        self.source.chmod(0o777)
        (self.source / "script").chmod(0o666)
        (self.source / "empty").chmod(0o775)
        try:
            self.apply("install")
            self.assertEqual(self.tree.stat().st_mode & 0o777, 0o755)
            self.assertEqual((self.tree / "script").stat().st_mode & 0o777, 0o644)
            self.assertEqual((self.tree / "empty").stat().st_mode & 0o777, 0o755)
            self.assertEqual(self.apply("status"), "synchronized")
            (self.tree / "script").chmod(0o664)
            self.assertEqual(self.apply("status"), "modified")
        finally:
            self.source.chmod(0o755)

    def test_conflict_messages_name_the_destination(self):
        self.tree.mkdir(parents=True)
        self.assertEqual(self.apply("status"), f"unmanaged conflict ({self.tree})")
        with self.assertRaisesRegex(ValueError, f"unmanaged conflict \\({self.tree}\\)"):
            self.apply("install")
        self.tree.rmdir()
        self.apply("install")
        self.link.unlink()
        self.link.symlink_to(self.home)
        self.assertEqual(
            self.apply("status"), f"link conflict ({self.link})"
        )

    def test_failed_save_does_not_leak_into_later_skills(self):
        other = self.source.parent / "other"
        other.mkdir()
        (other / "SKILL.md").write_text("other")
        self.sources["other"] = other
        manager = Manager(self.home, self.sources)
        manager.apply("install", "demo")
        manager.apply("install", "other")
        (self.source / "script").write_text("v2")
        (other / "SKILL.md").write_text("other v2")
        real = Manager.save
        calls = []

        def flaky(self):
            if not calls:
                calls.append(1)
                raise OSError(errno.ENOSPC, "No space left on device")
            real(self)

        with patch.object(Manager, "save", flaky):
            with self.assertRaises(OSError):
                manager.apply("sync", "demo")
            # The same manager goes on, as a bare sync does.
            self.assertEqual(manager.apply("sync", "other"), "synchronized")
        fresh = Manager(self.home, self.sources)
        self.assertEqual(fresh.apply("status", "demo"), "outdated")
        self.assertEqual(fresh.apply("sync", "demo"), "synchronized")
        self.assertEqual((self.link / "script").read_text(), "v2")

        calls.clear()
        manager = Manager(self.home, self.sources)
        with patch.object(Manager, "save", flaky):
            with self.assertRaises(OSError):
                manager.apply("uninstall", "demo")
            (other / "SKILL.md").write_text("other v3")
            self.assertEqual(manager.apply("sync", "other"), "synchronized")
        fresh = Manager(self.home, self.sources)
        self.assertEqual(fresh.apply("status", "demo"), "missing, missing link")
        self.assertEqual(fresh.apply("uninstall", "demo"), "uninstalled")

    def test_different_owner_token_is_a_conflict(self):
        self.apply("install")
        os.setxattr(self.tree, "user.skillbridge", b"0" * 32)
        self.assertEqual(self.apply("status"), f"tree conflict ({self.tree})")
        with self.assertRaisesRegex(ValueError, "tree conflict"):
            self.apply("uninstall")
        self.assertTrue(self.tree.exists())

    def test_special_mode_bits_in_source_are_rejected(self):
        (self.source / "script").chmod(0o4755)
        with self.assertRaisesRegex(ValueError, "special mode bits"):
            self.apply("install")
        self.assertIn("invalid source (special mode bits", self.apply("status"))

    def test_invalid_source_of_an_uninstalled_skill(self):
        (self.source / "escape").symlink_to(self.home)
        self.assertIn("invalid source (unsupported file", self.apply("status"))
        with self.assertRaisesRegex(ValueError, "invalid source"):
            self.apply("install")
        self.assertEqual(self.apply("uninstall"), "absent")
        self.assertFalse(self.tree.parent.exists())

    def retained(self, directory):
        return [p for p in directory.iterdir() if p.name.startswith(".retired-")]

    def test_uninstall_puts_back_an_entry_that_changed_after_detaching(self):
        self.apply("install")
        real = Manager.detach

        def tamper_tree(manager, path):
            moved = real(manager, path)
            if not moved.is_symlink():
                (moved / "script").write_text("edited meanwhile")
            return moved

        with patch.object(Manager, "detach", tamper_tree), self.assertRaisesRegex(
            ValueError, "contents changed"
        ):
            self.apply("uninstall")
        self.assertEqual(self.retained(self.tree.parent), [])
        self.assertEqual((self.tree / "script").read_text(), "edited meanwhile")
        self.assertEqual(self.apply("status"), "modified, missing link")
        self.assertIn("demo", json.loads(self.manager.manifest.read_text())["skills"])

    def test_uninstall_puts_back_a_link_that_was_replaced_after_detaching(self):
        self.apply("install")
        real = Manager.detach

        def replace_link(manager, path):
            moved = real(manager, path)
            if moved.is_symlink():
                moved.unlink()
                moved.symlink_to(self.home)
            return moved

        with patch.object(Manager, "detach", replace_link), self.assertRaisesRegex(
            ValueError, "entry replaced"
        ):
            self.apply("uninstall")
        self.assertEqual(self.retained(self.link.parent), [])
        self.assertEqual(os.readlink(self.link), str(self.home))
        self.assertTrue((self.tree / "script").exists())
        self.assertIn("demo", json.loads(self.manager.manifest.read_text())["skills"])

    def test_sync_restores_a_tree_that_changed_after_detaching(self):
        self.apply("install")
        before = self.manager.manifest.read_bytes()
        (self.source / "script").write_text("v2")
        real = Manager.detach

        def tamper(manager, path):
            moved = real(manager, path)
            (moved / "empty/mine").write_text("local")
            return moved

        with patch.object(Manager, "detach", tamper), self.assertRaisesRegex(
            ValueError, "changed during synchronization"
        ):
            self.apply("sync")
        self.assertEqual((self.tree / "empty/mine").read_text(), "local")
        self.assertEqual(self.retained(self.tree.parent), [])
        self.assertEqual(before, self.manager.manifest.read_bytes())

    def test_home_with_a_symlinked_ancestor_names_the_fix(self):
        real_home = self.home.parent / "data/home"
        real_home.mkdir(parents=True)
        (self.home.parent / "alias").symlink_to(real_home.parent)
        result = subprocess.run(
            [CLI, "status"],
            env=dict(os.environ, HOME=str(self.home.parent / "alias/home")),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn(f"run with HOME={real_home}", result.stderr)

    def test_uninstall_retains_an_entry_it_cannot_put_back(self):
        self.apply("install")
        real = Manager.detach

        def occupy(manager, path):
            moved = real(manager, path)
            if not moved.is_symlink():
                (moved / "script").write_text("edited meanwhile")
                path.mkdir()
            return moved

        with patch.object(Manager, "detach", occupy), self.assertRaisesRegex(
            ValueError, "inspect retained files at"
        ):
            self.apply("uninstall")
        (kept,) = self.retained(self.tree.parent)
        self.assertEqual((kept / "script").read_text(), "edited meanwhile")

    def test_publish_never_replaces_an_existing_entry(self):
        publish = module["publish"]
        for kind in ("file", "directory", "symlink"):
            with self.subTest(kind):
                source = self.home.parent / f"source-{kind}"
                source.mkdir()
                target = self.home.parent / f"target-{kind}"
                if kind == "file":
                    target.write_text("mine")
                elif kind == "directory":
                    target.mkdir()
                else:
                    target.symlink_to(self.home)
                with self.assertRaises(FileExistsError):
                    publish(source, target)
                self.assertTrue(source.is_dir())
        free = self.home.parent / "free"
        publish(self.home.parent / "source-file", free)
        self.assertTrue(free.is_dir())

    def test_created_directories_and_manifest_are_private(self):
        self.apply("install")
        for path in (
            self.manager.skills.parent,
            self.manager.skills,
            self.manager.links.parent,
            self.manager.links,
            self.manager.state,
        ):
            self.assertEqual(path.stat().st_mode & 0o777, 0o700, path)
        self.assertEqual(self.manager.manifest.stat().st_mode & 0o777, 0o600)

    def test_each_supported_agent_finds_the_installed_skill(self):
        self.apply("install")
        # Codex, Gemini CLI and OpenCode read the shared directory. Claude Code
        # reads its own directory, where the skill is a link to the shared copy.
        shared = self.home / ".agents/skills/demo/SKILL.md"
        claude = self.home / ".claude/skills/demo/SKILL.md"
        for agent, location in {
            "codex": shared,
            "gemini": shared,
            "opencode": shared,
            "claude": claude,
        }.items():
            with self.subTest(agent):
                self.assertTrue(location.is_file())
                self.assertIn("name: demo", location.read_text())
        self.assertTrue((self.home / ".claude/skills/demo").is_symlink())

    def test_argument_and_nesting_limits(self):
        for name in ("a" * 65, "Bad_Name", "double--hyphen"):
            result = self.run_cli("install", name, check=False)
            self.assertEqual(result.returncode, 2)
            self.assertIn("invalid skill name", result.stderr)
        deep = self.source
        for _ in range(70):
            deep = deep / "d"
            deep.mkdir()
        self.assertIn("invalid source", self.apply("status"))
        with self.assertRaisesRegex(ValueError, "levels deep"):
            self.apply("install")

    def test_sync_of_a_skill_that_is_not_installed_points_to_install(self):
        with self.assertRaisesRegex(ValueError, "not installed; use install"):
            self.apply("sync")
        self.assertEqual(self.apply("uninstall"), "absent")
