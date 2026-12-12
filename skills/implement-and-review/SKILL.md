---
name: implement-and-review
description: Coordinate implementation, independent review, corrections and follow-up verification when a user wants agents to examine a new or existing deliverable.
---

# Implement and review

## Establish ownership and scope

Act as coordinator. Establish the intended deliverable, acceptance criteria, applicable rules, authorized actions and any intentional deferrals from the user's request and primary materials. Ask for missing information when it affects a decision. Use the arrangement the user requests or infer the simplest one that fits. If the user authorizes no corrections, run the review and report without editing the deliverable.

| Arrangement          | Initial implementation | Who handles corrections                                 |
| -------------------- | ---------------------- | ------------------------------------------------------- |
| Implement here       | Coordinator            | Coordinator                                             |
| Delegate             | Assigned implementer   | Same implementer unless the coordinator takes ownership |
| Review existing work | Already completed      | Coordinator unless another owner is assigned            |
| Custom               | User's choice          | User's choice                                           |

Assign a fresh reviewer for each independent round. This requires a separate context that can inspect the deliverable without inheriting the implementation conversation. A user can relay a brief to a separate session. Confirm how to return to that reviewer for follow-ups. Honor role and model selections the host supports. If a requested capability is unavailable, explain the affected step and seek a supported arrangement before proceeding with that step.

State the owners, scope and stopping rules briefly. By default run one independent round and allow up to three follow-up verdicts in it. The user can change that limit, set a smaller time or cost budget, require manual checkpoints, or authorize a bounded series of independent rounds with a stopping condition, collecting standing scope instructions then (see Close or continue). Existing authorization suffices within those bounds.

Require an explicit user decision to adopt a materiality bar, change scope, defer a requirement, accept a limitation or accept a risk. For an open-ended task built from scratch, propose concrete boundaries and acceptance criteria up front where they are unclear, and offer a materiality bar the user can define for what affects acceptance. As decisions accumulate, check their combined effect on the original objective and ask the user to resolve any threat to it.

## Identify the work

Before implementing, identify or capture the starting state when possible. Give each reviewed or corrected deliverable a stable reference covering the actual materials, including pending edits and associated assets. Use an existing revision, a scoped snapshot or a retained export. For a mutable artifact, preserve a copy or identify its contents and check for drift before acting on a verdict. If it changed, establish which state the evidence covers and verify the current one.

Implement or delegate the task with its requirements, source materials and permissions. Whenever ownership changes, the incoming owner reads the task and rules, inspects the actual deliverable and its dependencies, and checks its behavior or contents against the requirements before proposing changes. Treat a handoff report as leads. Record what was confirmed and what remains unknown. If the starting state is missing, review the current artifact directly and identify any change or regression claims that cannot be verified. Pause for missing material when it prevents meaningful assessment.

## Open an independent round

Keep a private coordinator record outside the reviewer's materials, using a note or resumable conversation. At each handoff save the round and phase, owners and session references, baseline and candidate references, follow-up count and remaining authorization. Record findings, responses, verdicts and explicit user decisions as they occur. Rounds count reviewers. Revisions count changed deliverables, and several reviews can examine the same revision. Use temporary checkpoints where authorized and consistent with host practice. Use names from the user or project, or a plain sequence such as `iteration 1`, `iteration 2`, `iteration 3`. Map each label to its contents and the round it answers, if any.

Consolidate findings across rounds in that record. Keep each finding's ID, category, severity, originating round, current status and any associated user decision. Distinguish new defects, recurring or substantially equivalent findings, and findings tied to scope ambiguities, proposed requirements or clarified boundaries. Link equivalent reports to the original and preserve their evidence. Treat a covered deferral, limitation or risk as already recorded unless relevant new evidence changes its applicability.

Keep the dispositions distinct. Out of scope means the behavior is outside the required work. An accepted limitation is a known deficiency the user tolerates in the current behavior. Deferred work remains valid for later. A false positive is a technically mistaken finding. An accepted risk is a specific risk the user chose to leave unmitigated for now. Record explicit user rulings and acceptances separately from technical assessments and resolutions.

Start a fresh context with the [reviewer instructions](reviewer.md) and a neutral brief covering the following.

- The original task and applicable rules, including confirmed scope, acceptance criteria, deferred requirements, accepted limitations and risks, any user-defined materiality bar, and other constraints established by the user.
- Access to the full candidate and its stable reference, relevant inputs, baseline if known, and factual limitations on access or comparison.
- Permitted validation, resource constraints and how to request missing source materials.

Carry forward applicable user decisions as plain rules. If a rule cannot be stated without revealing a finding or its reasoning, ask the user how to phrase it. Keep implementer explanations, earlier findings, verdicts, follow-up discussions and predicted outcomes out of the brief. Prefer clean artifact views when shared notes, annotations, revision messages or workspace history reveal prior conclusions. Preserve documentation that belongs to the deliverable. Answer requests for evidence from primary materials. Record unavoidable exposure and its effect. If the reviewer inherited substantive conclusions, restart with a clean context or pause and let the user choose a qualified assessment.

## Handle the verdict

1. Record the reviewer's verdict against the exact candidate. Report the outcome, findings and validation gaps to the user. If approved, close the round. A user decision to stop or accept the remaining limitations also closes the round with the reviewer's actual verdict. So does a user ruling for the owner that settles every remaining disputed finding. Findings the ruling does not cover keep going through the cycle. If evidence is missing, obtain it within scope or pause with the specific blocker.
2. Before assigning more work, apply the stopping rules in step 4. Send the correction owner the findings and reviewed state. Have the owner, who must be an agent, read the full review and judge every finding against the current deliverable and requirements before editing. The owner decides validity and chooses the best correction for the requirement. Apply any user-defined materiality bar and keep below-bar findings in the record with their actual status. Correct every valid in-scope finding unless an explicit user decision permits it to remain for this task. When correcting a finding, fix the error where reported and wherever it recurs in scope, and update related material such as documentation, indexes or examples. Return one forwardable response covering every ID with the owner's judgment, evidence, and the correction or reason it remains unchanged. Explain why any alternative fix satisfies the requirement. Identify the changed artifacts, resulting state, checks and results, or why a relevant check was skipped. Preserve each original finding alongside the response.
3. Return the responses, updated deliverable and comparison with the reviewed state to the **same reviewer in the same context**. Include decisions affecting this round. Count the resulting follow-up verdict, update each finding and route any new findings through the same cycle. Handle that verdict from step 1: report it, and close the round if it approves.
4. Before another correction, follow-up or independent round, check remaining authorization, cost and progress. Pause if the limit is exhausted, positions repeat without new evidence, or the choice requires a consequential change in scope, cost or accepted risk.

   Compare successive verdicts, both follow-up verdicts within a round and independent rounds, for signs that review has stopped converging. Look for increasingly marginal findings, repeated scope ambiguity, proposed new requirements, conflicts with settled decisions, or style preferences unrelated to requirements. With a user-defined materiality bar, consecutive verdicts whose new findings all fall below it are a strong signal. Judge progress against the remaining requirements and evidence. Round count and declining severity alone are insufficient, and a serious late defect still needs attention.

   If review is failing to converge, pause the affected work. Explain the pattern and its impact, and propose specific scope boundaries or acceptance criteria, including a materiality bar the user may adopt. Ask the user to decide and keep unresolved findings visible while waiting.

   Have the owner and reviewer try to settle technical disagreements through a follow-up exchange of evidence. Escalate only unreconciled disagreements. Present each position, its evidence, the unresolved impact and the decision needed. The user's ruling on validity or adequacy of a fix is final. Keep the reviewer's concern in the report when the user rules for the owner. Return a clarification or changed deliverable to the reviewer when verification is needed and authorized.

On interruption, recover the record, check the artifact reference, pending responses and remaining budget, and resume at the first unfinished handoff. A replacement correction owner studies the work as above. If the original review session is lost, preserve its last verdict and outstanding findings. Ask whether to restore the session, end with an incomplete round, or close it as interrupted and start a separately authorized fresh round. A fresh reviewer receives the neutral brief. Carry outstanding IDs from the interrupted round into the final report. After the fresh reviewer returns a verdict, the coordinator may link specific evidence from that review to an earlier finding and record who assessed it. A general approval leaves unaddressed IDs open.

## Close or continue

If the user authorizes edits to the deliverable and project conventions permit or require it, document user-accepted limitations in it as factual constraints on current behavior, applying the usual candidate and verification rules to those updates. Otherwise name each such limitation in the handoff as a recommended documentation update. Preserve deferred work in the appropriate project record when authorized and identify it in the handoff.

At round closure report the reviewed state, verdict, findings with their dispositions, corrections, evidence and unverified areas. Distinguish reviewer approval, a ruling for the owner with the reviewer's retained concern, user acceptance with limitations, and incomplete verification. Use the recorded standing scope rules in the next brief. Collect standing instructions when a bounded series is authorized. Ask for additional standing instructions only when already pausing for the user. Recommend another independent perspective when it could address a specific remaining uncertainty. Start the next round only on user request or within remaining advance authorization and its stopping condition, applying step 4 first. Otherwise end with the final artifact reference, review history and outstanding decisions. On a pause, name the pending decision and the step that will resume.
