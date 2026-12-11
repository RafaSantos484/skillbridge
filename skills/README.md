# Skills

A skill is a folder that gives an AI agent instructions for one task. This file defines the folder convention.

## Layout

```text
skills/
  README.md
  <skill-name>/
    SKILL.md
    <supporting files, optional>
```

- Put one folder per skill directly under `skills/`. Nothing else belongs in `skills/` except this README.
- The folder name is the skill's `name`. Use lowercase letters and digits, separated by single hyphens, with at most 64 characters.
- Every skill folder has a `SKILL.md`.
- Supporting files, such as reference notes, examples or scripts, are optional. Link each supporting file from `SKILL.md`, so an agent can find it.

## Frontmatter

`SKILL.md` begins with a frontmatter block that has the two fields every skill needs, `name` and `description`. The [Agent Skills specification](https://agentskills.io/specification) defines them, and this repository uses no other field:

```yaml
---
name: skill-folder-name
description: One sentence that says what the skill does and when to use it.
---
```

- `name` equals the folder name.
- `description` is one line of at most 1024 characters.
- Quote a value when YAML would read it as something other than the text you wrote, such as a value that contains ` #`.

## Body

Keep the instructions agent-agnostic, as the rule in AGENTS.md requires. Write them in plain Markdown. Describe the capability a step needs, such as "read files in the repository" or "run the project's tests", rather than the name of one vendor's tool.

## Versioning

Installations track repository revisions and content digests. See [skill versioning](../docs/skill-policy/versioning.md).
