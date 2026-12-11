# Work tiers

## Decision

Work takes the smallest of three tiers that fits:

1. A branch and a pull request into `main`, with no issue.
2. A planned-change issue, then a branch and a pull request that closes it.
3. A large-feature parent issue with child issues, an integration branch, child pull requests and a parent pull request.

[CONTRIBUTING.md](../../CONTRIBUTING.md) gives the test for choosing between the tiers.

## Reasons

The owner set the three tiers. No further reason was recorded. Each role in a tier has a template, so a contributor can start from the one that matches the tier.

## Alternatives weighed

Not evaluated.

## Consequences

- Tiers 1 and 2 use the standalone pull request template, and tier 2 also uses the planned-change issue template. Tier 3 uses the large-feature and child-task issue templates and the parent and child pull request templates. [CONTRIBUTING.md](../../CONTRIBUTING.md) gives the details.
- Sub-issue and "blocked by" links between a parent and its children are maintained by hand. The link from a child pull request to its child issue is automated, as [child issues](child-issues.md) describes.
