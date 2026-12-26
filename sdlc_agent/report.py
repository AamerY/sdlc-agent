"""Render analysis results as a report or a PR description."""

from __future__ import annotations

from .rules import Analysis


def render_report(analysis: Analysis) -> str:
    lines = [
        f"Risk: {analysis.risk_level} (score {analysis.score}/100)",
        f"Files changed: {len(analysis.changes)}  "
        f"(+{analysis.total_additions} / -{analysis.total_deletions})",
    ]
    if analysis.findings:
        lines.append("Findings:")
        for finding in analysis.findings:
            lines.append(f"  - [{finding.severity}] {finding.message}")
    else:
        lines.append("Findings: none. This change looks clean.")
    return "\n".join(lines)


def render_pr_description(analysis: Analysis, title: str = "") -> str:
    areas = sorted({c.path.split("/")[0] for c in analysis.changes})
    lines = [
        f"## {title}" if title else "## Summary",
        "",
        f"This change touches {len(analysis.changes)} file(s) "
        f"(+{analysis.total_additions} / -{analysis.total_deletions}) "
        f"across: {', '.join(areas) if areas else 'n/a'}.",
        "",
        f"**Risk level:** {analysis.risk_level} (score {analysis.score}/100)",
        "",
        "## Changed files",
        "",
    ]
    for change in analysis.changes:
        lines.append(f"- `{change.path}` (+{change.additions} / -{change.deletions})")
    lines += ["", "## Review notes", ""]
    if analysis.findings:
        for finding in analysis.findings:
            lines.append(f"- [{finding.severity}] {finding.message}")
    else:
        lines.append("- No automated findings.")
    lines += [
        "",
        "## Test plan",
        "",
        "- [ ] Unit tests pass",
        "- [ ] Manual verification of the changed behavior",
    ]
    return "\n".join(lines)
