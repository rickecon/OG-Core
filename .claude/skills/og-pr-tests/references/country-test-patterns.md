# Country repo test patterns

How the OG-Core country repos test themselves (read 2026-12-15 at OG-USA c225f85, OG-UK 29f0992,
OG-PHL 2e46ef9, OG-ZAF 9259d22, OG-IDN a52f2b9, OG-ETH 30266a8). Each repo has a top-level
`tests/` folder except OG-UK (`oguk/tests/`). `local` marks the slow ones, as in OG-Core.

## Test files the EAPD-DRB repos share

| File | What it checks |
|---|---|
| `test_import_smoke.py` | The installed package imports (`og<xxx>`, `calibrate.Calibration`, `macro_params`) and packaged data load through `importlib.resources` (the default-parameters JSON, the SAM). Catches packaging and ogcore-API breaks fast. |
| `test_calibrate.py` | `Calibration(p, update_from_api=False)` builds without the network. |
| `test_macro_params.py` | Data fetches with `monkeypatch`: success, empty payload raises, failure keeps the packaged value, `update_from_api=False` returns nothing. |
| `test_income.py` | The earnings (e) matrix: shape S × J, positive, the right group ordering. |
| `test_input_output.py` | SAM and IO helpers for the multi-industry overlay. |
| `test_update_baseline.py` | The script that regenerates the default JSON. |
| `test_run_example.py` | `local`: runs `examples/run_og_<xxx>.py` end to end. |

Country-specific additions worth copying:

- **Value-pinning tests on the packaged JSON** (OG-ZAF `tests/test_default_parameters.py`): load
  `og<xxx>_default_parameters.json` with `importlib.resources.files`, assert each curated value,
  and put the source and the reasoning in the comment above the assert (SARS schedule, Budget
  Review table, MTBPS table). They stop a regeneration or a live-API refresh from silently
  changing hand-set values. Pin effective rates by range when the exact value is tuned
  (`0.0 < tau_bq < 0.01`, never the statutory rate).
- **Target tests** (OG-ZAF `test_targets.py`) and **warm-start tests** (`test_warm_start.py`).
- **Review checks** (OG-ETH `test_review_checks.py`), **demographic gradients**
  (`test_demographic_gradients.py`), **initial wealth** and **family transfers** tests.
- **Unit invariance** (OG-UK `test_industry_params.py::test_sector_tfp_is_unit_invariant`):
  rescale K and L and check the TFP residual is unchanged.
- **Resource constraint and outer method** (OG-UK `test_resource_constraint.py`,
  `test_outer_method.py`).
- OG-USA tests its data pipeline module by module (`test_psid_data_setup.py`, `test_wealth.py`,
  `test_estimate_lifecycle_params.py`, `test_get_micro_data.py`), with large data mocked or marked
  `local`.

## Rules that come from these repos

- A calibration PR that changes a value in the packaged JSON adds or updates its pin, with the
  source in the comment. A tuned value pins to the tuned number and says what moment it was tuned
  to.
- Data-fetch code never hits the network in CI; mock it. The packaged JSON must work with
  `update_from_api=False`.
- When the repo moves to a new ogcore, the smoke, packaged-data and pin tests must pass unchanged;
  a pin that changes needs a reason in the PR.
- Country CI is usually `pytest -m "not local"` on Linux (some on all three OSs); check the repo's
  `.github/workflows/` and its `pyproject.toml` markers.
