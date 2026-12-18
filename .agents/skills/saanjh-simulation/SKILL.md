---
name: saanjh-simulation
description: "Implement one SAANJH scenario, eligibility or dispatch feature when changing the offline F-07 model or its console."
---

# SAANJH simulation

Read the selected feature ID, dependencies, docs/assumptions.md and data/demo/f07.csv. Use the README environment. Run `uv run --locked python scripts/check.py fast`. Write a failing acceptance test and reproduce it with `uv run --locked python -m pytest tests/test_peak.py -q` or the new test path.

Keep calculations in src/saanjh and UI in app.py. Use integer watts for selection, AC kW for feeder results and battery kWh for reserve. Deduplicate opt-outs, enforce one event per day, order by monthly events then ID and keep the 90-minute cap. Preserve the single calculated point and distinguish available power from dispatched power.

Rerun the focused test and `uv run --locked python scripts/check.py full`. Expect the default 667 homes and 2,199.9 kW, plus 0.2 kW remaining after 34 skips. Report changed assumptions and evidence against the feature ID.
