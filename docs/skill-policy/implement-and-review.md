# Design of the implement-and-review skill

[Issue 2](https://github.com/RafaSantos484/skillbridge/issues/2) calls for independent assessment of both new and existing work. These decisions apply to the [implement-and-review skill](../../skills/implement-and-review/SKILL.md).

## Decision

- **Roles.** The coordinator and the correction owner are assigned per task. They can be the same agent or different ones, and a new owner inspects the artifact before acting.
- **Reviewer context.** Each independent round starts a fresh reviewer with its own instruction file, primary materials and a neutral brief.
- **Carried scope rules.** Scope instructions from the user, such as matters outside the review, pass to later reviewers as plain rules without the findings behind them.
- **Evaluated findings.** The correction owner, an agent and not the user, judges each finding and chooses the best fix, which can differ from the reviewer's suggestion. The owner also updates related material, such as documentation. The user decides only a disagreement that the owner and the reviewer cannot reconcile, whether it concerns validity or the adequacy of a fix. That decision is final and can go either way.
- **Follow-up.** The same reviewer verifies the corrections in the same context. The coordinator keeps a small private record for recovery and reporting.
- **Limits.** Automation is bounded: one round and three follow-up verdicts by default, with escalation to the user for stalled or consequential decisions.
- **Work states.** The skill identifies artifact states independently of rounds and version control. Temporary checkpoints are optional, and their names come from the user or the host project. The skill only suggests a plain sequence such as `iteration 1`, `iteration 2`, `iteration 3`. A label has no meaning of its own, and the record maps each one to its contents and the round it answers, if any.

## Reasons

- **Roles.** Coordinating, implementing and reviewing are separate duties, but they do not need separate agents. Assigning ownership per task lets one review cycle serve every arrangement. The handoff rule keeps a new owner from acting on a report instead of the deliverable.
- **Reviewer context.** A reviewer is useful when it judges the deliverable on its own evidence. Implementer explanations and earlier findings carry conclusions that anchor the reviewer. A neutral brief still supplies intent, binding decisions and limits, which a diff alone omits. The reviewer instructions live in their own file, so a reviewer receives its own procedure without the coordinator's workflow. Isolation depends on the host, so the skill tells the coordinator to assess shared-artifact exposure and record it.
- **Carried scope rules.** A fresh reviewer knows nothing about what the user already ruled out, so it can repeat a settled point and force the same decision again. A rule such as "do not report X" settles that without telling the reviewer what was found or how it was resolved. A rule that cannot be phrased that way goes back to the user. The coordinator records rules whenever the user gives them and collects standing rules when a series of rounds is authorized, so carrying them never waits for a question at closure.
- **Evaluated findings.** A reviewer can be wrong about a claim, or right about the problem and wrong about the fix. The owner holds the requirements and the surrounding material, so the owner is placed to choose the better correction. Related material, such as documentation and indexes, goes stale if only the flagged spot changes. The reasoned response lets the reviewer evaluate the owner's choice instead of trusting it. When they still disagree, the user's ruling is recorded as the user's decision, so it is not mistaken for a verified correction or an accepted risk.
- **Follow-up.** Verifying a correction depends on the reviewer's own earlier findings and reasoning, so notes alone cannot replace the reviewer. The private record exists for recovery and reporting, and a lost reviewer leaves an explicitly interrupted cycle.
- **Limits.** An unbounded loop can repeat a dispute, and a universal hard limit can cut off productive work. Three follow-ups is a judgment, not a measured value: it allows a correction, a fix for a regression found while verifying it, and a final check. The user can change it, and accepting a risk does not erase the technical finding.
- **Work states.** Mandatory commits exclude work that has no version control, and commit history can show review conclusions to later reviewers. A numbering scheme with fixed meanings is a workflow preference, and the user or the host project is better placed to choose it. Keeping the meaning in the record works in every environment. The record stays the authority for what each label contains.

## Alternatives weighed

- A dedicated orchestrator agent. Rejected: it adds a handoff even when the implementer can coordinate. Separate workflows for each arrangement were also rejected, because they duplicate the review cycle.
- A diff alone as reviewer input. Rejected: it omits intent and surrounding behavior. The full implementation conversation was rejected too, because it supplies earlier conclusions.
- Passing nothing to later reviewers. Rejected: settled points get reported again. Passing the earlier findings was rejected as well, because it anchors the reviewer.
- Applying each finding and its suggested fix as written. Rejected: it replaces the owner's judgment with the reviewer's and can add a worse fix or a wrong change.
- A reviewer rebuilt from notes after each follow-up. Rejected: it loses continuity. Session memory alone was rejected because an interruption would be hard to recover from.
- Unlimited retries or a universal hard limit. Rejected for the reasons given above.
- Mandatory temporary commits. Rejected because they exclude non-versioned work. A fixed numbering scheme for labels was rejected too, because it would impose one workflow on every project that uses the skill.

## Consequences

- A reviewer can request more evidence, and shared artifact history can still reveal prior reasoning, so the coordinator assesses exposure.
- A fresh review cannot certify the previous reviewer's agreement, and a general approval leaves unaddressed finding IDs open.
- A carried rule still hints at an earlier concern, and the coordinator decides how far to narrow its wording.
- A ruling for the owner that settles every disputed finding closes the round with the reviewer's actual verdict. The closure report lists it as its own outcome and keeps the reviewer's concern, so the outcome shows who decided.
- A correction can touch more than the flagged spot, so the reviewer verifies the related changes as well.
- Additional rounds spend a separate authorization.
- An export can identify a document as precisely as a revision identifies tracked files. A missing baseline limits claims about change and still allows direct assessment.
- Labels depend on the coordinator keeping the record, since a label alone does not show which round it answers. Temporary checkpoints are scaffolding, and the host project decides whether to keep or rewrite them after the work closes.
