# Contributing

This document owns the contribution workflow: how work is split, named, committed, reviewed and merged. [AGENTS.md](AGENTS.md) points to it.

## Choose a workflow

Use the smallest tier that fits.

1. **Small and clear.** Create a branch from `main` and open a pull request into `main`. No issue is needed.
2. **Needs planning first.** Open a planned-change issue. Create a branch from `main` and open a pull request into `main` with `Closes #<issue-number>` in its description. Merge when the pull request is approved.
3. **Too large for one reviewable pull request.** Use a parent issue with child issues, as described in [Parent and child work](#parent-and-child-work).

Choosing between tiers 1 and 2: use tier 2 when the change needs agreement on its scope or design before work starts, such as a decision a reviewer must make in advance. Use tier 1 when the scope is already settled and a reviewer can judge the change from the pull request alone.

Choosing between tiers 2 and 3: could a reviewer judge the whole change in one sitting? If yes, use one pull request. If no, split the work.

## Branches

- Name a branch `<type>/<slug>` when no issue is linked, or `<type>/<issue-number>-<slug>` when it is. Use lowercase letters, digits and hyphens in the slug.
- The types are `feat`, `fix`, `docs`, `test`, `refactor` and `chore`.
- The `integration/` prefix is reserved for integration branches. Do not use it for any other branch.
- Delete each branch after it merges.

## Commits

- Use Conventional Commits: `type(scope): imperative summary`. The scope is optional. Example: `docs: explain the skill folder layout`.
- Write the summary in English, in the imperative mood, in about 72 characters or fewer.
- Keep each commit focused on one change. Keep all files of one change in the same branch, so each pull request is complete.
- Use the commit body to explain why a change is needed when the summary does not say it.

## Pull requests

- Squash-merge every pull request, including child pull requests into an integration branch. The squash commit message must use the pull request title, so write the title in the commit format above. GitHub's repository settings choose the squash commit message, and those settings are not recorded in this repository.
- Describe the result by behavior, not commit by commit.
- Never claim a check you did not run. List the checks you ran, with their results.
- Delete optional sections you do not use. Do not write "N/A".
- Choose the template that matches the pull request's role. Add the `template` query parameter, set to the file name, to the compare URL:
  - `standalone.md` for tiers 1 and 2, with `Closes #<issue-number>` only when a planned-change issue exists.
  - `parent.md` for the parent pull request into `main`, with `Closes #<parent-issue-number>`.
  - `child.md` for a child pull request into an integration branch, with `Child issue: #<child-issue-number>`. Do not use a closing keyword in a child pull request. GitHub reads closing keywords only for pull requests into the default branch.

## Issues

- **Planned change.** Use it for tier 2. Sections: Objective, Context, Scope and Acceptance criteria.
- **Large feature.** Use it as the parent for tier 3. Sections: Objective, Motivation, Scope, Non-goals, Open decisions, Global acceptance criteria and a Decomposition table. The global acceptance criteria describe the whole result. They are not the sum of the child criteria.
- **Child task.** Use it for each child of a large feature. Sections: Objective, Context, optional Tasks and Definition of done. The `Parent: #<parent-issue-number>` line at the top links the parent issue by hand, next to the sub-issue link. The objective states a behavior or a decision, never a list of files. The context states only what goes beyond the parent.

## Parent and child work

Use tier 3 only when one pull request cannot be reviewed in one sitting.

1. Open a large-feature issue as the parent. Fill in its scope, non-goals, open decisions and global acceptance criteria.
2. Create the integration branch `integration/<parent-issue-number>-<slug>` from `main`.
3. Open one child task issue for each piece of work. Add each child to the parent as a GitHub sub-issue. Record dependencies with "blocked by" relationships in GitHub.
4. For each child, create a branch `<type>/<child-issue-number>-<slug>` from the integration branch. Open a pull request whose base is the integration branch, and use `child.md`. A child whose dependency is still open waits until that dependency has merged into the integration branch. Child branches are not stacked on each other.
5. Squash-merge each child pull request into the integration branch after review. The child-issues workflow then links the pull request to the child issue and closes the issue as completed, unless the issue is already closed. If the workflow stops, link and close the issue by hand.
6. Open the parent pull request from the integration branch into `main`, using `parent.md`. Its description lists each child once, and its integration review checks the whole result against the parent's global acceptance criteria.
7. Squash-merge the parent pull request. Its `Closes #<parent-issue-number>` line closes the parent issue.

The workflow in `.github/workflows/child-issues.yml` links and closes child issues. It acts only on a merged child pull request into an integration branch, and it never closes the parent issue. See [child issues](docs/contribution/child-issues.md).

## Formatting

Install the formatter once with `npm ci`. Run `npm run format` to format the Markdown, JSON and YAML files with Prettier, and `npm run format:check` to list the files that would change. The repository has no validation script and no validation workflow, as [validation and CI](docs/repository/validation-and-ci.md) records.

For installer changes on Linux, run `python3 -m unittest discover -s tests -v` from the checkout. See the [installation decision](docs/repository/linux-installation.md).
