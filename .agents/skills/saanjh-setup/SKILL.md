---
name: saanjh-setup
description: "Recover SAANJH's local Python and uv setup or diagnose a failed locked sync, import or solver smoke test."
---

# SAANJH setup

Start with the failing command, OS and stderr. From the Git root inspect `git status --short`, `.python-version`, `pyproject.toml` and `uv.lock`. On Windows run `python scripts/setup.py` to bootstrap local uv and sync. The script also works for an existing install. Use the README PowerShell environment lines before running uv directly.

Run `uv lock --check`, `uv sync --locked --group dev`, then `uv run --locked python scripts/doctor.py`. Expect versions, a converged two-bus case, two distinct predictions and CP-SAT optimum 3. Run `uv run --locked python scripts/check.py full` for UI and loopback evidence. If downloads are unavailable, try the cached sync with `--offline`. Preserve the lock, list any missing wheel or interpreter, and record the exact recovery command in PROGRESS.md. Never install from a hook or change machine settings.
