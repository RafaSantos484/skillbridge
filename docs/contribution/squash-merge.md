# Squash merge

## Decision

Every pull request is squash-merged, including a child pull request into an integration branch. The squash commit message must use the pull request title. The title follows the Conventional Commits format in [CONTRIBUTING.md](../../CONTRIBUTING.md).

GitHub's repository settings choose what the squash commit message contains. Those settings are not recorded in the repository.

## Reasons

The owner set this merge method, and on 2026-12-10 confirmed that child pull requests into an integration branch are squash-merged too. No further reason was recorded. Each pull request becomes one commit on `main`.

## Alternatives weighed

Not evaluated.

## Consequences

- With a setting that uses the pull request title only, the commit subjects on a branch do not reach `main`. With other settings, they can appear in the commit body.
- Nothing in the repository checks pull request titles or commit subjects. See [validation and CI](../repository/validation-and-ci.md).
