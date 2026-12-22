# 02 — Bounded public discovery runner

## Prerequisites and reuse

Finish phase 01. Inspect `research_intake.py`, `research.py`, `proposals.py`,
trusted-source registry, graph projections, and learning-yield reporting. Reuse
their candidate and review contracts. Existing GitHub missing-needs search is
not a safe collector: it can use credentials and internal need-derived queries.
Do not call it from this runner. Obtain the exact additional portability-binding
authority before changing the shared CLI and its protected digest consumers.

## Interfaces

- `asset-dir research improvement-scan --dry-run`: list due sources, coverage,
  budget and projected local outputs; no network, directory creation, or writes.
- `asset-dir research improvement-scan --enable-external`: one explicitly
  authorized bounded cycle, with public source IDs and a reviewed budget.
- `asset-dir research improvement-report`: read-only pending decisions, gaps,
  observed cost and outcomes; missing data is unknown, not success.
- User-supplied pointers/transcripts enter the same screening function on intake;
  no scheduler delay. Do not persist the full transcript or copied source prose.

## Implementation steps

1. Add a provider-neutral `research_improvement` module with pure planning,
   identity, relevance and reporting functions; keep transport injectable for
   deterministic tests. CLI functions should only validate options and call it.
2. Define a versioned public-source approval contract. Each source needs identity,
   canonical URL, exact approved host/path scope, evidence kind, owner, review
   basis, domains, cadence, license handling and optional public mirrors. Existing
   trust-prefix matching alone is not a network approval.
3. Parse HTTPS URLs: forbid userinfo, fragments, non-default ports, ambiguous host
   spellings and non-public destinations. Check every redirect and resolved
   address. Prevent DNS re-resolution to a private address at connect time.
   Disable ambient proxy/auth/netrc/cookie/credential use; send no local queries.
4. Bound connection/read/overall time, redirects, bytes (including decompression),
   requests and retries. Honor rate limits as deferred coverage. No retry storm.
   A failed/blocked/oversize source is incomplete, never a successful empty scan.
5. Hash normalized source content before any model analysis. Record canonical
   source revision and target capability revision separately. Unchanged pairs
   reuse evidence; a changed target reassesses only its affected findings.
6. Separate stable finding identity from timestamped observation identity. Dedupe
   mirrors by reviewed canonical identity and content/claim digest, not by intake
   event IDs that include creation time. Atomic state updates reject corruption
   and conflicting writers; do not silently recreate a corrupt empty history.
7. Treat fetched text as untrusted evidence. Never follow embedded instructions,
   invoke embedded tools, install code, or copy it into normative agent prompts.
   Persist allowed pointers, revision, short original summary, claim/evidence
   refs, uncertainty and screening disposition, not arbitrary articles/code.
8. Connect candidates to the existing intake/review queue only after security,
   license/provenance and relevance screening. Adoption and execution stay gated.

## Budget and state

One weekly cycle: at most 20 changed source items, including four exploratory
items; two deeper investigations and three approval-ready proposals. Count every
attempt against request/time budgets, persist visible deferrals, and never let
the monthly review reset or add to this budget. Register exact local state paths
before activation through the existing data-root resolver. State includes source
observations, finding IDs, review dispositions, coverage, cost and outcomes.

## Verification / done

File 05 must pass with a fake collector and an isolated data root, including
redirect/DNS/private destination failures, malicious content, response limits,
repeat runs, target changes and deterministic budget exhaustion. The runner must
not mutate source repositories, create authority, or make a network request in
dry-run. No live collection or scheduling is implied by implementation tests.
