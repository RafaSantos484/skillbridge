# No validation script and no validation workflow

## Decision

The repository has no validation script and no `check` command. Its only workflow is [child-issues.yml](../../.github/workflows/child-issues.yml), which links and closes child issues, as [child issues](../contribution/child-issues.md) describes. No workflow runs a check on the repository's content. Contributors run the [installer tests](linux-installation.md) locally for executable behavior and invoke [Prettier](formatting.md) for formatting.

## Reasons

The skills and the documents about them are static text. An earlier validation script and CI workflow checked the Markdown structure, the frontmatter, the links, the indexes and the wording. Each added check needed rules of its own, and the rules checked form rather than the usefulness of the content. The owner chose on 2026-12-11 to remove them. No further reason was recorded. The skill manager in `bin/skillbridge` is executable and changes the user's files, so it has regression tests that contributors run by hand. The tests check its behavior, not the content of skills or documents.

## Alternatives weighed

Not evaluated.

## Consequences

- Nothing in the repository checks links, indexes, frontmatter or pull request titles. A contributor checks these by hand.
- Nothing runs the installer tests automatically. A contributor who changes `bin/skillbridge` runs them, as the [installation decision](linux-installation.md) describes.
- The rules in [CONTRIBUTING.md](../../CONTRIBUTING.md) and [AGENTS.md](../../AGENTS.md) are not enforced by a tool, except that the child-issues workflow enforces the child pull request line it reads.
- Adding a check or a workflow needs a new decision document, in the folder of its topic. The decision for the existing workflow is in [child issues](../contribution/child-issues.md).
