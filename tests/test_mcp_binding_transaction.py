"""Isolated regression tests for the narrowly scoped MCP rebind transaction."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

SPEC = importlib.util.spec_from_file_location("mcp_rebind", Path(__file__).parents[1] / "scripts/rebind_mcp_contract.py")
binding = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(binding)
pytestmark = pytest.mark.unit


def fixture_root(tmp_path):
    root = tmp_path.resolve()
    files = {
        "src/digital_asset_directory/mcp_server.py": b"# new MCP bytes\r\n",
        "docs/MCP_FIRST_INTEGRATION_POLICY.md": b"# MCP\r\n",
    }
    for label, raw in files.items():
        path = root / label
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    mapping = {"nodes": [{"node_id": "server", "fingerprint": {
        "kind": "exact_sha256", "path": "src/digital_asset_directory/mcp_server.py", "sha256": "sha256:" + "0" * 64}}]}
    registry = {"cards": [
        {"card_id": "portability-card:capability-dad-governed-mcp", "portable_files": list(files) + [binding.MAP], "content_digest": "sha256:" + "1" * 64},
        {"card_id": "portability-card:harness-portable-capability-control-plane", "portable_files": [binding.MAP], "content_digest": "sha256:" + "2" * 64},
        {"card_id": "protected:unrelated", "content_digest": "do-not-change", "owner": "other", "nested": {"read_only": True}},
    ]}
    before = {binding.MAP: json.dumps(mapping, indent=2).replace("\n", "\r\n").encode(),
              binding.REGISTRY: json.dumps(registry, indent=2).replace("\n", "\r\n").encode()}
    for label, raw in before.items():
        path = root / label
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    return root, before


@pytest.mark.parametrize("raw", [b'{"a":1,"a":2}', b'{"a":NaN}', b'{"a":Infinity}'])
def test_strict_parse_rejects_ambiguous_json(raw):
    with pytest.raises(ValueError):
        binding.parse(raw)


@pytest.mark.parametrize("label", ["../secret", "C:/Windows/not-authorized", "/not-authorized"])
def test_source_escape_rejected_before_read(tmp_path, label):
    root, before = fixture_root(tmp_path)
    registry = json.loads(before[binding.REGISTRY])
    registry["cards"][0]["portable_files"] = [label]
    with pytest.raises((ValueError, FileNotFoundError)):
        binding.candidate(root, "card", json.dumps(registry).encode())
    assert (root / binding.REGISTRY).read_bytes() == before[binding.REGISTRY]


def test_compose_is_dry_and_normalization_matches_production(tmp_path):
    from digital_asset_directory.portability_control import _portable_files_digest

    root, before = fixture_root(tmp_path)
    proposed, edits = binding.compose(root, before)
    assert len(edits[binding.MAP]) == 1
    assert len(edits[binding.REGISTRY]) == 2
    old = json.loads(before[binding.REGISTRY])
    new = json.loads(proposed[binding.REGISTRY])
    assert old["cards"][2] == new["cards"][2]
    assert proposed[binding.REGISTRY].count(b"\r\n") == before[binding.REGISTRY].count(b"\r\n")
    for label, raw in before.items():
        assert (root / label).read_bytes() == raw
    (root / binding.MAP).write_bytes(proposed[binding.MAP])
    for card in new["cards"][:2]:
        assert _portable_files_digest(root, card) == card["content_digest"]


def test_apply_validates_both_then_releases_owned_locks(tmp_path, monkeypatch):
    root, before = fixture_root(tmp_path)
    proposed, _ = binding.compose(root, before)
    calls = []
    def validate(target):
        assert target == root
        assert all((root / label).read_bytes() == raw for label, raw in proposed.items())
        calls.append(True)
    monkeypatch.setattr(binding, "validate", validate)
    binding.apply_transaction(root, before, proposed)
    assert calls == [True]
    assert not list(root.rglob("*.lock"))
    assert not list(root.rglob(".mcp-binding-*"))


def test_failed_validation_restores_both_exact_preimages(tmp_path, monkeypatch):
    root, before = fixture_root(tmp_path)
    proposed, _ = binding.compose(root, before)
    def reject(_root):
        raise ValueError("validation failed")
    monkeypatch.setattr(binding, "validate", reject)
    with pytest.raises(ValueError, match="validation failed"):
        binding.apply_transaction(root, before, proposed)
    assert all((root / label).read_bytes() == raw for label, raw in before.items())
    assert not list(root.rglob("*.lock"))


def test_concurrent_write_is_not_rolled_back(tmp_path, monkeypatch):
    root, before = fixture_root(tmp_path)
    proposed, _ = binding.compose(root, before)
    def conflicting_write(_root):
        (root / binding.REGISTRY).write_bytes(b"external owner")
        raise ValueError("external drift")
    monkeypatch.setattr(binding, "validate", conflicting_write)
    with pytest.raises(ValueError, match="external drift"):
        binding.apply_transaction(root, before, proposed)
    assert (root / binding.REGISTRY).read_bytes() == b"external owner"
    assert (root / binding.MAP).read_bytes() == proposed[binding.MAP]


def test_existing_lock_prevents_all_writes_and_is_preserved(tmp_path):
    root, before = fixture_root(tmp_path)
    proposed, _ = binding.compose(root, before)
    lock = binding.lock_path(root, binding.REGISTRY)
    lock.write_bytes(b"other owner")
    with pytest.raises(FileExistsError):
        binding.apply_transaction(root, before, proposed)
    assert lock.read_bytes() == b"other owner"
    assert all((root / label).read_bytes() == raw for label, raw in before.items())


def test_duplicate_card_identity_fails_before_candidate(tmp_path):
    root, before = fixture_root(tmp_path)
    registry = json.loads(before[binding.REGISTRY])
    registry["cards"].append(registry["cards"][0])
    with pytest.raises(ValueError, match="non-unique"):
        binding.candidate(root, "card", json.dumps(registry).encode())


def test_lock_is_never_an_untracked_governed_file(tmp_path):
    from digital_asset_directory import portability_control as pc

    for label in (binding.MAP, binding.REGISTRY):
        lock = binding.lock_path(tmp_path, label)
        relative = lock.relative_to(tmp_path).as_posix()
        assert relative.startswith(".tmp/")
        assert not any(relative.startswith(prefix) for prefix in pc._GOVERNED_PREFIXES)
    assert binding.lock_path(tmp_path, binding.MAP) != binding.lock_path(tmp_path, binding.REGISTRY)
