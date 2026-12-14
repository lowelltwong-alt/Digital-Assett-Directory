# Agent Operating Contract

This file is read by Codex and may be imported by Claude Code through `CLAUDE.md`.

## Read first

1. `AI_FRONT_DOOR.md`
2. `MACHINE_NAVIGATION_MANIFEST.json`
3. `registry/source-of-truth.json`
4. `registry/design-authority.json`
5. `AI_TABLE_OF_CONTENTS.md`
6. task-relevant schemas, registries, and roadmap gates

## Reusable engineering assets

Check these before building something reusable. Full conditions are in
`docs/AGENT_OPERATING_DETAIL.md`.

- Any coding, refactor, or repo template: `assets/asset-registry.json`,
  `registry/coding-asset-registry.json`, `assets/ai-engineering-preflight/`.
- Python: `assets/python-ai-advantage-preflight/` and
  `assets/python-underused-idioms/idioms.json` (cite `py-idiom:*` ids).
- Performance, Rust, or Python-to-Rust: `assets/rust-buildout-guide/rust-buildout.json`.
  Profiling evidence comes before any Rust proposal.
- Profile routing and midflight tactics: `registry/preflight-profile-router.json`,
  `registry/coding-tactics-radar.json`.
- Language frontier work: `registry/language-coding-advantage-registry.json`.
- Agent skills: `registry/agent-skill-library.json`, `docs/AGENT_SKILL_LIBRARY.md`.
  Downstream repos get pointers or wrappers by local approval, never full copies.
- CI, test ownership, required checks, module boundaries, cross-repo release lanes:
  `assets/agent-skills/dad-ci-module-boundary-governance/` and
  `.ci/module-boundaries.yaml`. Fail closed on undeclared workflows, silent scope
  broadening, or path-filtered required checks.

These are candidate guidance unless a record is explicitly reviewed or promoted.
Consulting an asset does not authorize mutating another repository; use its
dry-run deployment and audit scripts first.

## Before material work

CLI examples use `asset-dir` when DAD is installed. If `asset-dir` is not on
`PATH`, first try the stable user shim at `$HOME/.dad/bin/asset-dir` or
`$HOME\.dad\bin\asset-dir.ps1`. In a raw source checkout, use
`PYTHONPATH=src python -m digital_asset_directory.cli ...` instead; in
PowerShell, set `$env:PYTHONPATH='src'` before running the command.

Run a preflight:

```text
asset-dir agent preflight --repo . --agent <agent-id> --task "<task>"
```

Use an arbitrary non-empty `<agent-id>` such as `codex`, `claude-code`,
`cursor`, `copilot`, `human`, `ci`, or `other`. DAD's durable contract is
agent-agnostic; runtime-specific files and hooks are optional adapters.
Internal agent integrations default to MCP-style tools, resources, and prompts
over direct vendor APIs. Direct APIs are external fallback adapters only; MCP
tools with side effects still require the DAD lifecycle, audit records, and
human gates. See `docs/MCP_FIRST_INTEGRATION_POLICY.md`.

Transport/data-plane checks are part of normal orientation. Runtime data should
resolve through `DAD_DATA_ROOT` only after an initialized marker exists; a
configured-but-uninitialized root must still fall back to legacy paths. Inspect
with:

```text
asset-dir data status
asset-dir transport audit
asset-dir daemon status
asset-dir journal status
```

State the route, scope, validation plan, and stop conditions before editing.

If preflight returns `required_learning_rule_acknowledgements`, or if matching context
appears later during calibration, duplicate/variant review, temp-fixture review, or lesson
reuse, run a midflight check:

```text
asset-dir agent midflight --session <SESSION_ID> --context "<context>" --path "<path>" --ack-rule "<rule-id>"
```

Do not continue a matching task while required learning-rule acknowledgements are missing.

For material coding, governance, mail, enrollment, schema, registry, public/private,
or cross-repo work, use the preflight `recommended_review_lanes`:

- `review-lane:red-team-and-premortem` checks the current change for bugs,
  false confidence, governance drift, sensitive-data movement, and missing tests.
- `review-lane:lesson-asset-harness-scout` looks for reusable lessons, novel or
  important digital assets, coding-harness ideas, skill updates, and DAD needs.

Use subagents for those lanes when the environment supports them and the work is
large enough to benefit. Otherwise run them as explicit checklist prompts. Record
useful findings in postflight, and for downstream repos route candidate learning
through the repo outbox only when local policy allows. Do not copy private rows,
secrets, or long source blobs into DAD learning records.

Three conditional procedures apply only when their trigger fires. Read the
matching section of `docs/AGENT_OPERATING_DETAIL.md` at that point, not before:

- **Long runs.** A command reaches 60 seconds of wall time, or is expected to run
  at least 120 seconds: apply `skill:long-run-optimization-review-pack` once per
  command signature per session.
- **Repeated work.** The second same-state repeat of a command that took at least
  five seconds, or the third when duration is unknown: use the deterministic
  redundant-work guard before running it again.
- **Learning discovery.** Before postflight on every material build, refactor,
  investigation, or cross-repo task: apply `skill:material-work-learning-discovery`.
  Never store raw transcripts, hidden chain-of-thought, secrets, private payloads,
  or inferred private reasoning.

## Operating rules

Agents must:

- inventory before editing;
- preserve source-repository authority boundaries;
- keep raw observations immutable and append-only;
- treat generated metadata, links, scores, and synergies as candidates;
- use stable asset identity and separate revision identity;
- preserve provenance and confidence labels;
- keep changes narrow and reversible;
- run task-relevant validation;
- report exact commands and results;
- capture at least one explicit lesson or state that no reusable lesson was found;
- honor reviewed deterministic learning rules surfaced by preflight or midflight;
- produce a postflight before reporting completion.

Agents must not:

- mutate scanned source files during discovery;
- store secrets or raw credentials;
- infer a source repo's canon from runtime evidence;
- silently change registry semantics;
- mark roadmap work complete without acceptance evidence;
- claim tests passed unless they were run;
- treat graph centrality, similarity, entropy reduction, stars, or model output as proof of truth or value;
- auto-merge external code without license, provenance, security, and compatibility review.

## Required postflight

```text
asset-dir agent postflight --session <SESSION_ID> --repo . --summary "<summary>" --test "<command that passed>" --test-not-run "<command not run>"
```

The final report must include:

- files changed;
- commands run;
- tests run and results;
- tests not run;
- confirmed findings;
- inferred findings;
- assumptions;
- unknowns;
- reusable lessons;
- remaining risks.

Postflight should also close the review lanes with `--review-lane` records:

```text
--review-lane "review-lane:red-team-and-premortem:<subagent|checklist|not_applicable|not_run>:<summary>"
--review-lane "review-lane:lesson-asset-harness-scout:<subagent|checklist|not_applicable|not_run>:<summary>"
```

If a lane was not run, record `not_run` or let postflight default it to
`not_run`; do not leave lane status implicit.

## Validation baseline

```bash
$env:PYTHONPATH='src'
python -m pytest
python -m digital_asset_directory.cli validate
python -m digital_asset_directory.cli roadmap check --no-update
```

<!-- BEGIN DIGITAL_ASSET_DIRECTORY_GOVERNANCE -->
## Digital Asset Directory enrollment contract

Repo enrollment ID: `dad`
Central DAD hub: `dad://hub/Digital-Assett-Directory` resolved by `--hub`, `DAD_HUB`, or
`~/.dad/hub.json`.
Contract: `.digital-asset/dad-integration.json`

Before material AI-assisted work, read this repo's front door and run:

```text
asset-dir agent preflight --repo . --agent <agent-id> --task "<task>"
```

`<agent-id>` is any arbitrary non-empty string; Claude, Codex, Cursor, Copilot,
human, CI, and future runtimes are optional adapters over the same DAD contract.

Read the returned `context_pack` before editing. If DAD is unavailable, local
coding may continue with a logged warning, but cross-repo writes, public
release, enrollment apply/update, protected repo work, and mail containing
sensitive payloads fail closed unless a named human bypass is recorded.

Use `.digital-asset/context-map.json` to decide which DAD assets, skills,
templates, architecture references, governance maps, or data maps are relevant.
Mail is checked daily by digest; asset, skill, template, architecture,
governance-map, data-map, and enrollment freshness checks are weekly and should
surface preflight warnings only when stale.

DAD may write broadly only during `asset-dir enroll apply` or
`asset-dir enroll update-apply` with a reviewed approval ID. Normal recurring
DAD operation writes only to `.digital-asset/mail/**`.

Mail, assets, skills, and templates are candidate evidence until reviewed
locally. This repo keeps local source authority and decides whether to adopt
any suggestion. Public-facing repos cannot receive private/internal/
restricted/unknown-origin mail without a DAD human release record.

If work is PR-ready, an actual PR is open, or a branch is intentionally left
after a work session, record branch/PR status, owner or next reviewer,
validation refs, next action, and escalation date. Send metadata-only DAD mail
for stuck, superseded, duplicate, conflict-heavy, or stale PR/branch queues when
local policy allows.

Close material work with postflight and include the preflight trace ID plus any
used, ignored, failed, or harmful DAD recommendations.
<!-- END DIGITAL_ASSET_DIRECTORY_GOVERNANCE -->
