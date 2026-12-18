# SAANJH working agreement

Team Phoenix's Challenge 03 demo asks whether voluntary self-supply can cover the synthetic F-07 peak. Use fictional IDs and local **illustrative simulation data** on every screen and export. No messages, hardware, live grid, credits, external deployment, API keys, energy export or transfers between homes. Never claim safety, regulatory approval, meter verification or avoided outages.

Use Asia/Kolkata, AC kW, integer W for selection, kWh for energy, minutes for durations and percent for charge. Keep the 60% floor inclusive, the 90-minute and one-event-per-day caps, all exclusions and deterministic rotation. A single peak decision gives no evening curve.

- `app.py` owns Streamlit and Plotly. `src/saanjh/` holds config, household, dispatch and scenario logic. Keep calculations pure.
- `data/demo/f07.csv` is the slide 10 baseline. See `docs/assumptions.md` and `docs/architecture.md` before changing it.
- `tests/`, `scripts/`, `.agents/skills/` and `.codex/hooks.json` contain verification, recovery and session support. Hooks require separate user trust. Never enable them globally or bypass review.

## Each session

1. Read `PROGRESS.md` and `feature_list.json`. Inspect `git status --short -uall`, `git diff` and `git diff --cached`. Preserve existing work. No automatic commits, pushes, resets or global changes.
2. From the root use the PowerShell environment below. Run setup only for an absent or broken environment. Start with the fast check.
3. Pick one pending feature whose dependencies passed. Write and run a failing test, implement the smallest change and rerun the focused tests. Include units, limits, skipped and invalid cases and deterministic reruns. Exercise UI changes with AppTest. Never weaken tests.
4. Review all changes including untracked files. Run the full check. Record actual results, unresolved problems and one next task in PROGRESS.md. Mark passed in feature_list.json only with evidence.
5. Limit repairs to three attempts per distinct failure. Preserve diagnostics and exact recovery commands, continue independent work and flag remaining blockers. No unattended loops or scheduled jobs.

```powershell
python scripts/setup.py
$env:UV_CACHE_DIR = "$PWD\.uv-cache"
$env:UV_PYTHON_INSTALL_DIR = "$PWD\.python-local"
$env:Path = "$PWD\.bootstrap\Scripts;$env:Path"
uv run --locked python scripts/check.py fast
uv run --locked python -m pytest tests/test_peak.py tests/test_app.py -q
uv run --locked python scripts/check.py full
uv run --locked --offline streamlit run app.py
```

To change dependencies deliberately, edit pyproject.toml, run `uv lock` and `uv sync --locked --group dev`, then review the lock diff. Hooks must use the existing environment without installing anything.
