# Issue and pull request templates

## Decision

The repository has three issue templates and three pull request templates:

- Issues: planned change (tier 2), large feature as the parent (tier 3) and child task (tier 3).
- Pull requests: standalone (tiers 1 and 2), parent (the parent pull request into `main`) and child (a child pull request into an integration branch).

Blank issues are disabled in `.github/ISSUE_TEMPLATE/config.yml`, so every issue starts from one of the three templates. The repository has no bug-report template. A reported bug is opened as a planned-change issue when it needs agreement on scope first, and as a pull request otherwise.

## Reasons

[CONTRIBUTING.md](../../CONTRIBUTING.md) gives each role a template: the planned-change issue for tier 2; the large-feature and child-task issues for tier 3; and the standalone, parent and child pull request templates for the matching pull requests. Dropping any of them would leave a role without a template. No further reason was recorded.

## Alternatives weighed

- Keep only the large-feature issue template and the standalone and child pull request templates. Rejected: tier 2 would have no issue template, tier 3 would have no child-task issue template, and tier 3 would have no parent pull request template.

## Consequences

- Six template files are maintained. Their sections follow the rules in [CONTRIBUTING.md](../../CONTRIBUTING.md), so a change to a rule means a change to a template.
