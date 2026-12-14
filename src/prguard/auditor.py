"""Open-source repository hygiene and release readiness auditor."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class AuditCheck:
    name: str
    status: str  # pass | warn | fail
    detail: str


@dataclass
class AuditReport:
    repo_path: str
    checks: list[AuditCheck] = field(default_factory=list)

    @property
    def passed(self) -> int:
        return sum(1 for c in self.checks if c.status == "pass")

    @property
    def warnings(self) -> int:
        return sum(1 for c in self.checks if c.status == "warn")

    @property
    def failures(self) -> int:
        return sum(1 for c in self.checks if c.status == "fail")


def _any_exists(root: Path, candidates: list[str]) -> str | None:
    for rel in candidates:
        if (root / rel).exists():
            return rel
    return None


def audit_repository(repo_path: Path) -> AuditReport:
    """Audit a repository directory for standard open-source readiness."""
    root = repo_path.resolve()
    checks: list[AuditCheck] = []

    # Required core files
    license_file = _any_exists(root, ["LICENSE", "LICENSE.md", "LICENSE.txt"])
    checks.append(
        AuditCheck(
            name="LICENSE",
            status="pass" if license_file else "fail",
            detail=f"Found {license_file}" if license_file else "Missing LICENSE file.",
        )
    )

    readme_file = _any_exists(root, ["README.md", "README.rst", "README.txt"])
    checks.append(
        AuditCheck(
            name="README",
            status="pass" if readme_file else "fail",
            detail=f"Found {readme_file}" if readme_file else "Missing README file.",
        )
    )

    # Community & security docs (recommended)
    contrib_file = _any_exists(
        root, ["CONTRIBUTING.md", ".github/CONTRIBUTING.md"]
    )
    checks.append(
        AuditCheck(
            name="CONTRIBUTING",
            status="pass" if contrib_file else "warn",
            detail=(
                f"Found {contrib_file}"
                if contrib_file
                else "Missing CONTRIBUTING.md guide."
            ),
        )
    )

    security_file = _any_exists(root, ["SECURITY.md", ".github/SECURITY.md"])
    checks.append(
        AuditCheck(
            name="SECURITY",
            status="pass" if security_file else "warn",
            detail=(
                f"Found {security_file}"
                if security_file
                else "Missing SECURITY.md policy."
            ),
        )
    )

    changelog_file = _any_exists(root, ["CHANGELOG.md", "CHANGES.md"])
    checks.append(
        AuditCheck(
            name="CHANGELOG",
            status="pass" if changelog_file else "warn",
            detail=(
                f"Found {changelog_file}"
                if changelog_file
                else "Missing CHANGELOG.md."
            ),
        )
    )

    # CI Workflows
    workflows_dir = root / ".github" / "workflows"
    workflow_files = (
        list(workflows_dir.glob("*.yml")) + list(workflows_dir.glob("*.yaml"))
        if workflows_dir.is_dir()
        else []
    )
    checks.append(
        AuditCheck(
            name="CI Workflows",
            status="pass" if workflow_files else "fail",
            detail=(
                f"Found {len(workflow_files)} workflow(s)."
                if workflow_files
                else "No GitHub Actions workflows found in .github/workflows/."
            ),
        )
    )

    # Tests directory or test files
    has_tests = (root / "tests").is_dir() or any(root.rglob("test_*.py"))
    checks.append(
        AuditCheck(
            name="Test Suite",
            status="pass" if has_tests else "fail",
            detail=(
                "Test suite directory/files detected."
                if has_tests
                else "No tests/ directory or test_*.py files found."
            ),
        )
    )

    return AuditReport(repo_path=str(root), checks=checks)
