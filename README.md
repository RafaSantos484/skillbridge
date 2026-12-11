# SkillBridge

SkillBridge is a collection of agent skills. A skill is a folder that gives an AI agent instructions for one task. The skills in this repository are written for any agent, not for one tool.

This repository also holds the conventions for skills, the templates for issues and pull requests, and the documents that explain its choices.

## Layout

```text
.github/           Issue and pull request templates, and the child-issues workflow
bin/skillbridge    Linux command-line skill manager
tests/             Isolated installation and synchronization tests
docs/              Repository documentation, indexed in docs/README.md
skills/            One folder per skill, described in skills/README.md
.gitignore         Files that Git does not track
.prettierignore    Files that Prettier does not format
.prettierrc.json   Prettier settings
package.json       npm scripts and the formatter
package-lock.json  Exact version of the formatter
AGENTS.md          Rules for everyone who changes this repository
CONTRIBUTING.md    Contribution workflow, branches, commits, pull requests and issues
LICENSE            MIT License
```

## Using a skill

From a Linux checkout, add its `bin` directory to your shell path and install a skill for your user. Keep the checkout available for future commands.

```sh
export PATH="$PWD/bin:$PATH"
skillbridge list
skillbridge install implement-and-review
skillbridge status
skillbridge sync
skillbridge uninstall implement-and-review
```

`install NAME` installs or synchronizes one skill. `status [NAME]` shows one skill or all available and managed skills. After updating the checkout, use `sync [NAME]` to refresh one or all managed installations. `uninstall NAME` removes a managed skill and its Claude link. The CLI uses the checkout containing the executable, so it works from other working directories.

See the [Linux installation guide](docs/repository/linux-installation.md) for requirements, agent discovery paths, conflict resolution and recovery. For manual use, read a skill’s `SKILL.md` and keep its supporting files beside it.

## Contributing

Read [AGENTS.md](AGENTS.md) for the rules and [CONTRIBUTING.md](CONTRIBUTING.md) for the workflow. To format the Markdown, JSON and YAML files, install the formatter once and run it:

```sh
npm ci
npm run format
```

## Documents

| Document                             | Covers                                                | Read when                                         |
| ------------------------------------ | ----------------------------------------------------- | ------------------------------------------------- |
| [AGENTS.md](AGENTS.md)               | Rules for everyone who changes the repository         | Before you change anything                        |
| [CONTRIBUTING.md](CONTRIBUTING.md)   | Workflow, branches, commits, pull requests and issues | Before you create a branch, issue or pull request |
| [skills/README.md](skills/README.md) | Skill folder and frontmatter convention               | Before you add or change a skill                  |
| [docs/README.md](docs/README.md)     | Repository documentation index and topic ownership    | When you need the canonical document for a topic  |

## License

The project is licensed under the MIT License. See [LICENSE](LICENSE).
