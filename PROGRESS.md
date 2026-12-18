# SAANJH progress · 18 December 2026

Last check — Windows full verification passed with 46 tests, 100% package statement coverage, three working solver checks and HTTP 200 followed by port closure. Locked sync repeated successfully.

## Completed

- SET-01 created the local bootstrap, Python 3.12.16 environment, installable package and generated lock. The initial directory was empty apart from work and outputs. Git was initialized here. No commit or push.
- PEAK-01 uses the 14 matching slide 10 baseline values and deterministic whole-home selection. With 700 full homes, 210 kW was available and 667 homes supplied a calculated 200.1 kW. The 20:00 result was 2,199.9 kW. Battery eligibility required 0.5294118 kWh per home and left 70.5882%. The 350-home and 34-skip cases left 95 kW and 0.2 kW respectively.
- UI-01 added the local English household preview, persistent opt-out and undo, enrollment and charge controls, one computed peak marker and a labelled local CSV.
- DEV-01 added the session workflow, three validated skills, local hook handlers, tests, Windows CI definition and architecture. Hooks remain subject to trust review. Automatic firing has not been verified. GitHub CI has not run.

## Evidence and recovery notes

- `uv run --locked python scripts/check.py full` passed Ruff lint and format, 42 fast tests, then 46 tests in the complete suite including AppTest and hook subprocesses. Coverage measured 123 of 123 statements in src/saanjh. The fast tests are included in the 46.
- The pandapower two-bus case converged at 0.999933 pu. LightGBM predicted [10.097, 27.903] on toy inputs. OR-Tools CP-SAT returned optimum 3. These are dependency checks only.
- A real loopback server returned HTTP 200 and body `ok` on port 53019. The test stopped PID 27768 and confirmed port closure. Earlier Windows taskkill cleanup failed on port 55475. That port was confirmed closed and cleanup now uses the test server's process handle.
- Initial sandbox restrictions on Git, package downloads and protected project paths were resolved with scoped permissions. An early dev-only environment lacked Pydantic and the hook module was pending. Use the full locked sync. AppTest now resolves the entry point relative to tests/. Setup reuses the managed interpreter to avoid recreating its Windows link.
- `python scripts/setup.py` repeated the locked install and checked 65 packages. `uv pip check --python .venv/Scripts/python.exe` found them compatible. No open installation or demo blocker. For a new machine, run the README bootstrap with network access, then repeat the full command offline.

## Next task

F07-01 only. Specify a synthetic feeder and transformer topology and a failing allocation and power-balance test. Compare paired time series with the same synthetic inputs and report losses. Leave all later milestones queued in feature_list.json.
