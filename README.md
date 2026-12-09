# Digital Asset Directory (DAD)

[![validate](https://github.com/lowelltwong-alt/Digital-Assett-Directory/actions/workflows/validate.yml/badge.svg?branch=main)](https://github.com/lowelltwong-alt/Digital-Assett-Directory/actions/workflows/validate.yml)
![python](https://img.shields.io/badge/python-3.11%2B-blue)
![rust](https://img.shields.io/badge/rust-scan%20core-orange)

**A local-first knowledge graph of everything you have built, and a governed
operating layer that makes AI coding agents read it before they build anything
new.**

Most people who build with AI end up with dozens of repositories full of
prompts, schemas, skills, tests, lessons, and half-finished ideas, and no way
to answer "have I already solved this?" DAD scans those repositories
read-only, gives every file a stable identity, connects the files into a
graph, and then puts that graph to work: it finds orphans, duplicates, dormant
assets, and pairs that would be worth more together, and it hands agents a
ranked context pack before they start a task.

## What it answers

- What have I already built, and which of it is reusable, verified, stale,
  duplicated, or missing context?
- Which forgotten asset just became relevant because something new appeared?
- Which two or three assets could combine into a higher-value capability?
- What missing piece would activate an otherwise dormant asset?
- What should an AI agent read before it starts this build?
- What lesson from this build must be captured for the next one?

## Try it in two minutes

The demo points the scanner at this repository itself. It needs no
credentials and no network access.

```bash
git clone https://github.com/lowelltwong-alt/Digital-Assett-Directory.git
cd Digital-Assett-Directory
python -m venv .venv && . .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -e .

asset-dir scan --hub . --config examples/demo_config/sources.demo.yaml --local-only --max-files 300
asset-dir status --hub .
asset-dir context "evaluation harness and learning loops" --hub .
```

A 300-file scan takes under a minute and writes everything to git-ignored
folders:

| Output | Where |
| --- | --- |
| Catalog (SQLite + JSONL) | `state/catalog.sqlite3`, `processed/catalog/assets.jsonl` |
| Knowledge graph (JSON, edges, duplicate clusters, deltas) | `processed/graph/` |
| Synergy candidates and activation triggers | `processed/graph/synergies.jsonl`, `processed/graph/activation_triggers.jsonl` |
| Alert inbox for human review | `processed/alerts/alert_inbox.md` |
| Scan summary | `processed/reports/scan_summary.md` |
| Context packs for agents | `processed/context_packs/` |

Drop `--max-files` to scan the whole repository. On a small cloud container
that took about four minutes and produced 1,760 assets, 6,949 graph edges, 113
duplicate clusters, 307 synergy candidates, and 94 activation triggers, with
`source_files_mutated: false`.

To scan your own work, copy `config/sources.example.yaml` to
`config/sources.local.yaml`, point it at your folders, and run
`asset-dir scan`. See [docs/OPERATIONS.md](docs/OPERATIONS.md) and
[docs/DAD_LOCAL_DEPLOYMENT.md](docs/DAD_LOCAL_DEPLOYMENT.md) for the full
setup, including the Windows bootstrap scripts.

## How it works

```mermaid
flowchart TD
    A[Local folders and GitHub repos] --> B[Read-only source adapters]
    B --> C[Raw immutable observations]
    C --> D[Stable asset identity + revision identity]
    D --> E[Identity ladder: fingerprint, SHA-256, chunk hashes, MinHash]
    E --> F[(SQLite catalog + JSONL)]
    F --> G[Knowledge graph + value and freshness scoring]
    G --> H[Orphan and missing-part radar]
    G --> I[Dormant-asset activation radar]
    G --> J[Synergy candidates]
    G --> K[Context packs for agents]
    H & I & J & K --> L[Human review and governed promotion]
    C -.-> M[Append-only audit log]
    L -.-> M
```

**Identity that survives edits.** An `asset_id` names a logical asset and a
`revision_id` changes with its content, so an edited file is a new revision of
the same thing. Similarity is layered deliberately: metadata fingerprint, exact
SHA-256, deterministic chunk hashes, MinHash near-duplicates, then graph
relationships. Embeddings sit behind explicit privacy, license, and evaluation
gates. See
[docs/ASSET_IDENTITY_AND_SIMILARITY_LADDER.md](docs/ASSET_IDENTITY_AND_SIMILARITY_LADDER.md).

**Deterministic first.** Scanning, hashing, tagging, graph construction, and
scoring use no model calls, so two runs over the same input give the same
catalog. Where a model would help, the system produces a *candidate* and says
so.

**Candidates, not conclusions.** Every generated link, score, synergy, and
recommendation is labeled as a candidate with its evidence and confidence
until a human reviews it. Graph centrality, similarity, and model output are
never treated as proof of value.

**Read-only by default.** Source files are hashed before and after a scan and
are never edited, moved, or deleted. Symlinks are not followed. Secrets,
`.env` files, keys, and dependency folders are excluded, and absolute local
paths are replaced with source aliases in every output.

## The agent operating layer

The catalog is half of the project. The other half is a lifecycle that any
coding agent (Claude Code, Codex, Cursor, Copilot, or a human) follows around
material work:

```bash
asset-dir agent preflight  --repo . --agent claude-code --task "Implement a new scanner"
asset-dir agent midflight  --session <SESSION_ID> --context "<what changed>"
asset-dir agent postflight --session <SESSION_ID> --repo . --summary "..." --test "pytest"
```

- **Preflight** returns a context pack of relevant prior assets, reviewed
  learning rules the agent must acknowledge, and recommended review lanes
  (red-team and premortem, lesson and asset scouting).
- **Postflight** records what changed, which tests ran and which did not, and
  at least one reusable lesson, so each build leaves the next one better
  informed.
- **Hooks and CI enforce it.** Claude Code hooks, Git hooks, and a CI contract
  check back the written rules, because instructions alone are not
  enforcement. See
  [docs/HARNESS_VS_DETERMINISTIC_ENFORCEMENT.md](docs/HARNESS_VS_DETERMINISTIC_ENFORCEMENT.md).

Around that core sit a read-only **MCP server** that exposes the graph to
agent hosts (`asset-dir mcp graph-stdio`), a **skill and subagent library**
with post-use evaluation records, **cross-repo enrollment** with human
approval gates, a **mail center** for metadata-only messages between enrolled
repositories, and an **exceptions lake** that turns failures into candidate
lessons.

## What is in the repository

| Area | Contents |
| --- | --- |
| `src/digital_asset_directory/` | About 131,000 lines of Python across 142 modules: scanners, identity, graph engine, radars, agent lifecycle, MCP server, CLI |
| `tools/dad_scan_core/` | Rust crate for deterministic scan probes, called from Python through a bridge |
| `tests/` | 2,175 tests |
| `schemas/` | 201 JSON Schemas for every record the system writes |
| `registry/` | Machine-readable registries: sources of truth, capabilities, skills, learning rules |
| `ontology/`, `config/taxonomy.yaml` | SKOS taxonomy and RDF/OWL ontology seeds |
| `docs/` | Architecture, data flow, governance, and design records |
| `roadmap/` | Phased roadmap with machine-checkable acceptance gates and evidence |
| `.ci/module-boundaries.yaml` | CI ownership contract: every changed path must belong to a module, and scope changes need a reviewed exception |

Good places to start reading:

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/KNOWLEDGE_GRAPH_MODEL.md](docs/KNOWLEDGE_GRAPH_MODEL.md)
- [docs/ORPHAN_ACTIVATION_AND_SYNERGY_RADAR.md](docs/ORPHAN_ACTIVATION_AND_SYNERGY_RADAR.md)
- [docs/ASSET_VALUE_MODEL.md](docs/ASSET_VALUE_MODEL.md)
- [docs/AI_GOVERNANCE.md](docs/AI_GOVERNANCE.md)
- [docs/SECURITY_AND_PRIVACY.md](docs/SECURITY_AND_PRIVACY.md)

## Core commands

```bash
asset-dir scan                      # read-only inventory, then catalog, graph, radars, alerts
asset-dir status                    # catalog and latest-scan summary
asset-dir context "<query>"         # ranked context pack for a topic
asset-dir idea "<idea>"             # context pack for a build idea
asset-dir recommend skills          # skills worth extracting from repeated patterns
asset-dir recommend swarm "<goal>"  # candidate agent team for a goal
asset-dir research missing          # candidates for missing parts
asset-dir lesson add ...            # capture a reusable lesson
asset-dir doctor                    # is the local hub operational?
asset-dir validate                  # repository contract validation
asset-dir roadmap check             # evaluate roadmap acceptance gates
```

Run `asset-dir --help` for the full list.

## Development

```bash
pip install -e '.[dev]'
python -m pytest
python -m ruff check src tests scripts
python -m mypy src/digital_asset_directory
asset-dir validate --hub .
```

`nox -l` lists the same tasks as sessions. CI runs only the suites that own
the changed paths on a pull request and keeps the full regression on a
schedule; the rules live in `.ci/module-boundaries.yaml`.

Some `asset-dir validate` gates check evidence that lives outside the
repository (installed agent hosts, personal skill sources), so a fresh clone
can report stale or unavailable evidence for those gates.

## For AI agents

Agents start at [AI_FRONT_DOOR.md](AI_FRONT_DOOR.md), not here. Read order:

```text
AI_FRONT_DOOR.md
AGENTS.md
MACHINE_NAVIGATION_MANIFEST.json
registry/source-of-truth.json
registry/design-authority.json
registry/identity-layer-registry.json
AI_TABLE_OF_CONTENTS.md
docs/ARCHITECTURE.md
docs/ASSET_IDENTITY_AND_SIMILARITY_LADDER.md
docs/ASSET_VALUE_MODEL.md
roadmap/roadmap.yaml
```

## Status and license

DAD is an actively developed personal system, built by one person working
with AI coding agents under the governance described above. It is not
packaged for general release, and its outputs are review candidates by
design.

No reuse license has been granted yet; see
[LICENSE_DECISION_REQUIRED.md](LICENSE_DECISION_REQUIRED.md). Until one is
chosen, the code is published for reading and evaluation.
