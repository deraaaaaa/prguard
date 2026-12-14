# prguard

**Zero-dependency PR risk analyzer and open-source release readiness gatekeeper.**

[中文文档 (简体中文)](./README.zh-CN.md)

`prguard` helps open-source maintainers triage pull requests faster and enforce repository hygiene before cutting a release. It inspects unified git diffs for blast-radius signals (sensitive paths, hardcoded secrets, missing tests, oversized PRs) and audits repository health—outputting terminal summaries, JSON for automation/AI agents, or GitHub-flavored Markdown ready to post as a PR comment.

## Features

- **Zero runtime dependencies**: Pure Python 3.10+ standard library—fast to install in any CI runner.
- **PR Diff Risk Scoring (`prguard analyze`)**:
  - Detects accidental secrets/tokens (`AKIA...`, `ghp_...`, `sk-...`, private key headers).
  - Flags sensitive paths (`.github/workflows/`, `Dockerfile`, `pyproject.toml`, `package.json`, auth/security modules).
  - Warns when source files change without accompanying test updates.
  - Flags oversized or high-churn PRs.
- **OSS Hygiene & Release Audit (`prguard audit`)**:
  - Checks for `LICENSE`, `README.md`, `CONTRIBUTING.md`, `SECURITY.md`, `CHANGELOG.md`, CI workflows, and test suites.
- **CI & Automation Friendly**: Supports `--format text|json|markdown` and strict exit codes (`--fail-on`, `--strict`).

## Quick Start

```bash
pip install -e .
```

### Analyze a Pull Request Diff

```bash
# Analyze a saved diff file as Markdown (great for GitHub PR comments)
prguard analyze --diff-file pr.diff --format markdown

# Analyze a git range directly and fail CI on critical/high risk
prguard analyze --git-range origin/main...HEAD --fail-on high

# Pipe from git diff
git diff main...HEAD | prguard analyze --stdin --format json
```

### Audit Repository OSS Readiness

```bash
prguard audit .
prguard audit . --strict --format markdown
```

## GitHub Actions Integration

See [`.github/workflows/pr-check.yml`](.github/workflows/pr-check.yml) for a drop-in workflow that automatically runs `prguard` on every pull request.

## Roadmap

- [ ] Custom `.prguard.toml` rule thresholds and path weights
- [ ] SARIF output for GitHub Code Scanning tab
- [ ] MCP server mode for AI coding agents

## Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](./CONTRIBUTING.md) before opening a pull request.

## License

MIT — see [LICENSE](./LICENSE).
