---
name: saanjh-review
description: "Audit SAANJH feeder assumptions, energy accounting, opt-outs and reliability claims against the deck and reproducible local results."
---

# SAANJH review

Use the requested diff, the relevant feature acceptance steps, docs/assumptions.md and the CSV. Inspect `git diff`, `git diff --cached` and untracked files. From the README environment run `uv run --locked python -m pytest tests/test_peak.py tests/test_app.py -q` and `uv run --locked python scripts/check.py full`.

Recompute the peak gap and whole-home ceiling independently. Check AC energy divided by efficiency, the inclusive 60% reserve, skipped IDs, 350 and 700 cases, all-skipped UI and labelled CSV. Flag any extension of a point to a time series, or conflation of available, calculated and verified relief. Treat 48/60 as a conditional expectation only. Reject live actions and safety or approval claims.

Return prioritized findings with paths, reproduction inputs, expected versus observed results, and untested risks. Record the check outcome even when no findings remain.
