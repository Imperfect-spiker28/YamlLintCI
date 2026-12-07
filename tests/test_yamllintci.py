"""Tests for YamlLintCI."""

from __future__ import annotations

import json
from pathlib import Path

from yamllintci.cli import main


def test_clean_workflow_passes(tmp_path: Path, capsys) -> None:
    wf = tmp_path / "ci.yml"
    wf.write_text(
        "name: CI\non: [push]\npermissions:\n  contents: read\njobs:\n  test:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@v4\n",
        encoding="utf-8",
    )
    assert main(["check", str(wf), "--fail-on", "low", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["findings"] == []


def test_detects_tab_unpinned_action_missing_permissions_and_injection(tmp_path: Path, capsys) -> None:
    wf = tmp_path / "unsafe.yml"
    wf.write_text(
        "name: Unsafe\non: [pull_request]\njobs:\n  build:\n\truns-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@main\n      - run: echo ${{ github.event.issue.title }}\n",
        encoding="utf-8",
    )
    rc = main(["check", str(wf), "--fail-on", "high", "--json"])
    assert rc == 1
    payload = json.loads(capsys.readouterr().out)
    ids = {f["rule_id"] for f in payload["findings"]}
    assert {"YL001", "YL003", "YL004", "YL005"}.issubset(ids)
