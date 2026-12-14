# Contributing to prguard

Thank you for your interest in contributing to `prguard`!

## Development Setup

```bash
git clone https://github.com/deraaaaaaa/prguard.git
cd prguard
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Running Tests

```bash
# Standard library runner
python3 -m unittest discover -s tests -v

# Or with pytest
pytest -v
```

## Pull Request Checklist

1. Keep runtime dependencies at zero (Python 3.10+ stdlib only).
2. Add or update unit tests in `tests/` for any behavioral change.
3. Ensure all tests pass and run `python3 -m prguard.cli audit .` cleanly.
4. Keep commit messages clear and scoped (Conventional Commits recommended, e.g. `feat: ...`, `fix: ...`).
