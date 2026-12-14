# Agent Operating Detail

This file holds the conditional detail behind `AGENTS.md`. `AGENTS.md` names each
trigger; read the matching section here when the trigger fires. The text below was
moved from `AGENTS.md` unchanged, so it carries the same authority.

## Reusable engineering assets

Before coding, refactoring, or creating repo templates, check
`assets/asset-registry.json`, `registry/coding-asset-registry.json`, and
consult `assets/ai-engineering-preflight/`
when the task involves AI-assisted Python, Rust, mixed-language, or agent
instruction work.

For Python-specific work, also consult
`assets/python-ai-advantage-preflight/` and the underused-idiom card in
`assets/python-underused-idioms/idioms.json` (cite `py-idiom:*` ids in reviews
and lessons). For performance, Rust, or Python-to-Rust migration work, consult
`assets/rust-buildout-guide/rust-buildout.json` and follow its staged path;
profiling evidence comes before any Rust proposal. For task-to-profile routing
and midflight tactic selection, use `registry/preflight-profile-router.json`
and `registry/coding-tactics-radar.json`. For Python, Rust, mixed-language, or
future-language frontier work, consult
`registry/language-coding-advantage-registry.json`; it routes trusted sources,
overlooked patterns, harnesses, and validation gates. These are candidate
guidance unless a record is explicitly reviewed or promoted.

Use the asset's dry-run deployment and audit scripts before applying downstream
repo changes. Installing or consulting the central asset does not authorize
mutating another repository.

Before creating, updating, retiring, replacing, or checking out agent skills,
check `registry/agent-skill-library.json` and `docs/AGENT_SKILL_LIBRARY.md`.
Downstream repos should receive skill pointers or wrappers by local approval;
do not copy full DAD skills, plugins, hooks, or automation into another repo
from the library alone.

For CI, test ownership, path filters, required checks, module boundaries,
monorepo workflows, or cross-repo release lanes, use
`assets/agent-skills/dad-ci-module-boundary-governance/`. Ordinary PR checks
must follow `.ci/module-boundaries.yaml` ownership and declared dependency
edges. Keep scheduled full-system regression separate, and fail closed on
undeclared workflows, silent scope broadening, or path-filtered required checks.
Do not infer a complete dependency graph when observed-edge coverage is absent.

## Long runs, repeated work, and learning discovery

When a command reaches 60 seconds of measured wall time, or is expected to run
for at least 120 seconds, apply
`skill:long-run-optimization-review-pack` once per normalized command signature
per session. Start a high-effort optimization director that delegates independent
algorithm/architecture, primary-source library/web research, and language/runtime
reviews; add a benchmark/parity reviewer and a separate high-effort builder only
when a concrete candidate earns an approved bounded brief. The language review
must consider Rust and existing DAD Rust modules, but profiling and shadow parity
remain mandatory. If subagents are
unavailable, run the same lanes as explicit local checklists and record that
fallback in postflight. Retrigger only after a material implementation change
or a measured duration increase of at least 25 percent.

For instrumented shell-level work, before repeating an expensive command against
unchanged inputs, use the deterministic redundant-work guard.
The second same-state repetition after a prior run of at least five seconds, or
the third same-state repetition when duration is unknown, is a candidate for
reuse, narrowing, batching, or an immutable state-keyed cache. Exact evidence
uses zero model calls; ambiguous changed clusters may use one Luna/low observer,
Terra is reserved for measured redesign, and Sol is reserved for unresolved
high-consequence cross-repository architecture. Suppress intentional benchmarks,
changed inputs, explicit failure retries, and isolation tests. Never cache mutable
current state without an exact invalidation fingerprint, and never store raw
commands or sensitive payloads in DAD. Repetition inside one process requires
explicit work-unit instrumentation; otherwise report `coverage_unavailable`,
never a clean result.

Before postflight for every material build, refactor, investigation, or
cross-repo task, apply `skill:material-work-learning-discovery`. Check the DAD
agent and asset libraries first, then run learning-loop, digital-asset/pattern,
conversation-delta, prompt-curation, and reuse/application lanes. Start the
learning sentinel and prompt screener at low effort and escalate only on
uncertainty or high leverage. Capture explicit reusable decisions and failure
lessons that are absent from final artifacts, but never store raw transcripts,
hidden chain-of-thought, secrets, private payloads, or inferred private
reasoning. Dedupe all outputs and route only privacy-safe candidates through
allowed DAD channels. For every reused or created subagent, record
criterion-level post-use outcomes. Assign or interpret a numeric rating only
under a pinned evaluation profile and methodology with task difficulty or a
comparable cohort, independent evaluator relationship/integrity, and
uncertainty/limitations; otherwise record `unscored`/`insufficient_evidence`.
A task-verification PASS is attempt evidence, not a capability score.
