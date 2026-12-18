# SAANJH · Feeder Flex Console

Team Phoenix • Yuva Yodha Energy Tech Hackathon 2026 • Challenge 03, Grid Reliability

**Illustrative simulation data.** Can participating homes cover a 200 kW feeder shortfall by powering their own essentials for a proposed event? Change enrollment, skips and starting charge to explore one calculated peak. No electricity is exported or shared. The demo sends nothing, controls no devices and issues no credits. It cannot establish safety, approval, verified delivery or outage prevention.

## Run from Windows PowerShell

Start in the project root with Git and a working Python with pip and venv. If extracting the source ZIP into a fresh standalone directory, run `git init` there once for hook checks. The original workspace is already initialized. The first installation needs internet access for Python and public packages. No key, activation script or admin install is required.

```powershell
python scripts/setup.py
$env:UV_CACHE_DIR = "$PWD\.uv-cache"
$env:UV_PYTHON_INSTALL_DIR = "$PWD\.python-local"
$env:Path = "$PWD\.bootstrap\Scripts;$env:Path"
uv run --locked --offline python scripts/check.py full
uv run --locked --offline streamlit run app.py
```

Open [the console](http://127.0.0.1:8501) or the local URL printed by Streamlit. Use Ctrl+C in the launching terminal to stop it. On later runs repeat the three session environment lines and the final command. The app uses loopback only, disables usage statistics and reads the bundled CSV. The file watcher is off, so restart after editing code.

Setup bootstraps uv 0.14.0 under `.bootstrap`, finds or installs Python 3.12 under `.python-local`, verifies `uv.lock` and runs `uv sync --locked --group dev` into `.venv`. Keep the checkout together and rerun setup after moving it. Use `uv lock` only for intentional dependency changes. For a missing download, restore package access and rerun `python scripts/setup.py`. For an import or solver problem, run `uv run --locked python scripts/doctor.py` and keep the first failing diagnostic.

## Demo walkthrough

The chart has 14 baseline samples, an assumed 2,200 kW limit and a single diamond at 20:00. The baseline reaches 2,400 kW. Use the sidebar with 100% starting charge.

| Enrolled | Unique skips | Available kW | Selected | Dispatched kW | Peak after, kW | Overload kW |
|---:|---:|---:|---:|---:|---:|---:|
| 700 | 0 | 210 | 667 | 200.1 | 2,199.9 | 0 |
| 350 | 0 | 105 | 350 | 105 | 2,295.0 | 95 |
| 700 | 34 | 199.8 | 666 | 199.8 | 2,200.2 | 0.2 |
| 1,000 | 0 | 300 | 667 | 200.1 | 2,199.9 | 0 |

1. Start with 700 homes. Compare available and dispatched power. Each selected battery would supply 0.5294 kWh over 90 minutes and retain 70.59% charge.
2. Choose 350 homes to see the shortage. Return to 700, set 33 skips, then press **Skip tonight** in the English household preview. H-0001 becomes the 34th skip. The warning and calculated point change. **Undo my skip** restores the prior result.
3. Set starting charge to 89%. The proposed window would breach the 60% floor, so nobody qualifies. At 90% the homes qualify again.
4. Download the single-row CSV to inspect the units, inputs, selected IDs and result. This is a local simulation export. Only the peak is recalculated.

## Development and handoff

- `uv run --locked python scripts/check.py fast` checks Ruff, formatting and fast tests. Full mode adds the doctor, complete pytest suite including Streamlit AppTest and hook subprocesses, package coverage and a temporary loopback server. It checks HTTP health and closes its own port. CI uses the same full command on Windows.
- See [assumptions and slide differences](docs/assumptions.md), [architecture](docs/architecture.md), [session instructions](AGENTS.md), [progress](PROGRESS.md) and the [feature checklist](feature_list.json).
- The setup, simulation and review skills are under `.agents/skills`. The [session workflow](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) is adapted to the project initializer, stable feature IDs, one tested change per session and a written handoff. No scheduled jobs or automatic commits.
- [Codex hooks](https://developers.openai.com/codex/hooks/) need project and individual hook trust. Review `.codex/hooks.json` and `scripts/hooks.py` in the CLI's `/hooks` flow before opting in. No global configuration is required. SessionStart reads the next unblocked feature and last check. Stop filters Git changes, skips active continuations, and runs the existing environment's fast check with a 28-second limit. Only a per-session digest in OS temporary storage suppresses duplicate events in the same turn. Failures produce a warning without resuming the agent.

Manual equivalents from the project root use no package installation.

```powershell
'{"hook_event_name":"SessionStart","source":"startup"}' | python -B scripts/hooks.py
'{"hook_event_name":"Stop","stop_hook_active":false}' | python -B scripts/hooks.py
.\.venv\Scripts\python.exe -B scripts/check.py fast
```
