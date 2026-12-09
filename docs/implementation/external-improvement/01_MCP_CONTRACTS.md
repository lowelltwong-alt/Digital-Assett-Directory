# 01 — MCP contracts

## Prerequisites

- Owned worktree and relationship gate pass; pre-existing security changes pinned.
- Narrow authority for the governed MCP capability card and deterministic
  dependency bindings. Other records and host configuration remain protected.
- Inspect `mcp_server.py`, `mcp_packets.py`, `portfolio_recovery.py`,
  `mcp_dependency_map.py`, and the MCP tests before editing.

## Build steps

1. Preserve all eleven tool names, accepted inputs, JSON-RPC methods, and stdio
   transport. Do not add an arbitrary execution tool, sandbox, or meta-catalog.
2. Give every tool a JSON Schema for its actual successful result envelope,
   including required identifiers, state fields, bounded counts, and authority
   flags. Preserve additive nested source extensions and existing status values.
3. Classify queries and packet preparation separately from receipt persistence.
   Packet timestamps can change; do not claim packet preparation is idempotent.
   Receipt tools append local audit evidence; never advertise them as read-only.
4. Sanitize once and derive both `structuredContent` and JSON text from that same
   object. Retain public identifiers and explicit false execution/dispatch flags.
5. Test direct tool calls as well as JSON-RPC dispatch: schema annotations cannot
   grant private access, bypass worker/checker separation, or authorize execution.
6. Review the effect implementation, not just its function name. Rebind only
   deterministic source fingerprints using identity-addressed, digest-pinned,
   exclusive-lock atomic transactions and exact-preimage rollback guards.
7. Update MCP documentation and run affected contract, packet, dependency-map,
   recovery, portability, and repository checks. Record stale host evidence as
   stale; do not promote it to verified.

## Verification and completion

Validate schemas against actual successful outputs for all eleven tools. Verify
structured/text equivalence, forbidden-field redaction, unknown argument/tool
rejection, private resource denial, forged packet denial, stale evidence denial,
and no execution authority. Run an independent security/scope review against the
exact candidate. Completion requires accepted review and valid deterministic
bindings; cross-provider readiness requires separately authorized observed
client/version smoke tests.

Specification basis: [MCP tools](https://modelcontextprotocol.io/specification/2025-06-18/server/tools).
Annotations are descriptions, never enforcement or approval.
