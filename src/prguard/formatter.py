"""Output formatters (text, json, markdown) for prguard reports."""

from __future__ import annotations

import json
from dataclasses import asdict

from prguard.analyzer import AnalysisReport
from prguard.auditor import AuditReport


def format_analysis_json(report: AnalysisReport) -> str:
    return json.dumps(asdict(report), indent=2, ensure_ascii=False)


def format_analysis_text(report: AnalysisReport) -> str:
    lines = [
        f"PR Risk Level : {report.risk_level.upper()} (score: {report.risk_score}/100)",
        f"Files Changed : {report.files_changed} (+{report.total_additions} / -{report.total_deletions})",
    ]
    if report.findings:
        lines.append("Findings:")
        for item in report.findings:
            loc = f" [{item.file_path}]" if item.file_path else ""
            lines.append(
                f"  - [{item.severity.upper()}] ({item.category}){loc}: {item.message}"
            )
    else:
        lines.append("Findings: None. Ready for standard review.")
    return "\n".join(lines)


def format_analysis_markdown(report: AnalysisReport) -> str:
    lines = [
        "## prguard PR Risk Report",
        "",
        f"- **Risk Level**: `{report.risk_level.upper()}` (score: **{report.risk_score}/100**)",
        f"- **Changes**: {report.files_changed} file(s), `+{report.total_additions}` / `-{report.total_deletions}`",
        "",
    ]
    if report.findings:
        lines.extend(["### Findings", "", "| Severity | Category | File | Details |", "| --- | --- | --- | --- |"])
        for item in report.findings:
            fpath = f"`{item.file_path}`" if item.file_path else "—"
            lines.append(
                f"| `{item.severity.upper()}` | `{item.category}` | {fpath} | {item.message} |"
            )
    else:
        lines.append("No risk flags detected. Ready for standard review.")
    return "\n".join(lines)


def format_audit_json(report: AuditReport) -> str:
    payload = {
        "repo_path": report.repo_path,
        "summary": {
            "passed": report.passed,
            "warnings": report.warnings,
            "failures": report.failures,
        },
        "checks": [asdict(c) for c in report.checks],
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def format_audit_text(report: AuditReport) -> str:
    lines = [
        f"OSS Readiness Audit: {report.repo_path}",
        f"Summary: {report.passed} passed, {report.warnings} warnings, {report.failures} failed",
    ]
    for check in report.checks:
        lines.append(f"  - [{check.status.upper()}] {check.name}: {check.detail}")
    return "\n".join(lines)


def format_audit_markdown(report: AuditReport) -> str:
    lines = [
        "## prguard OSS Readiness Audit",
        "",
        f"**Summary**: {report.passed} passed · {report.warnings} warnings · {report.failures} failed",
        "",
        "| Check | Status | Details |",
        "| --- | --- | --- |",
    ]
    for check in report.checks:
        lines.append(f"| {check.name} | `{check.status.upper()}` | {check.detail} |")
    return "\n".join(lines)
