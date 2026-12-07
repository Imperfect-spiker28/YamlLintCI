"""YAML and GitHub Actions workflow security/hygiene linter."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List

_SEVERITY_RANK = {"LOW": 1, "MEDIUM": 2, "HIGH": 3}
_USES_RE = re.compile(r"^\s*-?\s*uses:\s*([^\s#]+)")
_INJECTION_RE = re.compile(r"\$\{\{\s*github\.event\.(?:issue|pull_request|comment|head_commit)\.")


@dataclass
class YamlFinding:
    rule_id: str
    severity: str
    file: str
    line: int
    message: str


@dataclass
class YamlReport:
    files_scanned: int
    findings: List[YamlFinding] = field(default_factory=list)

    def count_by_severity(self) -> Dict[str, int]:
        counts = {"HIGH": 0, "MEDIUM": 0, "LOW": 0}
        for f in self.findings:
            counts[f.severity] = counts.get(f.severity, 0) + 1
        return counts

    def should_fail(self, fail_on: str) -> bool:
        threshold = _SEVERITY_RANK[fail_on.upper()]
        return any(_SEVERITY_RANK.get(f.severity, 0) >= threshold for f in self.findings)


def lint_yaml_file(file_path: Path) -> List[YamlFinding]:
    text = file_path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    findings: List[YamlFinding] = []

    is_workflow = "jobs:" in text and "on:" in text
    has_permissions = bool(re.search(r"^permissions:\s*", text, re.MULTILINE))
    in_run_block = False

    for idx, line in enumerate(lines, start=1):
        if "\t" in line.split("#", 1)[0]:
            findings.append(YamlFinding("YL001", "HIGH", str(file_path), idx, "Tab indentation is invalid in YAML."))

        if line.rstrip() != line:
            findings.append(YamlFinding("YL002", "LOW", str(file_path), idx, "Trailing whitespace detected."))

        m_uses = _USES_RE.match(line)
        if m_uses:
            ref = m_uses.group(1)
            if "@" in ref:
                tag = ref.rsplit("@", 1)[1].lower()
                if tag in ("main", "master", "head", "latest"):
                    findings.append(
                        YamlFinding(
                            "YL003",
                            "HIGH",
                            str(file_path),
                            idx,
                            f"GitHub Action '{ref}' is pinned to mutable branch '{tag}'.",
                        )
                    )

        stripped = line.strip()
        if stripped.startswith("run:") or stripped.startswith("- run:"):
            in_run_block = True
            if _INJECTION_RE.search(line):
                findings.append(
                    YamlFinding(
                        "YL005",
                        "HIGH",
                        str(file_path),
                        idx,
                        "Untrusted github.event.* interpolation inside run: command.",
                    )
                )
        elif in_run_block:
            if stripped and not line.startswith(" "):
                in_run_block = False
            elif _INJECTION_RE.search(line):
                findings.append(
                    YamlFinding(
                        "YL005",
                        "HIGH",
                        str(file_path),
                        idx,
                        "Untrusted github.event.* interpolation inside run: block.",
                    )
                )

    if is_workflow and not has_permissions:
        findings.append(
            YamlFinding(
                "YL004",
                "MEDIUM",
                str(file_path),
                1,
                "GitHub Actions workflow is missing a top-level 'permissions:' block.",
            )
        )

    return findings


def scan_yaml_paths(target: str | Path) -> YamlReport:
    root = Path(target)
    if not root.exists():
        raise FileNotFoundError(f"Path not found: {root}")
    candidates = [root] if root.is_file() else sorted(root.rglob("*"))
    scanned = 0
    findings: List[YamlFinding] = []
    for p in candidates:
        if not p.is_file() or p.suffix.lower() not in (".yml", ".yaml"):
            continue
        if ".git" in p.parts or "node_modules" in p.parts:
            continue
        scanned += 1
        findings.extend(lint_yaml_file(p))
    return YamlReport(files_scanned=scanned, findings=findings)
