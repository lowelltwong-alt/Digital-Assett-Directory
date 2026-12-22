# Revision-8 Launch Risk Review

Status: bounded revision-8 repair accepted for final independent review; launch blocked  
Risk tier: `high`  
Campaign: `dad-high-value-recovery-v1`  
Candidate revision: `8-mesh-completeness-binding-candidate-20260829`  
Campaign manifest: `sha256:586fefcab512935d3e0ed0acb3f3480326bef8a2a4096fbf2e9fd46ffbe9a865`

## Decision boundary

This review addresses only whether the local revision-8 mesh-completeness binding
repair is safe to retain as prelaunch evidence. It does not decide H-010, J-100,
campaign launch, publication, or merge. A passing mesh audit satisfies one named
prerequisite and cannot create execution authority.

## What revision 8 changes

- Preserves the frozen revision-7 mesh and adds a planning-only revision-8 mesh
  with one `mesh-meta-checker` role. The independent whole-work checker remains
  distinct, and the bounded writer remains unchanged.
- Binds six finite role assessments, one rejected missing-role assessment, two
  checker assignment/independence pairs, transition evidence, integrated outcome
  evidence, and privacy evidence through fourteen distinct paths.
- Adds an absent-audit predecessor envelope and a passing revision-8 envelope.
  Both deny execution and H-010 authority.
- Requires the local campaign adapter to verify one fixed global validator path,
  its exact SHA-256, every non-reparse path component, a stable single byte read,
  and the validator's embedded dependency pins before using its result.
- Keeps the only test fixture injection private to the Python API. There is no
  CLI, environment, path, or production fallback that can substitute fixture
  evidence for the live validator.
- Advances the portable core and adapter cards to revision 0.3.3 while preserving
  their contract and content digests. The adapter interface digest is
  `sha256:26c55fc36a2260f9fae4fefb913c2f3c1b413040a8b71cde56674875ab4c65ab`.

## Mesh evidence

- Frozen revision-7 raw digest:
  `sha256:7abe419666c465ac057e8f5ad03d3c6f94428ff1a80b873d08534f47b271f0e1`
- Frozen revision-7 object digest:
  `sha256:922b72fee8c72badc140e7de1e084755d9a97ed1ff8ac5a3f3616d0c9d926b56`
- Revision-8 core object digest:
  `sha256:95ff823cd09da42bcbbf3cf164fa8c3260ed9c423aeb2e911883f097c6eae582`
- Revision-8 audit object digest:
  `sha256:0e03b2f56f1e5e36ccb8879b0900cb0e010091fbc6bfdfd1af111ad6a26d8e9c`
- Revision-8 envelope object digest:
  `sha256:a8356c43875ce87fd6b3d5d2bfbad28df7138bcf908f61be83555f868366964c`

Every validator returns the gate
`audit_prerequisite_only_other_gates_unverified`. Planning and audit-prerequisite
status are true; execution, dispatch, and H-010 authority remain false.

## Operational result

The actual J-100 dry run is `blocked`. It has no stale source, qualification, or
mesh-binding reason. It remains blocked by the absence of an exact revision-8
execution authorization and the absence of an exact Portfolio lease and
ready-manual dispatch binding. Packet digest:
`sha256:68cb8ce4a18dda5527d23ca1a1c4bc0272e113d47f14a2cde240121355e4370c`.
All seven effect counters are zero, and both `execution_authorized` and
`dispatch_allowed` are false.

## Validation evidence

- Focused controller, receipt, Portfolio, authority, attempt-journal, and
  portability suite: 186 passed; one optional-runtime skip.
- Complete cacheless repository test suite: terminal 100%; no failures; one
  optional-runtime skip.
- Campaign schema and consistency validators: pass; static specification only.
- Revision-8 core, audit, and binding-envelope validators: pass at the object
  digests above.
- Ruff over the changed Python implementation and regressions: pass.
- Portable-capability validation: valid, zero hard findings, zero quarantine,
  and one unchanged archival warning.

Repository, roadmap, scoped workspace, exact final-manifest, and independent
acceptance results are recorded in the final checker receipt and task receipt;
this review does not manufacture those results before they run.

## Contained validation incident

Focused testing found that the verified validator module needed temporary
`sys.modules` registration during dataclass decoration. Production remained
fail-closed and no effect occurred. The loader now rejects an occupied module
slot, registers only the already digest-verified module bytes, and removes the
entry by identity in `finally`. Tests also now distinguish the detailed raw
evidence error from the intentionally generic public readiness error and bind
the stale-qualification test to the explicit revision-7 identity. Independent
incident review classified actual impact as low and release-availability
potential as moderate; no protected-state or execution risk materialized.

Sibling receipt-checker loaders currently load targets without dataclasses,
relative imports, pickling, or runtime type-introspection requirements. They
are not currently failing. Generalized loader hardening is a separate
preventive task and is not silently added to this repair.

## Launch blockers

1. No exact revision-8 H-010 or campaign execution authorization exists.
2. No exact campaign-bound Portfolio lease or ready-manual dispatch approval
   exists.
3. The bridge has no executor or launch operation; execution and dispatch are
   false by contract.
4. A passing mesh audit is only one prerequisite; all other launch gates remain
   unverified or human-owned.
5. No campaign job, downstream mutation, business-value observation, or launch
   has occurred.
6. Publication and merge remain separate governed decisions and are not covered
   by this repair.

## Rollback and stop rule

Rollback is non-activation: retain append-only evidence, reject or supersede the
revision-8 candidate, and remove no history. Stop on changed frozen digests,
validator or dependency drift, path aliasing, stale qualification bytes,
authority ambiguity, nonzero effects, privacy/security challenge, unreviewed
scope expansion, or independent checker rejection.

## Required next decision

Do not treat this document as launch authority. First require final independent
acceptance of the exact 39-path candidate and every repository/workspace gate.
Any later staging, commit, publication, H-010, J-100, or launch action requires
its own exact state-bound human authorization. Until then, staging, commit,
push, PR mutation, merge, deployment, downstream or enrollment mutation,
plugins, global settings, automation, branch deletion, cleanup, reset, rebase,
force operations, and secret access remain prohibited.
