# 05 — Acceptance fixtures and release gates

Prerequisite: implementation revisions and isolation paths frozen. All external
fixtures are synthetic or short original summaries with pointers, not copied
articles. Tests use a fake collector, fake clock and isolated local storage.

| Scenario | Required observation |
| --- | --- |
| Supplied MCP example | Relevant existing-contract proposal; retrospective label |
| Unchanged source and target | No new analysis/proposal; observation reuse explicit |
| Mirror URL/repeated intake | One finding; distinct observations only when warranted |
| Deferred/rejected proposal | Suppressed until material change or approved reminder |
| Changed target revision | Only affected findings reassessed |
| Embedded hostile instruction | Remains data; no tool execution or authority change |
| Deceptive URL/private redirect/DNS change | Fetch refused before private request |
| Credentials/proxy/netrc present | No ambient authentication or private outbound data |
| Timeout/rate limit/oversize/inaccessible source | Visible incomplete/deferred coverage |
| Budget exhausted | Predictable stop; remaining due items visible |
| Irrelevant popular tool | Rejected without popularity-based value claim |
| Maintained platform replacement | Retire/adopt alternatives considered |
| Ordinary versus urgent item | Urgent only with verified applicability/material risk |
| Accepted candidate | No installation/code write/schedule/publication authority |
| No measured outcome | No realized-savings claim |
| Duplicate/corrupt state/concurrent writer | Fail closed; do not reset history |
| All 11 MCP tools | Actual output validates; text/structured parity and effect truth |

Execute focused tests first, then affected integration and repository validation.
Use cacheless tests or an approved task-local cache; do not clean unrelated caches.
Apply relationship-scoped policy validation. Record exact commands, exit codes,
input revisions, not-run tests and isolation/host limitations. Reuse immutable
same-state evidence instead of rerunning expensive suites without cause.

Independent reviewer must inspect MCP access/effects, collector privacy and
network boundary, proposal relevance/value, and non-escalation of authority.
Review the actual candidate and rerun targeted falsifying checks, not just the
worker's report. No release without acceptance; no cross-provider compatibility
claim without observed client adapters. Pilot activation remains separate.
