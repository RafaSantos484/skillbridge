# Agent instructions

These are the rules for everyone who changes this repository: human contributors and AI coding agents alike. Read this file before you change anything. [docs/README.md](docs/README.md) indexes the other documents.

## What this repository is

SkillBridge is a collection of agent skills. Each skill is a folder under `skills/` with a `SKILL.md` file. The repository also holds the conventions for skills, the templates and the workflow for changing the repository, the Linux command-line tool that installs the skills (`bin/skillbridge`, with its tests), and the documents that explain them.

## Rules

- Write each skill so that any AI agent can use it. Use plain Markdown, and do not depend on the syntax, instruction files or features of one tool. This is the only rule about the wording of skills. The folder and frontmatter conventions are in [skills/README.md](skills/README.md).
- Add a skill as `skills/<name>/SKILL.md`. Follow [skills/README.md](skills/README.md) for the folder and the frontmatter.
- Document each consequential decision in the matching folder under `docs/`, and list it in that folder's `README.md`.
- Follow [CONTRIBUTING.md](CONTRIBUTING.md) for branches, commits, pull requests and issues.
