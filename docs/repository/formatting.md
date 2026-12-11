# Formatting

## Decision

Prettier formats the Markdown, JSON and YAML files of the repository. `npm run format` rewrites the files. Python files, such as `bin/skillbridge` and the tests, are outside Prettier, and no formatter or linter is configured for them. `npm run format:check` lists the files that would change and writes nothing.

Prettier is pinned to an exact version in `package.json` and `package-lock.json`. Install it with `npm ci`. The settings are in `.prettierrc.json`, with `proseWrap` set to `preserve`, so a paragraph is not rewrapped. `.prettierignore` excludes `package-lock.json` and `node_modules/`.

The formatter checks no content, and no workflow runs it. See [validation and CI](validation-and-ci.md).

## Reasons

The repository holds Markdown, JSON and YAML files written by several people and agents. Without a formatter, the layout of each file depends on its author. The owner chose to keep a formatter on 2026-12-11. No further reason was recorded.

## Alternatives weighed

- Prettier with `proseWrap` set to `always`. Rejected: it would rewrap every existing Markdown paragraph.

## Consequences

- A change to Prettier, or to its settings, changes `package.json` or `package-lock.json`, so it should be reviewed like any other change.
