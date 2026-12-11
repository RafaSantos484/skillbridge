# Deferred decisions

These decisions are postponed. Each has a trigger: the event that makes the decision due. Until its trigger occurs, nothing described here is implemented.

| Item                       | Trigger                                         | Document                                    |
| -------------------------- | ----------------------------------------------- | ------------------------------------------- |
| Skill compatibility policy | A skill change would break an existing consumer | [versioning.md](skill-policy/versioning.md) |

Installing skills outside the checkout already triggered the other half of the former versioning decision, and [versioning.md](skill-policy/versioning.md) records it. When a trigger occurs, write the decision in the matching folder under `docs/`, and update the document it replaces. The child-issue workflow is not deferred. Its security conditions are in [child issues](contribution/child-issues.md).
