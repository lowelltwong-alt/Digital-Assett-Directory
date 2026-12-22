"""Narrow, dry-run-first MCP fingerprint transaction; never changes other cards."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile

import yaml

MAP = "registry/mcp-dependency-map.json"
REGISTRY = "registry/portable-capability-registry.json"
CARDS = {"portability-card:capability-dad-governed-mcp",
         "portability-card:harness-portable-capability-control-plane"}


def safe_file(root, label):
    relative = Path(label)
    if relative.is_absolute() or relative.drive or ".." in relative.parts:
        raise ValueError("Unsafe source label")
    path = root / relative
    path.resolve(strict=True).relative_to(root)
    for component in [path, *path.parents]:
        if component == root:
            break
        info = component.lstat()
        if component.is_symlink() or getattr(info, "st_file_attributes", 0) & 0x400:
            raise ValueError("Reparse source refused")
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError("Non-regular or aliased source refused")
    return path


def strict_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def parse(raw):
    def nonfinite(_value):
        raise ValueError("Non-finite JSON is not allowed")
    return json.loads(raw, object_pairs_hook=strict_object, parse_constant=nonfinite)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def scalar_node(node, path):
    if not path:
        if not isinstance(node, yaml.ScalarNode):
            raise ValueError("Only scalar binding updates are allowed")
        return node
    key, *tail = path
    if isinstance(node, yaml.SequenceNode) and type(key) is int:
        return scalar_node(node.value[key], tail)
    if isinstance(node, yaml.MappingNode):
        matches = [value for name, value in node.value if name.value == key]
        if len(matches) == 1:
            return scalar_node(matches[0], tail)
    raise ValueError("Non-unique or missing structural path")


def candidate(root: Path, kind: str, raw: bytes, *, overrides=None):
    from digital_asset_directory.mcp_dependency_map import compute_fingerprint

    before = parse(raw)
    expected = copy.deepcopy(before)
    edits = []
    if kind == "map":
        eligible = {"src/digital_asset_directory/mcp_server.py", "docs/MCP_FIRST_INTEGRATION_POLICY.md",
                    # Owner-approved 2026-12-09: the two files of the host-scoped staleness change.
                    "src/digital_asset_directory/mcp_dependency_map.py", "tests/test_mcp_dependency_map.py"}
        identities = [row["node_id"] for row in before["nodes"]]
        if len(identities) != len(set(identities)):
            raise ValueError("Duplicate dependency identity")
        for index, row in enumerate(before["nodes"]):
            spec = row.get("fingerprint", {})
            if spec.get("path") not in eligible:
                continue
            safe_file(root, spec["path"])
            new = compute_fingerprint(root, spec)
            if new != spec["sha256"]:
                path = ("nodes", index, "fingerprint", "sha256")
                edits.append((path, spec["sha256"], new))
                expected["nodes"][index]["fingerprint"]["sha256"] = new
    else:
        identities = [row["card_id"] for row in before["cards"]]
        if len(identities) != len(set(identities)) or not CARDS.issubset(identities):
            raise ValueError("Binding identities missing or non-unique")
        for index, card in enumerate(before["cards"]):
            if card["card_id"] not in CARDS:
                continue
            if any(card.get(key) for key in ("resume_gate", "protected", "protection")):
                raise ValueError("Protected record requires separate authority")
            rows = []
            for label in card["portable_files"]:
                source = safe_file(root, label)
                data = (overrides or {}).get(label)
                if data is None:
                    data = source.read_bytes()
                try:
                    data = data.decode("utf-8").replace("\r\n", "\n").encode("utf-8")
                except UnicodeDecodeError:
                    pass
                rows.append({"path": label.replace("\\", "/"), "sha256": "sha256:" + digest(data)})
            # Independent reconstruction of portability_control's canonical digest.
            new = "sha256:" + digest(json.dumps(rows, sort_keys=True, separators=(",", ":"),
                                                  ensure_ascii=False).encode("utf-8"))
            if new != card["content_digest"]:
                edits.append((("cards", index, "content_digest"), card["content_digest"], new))
                expected["cards"][index]["content_digest"] = new
    text = raw.decode("utf-8")
    syntax = yaml.compose(text)
    spans = []
    for path, old, new in edits:
        node = scalar_node(syntax, path)
        if parse(text[node.start_mark.index:node.end_mark.index]) != old:
            raise ValueError("Expected-before mismatch")
        spans.append((node.start_mark.index, node.end_mark.index, json.dumps(new)))
    for start, end, replacement in sorted(spans, reverse=True):
        text = text[:start] + replacement + text[end:]
    result = text.encode("utf-8")
    if parse(result) != expected:
        raise ValueError("Semantic scope drift")
    return result, [{"path": list(path), "before": old, "after": new} for path, old, new in edits]


def atomic_replace(path, raw):
    mode = stat.S_IMODE(path.stat().st_mode)
    descriptor, temporary = tempfile.mkstemp(prefix=".mcp-binding-", dir=path.parent)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(temporary, mode)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def compose(root, before):
    proposed_map, map_edits = candidate(root, "map", before[MAP])
    proposed_registry, card_edits = candidate(root, "card", before[REGISTRY], overrides={MAP: proposed_map})
    return {MAP: proposed_map, REGISTRY: proposed_registry}, {MAP: map_edits, REGISTRY: card_edits}


def validate(root):
    code = ("from pathlib import Path; r=Path('.').resolve(); "
            "from digital_asset_directory.mcp_dependency_map import validate_mcp_dependency_map as m; "
            "from digital_asset_directory.portability_control import validate_portability as p; "
            "a=m(r); b=p(r); print({'structural': a['structural_claims_allowed'], 'portability': b['valid']}); "
            "raise SystemExit(0 if a['structural_claims_allowed'] and b['valid'] else 1)")
    env = dict(os.environ, PYTHONPATH=str(root / "src"), PYTHONDONTWRITEBYTECODE="1")
    subprocess.run([sys.executable, "-B", "-c", code], cwd=root, env=env, check=True, timeout=60)


LOCK_DIR = ".tmp/mcp-binding-locks"


def lock_path(root, label):
    """Exclusive per-artifact lock outside every governed prefix.

    A sidecar beside the registry is itself an untracked governed file, so the
    portability postvalidation reported it as undispositioned and every apply
    rolled back. The lock keeps one identity per artifact and O_EXCL creation.
    """
    directory = root / LOCK_DIR
    directory.mkdir(parents=True, exist_ok=True)
    return directory / (label.replace("/", "__") + ".mcp-binding.lock")


def apply_transaction(root, before, proposed):
    """Grouped locks, atomic per-file replacements, all-or-nothing guarded recovery."""
    locks = []
    try:
        for label in sorted(before):
            path = safe_file(root, label)
            lock = lock_path(root, label)
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            os.close(fd)
            locks.append(lock)
        if any(safe_file(root, label).read_bytes() != raw for label, raw in before.items()):
            raise ValueError("Concurrent artifact drift")
        if compose(root, before)[0] != proposed:
            raise ValueError("Concurrent source drift")
        try:
            for label, raw in proposed.items():
                atomic_replace(safe_file(root, label), raw)
            validate(root)
            if any(safe_file(root, label).read_bytes() != raw for label, raw in proposed.items()):
                raise ValueError("Postvalidation artifact drift")
            if compose(root, before)[0] != proposed:
                raise ValueError("Postvalidation source drift")
        except BaseException:
            current = {label: safe_file(root, label).read_bytes() for label in before}
            if all(current[label] in (before[label], proposed[label]) for label in before):
                for label, raw in before.items():
                    if current[label] == proposed[label] and current[label] != raw:
                        atomic_replace(safe_file(root, label), raw)
            raise
    finally:
        for lock in reversed(locks):
            lock.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--expected-map-sha256", required=True)
    parser.add_argument("--expected-registry-sha256", required=True)
    parser.add_argument("--candidate-map-sha256")
    parser.add_argument("--candidate-registry-sha256")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    before = {label: safe_file(root, label).read_bytes() for label in (MAP, REGISTRY)}
    if digest(before[MAP]) != args.expected_map_sha256 or digest(before[REGISTRY]) != args.expected_registry_sha256:
        raise ValueError("Baseline drift")
    proposed, edits = compose(root, before)
    receipt = {"before": {k: digest(v) for k, v in before.items()},
               "after": {k: digest(v) for k, v in proposed.items()}, "edits": edits, "applied": False}
    if args.apply:
        if (args.candidate_map_sha256 != digest(proposed[MAP]) or
                args.candidate_registry_sha256 != digest(proposed[REGISTRY]) or proposed == before):
            raise ValueError("Candidate was not reviewed or is a no-op")
        apply_transaction(root, before, proposed)
        receipt["applied"] = True
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
