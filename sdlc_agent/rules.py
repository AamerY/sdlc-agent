"""Risk rules and scoring for a set of file changes."""

from __future__ import annotations

import re
from dataclasses import dataclass

from .diff_parser import FileChange

SENSITIVE_PATTERNS = [
    (re.compile(r"(auth|login|password|token|secret|credential)", re.I), "authentication/secrets"),
    (re.compile(r"(payment|billing|checkout|invoice)", re.I), "payments"),
    (re.compile(r"(migration|migrations)/", re.I), "database migrations"),
    (re.compile(r"(\.github/workflows/|Dockerfile|docker-compose)", re.I), "CI/CD configuration"),
    (re.compile(r"\.env", re.I), "environment configuration"),
]

SECRET_LINE = re.compile(
    r"(api[_-]?key|secret|password|token)\s*[:=]\s*['\"][^'\"]{8,}['\"]", re.I
)
DEBUG_LINE = re.compile(r"\b(console\.log|print\(|debugger|pdb\.set_trace)\b")
TODO_LINE = re.compile(r"\b(TODO|FIXME|XXX)\b")

SEVERITY_POINTS = {"high": 30, "medium": 15, "low": 5}


@dataclass
class Finding:
    severity: str  # high | medium | low
    message: str


@dataclass
class Analysis:
    changes: list[FileChange]
    findings: list[Finding]
    score: int

    @property
    def risk_level(self) -> str:
        if self.score >= 60:
            return "HIGH"
        if self.score >= 30:
            return "MEDIUM"
        return "LOW"

    @property
    def total_additions(self) -> int:
        return sum(c.additions for c in self.changes)

    @property
    def total_deletions(self) -> int:
        return sum(c.deletions for c in self.changes)


def analyze(changes: list[FileChange]) -> Analysis:
    findings: list[Finding] = []

    for change in changes:
        for pattern, label in SENSITIVE_PATTERNS:
            if pattern.search(change.path):
                findings.append(
                    Finding("high", f"Sensitive path changed ({label}): {change.path}")
                )
                break
        if change.additions > 300:
            findings.append(
                Finding("medium", f"Large change in one file: {change.path} (+{change.additions})")
            )
        for line_no, text in change.added_lines:
            if SECRET_LINE.search(text):
                findings.append(
                    Finding("high", f"Possible hard-coded secret in {change.path}:{line_no}")
                )
            elif DEBUG_LINE.search(text):
                findings.append(
                    Finding("low", f"Debug statement left in {change.path}:{line_no}")
                )
            elif TODO_LINE.search(text):
                findings.append(
                    Finding("low", f"TODO/FIXME left in {change.path}:{line_no}")
                )

    source_changes = [c for c in changes if not c.is_test]
    test_changes = [c for c in changes if c.is_test]
    if source_changes and not test_changes:
        findings.append(
            Finding("medium", "No test files changed alongside source changes")
        )

    total_lines = sum(c.additions + c.deletions for c in changes)
    if total_lines > 800:
        findings.append(
            Finding("medium", f"Very large change overall ({total_lines} lines); consider splitting")
        )

    score = min(100, sum(SEVERITY_POINTS[f.severity] for f in findings))
    return Analysis(changes=changes, findings=findings, score=score)
