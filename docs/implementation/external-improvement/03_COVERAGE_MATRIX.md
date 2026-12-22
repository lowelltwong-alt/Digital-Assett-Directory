# 03 — Coverage and blind spots

Prerequisite: bounded collector and persistent dedupe contract accepted.
Build coverage from actual DAD capability IDs, source paths, owners, interface
and dependency revisions; never manufacture graph relationships from similarity.

| Domain | Inspect for | Evidence sources to review for approval |
| --- | --- | --- |
| MCP/integrations | discovery, output contracts, auth, compatibility | MCP specification and relevant client release notes |
| Asset organization | identity, duplicates, lifecycle, ownership | DAD reuse failures; maintained catalog standards |
| Search/knowledge | ranking, provenance, permissions, freshness | retrieval evaluations and primary research |
| Agents/skills | routing, independent checkers, cost, evaluations | runtime documentation and published evaluations |
| Learning/safety | repeated mistakes and tested prevention | DAD incident regressions and safety advisories |
| Data movement | incremental sync, cache, retry, transport | actual dependencies' release notes and protocols |
| Engineering/operations | tests, observability, CI, recovery | build/runtime official documentation |
| Portability/retirement | platform replacements and maintenance cost | maintained provider/platform capabilities |
| Security/supply chain | dependencies, licenses, external instructions | official advisories and dependency releases |
| Resilience/ownership | export, restore, migration, provider loss | storage standards and measured restore drills |
| Human usability | findability, explanation, approval burden | observed user tasks and accessibility guidance |

These are coverage requirements, not an approved network allowlist. Each live
row records source IDs, target capability/revision, owner, last successful check,
attempt status, unresolved gap and next due review. Missing owners, unsupported
interfaces, unclassified discoveries and stale sources enter a visible gap queue.

Implementation: inventory capability/dependency records; join only exact IDs;
emit unresolved relationships separately; implement a due-source planner that
reserves four weekly slots for adjacent/unfamiliar approaches. First-Monday
blind-spot review uses the same 20-item budget, not an extra research campaign.

When Lowell supplies a missed item, record one reproducible cause: missing
source, missing topic, inactive scheduler, failed retrieval, weak relevance,
stale evidence or notification suppression. Unknown stays unknown. Add a test
when the cause is reproducible. A retrospective replay must say retrospective.

Done: every listed domain has observed coverage or an explicit gap; unknowns
cannot be rendered as 'nothing to improve'; changes to unrelated targets do not
restart existing research.
