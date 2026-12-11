# Child issues are linked and closed by a workflow

## Decision

A workflow, [child-issues.yml](../../.github/workflows/child-issues.yml), runs when a child pull request into an integration branch is merged. It links that pull request to its child issue in the issue's Development section, and it closes the child issue as completed, unless the issue is already closed; in that case the reason the issue already has stands. It never closes the parent issue: the parent pull request into `main` does that.

Parent and child issues are still linked as GitHub sub-issues by hand, and dependencies are still recorded as "blocked by" relationships. The workflow checks that GitHub's sub-issue link between the parent and the child, in this repository, agrees with the pull request's `Child issue: #<number>` line and with its head branch. It stops without touching any issue if they do not. [CONTRIBUTING.md](../../CONTRIBUTING.md) describes these steps.

This implementation is final. Any change to the workflow needs a decision by the owner, and a review finding alone does not justify a change.

## Reasons

GitHub links and closes an issue from a closing keyword only when the pull request targets the default branch. A child pull request targets an integration branch, so GitHub does not do it. The owner asked on 2026-12-11 for the workflow to be restored, replacing the earlier decision to handle these links by hand.

The workflow runs with `pull_request_target`, which gives it a token that can write issues, and that event reads pull request data that a contributor can influence. It is written to stay safe under those conditions:

- It runs the file as it stands on the base branch of the pull request, which is the integration branch, so each integration branch runs its own copy. A change to the workflow on an integration branch therefore runs there before `main` has it, and it needs the same review as a change to `main`.
- It checks out nothing and runs no code from the repository.
- Every value from the pull request reaches the script through environment variables, never by expansion into the script.
- Before it touches an issue, it requires three things to agree: the parent named by the integration branch, the one `Child issue:` line in the pull request, and the child named by the head branch. GitHub's sub-issue relationship must then confirm the parent and child pair, and the child must have no sub-issues of its own, because a parent issue is closed only by its own pull request.

The workflow has `issues: write` and `pull-requests: read`, and nothing else.

## Alternatives weighed

- Handle the links and the closing by hand. This was the earlier decision. Replaced on 2026-12-11 at the owner's request, because each child needed a manual step after its merge.
- A workflow that closes the parent issue too. Rejected: the parent pull request into `main` closes the parent issue, through its own `Closes` line.

## Consequences

- Each child pull request has exactly one `Child issue: #<number>` line, with no closing keyword, as [child.md](../../.github/PULL_REQUEST_TEMPLATE/child.md) asks.
- A change to the workflow takes effect on an integration branch only once that branch contains it. An integration branch created before the workflow reached `main` has no workflow until `main` is merged into it, so its child pull requests are not linked or closed.
- A pull request into an integration branch that is neither a child pull request nor the one that brings `main` in fails at the body or branch check, before it touches any issue. The one that brings `main` in is recognized only by its head branch, which must be named `main` in this repository. Any other pull request that merges into an integration branch fails at those checks.
- If the workflow stops before it closes an issue, its run reports the reason, and the contributor links and closes the issue by hand.
- GitHub-side behavior is not verified by this repository: that `pull_request_target` runs the copy of the workflow on the base branch, that the `addCloseIssueReferences` and `closeIssue` mutations accept the token's permissions, that `closedByPullRequestsReferences` lists merged pull requests, that the `Issue.parent` and `Issue.subIssues` fields are available to the token, and how rulesets, branch protection and organization settings treat workflows on integration-branch pull requests. If one of them does not hold, the run stops with an error, and the contributor links and closes the issue by hand.
- Changing this workflow is a security-sensitive change. Its review must check the permissions and the three rules in the workflow header: no checkout, no code from the pull request, and pull request values only through `env`.
