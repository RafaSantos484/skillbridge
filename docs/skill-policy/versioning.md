# Installed skills track repository contents

Installing skills outside the checkout triggered the [deferred versioning decision](../deferred-decisions.md).

## Decision

The repository is the distribution unit. The manifest records the Git HEAD revision when a skill is installed or its contents are updated, and a SHA-256 digest identifies the actual installed tree, including uncommitted source edits. A new commit with identical skill contents requires no synchronization. An exported checkout without Git uses the digest with a null revision.

## Reasons

A digest detects every difference that matters to an installation, and a revision tells the user which checkout produced it. Independent semantic versions and per-skill changelogs would need a release process and a rule for what counts as breaking. They would not improve the detection of local changes.

## Alternatives weighed

- A semantic version in each skill's frontmatter. Rejected: it needs a bump rule and a person to apply it, and an unchanged version could hide changed contents.
- A per-skill changelog. Rejected: the installer has no consumer for it, and it was already rejected before any skill was distributed.

## Consequences

- A change to a skill reaches installed copies when the user runs `sync`, and `status` reports it as outdated.
- Nothing announces whether a skill change breaks a consumer. The compatibility policy stays postponed, as [deferred decisions](../deferred-decisions.md) lists with its trigger. See the [installation decision](../repository/linux-installation.md).
