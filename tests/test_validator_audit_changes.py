"""Regression tests for the 2026-12-09 validator audit changes.

Calendar expiry and machine-local state must stay visible without gating
routine validation; real contradictions must still fail.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest
from typer.testing import CliRunner

from digital_asset_directory import cli
from digital_asset_directory import portability_control as pc
from digital_asset_directory.roadmap import check_roadmap
from digital_asset_directory.validation import validate_repo

ROOT = Path(__file__).resolve().parents[1]


def _git_repo(root: Path) -> None:
    subprocess.run(["git", "init", "-q", str(root)], check=True, capture_output=True)
    (root / ".gitignore").write_text("processed/**\n", encoding="utf-8")
    (root / "roadmap").mkdir()


def _roadmap(root: Path, status: str, required: str) -> None:
    (root / "roadmap" / "roadmap.yaml").write_text(
        f"""
roadmap_version: test
phases:
  - id: phase-test
    status: {status}
    acceptance:
      required_files:
        - {required}
""",
        encoding="utf-8",
    )


def test_roadmap_skips_missing_gitignored_evidence(tmp_path: Path) -> None:
    _git_repo(tmp_path)
    _roadmap(tmp_path, "complete", "processed/reports/summary.md")

    result = check_roadmap(tmp_path, update=False)

    phase = result["phases"]["phase-test"]
    assert phase["evidence_not_checkable_here"] == ["processed/reports/summary.md"]
    assert phase["missing"] == []
    assert phase["computed_status"] == "complete"
    assert result["valid"] is True


def test_roadmap_fails_when_a_complete_phase_lacks_tracked_evidence(tmp_path: Path) -> None:
    _git_repo(tmp_path)
    _roadmap(tmp_path, "complete", "docs/required.md")

    result = check_roadmap(tmp_path, update=False)

    assert result["phases"]["phase-test"]["missing"] == ["docs/required.md"]
    assert result["status_mismatch_phase_ids"] == ["phase-test"]
    assert result["valid"] is False


def test_roadmap_in_progress_phase_is_not_a_mismatch(tmp_path: Path) -> None:
    _git_repo(tmp_path)
    _roadmap(tmp_path, "active", "docs/required.md")

    result = check_roadmap(tmp_path, update=False)

    assert result["phases"]["phase-test"]["status_warnings"]
    assert result["valid"] is True


def test_roadmap_outside_git_treats_nothing_as_ignored(tmp_path: Path) -> None:
    (tmp_path / "roadmap").mkdir()
    _roadmap(tmp_path, "complete", "processed/reports/summary.md")

    result = check_roadmap(tmp_path, update=False)

    assert result["phases"]["phase-test"]["missing"] == ["processed/reports/summary.md"]
    assert result["valid"] is False


def test_roadmap_check_cli_exits_nonzero_on_a_real_mismatch(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from types import SimpleNamespace

    _git_repo(tmp_path)
    _roadmap(tmp_path, "complete", "docs/required.md")
    monkeypatch.setattr(cli, "_cfg", lambda **_kwargs: SimpleNamespace(repo_root=tmp_path))

    failed = CliRunner().invoke(cli.app, ["roadmap", "check", "--no-update"])
    assert failed.exit_code == 1

    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "required.md").write_text("ok", encoding="utf-8")
    passed = CliRunner().invoke(cli.app, ["roadmap", "check", "--no-update"])
    assert passed.exit_code == 0


def test_repo_validation_reports_date_expiry_as_warnings_only() -> None:
    result = validate_repo(ROOT)

    assert not [row for row in result["errors"] if "stale_evidence" in row]
    assert not [row for row in result["errors"] if "external_source_unavailable" in row]
    assert not [row for row in result["errors"] if row.startswith("branch_")]


def test_expired_exception_warns_in_validation_and_blocks_protected_transitions(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _, active = pc.load_policy(ROOT)
    assert "expired_exception" not in active["objective_gate_codes"]

    real = pc.validate_portability

    def with_expired_exception(*args, **kwargs):
        result = real(*args, **kwargs)
        result["findings"] = [
            *result["findings"],
            {"code": "expired_exception", "artifact_id": "exception:test", "severity": "warning"},
        ]
        return result

    monkeypatch.setattr(pc, "validate_portability", with_expired_exception)

    routine = pc.assess_lifecycle(ROOT, stage="preflight", task="Routine docs edit", paths=[])
    assert routine["gate_outcome"] != "block"

    for stage in ("release", "public_export", "cross_repo_delivery"):
        blocked = pc.assess_lifecycle(ROOT, stage=stage, protected_transition=True)
        assert blocked["gate_outcome"] == "block"
        assert "expired_exception_at_protected_transition" in blocked["finding_codes"]
