# Country repositories and OG-Core 0.25.4: status, risks, and past update PRs

This file records, for each of six country models, how it depends on
`ogcore`, how it is installed and tested, which OG-Core APIs it calls, and
what would break or change if it moved to `ogcore` 0.25.4. It ends with how
past "update to the newest OG-Core" PRs were done and a summary table.

- Written: 2026-12-15. Records what was true when written; re-check before
  acting.
- OG-Core read at `4ad1f531` (tag `v0.25.4`).
- Country repos read at their cloned `HEAD` (commit and date in each
  section). Issue and PR text read from exported bodies (no comments).
- Parameter checks: `scripts/compare_params.py` run on every packaged
  parameter JSON against OG-Core 0.25.4's `ogcore/default_parameters.json`.
  Code checks: `grep` for `from ogcore`, `import ogcore` and `ogcore.` calls,
  then each called name checked against the 0.25.4 source. Nothing was
  installed or run.

See `ogcore-api-changes.md` for what each OG-Core release changed.

## How to re-run the parameter check

```bash
python .claude/skills/og-country-ogcore-update/scripts/compare_params.py \
    ogxxx/ogxxx_default_parameters.json --no-unset
# or against a given OG-Core tag
git -C /path/to/OG-Core show v0.25.4:ogcore/default_parameters.json > /tmp/d.json
python .claude/skills/og-country-ogcore-update/scripts/compare_params.py \
    ogxxx/ogxxx_default_parameters.json --ogcore-json /tmp/d.json
```

Exit status 1 means at least one key OG-Core rejects or one value it would
reject or misread.

---

## OG-USA (PSLmodels/OG-USA)

- HEAD: `c225f85e` (2026-10-12), "Merge pull request #162 from
  jdebacker/fix_filer_params". Package version 0.6.2 (`pyproject.toml`,
  `ogusa/__init__.py`, CHANGELOG agree).
- ogcore pin: `"ogcore>=0.21.0"` in `pyproject.toml`. `uv.lock` resolves
  `ogcore 0.21.0` (PyPI). The floor went from `>=0.18.0` to `>=0.21.0` in
  commit `a0e3642`, merged with PR #162.
- Python: `requires-python = ">=3.12, <3.14"`.
- Install: uv (`uv sync --extra dev`; docs add `--extra docs`).
- CI (`.github/workflows`, branch `master`):
  - `build_and_test.yml`: ubuntu, macOS, Windows x Python 3.12, 3.13;
    `uv run python -m pytest -m "not local and not needs_puf and not needs_tmd" --cov=./ --cov-report=xml`.
  - `check_ruff.yml` (`uvx ruff format --check .`, `uvx ruff check .`),
    `docs_check.yml`, `deploy_docs.yml`, `publish_to_pypi.yml` (`uv build`).
- Tests: `tests/` (`test_calibrate.py`, `test_calibrate_lifecycle.py`,
  `test_compute_moments.py`, `test_estimate_lifecycle_params.py`,
  `test_get_micro_data.py`, `test_income.py`, `test_macro_params.py`,
  `test_run_example.py`, `test_utils.py`, `test_wealth.py`, ...), fixtures in
  `tests/test_io_data/`. Markers: `local`, `needs_puf`, `needs_tmd`,
  `needs_fred`. `test_calibrate*.py` build `Specifications`.
- OG-Core APIs called:
  - `parameters.Specifications`; `execute.runner`;
    `SS.run_SS`, `SS.SS_solver`, `SS.solve_for_j`; `TPI.run_TPI`.
  - `demographics.get_pop_objs` (with `income_percentiles` in
    `calibrate.py`; without in `compute_moments.py`), `get_fert`, `get_mort`,
    `get_imm_rates`.
  - `txfunc.tax_func_estimate`.
  - `household.marg_ut_labor`, `get_y`, `get_tr`, `get_rm`, `get_bq`;
    `aggregates.get_ptilde`, `get_RM`.
  - `output_tables.macro_table`, `macro_table_SS`, `time_series_table`,
    `wealth_moments_table`, `dynamic_revenue_decomposition`,
    `tp_output_dump_table` (in `cs-config` only);
    `output_plots.plot_all`, `plot_aggregates`, `plot_gdp_ratio`,
    `ss_profiles`, `ability_bar_ss`; `parameter_plots`
    (`plot_income_data`, `plot_population`, `plot_pop_growth`,
    `plot_chi_n`, `plot_ability_profiles`); `parameter_tables.param_table`.
  - `utils.safe_read_pickle`, `mkdirs`, `params_to_json`, `Inequality`,
    `fetch_files_from_web`, `not_connected`; `ogcore.config.set_logging_level`.
- Parameter check against 0.25.4: `ogusa_default_parameters.json` has 0
  unknown keys and 0 incompatible values (38 OG-Core parameters unset).
  `ogusa_default_parameters_2sector.json` (12 keys) is also clean.
  `tau_payroll` and `alpha_db` are already `[[0.0]]`.
- Risks against 0.25.4 found by reading:
  1. `ogusa/calibrate_lifecycle.py` (`solve_ge_steady_state`) passes 7
     args to `SS.SS_fsolve` in the pre-0.24.0 order (`b, n, TR, Ig_baseline,
     factor, p, client`). Since 0.24.0 `SS_fsolve` unpacks 8 or 9 (it adds
     `FA_baseline`), so it raises `ValueError`, which the file catches and
     falls back to a cold `SS.run_SS` (slower, and silent apart from a
     log warning). Its later `SS.SS_solver(**kwargs)` call also lacks
     `FA_baseline`, a required positional argument since 0.24.0. Add
     `FA_baseline` (None in a baseline) in both places.
  2. `ogusa/estimate_lifecycle_params.py` builds `SS.SS_solver` kwargs by
     signature and raises `TypeError` ("missing required arguments:
     FA_baseline"), caught, then falls back to `SS.run_SS`. Works, but the
     warm start is lost.
  3. `ogusa/estimate_beta_j.py` reads `ss_output["bssmat_splus1"]`, an output
     key renamed `b_sp1` in OG-Core 0.14.0 (`KeyError`).
  4. `cs-config/cs_config/functions.py` calls `ot.tp_output_dump_table`,
     renamed `time_series_table` in 0.14.2 (legacy Compute Studio config).
  5. RESULTS: moving from the locked 0.21.0 to 0.25.4 crosses 0.21.1 (DB
     averaging window; OG-USA uses US-style Social Security, unaffected),
     0.22.0 (TPI t=0 household fix and `replacement_rate_adjust` fix; early
     years of the time path move about 0.1 percent), 0.24.0 (foreign aid,
     zero for the US). Regenerate any pinned TPI outputs.
- Latest ogcore tested against: 0.21.0 (uv.lock).

## OG-UK (PSLmodels/OG-UK)

- HEAD: `29f0992f` (2026-10-09), "Merge pull request #81 from
  vahid-ahmadi/fix/sector-tfp-unit-invariance". Version: `pyproject.toml`
  says 0.3.2; `oguk/__init__.py` and the CHANGELOG's top entry say 0.3.1.
- ogcore pin: `"ogcore>=0.15.6,<0.18"` in `pyproject.toml`, with the comment
  that ogcore 0.18 makes `income_percentiles` effectively required in
  `get_pop_objs` and breaks `calibrate()`. The cap was added in commit
  `8439e85` (merged with PR #69, 2026-08-03). No `uv.lock` is committed, so
  uv resolves the newest allowed version, 0.17.0.
- Python: `requires-python = ">=3.11"`; `environment.yml` (conda) has
  `python>=3.11,<3.14` plus `pip: oguk[dev]`. OG-Core 0.16.3 and later need
  Python 3.12.
- Install: `uv sync` (README main path) or conda `environment.yml`.
  Depends also on `policyengine[uk]>=5.0,<6`.
- CI (`ci.yml`, branch `main`, Python 3.13 only): `uvx ruff check .`,
  `uvx ruff format --check .`, `uv sync --dev`,
  `echo "" > un_api_token.txt`, `uv run pytest -x -m "not full_run" --tb=short`.
  Also `docs_check.yml` and `deploy_docs.yml` on Python 3.11.
- Tests: `oguk/tests/` (`test_get_micro_data.py`, `test_industry_params.py`,
  `test_outer_method.py`, `test_resource_constraint.py`,
  `test_run_example.py`). Marker `full_run` is used but not registered in
  `pyproject.toml` (pytest warns). `test_outer_method.py` builds
  `Specifications`.
- OG-Core APIs called: `parameters.Specifications`; `SS.run_SS`;
  `TPI.run_TPI`; `demographics.get_pop_objs` (in `oguk/calibrate.py` line 76
  and `oguk/api.py` line 806, both without `income_percentiles`);
  `txfunc.txfunc_est`, `txfunc.get_tax_rates`; `utils.safe_read_pickle`.
- Parameter check against 0.25.4 (`oguk/oguk_default_parameters.json`, 79
  keys, J=7, T=60): 0 unknown keys; 6 parameters OG-Core would reject:
  - `omega` and `imm_rates` are 400x80 (need T x S x J), `rho` is 1x80;
  - `omega_SS` and `omega_S_preTP` are length 80 (need S x J);
  - `tau_payroll` is `[0.15]` (needs `[[0.15]]` since 0.20.4).
  `oguk/macro_params.py` also writes `"tau_payroll": [0.15]`.
- Other risks: `get_pop_objs` without `income_percentiles` returns J=1
  arrays on OG-Core >= 0.18.1, which do not fit J=7. Pass
  `income_percentiles=p.lambdas.flatten()` (or the J shares) as the other
  repos did. `retirement_age` is `[46]` (one value; allowed).
- Latest ogcore tested against: 0.17.0 (https://github.com/PSLmodels/OG-UK/pull/78 benchmarked Anderson
  acceleration on 0.17.0 and states the `<0.18` pin).

## OG-PHL (EAPD-DRB/OG-PHL)

- HEAD: `2e46ef9f` (2026-12-15), "Merge pull request #109 from
  EAPD-DRB/dependabot/uv/pandas-3.0.6". Package version 0.1.1
  (`pyproject.toml`, `__init__.py`; CHANGELOG top entry 0.1.1).
- ogcore pin: `"ogcore>=0.18.0"`; `uv.lock` resolves `ogcore 0.20.1`
  (Dependabot PR #110, merged 2026-12-10).
- Python: `">=3.12, <3.14"`.
- Install: uv (`uv sync --extra dev`).
- CI: `build_and_test.yml` (ubuntu, macOS, Windows x 3.12, 3.13):
  `uv run python -m pytest -m "not local" --cov=./ --cov-report=xml`;
  `check_ruff.yml`; `docs_check.yml`; `deploy_docs.yml`;
  `publish_to_pypi.yml` (pip-installs the package on 3.12 and 3.13 and runs
  `tests/test_import_smoke.py` from a temp dir, then `uv build`).
- Tests: `tests/` (`test_calibrate.py`, `test_import_smoke.py`,
  `test_income.py`, `test_input_output.py`, `test_macro_params.py`,
  `test_run_example.py` (marked `local`), `test_update_baseline.py`). Marker:
  `local`. Only `test_update_baseline.py` loads the packaged JSON through
  `Specifications`; the smoke test only `json.load`s it.
- OG-Core APIs called: `parameters.Specifications` (also
  `from ogcore import Specifications`); `execute.runner`;
  `demographics.get_pop_objs` (with `income_percentiles`), `get_fert`,
  `get_mort`, `get_imm_rates`; `output_tables.macro_table`;
  `output_plots.plot_all`; `parameter_plots.plot_ability_profiles`,
  `plot_population`, `plot_pop_growth`, `plot_income_data`;
  `parameter_tables.param_table`; `utils.Inequality`,
  `utils.safe_read_pickle`.
- Parameter check against 0.25.4 (`ogphl/ogphl_default_parameters.json`):
  0 unknown keys; 2 parameters OG-Core rejects:
  - `alpha_db` is `0.0` (needs `[[0.0]]` since 0.21.0);
  - `tau_payroll` is `[0.14]` (needs `[[0.14]]` since 0.20.4). The rate is
    nonzero, so the 0.19.2 and 0.20.4 payroll revenue changes apply.
- Risk: the floor `ogcore>=0.18.0` has no ceiling, so a pip install today
  gets 0.25.4 and the packaged JSON fails ParamTools validation. uv users are
  protected by the lock.
- Latest ogcore tested against: 0.20.1 (uv.lock).

## OG-ZAF (EAPD-DRB/OG-ZAF)

- HEAD: `9259d221` (2026-10-29), "Merge pull request #185 from
  marcelolafleur/feature/sa-calibration". Package version 0.3.0.
- ogcore pin: `"ogcore>=0.22.0"`; `uv.lock` resolves `ogcore 0.22.0`. The
  floor was raised in commit `77df59a` ("Require ogcore 0.22.0: tau_payroll
  and alpha_db become T x J arrays"), merged with PR #185. Dependabot PR #194
  (0.22.0 to 0.23.0) is open.
- Python: `">=3.12, <3.14"`.
- Install: uv (`uv sync --extra dev`).
- CI: same layout as OG-PHL (`build_and_test.yml` with
  `pytest -m "not local"`, ruff, docs, publish with a pip-install smoke
  test).
- Tests: `tests/` (`test_calibrate.py`, `test_default_parameters.py`
  (pins calibrated values, for example `tau_payroll == [[0.012681]]`),
  `test_import_smoke.py`, `test_income.py`, `test_input_output.py`,
  `test_macro_params.py`, `test_run_example.py`, `test_targets.py`,
  `test_update_baseline.py`, `test_update_demographics.py`,
  `test_warm_start.py`). Marker: `local`.
- OG-Core APIs called: `parameters.Specifications`; `execute.runner`;
  `SS.SS_initial_guesses` (monkeypatched by `ogzaf/warm_start.py`);
  `firm.get_w_from_r`; `demographics.get_pop_objs` (with
  `income_percentiles` and gradients), `get_fert`, `get_mort`,
  `get_imm_rates`; `output_tables.macro_table`; `output_plots.plot_all`,
  `plot_aggregates`, `plot_gdp_ratio`, `ability_bar`, `inequality_plot`;
  `parameter_plots`; `parameter_tables.param_table`;
  `utils.safe_read_pickle`, `params_to_json`.
- Parameter check against 0.25.4: both `ogzaf_default_parameters.json` and
  `ogzaf_default_parameters_multisector.json` are clean (0 unknown, 0
  incompatible).
- Risks: `ogzaf/warm_start.py` replaces `SS.SS_initial_guesses`; its
  signature `(p, b_val=None, n_val=None, r_tr_scalars=None)` is unchanged
  through 0.25.4, but keep `test_warm_start.py` in the update PR. A docs
  script (`docs/book/content/UNtutorial/.../run_og_zaf_multiple_industry.py`)
  imports `param_dump_json`, removed in 0.14.2. RESULTS changes from 0.22.0
  to 0.25.4 are small for a US-style Social Security model with
  `alpha_FA = 0`; re-run the example and update pinned values.
- Latest ogcore tested against: 0.22.0 (uv.lock).

## OG-IDN (EAPD-DRB/OG-IDN)

- HEAD: `a52f2b9c` (2026-08-31), "Merge pull request #83 from
  jdebacker/uv". Version: `pyproject.toml` and `__init__.py` say 0.2.0; the
  CHANGELOG's top entry is 0.3.0 (2026-08-31, the 0.18 migration).
- ogcore pin: `"ogcore>=0.18.0"`; `uv.lock` resolves `ogcore 0.20.0`.
- Python: `">=3.12, <3.14"`.
- Install: uv (`uv sync --extra dev`).
- CI: same layout as OG-PHL and OG-ZAF.
- Tests: `tests/` (`test_calibrate.py`, `test_import_smoke.py`,
  `test_income.py`, `test_input_output.py`, `test_macro_params.py`,
  `test_run_example.py`, `test_update_baseline.py`,
  `test_update_baseline_demographics.py`). Marker: `local`.
- OG-Core APIs called: `parameters.Specifications`; `execute.runner`;
  `demographics.get_pop_objs` (with `income_percentiles`), `get_fert`,
  `get_mort`, `get_imm_rates`; `output_tables.macro_table`;
  `output_plots.plot_all`, `plot_aggregates`, `plot_gdp_ratio`,
  `ability_bar`, `inequality_plot`, `plot_industry_aggregates`;
  `parameter_plots`; `utils.Inequality`, `utils.safe_read_pickle`.
- Parameter check against 0.25.4: both `ogidn_default_parameters.json` and
  `ogidn_multisector_default_parameters.json` have 0 unknown keys and 2
  rejected values: `alpha_db` is `0.0` and `tau_payroll` is `[0.0]`.
- Risks: same unbounded-floor problem as OG-PHL for pip users. Two docs
  scripts import `param_dump_json`. Version metadata disagrees with the
  CHANGELOG.
- Latest ogcore tested against: 0.20.0 (uv.lock).

## OG-ETH (EAPD-DRB/OG-ETH)

- HEAD: `30266a8b` (2026-12-15), "Merge pull request #117 from
  EAPD-DRB/dependabot/uv/python-minor-and-patch-69b7eb5a5e". Package version
  0.4.0, with an `[Unreleased]` CHANGELOG section.
- ogcore pin: PyPI metadata `"ogcore>=0.24.5"`, but `[tool.uv.sources]` pins
  `ogcore = { git = "https://github.com/marcelolafleur/OG-Core", rev =
  "9d8814fb056071d41ed44efa81a8cb14481174c2" }` (branch `int/eth-pin-v4`).
  The comment says this is master at 0.25.2 (`aa6c0195`) plus open
  PSLmodels/OG-Core PRs #1279 (`alpha_D_ext`, `r_D_ext_annual`), #1293
  (`fixper`), #1297 (`eta`, `eta_RM` by year), #1298 (`phi_FT`), and #1299,
  #1305, #1306, #1307, #1309, #1310 (multi-industry, tracked in #1308).
  `uv.lock` reports this build as `ogcore 0.25.5`. It does not contain
  OG-Core 0.25.3 or 0.25.4.
- Python: `">=3.12, <3.14"`.
- Install: uv only for the pinned build. PyPI publishing happens on release
  tags (PR #113), because a package index cannot depend on a git commit
  (PR #111 shipped a JSON that OG-Core 0.25.2 from PyPI could not load).
- CI: same layout as OG-PHL; `pytest -m "not local"`.
- Tests: `tests/` (`test_demographic_gradients.py`,
  `test_family_transfers.py`, `test_import_smoke.py`, `test_income.py`,
  `test_initial_wealth.py`, `test_input_output.py`, `test_review_checks.py`,
  `test_run_example.py`, `test_update_baseline.py`). Marker: `local`.
  `test_update_baseline.py` loads the packaged JSON with `Specifications`.
- OG-Core APIs called: `parameters.Specifications`; `execute.runner`;
  `SS.run_SS`, `SS.SS_solver`, `SS.scatter_params`;
  `firm.get_w_from_r`, `get_r`, `get_pm`, `get_Y`;
  `household.marg_ut_labor`; `demographics.get_pop_objs` (with
  `income_percentiles` and `fixper`), `get_fert`, `get_mort`,
  `get_imm_rates`; output tables and plots; `parameter_tables.param_table`;
  `utils.safe_read_pickle`.
- Parameter check against 0.25.4:
  - `ogeth_default_parameters.json`: 3 unknown keys (`alpha_D_ext`,
    `phi_FT`, `r_D_ext_annual`); `eta` and `eta_RM` are 319x80x7 but
    0.25.4 has `number_dims` 2.
  - `ogeth_multi_industry_parameters.json`: 3 unknown keys
    (`import_shares`, `export_shares`, `fixed_exports`).
- Code risks against 0.25.4:
  1. `ogeth/calibrate.py` passes `fixper=` to `get_pop_objs` (TypeError on
     0.25.4; needs #1293).
  2. `examples/tune.py` does `tau_p = np.asarray(p.tau_payroll)[0]` then
     `float(tau_p[-1] / ...)`. With 0.25.3's `(T+S) x S x J` shape,
     `tau_p[-1]` is a length-J vector and `float()` raises. Use
     `tax.payroll_tax_rate` or index `[0, :, :]` explicitly.
  3. `ogeth/warm_start.py` passes `**extra_ss` to `SS.SS_solver`; it reads
     the extra names from `SS.extra_unknowns` with a `getattr` default, so on
     0.25.4 the list is empty and the call works.
- Latest ogcore tested against: the fork build `9d8814fb` (0.25.2 plus the
  open PRs). OG-ETH cannot move to a released OG-Core until those PRs are
  merged and released.

---

## How past "update to the newest OG-Core" PRs were done

There are three kinds.

### 1. Dependabot lock bumps (no code change)

Dependabot (`package-ecosystem: "uv"`, weekly) opens "Bump ogcore from X to
Y" PRs that change only `uv.lock`. They are merged when CI passes:
OG-PHL https://github.com/EAPD-DRB/OG-PHL/pull/91,
https://github.com/EAPD-DRB/OG-PHL/pull/94,
https://github.com/EAPD-DRB/OG-PHL/pull/95,
https://github.com/EAPD-DRB/OG-PHL/pull/110;
OG-ZAF https://github.com/EAPD-DRB/OG-ZAF/pull/132,
https://github.com/EAPD-DRB/OG-ZAF/pull/146;
OG-IDN https://github.com/EAPD-DRB/OG-IDN/pull/49,
https://github.com/EAPD-DRB/OG-IDN/pull/64;
OG-ETH https://github.com/EAPD-DRB/OG-ETH/pull/79.
When a release breaks the country (0.18.x to 0.20.x), the Dependabot PRs are
closed unmerged and a migration PR replaces them: OG-ZAF
https://github.com/EAPD-DRB/OG-ZAF/pull/153,
https://github.com/EAPD-DRB/OG-ZAF/pull/156,
https://github.com/EAPD-DRB/OG-ZAF/pull/160,
https://github.com/EAPD-DRB/OG-ZAF/pull/164,
https://github.com/EAPD-DRB/OG-ZAF/pull/170,
https://github.com/EAPD-DRB/OG-ZAF/pull/176;
OG-IDN https://github.com/EAPD-DRB/OG-IDN/pull/72,
https://github.com/EAPD-DRB/OG-IDN/pull/76,
https://github.com/EAPD-DRB/OG-IDN/pull/80. The pip floor
in `pyproject.toml` is not raised by these PRs, so the floor can lag the
lock.

A proposal to stop committing `uv.lock` so installs always get the newest
OG-Core was closed unmerged in all four EAPD repos
(https://github.com/EAPD-DRB/OG-PHL/pull/55,
https://github.com/EAPD-DRB/OG-ZAF/pull/116,
https://github.com/EAPD-DRB/OG-IDN/pull/41,
https://github.com/EAPD-DRB/OG-ETH/pull/51). Locks stay committed.

### 2. Migration PRs for a breaking OG-Core release

Typical contents, in order:

1. Raise the floor in `pyproject.toml` (`ogcore>=X`) and relock `uv.lock`.
   Raise the Python floor if OG-Core did (OG-ETH
   https://github.com/EAPD-DRB/OG-ETH/pull/62 moved to Python 3.12 for
   0.16.3).
2. Fix the calls OG-Core changed (for 0.18: pass
   `income_percentiles=p.lambdas.flatten()` to every `get_pop_objs` call;
   sum `omega_SS` over J before 1-D age weights are needed).
3. Regenerate the packaged parameter JSON with the repo's own tool, under the
   new OG-Core: `update_baseline.py` for a full refresh (OG-ZAF
   https://github.com/EAPD-DRB/OG-ZAF/pull/134, OG-IDN
   https://github.com/EAPD-DRB/OG-IDN/pull/52, OG-ETH
   https://github.com/EAPD-DRB/OG-ETH/pull/63), or
   `update_baseline_demographics.py`, which rewrites only the demographic
   keys and the derived `e` and refuses to write if any other key would
   change (OG-PHL https://github.com/EAPD-DRB/OG-PHL/pull/80, OG-IDN
   https://github.com/EAPD-DRB/OG-IDN/pull/69). To load a JSON whose arrays
   the new schema rejects, these tools load it without the keys being
   regenerated.
4. Remove hidden couplings: OG-PHL #80 and OG-IDN #69 stopped loading
   OG-USA's JSON through `Specifications` (it was on a different schema) and
   read the raw JSON instead.
5. Add a CHANGELOG entry and bump the package version (`pyproject.toml`,
   `__init__.py`): OG-IDN 0.3.0 for the 0.18 migration; OG-USA 0.5.0 after
   https://github.com/PSLmodels/OG-USA/pull/153.
6. Verify and report in the PR body: `pytest -m 'not local'` passes, `make
   lint`/ruff is clean, the example runs end to end, the resource-constraint
   error is within `RC_TPI`, and key steady-state numbers (r, debt/GDP, K/Y)
   and the reform's percentage-change table match the previous ones when no
   result change is expected.

Examples by OG-Core release:

- 0.9.0 dimensions: https://github.com/PSLmodels/OG-UK/pull/49,
  https://github.com/PSLmodels/OG-USA/pull/66.
- 0.10.x tax function parameter lists:
  https://github.com/PSLmodels/OG-USA/pull/69; environment for 0.10.1:
  https://github.com/EAPD-DRB/OG-ZAF/pull/25.
- 0.10.10 `surv_rate` removed, `rho` 2-D:
  https://github.com/EAPD-DRB/OG-ZAF/pull/48. Later catch-up:
  https://github.com/EAPD-DRB/OG-ZAF/pull/54.
- 0.11.13 `AIME_num_years` to `avg_earn_num_years`:
  https://github.com/PSLmodels/OG-USA/pull/120,
  https://github.com/EAPD-DRB/OG-ZAF/pull/60.
- 0.16.3 demographics: https://github.com/EAPD-DRB/OG-PHL/pull/67,
  https://github.com/EAPD-DRB/OG-ZAF/pull/134,
  https://github.com/EAPD-DRB/OG-IDN/pull/52,
  https://github.com/EAPD-DRB/OG-ETH/pull/62,
  https://github.com/EAPD-DRB/OG-ETH/pull/63.
- 0.18 demographics by J: https://github.com/PSLmodels/OG-USA/pull/153,
  https://github.com/EAPD-DRB/OG-ZAF/pull/165,
  https://github.com/EAPD-DRB/OG-ETH/pull/75,
  https://github.com/EAPD-DRB/OG-PHL/pull/80 (supersedes #78),
  https://github.com/EAPD-DRB/OG-IDN/pull/69 (supersedes #62).
  Several were drafted against an OG-Core branch before release ("Depends
  on: OG-Core `demog_J` branch").
- 0.20.4/0.21.0 `tau_payroll` and `alpha_db` 2-D: OG-ZAF commit `77df59a`
  in https://github.com/EAPD-DRB/OG-ZAF/pull/185 (nested both values in both
  JSONs, raised the floor to 0.22.0, relocked); OG-USA raised its floor to
  0.21.0 with https://github.com/PSLmodels/OG-USA/pull/162.

### 3. Holding back or running ahead of OG-Core

- Cap when not ready: OG-USA proposed `ogcore>=0.14.6,<=0.17.0`
  (https://github.com/PSLmodels/OG-USA/pull/154, closed unmerged, with issue
  https://github.com/PSLmodels/OG-USA/issues/155) and then migrated in #153.
  OG-UK still caps `<0.18` (added with
  https://github.com/PSLmodels/OG-UK/pull/69).
- Unreleased features: OG-ETH pins a fork commit in `[tool.uv.sources]` and
  keeps a PyPI floor in `[project.dependencies]`; it publishes to PyPI only
  on release tags (https://github.com/EAPD-DRB/OG-ETH/pull/113) after
  https://github.com/EAPD-DRB/OG-ETH/pull/111 showed a pip install could not
  load the packaged JSON.
- Solver settings that come with a release are adopted separately:
  `TPI_outer_method = "anderson"` with `nu = 0.2` (OG-IDN #69,
  https://github.com/PSLmodels/OG-UK/pull/78).

### Gaps seen in the past PRs

- The pip floor often lags the lock (OG-PHL and OG-IDN say `>=0.18.0` but
  their JSON needs `<0.20.4`). A pip user gets a version the package cannot
  load. Set both a floor and, until migrated, a ceiling.
- Few fast tests load the packaged JSON through `Specifications`; the
  pip-install smoke tests only `json.load` it. A test that calls
  `Specifications().update_specifications(packaged_json)` catches every
  shape break in seconds (OG-ETH's `test_update_baseline.py` does this).
- Version metadata drifts (OG-UK 0.3.2 vs 0.3.1; OG-IDN 0.2.0 vs CHANGELOG
  0.3.0).

---

## Summary table

| Repo | Pinned ogcore | Latest ogcore tested (inferred) | Likely work to reach 0.25.4 |
|---|---|---|---|
| OG-USA | `ogcore>=0.21.0` (lock 0.21.0) | 0.21.0 | Small. JSON clean. Add `FA_baseline` to the `SS.SS_solver` / `SS.SS_fsolve` warm starts in `calibrate_lifecycle.py` and `estimate_lifecycle_params.py`; fix `bssmat_splus1` in `estimate_beta_j.py` (and `tp_output_dump_table` in `cs-config`); relock; regenerate pinned TPI outputs (0.22.0 results change). |
| OG-UK | `ogcore>=0.15.6,<0.18` (no lock; resolves 0.17.0) | 0.17.0 | Large. Python floor to 3.12; lift cap; pass `income_percentiles` to both `get_pop_objs` calls; regenerate `omega`, `rho`, `imm_rates`, `omega_SS`, `omega_S_preTP` (and add the 0.16.3 `*_preTP` seeds) in `S x J` shapes; `tau_payroll` to `[[0.15]]` in JSON and `macro_params.py`; re-check results across 0.16.3-0.25.4; add a lock. |
| OG-PHL | `ogcore>=0.18.0` (lock 0.20.1) | 0.20.1 | Small to medium. Nest `alpha_db` (`[[0.0]]`) and `tau_payroll` (`[[0.14]]`); raise floor; relock; re-run the example (nonzero payroll tax; 0.22.0 TPI changes); coordinate with the open recalibration PR #112. |
| OG-ZAF | `ogcore>=0.22.0` (lock 0.22.0) | 0.22.0 | Small. JSONs clean. Raise floor, relock (supersede Dependabot #194), run `test_warm_start.py` and the example, update pinned values if they move. |
| OG-IDN | `ogcore>=0.18.0` (lock 0.20.0) | 0.20.0 | Small to medium. Nest `alpha_db` and `tau_payroll` in both JSONs; raise floor; relock; re-run example; fix version metadata; fix `param_dump_json` in docs scripts. |
| OG-ETH | git fork `9d8814fb` (0.25.2 + open PRs); PyPI floor `>=0.24.5` | fork build "0.25.5" | Blocked on upstream. Needs PSLmodels/OG-Core #1279, #1293, #1297, #1298 and #1299-#1310 released. Then pin the release, fix `examples/tune.py` for the 0.25.3 `tau_payroll` shape, re-run. Rebasing the fork on 0.25.4 is the interim path. |
