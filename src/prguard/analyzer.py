"""Pull request diff parsing and risk analysis."""

from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("AWS Access Key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("GitHub Personal Access Token", re.compile(r"ghp_[A-Za-z0-9]{20,}")),
    ("OpenAI / API Secret Key", re.compile(r"sk-[A-Za-z0-9]{20,}")),
    (
        "Private Key Header",
        re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    ),
]

SENSITIVE_PATH_PATTERNS: list[tuple[str, str, re.Pattern[str]]] = [
    ("CI/CD Workflow", "high", re.compile(r"^\.github/workflows/")),
    (
        "Container / Infra Config",
        "medium",
        re.compile(r"(^|/)(Dockerfile|docker-compose\.ya?ml)$"),
    ),
    (
        "Dependency / Package Manifest",
        "medium",
        re.compile(
            r"(^|/)(pyproject\.toml|package\.json|package-lock\.json|requirements.*\.txt|Cargo\.toml|go\.mod)$"
        ),
    ),
    (
        "Auth or Security Module",
        "high",
        re.compile(r"(auth|security|permission|token|secret)", re.IGNORECASE),
    ),
]

SOURCE_EXTENSIONS = {
    ".py",
    ".ts",
    ".tsx",
    ".js",
    ".jsx",
    ".go",
    ".rs",
    ".java",
    ".rb",
    ".php",
    ".cs",
}

RISK_RANK = {"low": 0, "medium": 1, "high": 2, "critical": 3}


@dataclass
class FileDiff:
    path: str
    additions: int = 0
    deletions: int = 0
    added_lines: list[str] = field(default_factory=list)


@dataclass
class Finding:
    severity: str  # low | medium | high | critical
    category: str
    message: str
    file_path: str | None = None


@dataclass
class AnalysisReport:
    files_changed: int
    total_additions: int
    total_deletions: int
    risk_score: int
    risk_level: str
    findings: list[Finding] = field(default_factory=list)
    touched_files: list[str] = field(default_factory=list)


def parse_unified_diff(diff_text: str) -> list[FileDiff]:
    """Parse a unified git diff into per-file change summaries."""
    files: list[FileDiff] = []
    current: FileDiff | None = None

    for raw_line in diff_text.splitlines():
        if raw_line.startswith("diff --git "):
            parts = raw_line.split()
            b_path = parts[3] if len(parts) >= 4 else "unknown"
            if b_path.startswith("b/"):
                b_path = b_path[2:]
            current = FileDiff(path=b_path)
            files.append(current)
            continue

        if current is None:
            continue

        if raw_line.startswith("+++ "):
            target = raw_line[4:].strip()
            if target != "/dev/null":
                if target.startswith("b/"):
                    target = target[2:]
                current.path = target
            continue

        if raw_line.startswith("--- ") or raw_line.startswith("@@ "):
            continue

        if raw_line.startswith("+"):
            current.additions += 1
            current.added_lines.append(raw_line[1:])
        elif raw_line.startswith("-"):
            current.deletions += 1

    return files


def _is_test_file(path: str) -> bool:
    lower = path.lower()
    name = Path(lower).name
    return (
        lower.startswith("tests/")
        or "/tests/" in lower
        or "/__tests__/" in lower
        or name.startswith("test_")
        or ".test." in name
        or ".spec." in name
    )


def _is_source_file(path: str) -> bool:
    if _is_test_file(path):
        return False
    return Path(path).suffix.lower() in SOURCE_EXTENSIONS


def analyze_diff(
    diff_text: str, *, max_files: int = 15, max_lines: int = 500
) -> AnalysisReport:
    """Analyze a unified diff and compute risk score, level, and findings."""
    file_diffs = parse_unified_diff(diff_text)
    findings: list[Finding] = []
    score = 0

    total_additions = sum(f.additions for f in file_diffs)
    total_deletions = sum(f.deletions for f in file_diffs)
    touched_files = [f.path for f in file_diffs]

    # 1. Secret detection on added lines
    for fdiff in file_diffs:
        seen_labels: set[str] = set()
        for line in fdiff.added_lines:
            for label, pattern in SECRET_PATTERNS:
                if label not in seen_labels and pattern.search(line):
                    seen_labels.add(label)
                    findings.append(
                        Finding(
                            severity="critical",
                            category="secret-exposure",
                            message=f"Potential {label} detected in added lines.",
                            file_path=fdiff.path,
                        )
                    )
                    score += 50

    # 2. Sensitive path detection
    for fdiff in file_diffs:
        for label, severity, pattern in SENSITIVE_PATH_PATTERNS:
            if pattern.search(fdiff.path):
                findings.append(
                    Finding(
                        severity=severity,
                        category="sensitive-path",
                        message=f"Sensitive path modified ({label}).",
                        file_path=fdiff.path,
                    )
                )
                score += 25 if severity == "high" else 15
                break

    # 3. Source code modified without tests
    has_source_change = any(_is_source_file(p) for p in touched_files)
    has_test_change = any(_is_test_file(p) for p in touched_files)
    if has_source_change and not has_test_change:
        findings.append(
            Finding(
                severity="medium",
                category="missing-tests",
                message="Source files were modified without accompanying test changes.",
            )
        )
        score += 20

    # 4. PR size / blast radius
    total_changes = total_additions + total_deletions
    if len(file_diffs) > max_files or total_changes > max_lines:
        findings.append(
            Finding(
                severity="medium",
                category="large-pr",
                message=(
                    f"Large PR ({len(file_diffs)} files, {total_changes} changed lines); "
                    "consider splitting for easier review."
                ),
            )
        )
        score += 15

    score = min(score, 100)
    if any(f.severity == "critical" for f in findings) or score >= 75:
        risk_level = "critical"
    elif any(f.severity == "high" for f in findings) or score >= 45:
        risk_level = "high"
    elif score >= 15:
        risk_level = "medium"
    else:
        risk_level = "low"

    return AnalysisReport(
        files_changed=len(file_diffs),
        total_additions=total_additions,
        total_deletions=total_deletions,
        risk_score=score,
        risk_level=risk_level,
        findings=findings,
        touched_files=touched_files,
    )


def run_git_diff(repo_path: Path, git_range: str) -> str:
    """Execute git diff for a given revision range."""
    result = subprocess.run(
        ["git", "-C", str(repo_path), "diff", "--unified=3", git_range],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout
