# OG-Core test patterns

How OG-Core's own tests are built (read at 0.25.4, 2026-12-15). Copy the pattern the module's test
file already uses.

## Layout and running

- `tests/test_<module>.py` per module in `ogcore/`; shared fixtures (a Dask client,
  `dask_client`) in `tests/conftest.py`, which also sets the matplotlib `Agg` backend.
- Expected outputs live in `tests/test_io_data/` (pickles: `SS_fsolve_*`, `SS_solver_outputs_*`,
  `TPI_vars_*`, `TxFuncEst_*`, `create_params_*`) and `tests/OUTPUT*`. Read them with
  `utils.safe_read_pickle(os.path.join(CUR_PATH, "test_io_data", name))`, with
  `CUR_PATH = os.path.abspath(os.path.dirname(__file__))`.
- Markers (in `pyproject.toml`): `local` (too slow for GitHub Actions: full solves, example
  runs), `benchmark`, `distributed`, `memory`, `performance`, `slow`, `real`, `platform`.
- CI (`.github/workflows/build_and_test.yml`): Ubuntu, macOS and Windows × Python 3.12 and 3.15,
  `uv sync --extra dev` then `uv run python -m pytest -m "not local and not benchmark"`, with
  coverage to Codecov. `make pytest_ci` runs the same set; `make coverage` adds `-n 4` and an HTML
  report. Formatting: `ruff format`, `ruff check` (E, F, W; line length 79), `linecheck`
  (`make format`).

## Tiny Specifications

Most unit tests build a small model rather than the default S = 80, J = 7, T = 320. Every
parameter whose shape depends on S, J or T has to be given at the small size (see
`tests/test_tax.py`, `tests/test_household.py`):

```python
from ogcore.parameters import Specifications
import numpy as np

p = Specifications()
rho = np.zeros((1, 3, 1))
rho[0, -1, :] = 1.0
p.update_specifications(
    {
        "S": 3,
        "J": 1,
        "T": 3,
        "lambdas": [1.0],
        "rho": rho.tolist(),
        "rho_preTP": rho[0].tolist(),
        "e": np.ones((3, 1)),
        "chi_n": np.ones(3),
        "eta": (np.ones((3, 1)) / 3),
        "omega": (np.ones((1, 3, 1)) / 3).tolist(),
        "omega_SS": (np.ones((3, 1)) / 3).tolist(),
        "omega_S_preTP": (np.ones((3, 1)) / 3).tolist(),
        "imm_rates": np.zeros((1, 3, 1)).tolist(),
        "imm_rates_preTP": np.zeros((3, 1)).tolist(),
        "labor_income_tax_noncompliance_rate": [[0.0]],
        "capital_income_tax_noncompliance_rate": [[0.0]],
        "income_tax_filer": np.ones((3, 1)),
        "wealth_tax_filer": np.ones((3, 1)),
        "replacement_rate_adjust": [[1.0]],
    }
)
```

When `update_specifications` rejects a value, the validator message names the parameter and the
shape it wants. If a function reads only a few attributes, a `types.SimpleNamespace` is faster
and clearer than a full `Specifications` (`test_retry_root_if_failed_*` in `tests/test_TPI.py`):

```python
from types import SimpleNamespace

p = SimpleNamespace(FOC_root_method="hybr", mindist_TPI=1e-10)
```

## Parametrize tables

Tests that check one function under several settings use one `@pytest.mark.parametrize` with an
`ids=[...]` list naming each case ("Baseline", "Reform, baseline spending", "Small open",
"M=3, zero Kg"). Add a case to the table rather than a new test function when the function is the
same.

## Parameter tests (`tests/test_parameters.py`)

The checks that recent parameter changes carried:

- default value and shape after `Specifications()` (`test_tau_payroll_extended_over_T_and_J`);
- extrapolation over the time path and collapse when J changes
  (`test_TxJ_params_collapse_when_J_changes`, `test_J_dimensioned_length_guard`);
- regimes and calendar logic (`test_tau_payroll_pension_regime_grandfathers_older_workers`,
  `test_pension_regime_calendar_only`);
- bad reforms raise (`test_implement_bad_reform1..3`, `test_revision_warnings_errors`);
- an older shape still accepted (the `pensions.fdc_tau_array` and `tax.payroll_tax_rate` readers in
  0.25.3 read the pre-0.25.3 shapes, and a test covers each).

When a parameter is added, also add it to `ogcore/default_parameters.json` with its
description, type, `number_dims` and validators, and to the docs parameter list
(`docs/book/content/intro/parameters.md`) and theory chapter if it enters an equation.

## Invariants worth testing

These have caught real errors:

- a special case equals the general one (hybrid DB-FDC with the FDC floor at the DB cap equals the
  Defined Benefits system with `pension_earn_cap`, 0.25.2);
- a fairness or accounting identity (NDC expected present value of benefits equals contributions
  at the credited rate, `test_NDC_fair_at_credited_rate`, 0.25.1);
- turning a feature off reproduces the old result exactly (most parameter additions);
- a new term affects only what it should (`pension_FOC_linkage` removes only the accrual term,
  0.25.2).

## Solver regressions (`local`)

`test_run_SS` and `test_run_TPI` solve the model and compare every output with the pickles at
`atol=5e-04` (SS) through a variable-name mapping (`VAR_NAME_MAPPING`). A reform case first solves
its baseline into `tmpdir` and writes `SS/SS_vars.pkl` there. These take minutes to hours.

To regenerate an expected pickle after an intended results change: run the same inputs with the
PR's code, `pickle.dump` the output dict to the same filename, rerun the test to see it pass, and
in the CHANGELOG say **results change** and why. Commit the regenerated pickle in the same PR.

## Example of a well-tested OG-Core PR

0.25.4 (`TPI._retry_root_if_failed` fresh start): the change was in `ogcore/TPI.py`; the PR added
`_stuck_residual` (f(x) = x³ − 2x + 2, whose Newton steps from 0 cycle and whose
Levenberg-Marquardt stops at a non-root), `test_retry_root_if_failed_fresh_start` parametrized
over `hybr` and `lm` (stuck without the fresh start, solved with it, the root's value pinned), and
`test_retry_root_if_failed_converged_untouched` (a converged result returned as is). The CHANGELOG
names both tests. Fast, deterministic, and fails without the change.
