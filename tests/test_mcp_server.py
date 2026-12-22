from __future__ import annotations

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from digital_asset_directory.cli import app
from digital_asset_directory.mcp_server import DADGraphMCPServer
from digital_asset_directory.transport import data_path
from digital_asset_directory.utils import sha256_file

pytestmark = pytest.mark.integration

ROOT = Path(__file__).resolve().parents[1]
RUNNER = CliRunner()
FORBIDDEN_KEYS = {"score", "rank", "centrality", "best", "top"}


def _assert_no_forbidden_keys(value) -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            assert key.lower() not in FORBIDDEN_KEYS
            _assert_no_forbidden_keys(child)
    elif isinstance(value, list):
        for child in value:
            _assert_no_forbidden_keys(child)


def _mcp_hub(tmp_path: Path) -> Path:
    hub = tmp_path / "hub"
    (hub / "registry").mkdir(parents=True)
    (hub / "registry" / "graph-surface-registry.json").write_text(
        (ROOT / "registry" / "graph-surface-registry.json").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    (hub / "registry" / "graph-edge-registry.json").write_text(
        (ROOT / "registry" / "graph-edge-registry.json").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    (hub / "registry" / "schema-registry.json").write_text(
        (ROOT / "registry" / "schema-registry.json").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    graph = {
        "schema_version": "0.1.0",
        "generated_at": "2026-07-07T00:00:00+00:00",
        "manifest_path": "processed/learning/lesson-graph-manifest.json",
        "nodes": [
            {
                "node_id": "lesson:alpha",
                "node_type": "lesson",
                "label": "Alpha lesson",
                "review_status": "candidate",
            },
            {
                "node_id": "repo:demo",
                "node_type": "repo",
                "label": "Demo repo",
                "review_status": "candidate",
            },
        ],
        "edges": [
            {
                "edge_id": "edge:alpha-demo",
                "source": "lesson:alpha",
                "target": "repo:demo",
                "edge_type": "learned_in",
                "edge_class": "join",
                "edge_basis": "lesson.repository",
                "method_version": "",
                "review_status": "candidate",
            }
        ],
        "authority_boundary": "candidate only",
    }
    learning = data_path(hub, "learning")
    learning.mkdir(parents=True, exist_ok=True)
    graph_path = learning / "lesson-graph.json"
    graph_path.write_text(json.dumps(graph, sort_keys=True), encoding="utf-8")
    manifest = {
        "schema_version": "0.1.0",
        "surface_id": "lesson-graph",
        "ontology_id": "knowledge",
        "generated_at": "2026-07-07T00:00:00+00:00",
        "builder_version": "test-builder",
        "graph_path": "processed/learning/lesson-graph.json",
        "manifest_path": "processed/learning/lesson-graph-manifest.json",
        "input_hashes": {},
        "methodology_hashes": {},
        "edge_registry_hash": "missing",
        "graph_content_hash": f"sha256:{sha256_file(graph_path)}",
        "freshness": {
            "state": "fresh",
            "computed_at": "2026-07-07T00:00:00+00:00",
            "reasons": [],
        },
        "counts": {"node_count": 2, "edge_count": 1},
        "authority_boundary": "candidate only",
    }
    (learning / "lesson-graph-manifest.json").write_text(
        json.dumps(manifest, sort_keys=True), encoding="utf-8"
    )
    return hub


def _request(server: DADGraphMCPServer, method: str, params: dict | None = None):
    return server.handle_request({"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}})


def _call_tool(server: DADGraphMCPServer, name: str, arguments: dict | None = None) -> dict:
    response = _request(
        server,
        "tools/call",
        {"name": name, "arguments": arguments or {}},
    )
    assert "error" not in response, response
    return response["result"]["structuredContent"]


def test_graph_mcp_initialize_lists_tools_and_resources(tmp_path: Path):
    server = DADGraphMCPServer(_mcp_hub(tmp_path))

    initialized = _request(server, "initialize")
    assert initialized["result"]["serverInfo"]["name"] == "dad-local-graph-surfaces"
    assert "prompts" in initialized["result"]["capabilities"]
    tools = _request(server, "tools/list")["result"]["tools"]
    assert {tool["name"] for tool in tools} == {
        "dad_graph_surface_status",
        "dad_graph_get_node",
        "dad_graph_neighbors",
        "dad_graph_search_nodes",
        "dad_mcp_dependency_status",
        "dad_mcp_dependency_impact",
        "dad_mcp_dependency_refresh_candidate",
        "dad_lifecycle_packet_prepare",
        "dad_recovery_packet_prepare",
        "dad_lifecycle_result_record",
        "dad_recovery_result_record",
    }
    resources = _request(server, "resources/list")["result"]["resources"]
    uris = {resource["uri"] for resource in resources}
    assert "dad://registry/graph-surface-registry" in uris
    assert "dad://surface/lesson-graph/manifest" in uris
    assert "dad://report/scheduled-tasks" in uris
    assert "dad://report/surface-version-status" in uris
    manifest = _request(
        server,
        "resources/read",
        {"uri": "dad://surface/lesson-graph/manifest"},
    )
    assert manifest["result"]["contents"][0]["mimeType"] == "application/json"
    surface_status = _request(
        server,
        "resources/read",
        {"uri": "dad://report/surface-version-status"},
    )
    assert surface_status["result"]["contents"][0]["mimeType"] == "application/json"
    scheduled_tasks = _request(
        server,
        "resources/read",
        {"uri": "dad://report/scheduled-tasks"},
    )
    assert scheduled_tasks["result"]["contents"][0]["mimeType"] == "application/json"
    scheduled_payload = json.loads(scheduled_tasks["result"]["contents"][0]["text"])
    assert scheduled_payload["schema_version"] == "dad.daemon.scheduled_tasks.v1"


def test_graph_mcp_prompts_are_provider_neutral_and_read_only(tmp_path: Path):
    server = DADGraphMCPServer(_mcp_hub(tmp_path))

    prompts = _request(server, "prompts/list")["result"]["prompts"]
    names = {prompt["name"] for prompt in prompts}
    assert names == {
        "dad_preflight_briefing",
        "dad_review_lane_checklist",
        "dad_postflight_draft",
    }
    briefing = _request(
        server,
        "prompts/get",
        {"name": "dad_preflight_briefing", "arguments": {"task": "check", "agent": "cursor"}},
    )
    text = briefing["result"]["messages"][0]["content"]["text"]
    assert "cursor" in text
    assert "do not mutate" in text.lower()
    assert "OPENAI" not in text.upper()


def test_graph_mcp_prompts_require_bounded_arguments(tmp_path: Path):
    server = DADGraphMCPServer(_mcp_hub(tmp_path))
    for name, arguments in [
        ("dad_preflight_briefing", {"task": "", "agent": "codex"}),
        ("dad_review_lane_checklist", {}),
        ("dad_postflight_draft", {"summary": ""}),
        ("unknown", {}),
    ]:
        response = _request(server, "prompts/get", {"name": name, "arguments": arguments})
        assert response["error"]["code"] in {-32601, -32602}

    for arguments in [
        {"task": r"C:\Users\lowel\secret.txt", "agent": "codex"},
        {"task": "/home/lowel/private.txt", "agent": "codex"},
        {"task": "private_payload here", "agent": "codex"},
        {"task": "token=ABC123", "agent": "codex"},
        {"task": "api_key ABC123", "agent": "codex"},
        {"task": "x" * 241, "agent": "codex"},
        {"task": "check", "agent": "codex", "extra": "nope"},
    ]:
        response = _request(
            server,
            "prompts/get",
            {"name": "dad_preflight_briefing", "arguments": arguments},
        )
        assert response["error"]["code"] == -32602


def test_graph_mcp_packet_tools_prepare_and_record_without_authority(tmp_path: Path):
    server = DADGraphMCPServer(_mcp_hub(tmp_path))
    digest = "sha256:" + "a" * 64
    packet = _call_tool(
        server,
        "dad_lifecycle_packet_prepare",
        {
            "request_id": "req-mcp-test",
            "action_kind": "postflight",
            "repository_id": "dad",
            "source_snapshot_digest": digest,
            "expected_preconditions_digest": digest,
            "approval_ref": "approval-test",
        },
    )
    assert packet["execution_authorized"] is False
    result = _call_tool(
        server,
        "dad_lifecycle_result_record",
        {
            "packet": packet,
            "result_status": "verified",
            "before_snapshot_digest": digest,
            "after_snapshot_digest": digest,
            "worker_id": "worker-test",
            "checker_id": "checker-test",
            "evidence_refs": ["test:mcp:packet"],
        },
    )
    assert result["execution_authorized"] is False
    assert result["status"] == "recorded"


def test_graph_mcp_rejects_unknown_and_hostile_resource_uris(tmp_path: Path):
    server = DADGraphMCPServer(_mcp_hub(tmp_path))

    for uri in [
        "dad://surface/../manifest",
        "dad://surface/lesson-graph/not-manifest",
        "dad://registry/graph-surface-registry-extra",
        "dad://surface/lesson-graph/manifest?at=anything",
    ]:
        response = _request(server, "resources/read", {"uri": uri})
        assert response["error"]["code"] == -32602


def test_graph_mcp_tools_return_candidate_boundaries_without_false_authority(
    tmp_path: Path,
):
    server = DADGraphMCPServer(_mcp_hub(tmp_path))

    status = _call_tool(server, "dad_graph_surface_status")
    node = _call_tool(
        server,
        "dad_graph_get_node",
        {"surface_id": "lesson-graph", "node_id": "lesson:alpha"},
    )
    neighbors = _call_tool(
        server,
        "dad_graph_neighbors",
        {"surface_id": "lesson-graph", "node_id": "lesson:alpha", "limit": 1},
    )
    search = _call_tool(
        server,
        "dad_graph_search_nodes",
        {"surface_id": "lesson-graph", "query": "Alpha", "limit": 5},
    )

    for payload in [status, node, neighbors, search]:
        assert payload["authority_boundary"]
        _assert_no_forbidden_keys(payload)
    assert node["review_status"] == "candidate"
    assert neighbors["edges"][0]["edge_class"] == "join"
    assert "method_version" in neighbors["edges"][0]
    assert search["result_count"] == 1


def test_graph_mcp_limit_enforced_and_no_vendor_env_required(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    server = DADGraphMCPServer(_mcp_hub(tmp_path))

    assert _request(server, "tools/list")["result"]["tools"]
    response = _request(
        server,
        "tools/call",
        {
            "name": "dad_graph_neighbors",
            "arguments": {
                "surface_id": "lesson-graph",
                "node_id": "lesson:alpha",
                "limit": 101,
            },
        },
    )
    assert response["error"]["code"] == -32602


def test_graph_mcp_cli_help_exposes_stdio_server():
    result = RUNNER.invoke(app, ["mcp", "graph-stdio", "--help"])

    assert result.exit_code == 0, result.output
    assert "stdio" in result.output.lower()


def test_all_tool_descriptors_declare_output_and_effects(tmp_path: Path):
    from jsonschema import Draft202012Validator

    tools = DADGraphMCPServer(_mcp_hub(tmp_path)).list_tools()
    assert len(tools) == 11
    for tool in tools:
        Draft202012Validator.check_schema(tool["outputSchema"])
        assert tool["outputSchema"]["required"]
        persists = tool["name"].endswith("result_record")
        assert tool["annotations"]["readOnlyHint"] is (not persists)
        assert tool["annotations"]["destructiveHint"] is False
        assert tool["annotations"]["openWorldHint"] is False
        if tool["name"].endswith("packet_prepare"):
            assert tool["annotations"]["idempotentHint"] is False


def test_live_graph_and_lifecycle_outputs_match_advertised_schemas(tmp_path: Path):
    from jsonschema import validate

    server = DADGraphMCPServer(_mcp_hub(tmp_path))
    schemas = {t["name"]: t["outputSchema"] for t in server.list_tools()}
    registry = json.loads((server.hub_root / "registry/graph-surface-registry.json").read_text())
    surface_id = next(row["surface_id"] for row in registry["surfaces"]
                      if "lesson-graph" in str(row))
    calls = [
        ("dad_graph_surface_status", {}),
        ("dad_graph_get_node", {"surface_id": surface_id, "node_id": "lesson:alpha"}),
        ("dad_graph_neighbors", {"surface_id": surface_id, "node_id": "lesson:alpha"}),
        ("dad_graph_search_nodes", {"surface_id": surface_id, "query": "Alpha"}),
    ]
    for name, args in calls:
        result = server.call_tool(name, args)
        validate(result["structuredContent"], schemas[name])
        assert json.loads(result["content"][0]["text"]) == result["structuredContent"]
    digest = "sha256:" + "a" * 64
    packet = server.call_tool("dad_lifecycle_packet_prepare", {
        "request_id": "schema-test", "action_kind": "postflight", "repository_id": "dad",
        "source_snapshot_digest": digest, "expected_preconditions_digest": digest,
        "approval_ref": "test:approval",
    })["structuredContent"]
    validate(packet, schemas["dad_lifecycle_packet_prepare"])
    result = server.call_tool("dad_lifecycle_result_record", {
        "packet": packet, "result_status": "verified", "before_snapshot_digest": digest,
        "after_snapshot_digest": digest, "worker_id": "worker", "checker_id": "checker",
        "evidence_refs": ["test:schema"],
    })
    validate(result["structuredContent"], schemas["dad_lifecycle_result_record"])
    assert json.loads(result["content"][0]["text"]) == result["structuredContent"]


@pytest.mark.parametrize("status", ["verified", "failed", "aborted", "deduplicated"])
def test_recovery_result_schema_preserves_existing_statuses(status):
    from jsonschema import validate
    from digital_asset_directory.mcp_server import _tool_output_schema

    validate({"status": status, "result_id": "result:test", "packet_id": "packet:test",
              "decision_id": "decision:test", "execution_authorized": False},
             _tool_output_schema("dad_recovery_result_record"))


def test_tool_result_text_and_structured_content_share_redaction():
    from digital_asset_directory.mcp_server import _tool_result

    result = _tool_result({"nested": {"api_key": "do-not-return", "path": "C:\\private\\data"},
                           "execution_authorized": False})
    assert json.loads(result["content"][0]["text"]) == result["structuredContent"]
    assert "do-not-return" not in result["content"][0]["text"]
    assert "C:" not in result["content"][0]["text"]
    assert result["structuredContent"]["execution_authorized"] is False


def test_dependency_outputs_match_advertised_schemas():
    from jsonschema import validate

    server = DADGraphMCPServer(ROOT)
    schemas = {t["name"]: t["outputSchema"] for t in server.list_tools()}
    for name, arguments in [
        ("dad_mcp_dependency_status", {}),
        ("dad_mcp_dependency_refresh_candidate", {}),
        ("dad_mcp_dependency_impact", {"node_id": "mcp.node.registry.graph-surfaces"}),
    ]:
        result = server.call_tool(name, arguments)
        validate(result["structuredContent"], schemas[name])
        assert json.loads(result["content"][0]["text"]) == result["structuredContent"]


def test_recovery_tools_use_real_contract_and_reject_self_check(tmp_path, monkeypatch):
    from datetime import datetime, timedelta
    from types import SimpleNamespace
    from jsonschema import validate
    from digital_asset_directory import cli, mcp_server, portfolio_recovery
    from digital_asset_directory.mcp_server import MCPError
    from test_portfolio_recovery import T0, _record, _shaping

    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return T0 + timedelta(minutes=1)

    shaping, case_id, revision, choices = _shaping()
    recorded = _record(tmp_path, shaping, case_id, revision, choices[0], command_id="schema-decision")
    monkeypatch.setattr(cli, "_cfg", lambda **kwargs: SimpleNamespace(repo_root=tmp_path))
    monkeypatch.setattr(cli, "_rebuild_current_recovery_shaping", lambda cfg: ({}, {}, {}, shaping, {}))
    monkeypatch.setattr(mcp_server, "datetime", Clock)
    monkeypatch.setattr(portfolio_recovery, "datetime", Clock)
    server = DADGraphMCPServer(tmp_path)
    schemas = {t["name"]: t["outputSchema"] for t in server.list_tools()}
    result = server.call_tool("dad_recovery_packet_prepare", {"decision_id": recorded["decision_id"]})
    packet = result["structuredContent"]
    validate(packet, schemas["dad_recovery_packet_prepare"])
    assert json.loads(result["content"][0]["text"]) == packet
    arguments = dict(packet=packet, result_status="verified", before_snapshot_digest="sha256:" + "4" * 64,
                     after_snapshot_digest="sha256:" + "5" * 64, worker_id="worker", checker_id="worker",
                     evidence_refs=["test:mcp:recovery"], command_id="schema-result")
    with pytest.raises(MCPError, match="Recovery result was rejected"):
        server.call_tool("dad_recovery_result_record", arguments)
    arguments["checker_id"] = "checker"
    for expected in ["verified", "deduplicated"]:
        result = server.call_tool("dad_recovery_result_record", arguments)
        validate(result["structuredContent"], schemas["dad_recovery_result_record"])
        assert result["structuredContent"]["status"] == expected
        assert json.loads(result["content"][0]["text"]) == result["structuredContent"]


def test_direct_calls_cannot_grant_lifecycle_authority_or_private_resource_access(tmp_path):
    from digital_asset_directory.mcp_server import MCPError

    server = DADGraphMCPServer(_mcp_hub(tmp_path))
    with pytest.raises(MCPError, match="Unexpected lifecycle packet argument"):
        server.call_tool("dad_lifecycle_packet_prepare", {"execution_authorized": True})
    with pytest.raises(MCPError, match="not approved"):
        server.read_resource("dad://recovery/candidates")
    with pytest.raises(MCPError, match="not approved"):
        server.read_resource("dad://plans/search")


def test_every_tool_rejects_unknown_and_missing_arguments_as_mcp_errors(tmp_path):
    from digital_asset_directory.mcp_server import MCPError

    server = DADGraphMCPServer(_mcp_hub(tmp_path))
    tools = server.list_tools()
    assert len(tools) == 11
    for tool in tools:
        schema = tool["inputSchema"]
        assert schema["additionalProperties"] is False
        # Unknown keys never reach an implementation as keyword arguments.
        with pytest.raises(MCPError) as unknown:
            server.call_tool(tool["name"], {"execution_authorized": True})
        assert unknown.value.code == -32602
        if schema.get("required"):
            with pytest.raises(MCPError, match="Missing required tool argument") as missing:
                server.call_tool(tool["name"], {})
            assert missing.value.code == -32602
    # JSON-RPC dispatch reports the same invalid-params error, not an internal error.
    response = server.handle_request({
        "jsonrpc": "2.0", "id": 7, "method": "tools/call",
        "params": {"name": "dad_graph_search_nodes", "arguments": {"surface_id": "x", "query": "y", "shell": "z"}},
    })
    assert response["error"]["code"] == -32602
