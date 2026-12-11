# SkillBridge

SkillBridge is a collection of agent skills. A skill is a folder that gives an AI agent instructions for one task. The skills in this repository are written for any agent, not for one tool.

This repository also holds the conventions for skills, the templates for issues and pull requests, and the documents that explain its choices.

## Layout

```text
.github/           Issue and pull request templates, and the child-issues workflow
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

A skill is a folder under `skills/`. Read its `SKILL.md` first, and load a supporting file only when `SKILL.md` links to it. To use a skill, copy its folder to the place your agent reads skills from, or point the agent at its `SKILL.md`.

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
