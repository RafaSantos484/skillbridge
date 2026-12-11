# Linux skill installation

Issue 4 asks for a Linux command-line tool that installs, inspects, synchronizes and removes the skills in this checkout for the four supported agents. Use the commands in the [setup example](../../README.md#using-a-skill) from a checkout you trust.

## Decision

- **Layout.** Each skill has one complete directory at `~/.agents/skills/<name>`, including nested resources, empty directories and executable bits. The manager creates an absolute symlink at `~/.claude/skills/<name>` that points to it. It prepares both paths regardless of which agents are installed.
- **Tool.** `bin/skillbridge` is one Python file that uses only the standard library. Its commands are `list`, `install NAME`, `status [NAME]`, `sync [NAME]` and `uninstall NAME`.
- **Ownership.** The manifest at `~/.agents/.skillbridge/manifest.json` records the paths, the inode numbers of the installed directory and link, an ownership token, the link timestamp, the Git revision and a SHA-256 digest of the installed tree. The token is also stored in a `user.skillbridge` extended attribute on the installed directory. The digest covers file names, types, permissions and bytes.
- **Versioning.** The revision and the digest track installed skills. See [skill versioning](../skill-policy/versioning.md).
- **Tests.** Filesystem tests run in temporary homes with `python3 -m unittest discover -s tests -v`. They do not start any agent.

## Requirements

Linux, procfs mounted at `/proc`, Python 3.8 or newer, a libc that exposes `renameat2`, and a local filesystem that supports exclusive rename, advisory locking and user extended attributes. Git supplies the checkout revision when available. Use your normal account. The CLI expects the default user paths, and the path in `HOME` must not contain a symlink. If it does, the CLI stops and prints the resolved path to use as `HOME`. The directories from `~` down to `~/.claude/skills` must be real directories that you own and that only you can write to. On systems whose default umask is `002`, tools such as agents may have created `~/.claude` or `~/.agents` with group write permission. The CLI then stops and prints the `chmod go-w` command for the directory.

## Reasons

Codex, OpenCode and Gemini CLI read the shared directory, and Claude Code follows a symlinked skill directory in its personal skills directory. One copy therefore serves all four agents. Per-agent copies would need separate integrity checks and conflict resolution, and a hybrid strategy would add code paths without adding coverage.

| Agent                                                 | User discovery mechanism (from its documentation)                                                                                                                                                                        |
| ----------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| [Codex](https://developers.openai.com/codex/skills/)  | Reads the shared directory                                                                                                                                                                                               |
| [OpenCode](https://opencode.ai/docs/skills/)          | Scans the shared directory and `~/.claude/skills` as compatibility locations, and a duplicate skill name resolves to the source registered later. Whether it follows the link and lists the skill twice was not verified |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/)  | Recognizes the shared directory as its user skills alias                                                                                                                                                                 |
| [Claude Code](https://code.claude.com/docs/en/skills) | Follows the skill directory symlink from its personal skills directory                                                                                                                                                   |

The [skills ecosystem installer](https://github.com/vercel-labs/skills) handles additional sources and uses file exclusions and normalization in its lock hash. SkillBridge needs full local trees, exact bytes and ownership checks on removal. A checkout-local Python executable provides these with the standard library and Linux filesystem operations.

The tests check the filesystem layout and the failure handling. Running them requires no agent, so they say nothing about discovery. Tool output was recorded on Linux on 2026-12-11 for two agents only, Codex and Gemini CLI, which review agents ran with `implement-and-review` in an isolated home without model calls. The maintainer reported the other three rows from runs in the real user home after `skillbridge install implement-and-review`. No output was saved for them, so Claude Code and OpenCode discovery are not verified. They rest on the agents' documentation and on the maintainer's report.

| Agent       | Checked by and where         | Version      | Result                                                                                                         |
| ----------- | ---------------------------- | ------------ | -------------------------------------------------------------------------------------------------------------- |
| Codex       | Review agents, isolated home | 0.176.0      | The app-server `skills/list` request listed the skill with the `user` scope.                                   |
| Gemini CLI  | Review agent, isolated home  | 0.73.0       | `gemini skills list` listed the skill as enabled, located at `~/.agents/skills/implement-and-review/SKILL.md`. |
| Gemini CLI  | Maintainer, real home        | Not recorded | Reported, no recorded output: the same command listed the skill with the same location.                        |
| Claude Code | Maintainer, real home        | Not recorded | Reported, no recorded output: `/skills` listed the skill as a user skill.                                      |
| OpenCode    | Maintainer, real home        | Not recorded | Reported, no recorded output: the skill was available in a session.                                            |

No check observed OpenCode through a tool that records its result. In OpenCode 2.4.5, the `/api/skill` request returned an empty list in an isolated home for a skill in `~/.agents/skills`, in `~/.config/opencode/skills` and in a project `.opencode/skills`, so it settles nothing. The maintainer's runs have no independent confirmation, and the Gemini CLI real-home row only repeats what the isolated-home row recorded.

The maintainer then ran `skillbridge uninstall implement-and-review`, which removed the skill. The checks cover one skill, one machine and the versions installed there. The tests do not repeat any of them. To verify an agent again, install a skill, start the agent from an unrelated working directory and check the skills it lists. A filesystem status of synchronized establishes the installation state only.

## Alternatives weighed

- Managed copies for each agent. Rejected: duplicated content and several destinations to track for each skill.
- A hybrid of canonical directory, links and copies. Rejected: all four agents are covered by one copy and one link, so the extra paths add tests and manifest fields without adding coverage.
- The skills ecosystem installer. Rejected: it adds a dependency and a lock format that does not record the ownership data that uninstall needs.

## Consequences

### Inspecting and recovering installations

Status reads the manifest and the filesystem without changing either. It prints a line for every skill and reports an unexpected error for one skill on its own line. It exits with a nonzero code only when a skill had such an error, so a status of modified, outdated or conflicting alone still exits with zero.

| Status                                             | Action                                                                                                                                                                                                                                                     |
| -------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| available                                          | Install by name.                                                                                                                                                                                                                                           |
| synchronized                                       | No action. Repeated install and sync preserve the files and manifest.                                                                                                                                                                                      |
| outdated                                           | Run sync to take the current checkout's contents.                                                                                                                                                                                                          |
| missing / missing link                             | Run sync to recreate missing managed entries. A link pointing at a missing canonical directory is repaired by restoring the directory.                                                                                                                     |
| modified                                           | Back up your edits. Restore the expected contents, or move the whole edited directory aside and sync a clean copy. A file or directory that cannot be read, including the skill directory itself, is reported here with its path.                          |
| invalid source                                     | The checkout's copy of the skill cannot be read or holds an unsupported file, such as a symlink or a setuid file. Status reports this for installed and not yet installed skills, and the message names the path. Fix the checkout. Uninstall still works. |
| unmanaged conflict / tree conflict / link conflict | Inspect the destination that the message names and move it aside yourself if appropriate. SkillBridge refuses to adopt or replace it.                                                                                                                      |
| missing source                                     | Restore the checkout or uninstall the managed installation.                                                                                                                                                                                                |

Uninstall of a skill that is not installed prints `absent` and exits with zero. Sync of a skill that is not installed stops with `not installed; use install`. Uninstall verifies ownership and contents before removal. Parent directories and unrelated entries stay in place. A malformed manifest stops the command. Restore a trusted backup or move the manifest and affected installations aside before reinstalling. Removing the manifest alone leaves existing files unmanaged.

### Failure handling

Commands serialize on an advisory lock on the home directory. Each skill is a separate update. Sync without a name updates every managed skill it can. It prints `NAME: error (reason)` for each skill it cannot update, such as a modified one or one whose source was removed, and exits with a nonzero code at the end if there was any. Commands with a name stop at their error. The manager stages new files, records their identities by atomic manifest replacement, then publishes into vacant paths. During an update or an interrupted command a destination may be absent. Check status, fix the reported conflict or permission error, and retry. After an interrupted uninstall, retry uninstall to finish removal. A killed process may leave hidden staging or retired entries beside the manifest or in the agent skills directories. Codex and Gemini CLI skipped hidden leftovers in a check. The other agents were not checked. Inspect retained contents before manually cleaning them up.

### Limitations

- Use regular files and directories for bundled resources. The manager rejects symlinks and nested mounts inside a skill, special files, special mode bits (including a setgid directory, as in a checkout under a shared group directory) and trees deeper than 64 levels. No test creates a nested mount, because that needs root, so that check is untested. It removes group and other write permission from the installed copy, so a skill file that is group or world writable in the checkout does not stay writable by other users.
- Hidden entries in `skills/`, such as editor swap files, are ignored. Any other entry that is not a valid skill, such as a folder without `SKILL.md`, is reported on standard error and ignored, so it never blocks the other skills. A managed skill whose folder disappears is reported as missing source, and uninstall still works.
- A skill of the same name in an agent's own user directory is not detected and can still affect discovery. SkillBridge installs only into `~/.agents/skills` and `~/.claude/skills` and does not read other agent directories. Two checks with a same-name skill in the agent's own directory showed this. Gemini CLI 0.73.0 printed a conflict warning and listed only the copy from `~/.agents/skills`, so the other copy in `~/.gemini/skills` stopped being used. Codex 0.176.0 listed both copies, one from `~/.agents/skills` and one from `~/.codex/skills`. Rename or remove your own copy before you install a skill of the same name, or uninstall the managed one. OpenCode was not checked for this case.
- The staged files are not flushed to disk before publication, only the manifest is. After a power loss during an update, the tree may be incomplete or absent. Status then reports it as modified or missing. Sync repairs a missing tree. For a modified one, move it aside and run sync.
- The manifest does not record device numbers, because Linux can change them between boots. Ownership of the directory rests on the inode, the ownership token and the digest.
- Edit the checkout between commands and avoid editing managed files while an update or removal is running. A same-user edit in the short interval between the final check and the deletion is not detected. When uninstall or sync finds that an entry changed after it moved the entry aside, it moves the entry back under its name. If it cannot, because the name is taken again, it leaves the entry under a hidden `.retired-` name and the message names the path.
- Integrity checks cover contents and Unix permissions. ACLs, timestamps and custom extended attributes are outside the skill format.
- The tests need a filesystem that supports user extended attributes. libc implementations other than glibc and network filesystems are not tested. A review agent ran the test suite under CPython 3.8.20 with every test passing, except one that needs a Git checkout, and no recurring check covers 3.8.
- Agent configuration, skill permissions and project overrides can affect what a session exposes.
