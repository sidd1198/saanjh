"""Exercise the libraries locally, independently of the F-07 scenario."""

import importlib
import platform
import sys
from importlib.metadata import version


def flow():
    import pandapower as pp

    net = pp.create_empty_network()
    source = pp.create_bus(net, vn_kv=11)
    end = pp.create_bus(net, vn_kv=11)
    pp.create_ext_grid(net, source)
    pp.create_line_from_parameters(
        net,
        source,
        end,
        length_km=0.3,
        r_ohm_per_km=0.25,
        x_ohm_per_km=0.1,
        c_nf_per_km=0,
        max_i_ka=0.2,
    )
    pp.create_load(net, end, p_mw=0.1, q_mvar=0.02)
    pp.runpp(net, numba=False)
    voltage = net.res_bus.at[end, "vm_pu"]
    if not net.converged or not 0 < voltage < 1:
        raise RuntimeError("Two-bus flow failed")
    return f"converged at {voltage:.6f} pu"


def forecast():
    import lightgbm as lgb
    import numpy as np

    x = np.arange(20, dtype=float).reshape(-1, 1)
    dataset = lgb.Dataset(x, label=x[:, 0] * 2)
    model = lgb.train(
        {
            "objective": "regression",
            "verbosity": -1,
            "num_threads": 1,
            "min_data_in_leaf": 1,
            "min_data_in_bin": 1,
            "seed": 7,
        },
        dataset,
        num_boost_round=6,
    )
    y = model.predict(x[[0, -1]], num_threads=1)
    if not (np.isfinite(y).all() and y[1] > y[0]):
        raise RuntimeError("Invalid predictions")
    return f"fit and predicted {y.round(3).tolist()}"


def optimize():
    from ortools.sat.python import cp_model

    model = cp_model.CpModel()
    x = model.new_int_var(0, 10, "x")
    model.add(3 * x >= 7)
    model.minimize(x)
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1
    solver.parameters.max_time_in_seconds = 5
    if solver.solve(model) != cp_model.OPTIMAL or solver.value(x) != 3:
        raise RuntimeError("Expected optimum 3")
    return "CP-SAT optimum 3"


def main():
    print(
        "Illustrative simulation data | Python",
        platform.python_version(),
        sys.executable,
        flush=True,
    )
    errors = []
    for pkg in (
        "pandapower",
        "lightgbm",
        "ortools",
        "streamlit",
        "plotly",
        "numpy",
        "pandas",
        "pydantic",
        "pytest",
        "pytest-cov",
        "ruff",
        "pyyaml",
    ):
        try:
            if pkg != "ruff":
                importlib.import_module(
                    {"pyyaml": "yaml", "pytest-cov": "pytest_cov"}.get(pkg, pkg)
                )
            print(pkg, version(pkg), flush=True)
        except Exception as exc:
            errors.append(f"{pkg} unavailable: {exc}")
    for name, task in (("pandapower", flow), ("LightGBM", forecast), ("OR-Tools", optimize)):
        try:
            print(name, task(), flush=True)
        except Exception as exc:
            errors.append(f"{name} smoke failed: {exc}")
    for error in errors:
        print(error, file=sys.stderr)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
