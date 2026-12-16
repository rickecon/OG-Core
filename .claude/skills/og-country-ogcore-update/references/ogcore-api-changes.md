# OG-Core API changes that affect country models (0.7.0 to 0.25.4)

This file is a migration guide for country repositories (OG-USA, OG-UK, OG-PHL,
OG-ZAF, OG-IDN, OG-ETH, or a new one) that depend on `ogcore`. It lists what
changed in each OG-Core release that a country repo touches: its parameter
JSON, the functions it imports, the shapes of arrays it reads, the defaults
that move its results, and the Python and dependency floors.

- Written: 2026-12-15.
- Read: OG-Core `master` at `4ad1f531` (tag `v0.25.4`): `CHANGELOG.md`,
  `pyproject.toml`, `ogcore/default_parameters.json`, `ogcore/parameters.py`,
  `ogcore/demographics.py`, `ogcore/SS.py`, `ogcore/TPI.py`, and the other
  modules named below. Parameter changes were checked with a diff of
  `default_parameters.json` across every release tag from `0.7.0` to
  `v0.25.4`. Function signatures were checked with an AST scan of the tagged
  sources.
- This records what was true when written. Check newer releases with the
  method in "Find what changed yourself" at the end.

## Labels

- **BREAKING**: country code or its parameter JSON errors (ParamTools
  validation error, `TypeError`, `KeyError`, `AssertionError`).
- **RESULTS**: code runs, but model numbers change.
- **NEW**: optional capability. Nothing to do unless you want it.

Version numbers are those in `CHANGELOG.md`. A few changes landed one tag
later than the CHANGELOG heading says (the repo has no `v0.16.4` tag, for
example); the parameter diff names the first tag that contains each change.

## The short list for a move to 0.25.4

If a country repo is on an older `ogcore`, these are the changes most likely
to need work. Details are in the release sections.

1. **0.18.0 demographics by income group (BREAKING).** `omega`, `rho`,
   `imm_rates` are `T x S x J`; `omega_SS`, `omega_S_preTP`, `rho_preTP`,
   `imm_rates_preTP` are `S x J`. Pass `income_percentiles=p.lambdas.flatten()`
   to `demographics.get_pop_objs` and regenerate the packaged JSON.
2. **0.20.4 `tau_payroll` is 2-D (BREAKING).** `[0.124]` must become
   `[[0.124]]`. Since **0.25.3**, `p.tau_payroll` after `Specifications` is
   `(T+S) x S x J`, so code that indexes it directly must change.
3. **0.21.0 `alpha_db` is 2-D (BREAKING).** `0.02` must become `[[0.02]]`.
4. **0.22.0/0.23.0 retirement and pension arrays (BREAKING for code that reads
   them).** `retirement_age` takes one value; `p.retire` is a `(T+S) x S`
   integer array; `p.alpha_db`, `p.avg_earn_num_years`, `p.yr_contrib`,
   `p.tau_p`, `p.k_ret`, `p.indR` are expanded period-by-age arrays.
5. **0.24.0 foreign aid in the SS/TPI internals (BREAKING for warm starts).**
   `SS.SS_solver` takes `FA_baseline` after `Ig_baseline`.
6. **0.16.3 pre-time-path demographics (RESULTS, and BREAKING for code using
   `get_pop`).** Arrays shift by one period and there are new seeds
   `g_n_preTP`, `imm_rates_preTP`, `rho_preTP`. Regenerate the demographics.
7. **0.14.0 / 0.14.2 output names (BREAKING).** SS/TPI output keys renamed
   (`Kss` to `K`, `bssmat_splus1` to `b_sp1`, `c_path` to `c`, ...);
   `ot.tp_output_dump_table` became `ot.time_series_table`;
   `utils.param_dump_json` became `utils.params_to_json`.
8. **Pension results changes (RESULTS).** 0.21.1 (DB averaging window),
   0.22.0 (`replacement_rate_adjust` was applied twice on the household path;
   unconverged households at t=0), 0.24.1 (NDC annuity survival timing),
   0.24.2 (NDC rate paths), 0.25.1 (NDC crediting through R), 0.25.2
   (`pension_FOC_linkage` default false changes FDC results).
9. **Floors.** Python `>=3.12, <3.16` (3.11 dropped in 0.16.3);
   `numpy>=2.5` (0.20.3); `scipy>=1.15`; `paramtools>=0.20.0`; `pygam` is an
   optional extra from 0.23.1.

Parameters added after a country's JSON was built take OG-Core's defaults.
That is safe for every parameter added after 0.16.3 except the demographic
seeds, because their defaults reproduce the earlier behavior.

---

## Release notes, newest first

### 0.25.4 (2026-12-15)

- RESULTS (only where it helps). `TPI._retry_root_if_failed` takes a
  `fresh_x0`; `TPI.inner_loop` takes an optional `ss_guesses`. A household
  problem stuck at a non-root now restarts from the steady state at its ages.
  Households that converged are unchanged. A run that failed the final Euler
  error check may now pass.
- What a country repo must do: nothing, unless it calls `TPI.inner_loop`
  directly (the new argument has a default).

### 0.25.3 (2026-12-08)

- BREAKING for direct indexing. `Specifications` expands `tau_payroll` to
  `(T+S) x S x J` (was `(T+S) x J`). Code such as `p.tau_payroll[t, j]` or
  `np.asarray(p.tau_payroll)[0][-1]` now gets an age row or an array where it
  expected a number. Use `tax.payroll_tax_rate(p, t, j, method, length=None,
  hh_ndim=1)`, which also reads the older shape. The JSON form is unchanged
  (`number_dims` 2, `[[rate]]` or a T x J path).
- BREAKING for direct indexing. `fdc_tau` and `tau_p` are expanded to
  `(T+S) x S x J` (were `(T+S) x S`). Use `pensions.fdc_tau_array(p)` and
  `pensions.tau_p_array(p)`. `pensions.deriv_NDC` takes an optional `j`;
  `pensions.NDC_3dim_loop` takes `tau_p` by period, age and group. Base values
  stay single numbers.
- NEW. `tau_payroll`, `fdc_tau`, `tau_p` can be set by birth cohort, and by
  income group, in `pension_regimes`.
- NEW. Parameter `fdc_from_payroll` (default `false`). Output adds
  `fdc_payroll_transfer`.
- Results are unchanged when no regime sets these rates.

### 0.25.2 (2026-11-23)

- NEW. `pension_system = "Hybrid DB-FDC"`. `pensions.hybrid_earn_cutoffs`
  replaces the hybrid DB-NDC cutoff check.
- RESULTS for FDC users. New parameter `pension_FOC_linkage` (default
  `false`). With `false`, the labor FOC drops the FDC accrual term, so FDC
  contributions act like a tax on earnings in the band. Earlier versions always
  included it. Set it to `true` to reproduce 0.25.0/0.25.1 FDC results. No
  effect when `fdc_tau` is 0 (the default).
- Note: the hybrid DB-FDC steady state needs `FOC_root_method = "lm"`.

### 0.25.1 (2026-11-22)

- RESULTS for NDC users (`Notional Defined Contribution` and `Hybrid DB-NDC`).
  NDC balances are credited through the retirement period R. Benefits rise by
  a factor of `1 + g_NDC` (about 3 percent with `"LR GDP"` and annual
  periods). `deriv_NDC_loop` is now `(1 + g_NDC)^(R - s)`.
- What a country repo must do: if it uses NDC, regenerate any pinned outputs
  and re-tune pension targets.

### 0.25.0 (2026-11-21)

- NEW. Funded defined contribution (FDC) pillar. Parameters `fdc_tau`
  (default `0.0`, pillar off), `fdc_earn_floor_factor` (default `[0.0]`),
  `r_fdc_wedge` (default `[0.0]`), `fdc_fund_reserve_max_GDPratio` (default
  0.5). New functions in `pensions`, `household` and `aggregates`
  (`fdc_lifetime`, `fdc_ss`, `fdc_tpi`, `get_F`, ...). Output adds `F`,
  `fdc_contrib`, `fdc_benefits`, `fdc_holdings`, `fdc_spread`,
  `fdc_fund_reserves`, `fdc_fund_revenue`, `fdc_fund_transfer`, `fdc_R`.
- Signature additions (all optional): `fiscal.get_G_ss(...,
  fdc_fund_revenue=None)`, `fiscal.get_TR(..., fdc_fund_revenue=None)`,
  `fiscal.D_G_path(r, dg_fixed_values, p, fdc_fund_revenue=None)`;
  `household.FOC_savings` and `FOC_labor` take an optional `net_tax`.
  `pensions.fdc_bequeathable` takes `r_p`.
- Results unchanged with `fdc_tau = 0`.

### 0.24.6 (2026-11-15)

- BREAKING later, DeprecationWarning now. `factor1_db_ndc_hybrid` renamed
  `db_earn_cap_factor`; `factor2_db_ndc_hybrid` renamed `dc_earn_cap_factor`.
  `update_specifications` maps the old names with a warning
  (`RENAMED_PARAMS` in `parameters.py`) and errors if both old and new are
  set. Rename them in country JSON now.
- NEW. `pension_earn_cap` (default `false`) caps benefit-earning income under
  the pure DB and NDC systems. `"exogenous"` choice for `ndc_growth_rate` and
  `dir_growth_rate`, with `ndc_growth_rate_exog_annual` and
  `dir_growth_rate_exog_annual` (default 0.02).
- BREAKING for code that reads the cap arrays. `db_earn_cap_factor` and
  `dc_earn_cap_factor` are cohort pension parameters, expanded to
  `(T+S) x S`. `pensions.earnings_band_at` takes the age as well as the
  period; `pension_earn_caps` returns period-by-age arrays.

### 0.24.5 (2026-11-13)

- Solver internals only. With `TPI_outer_method = "anderson"` and
  `initial_wealth_ratio`, initial wealth is accelerated with prices. `r_gov`
  output is the rate the solve uses. Faster convergence; same equilibrium.
- `pensions.DB_amount` caches per-household parameters. Reassign, do not edit
  in place, `retire`, `yr_contrib`, `avg_earn_num_years` and related arrays
  if you change them after `Specifications` is built.
- Fixes a sparse-Jacobian cache that leaked between baseline and reform runs.

### 0.24.4 (2026-11-07)

- NEW. `pension_system = "Hybrid DB-NDC"` with `factor1_db_ndc_hybrid` and
  `factor2_db_ndc_hybrid` (renamed in 0.24.6) and
  `avg_labor_inc_t1_model_units`.
- Optional `earn_lo`, `earn_hi` arguments on `pensions.DB_amount`,
  `NDC_amount` and their loops. Existing calls unchanged.

### 0.24.3 (2026-11-06)

- `pensions.pension_periods` caches its result and returns read-only arrays.
  Code that writes into them now errors.
- `theta` is computed only under `US-Style Social Security` during the SS
  solve; saved output unchanged.

### 0.24.2 (2026-11-05)

- BREAKING signatures. `pensions.pension_amount(r, w, n, ndc_rates, theta, t,
  j, shift, method, e, factor, p)`: the fourth argument is now `ndc_rates`
  (was `Y`). `pensions.NDC_amount(w, e, n, r, ndc_rates, t, j, method, p)`.
  `pensions.g_dir(r, Y, p)`. `NDC_1dim_loop`, `NDC_2dim_loop`,
  `NDC_3dim_loop` take credited-rate paths. `delta_ret` takes optional
  `g_dir_path`. `tax.net_taxes`, `household.FOC_savings`,
  `household.FOC_labor`, `TPI.firstdoughnutring`, `TPI.twist_doughnut`,
  `aggregates.revenue` take an optional `ndc_rates`.
- RESULTS for NDC users. `"LR GDP"` is the exact `exp(g_y)(1 + g_n_ss) - 1`;
  `"Curr GDP"` now works.
- NEW. `ndc_growth_avg_years` (default 1); `"wage bill"` and `"avg wage"`
  growth options.

### 0.24.1 (2026-11-04)

- RESULTS for NDC users. Survival timing in the NDC annuity factor corrected;
  conversion coefficients and NDC benefits fall. New `ndc_mortality` (default
  `"cohort"`; `"steady state"` was the old behavior).
- RESULTS when `initial_hhwealth_dist` / `initial_wealth_ratio` are set:
  initial wealth now uses population weights.
- BREAKING signature. `pensions.delta_ret_loop` no longer takes
  `dir_delta_s`.

### 0.24.0 (2026-10-31)

- BREAKING signatures. `fiscal.get_G_ss` and `fiscal.get_TR` take
  `foreign_aid`. The `dg_fixed_values` tuple of `fiscal.D_G_path` includes
  `foreign_aid` after `I_g`. `SS.SS_solver(bmat, nmat, r_p, r, w, p_m, Y, BQ,
  TR, Ig_baseline, FA_baseline, factor, p, client, fsolve_flag=False,
  scattered_p=None)`: `FA_baseline` is a new required positional argument.
  `SS.inner_loop`'s `outer_loop_vars` and `SS.SS_fsolve`'s args include
  `FA_baseline`. `TPI.get_initial_SS_values` returns `baseline_values` with
  `FAbaseline` after `Ig_baseline`. Country warm-start code that calls
  `SS.SS_solver` must pass `FA_baseline` (use `None` in a baseline).
- RESULTS for reforms with `baseline_spending=True` and `alpha_FA > 0`:
  foreign aid is held at its baseline level. `alpha_bs_I` now applies on the
  time path.
- NEW. `alpha_bs_FA`, `fiscal.get_foreign_aid`,
  `utils.get_baseline_foreign_aid`; output adds `foreign_aid`. Baseline
  pickles saved before 0.24.0 are read with a warning.

### 0.23.1 (2026-10-30)

- Python 3.15 supported (`requires-python = ">=3.12, <3.16"`). SciPy
  `>=1.18.1` on 3.15.
- `pygam` is optional (`ogcore[pygam]`) on Python 3.12-3.14. A country repo
  that uses OG-Core's pyGAM smoothing must install the extra or depend on
  `pygam` itself.

### 0.23.0 (2026-10-29)

- NEW. `pension_regimes`: a list of dicts passed to `update_specifications`
  (kept outside ParamTools validation). Each has `year`, optional
  `max_age_at_start`, and new values of `retirement_age`, `alpha_db`,
  `avg_earn_num_years`, `yr_contrib`, `tau_p`, `k_ret`, `indR` (later
  releases add more). This is how to phase in a retirement age change.
- BREAKING for code that reads pension attributes. After
  `compute_default_params`, `p.alpha_db` is `(T+S) x S x J`;
  `p.avg_earn_num_years`, `p.yr_contrib`, `p.tau_p`, `p.k_ret`, `p.indR`
  are `(T+S) x S`. User base values stay in the ParamTools data.
- New helpers `pensions.cohort_array`, `cohort_path`, `pension_periods`,
  `retirement_mask`, `NDC_3dim_loop`.
- Tax function estimation uses a platform-specific dask scheduler and warm
  starts across ages: re-estimated tax functions can differ slightly.

### 0.22.0 (2026-10-27)

- BREAKING. `retirement_age` takes one value. A year-varying list raises an
  error pointing at `pension_regimes`. `p.retire` is a `(T+S) x S` integer
  array (was a length `T+S` vector). `pensions.NDC_amount` takes `t` and
  `method`; DB/NDC loop signatures changed; `pension_periods` returns arrays.
- BREAKING for code that unpacks TPI internals. `TPI.get_initial_SS_values`
  returns `initial_values = (B0, b_sinit, b_splus1init, factor, initial_n)`
  (the redundant `initial_b` is gone). Euler errors from `TPI.inner_loop` are
  `(T+S) x 2S`; `euler_savings` and `euler_labor_leisure` outputs are
  `T x S x J` and cover households alive at t=0.
- RESULTS. Two bug fixes move results: `replacement_rate_adjust` was applied
  twice on the household path (fixed), and households alive at t=0 whose root
  finder failed were carried as if solved (fixed; early-period aggregates move
  about 0.1 percent). Initial TPI guesses use the `"quadratic"` shape. Pinned
  TPI outputs in country tests must be regenerated.
- NEW. `initial_hhwealth_dist` (S x J shares) and `initial_wealth_ratio`
  (wealth/GDP in period 0), default `null`. `TPI._retry_root_if_failed` (LM
  fallback). `utils.get_initial_path` accepts scalars and `1 x M` vectors.

### 0.21.2 (2026-10-14)

- RESULTS (bug fix) for runs that solve several pension systems in one
  process: the sparse Jacobian pattern cache is scoped to one `run_TPI` call.

### 0.21.1 (2026-10-12)

- RESULTS for `Defined Benefits`. `avg_earn_num_years` and `yr_contrib` are
  converted to model periods without the one-period shift (one more year
  averaged and credited). `avg_earn_num_years=1` no longer gives NaN. US-style
  Social Security results unchanged. `pension_periods` raises `ValueError` for
  an averaging window longer than the working life.

### 0.21.0 (2026-10-07)

- BREAKING. `alpha_db` is `number_dims` 2 (`T x J`). A scalar `0.02` must be
  `[[0.02]]`. This applies even when the country does not use the DB system,
  because the JSON is validated. (OG-PHL and OG-IDN JSONs still have
  `"alpha_db": 0.0`.)
- BREAKING signatures. `pensions.DB_amount(w, e, n, t, j, method, p)`;
  `deriv_DB` and `deriv_theta` take `t` and `j`; DB loops take arrays.

### 0.20.4 (2026-10-05)

- BREAKING. `tau_payroll` is `number_dims` 2 (`T x J`). `[0.124]` must be
  `[[0.124]]`. (OG-UK, OG-PHL and OG-IDN still use the flat form.)
- BREAKING signature. `aggregates.get_payroll_tax_revenue(w, n, e,
  pop_weights, iit_payroll_tax_revenue, p, method)` (was `(w, L, ...)`).
- NEW. `by_J` keyword on the demographic plots in `parameter_plots`.
  `Specifications` collapses `T x J` parameters back to one column when `J`
  changes and values are equal across groups.
- RESULTS for plots only: year indexing in `plot_imm_rates`,
  `plot_mort_rates_data`, `plot_population_path` fixed.

### 0.20.3 (2026-10-01)

- Floor change. `numpy>=2.5` (the `<2.4` ceiling is gone). Country repos
  that cap numpy below 2.5 cannot install `ogcore>=0.20.3`.
- CI workflows run only on `PSLmodels/OG-Core` `master`.

### 0.20.2 (2026-09-30)

- NEW. `initial_guess_b_SS`, `initial_guess_n_SS` (and `_no_zeta`
  versions). Aggregate hours in output. Local currency in
  `output_tables.npv_table`. SAU UN code.

### 0.20.1 (2026-09-17)

- NEW. `r_gov_floor` (default 0.0, the old hard floor) lets `r_gov` be
  negative. `output_tables.npv_table`.
- RESULTS for `Defined Benefits`, `Notional Defined Contribution` and
  `Points System`: `replacement_rate_adjust` now applies to them (it was
  ignored).

### 0.20.0 (2026-08-13)

- UN API token handling: `demographics.get_un_data(..., un_token=None)`,
  `UN_API_TOKEN` env var, per-user token file, `og-token` console script. A
  `un_api_token.txt` in the working directory still works, with a notice.
  Non-interactive runs fall back to the Population-Data archive.

### 0.19.2 (2026-08-18)

- RESULTS (bug fix) for any model with nonzero `tau_payroll`: payroll revenue
  was counted twice in `aggregates.revenue` in 0.19.0/0.19.1. A country with
  nonzero `tau_payroll` must not use 0.19.0 or 0.19.1.
- Dev floor `pytest>=9.1`.

### 0.19.1 (2026-08-10)

- NEW. `TPI_stall_window` (default 50) and `TPI_stall_action` (default
  `"warn"`).
- RESULTS for plots. `output_plots.plot_aggregates` and
  `plot_industry_aggregates` default to `stationarized=False`. Pass
  `stationarized=True` to keep old figures.
- Bug fixes: bequests with J-varying demographics (`household.get_bq`), JSON
  parameter names with special characters, same keys in SS and TPI output,
  payroll tax calculation.

### 0.19.0 (2026-07-29)

- NEW. `ndc_growth_rate`, `dir_growth_rate`, `points_growth_rate`
  (default `"LR GDP"`) are parameters, so NDC runs with a real
  `Specifications`.

### 0.18.1 (2026-07-22)

- Fix. `get_pop_objs` works again without `income_percentiles` (one income
  group, J=1). But the returned arrays then have J=1, so a model with J>1
  still needs `income_percentiles=p.lambdas.flatten()`.

### 0.18.0 (2026-07-20)

- BREAKING. Demographics vary by lifetime income group. `number_dims` changed:
  `omega`, `rho`, `imm_rates` 2 to 3 (`T x S x J`); `omega_SS`,
  `omega_S_preTP`, `rho_preTP`, `imm_rates_preTP` 1 to 2 (`S x J`).
  `demographics.get_pop_objs` adds `fert_gradient`, `mort_gradient`,
  `infmort_gradient`, `imm_pctiles`, `income_percentiles`. Returned
  `omega_SS` is `S x J`; code that needs age weights must sum over J (for
  example before `get_e_interp`).
- What country repos did: pass `income_percentiles=p.lambdas.flatten()` to
  every `get_pop_objs` call, regenerate the packaged JSON's demographic keys
  (OG-PHL and OG-IDN wrote `update_baseline_demographics.py` for this), and
  stop loading OG-USA's JSON through `Specifications` (it was on the old
  shape). With demographics common across groups, results are unchanged to
  machine precision.

### 0.17.0 (2026-07-16) and 0.16.4 (2026-07-02)

- NEW (0.16.4, first tagged in v0.17.0). `TPI_outer_method` (`"picard"`
  default, or `"anderson"`), `TPI_anderson_m`, `TPI_anderson_beta`,
  `TPI_trust_radius`. OG-IDN, OG-ZAF and OG-ETH ship `"anderson"` with
  `nu = 0.2`; OG-UK PR #78 halved TPI time with it.
- RESULTS for `Defined Benefits` / `Points System`: they now run against a
  real `Specifications` and on the time path. Fixes `alpha_FA` extension over
  the path and time-varying noncompliance in revenue.

### 0.16.3 (2026-06-25)

- BREAKING. `demographics.get_pop` returns one object (the population), and
  `get_pop` and `get_pop_objs` no longer take `pre_pop_dist`.
- RESULTS. Pre-time-path population handled consistently: transition arrays
  shift by one period, and new parameters `g_n_preTP`, `imm_rates_preTP`,
  `rho_preTP` seed period 0. A JSON built for older OG-Core lacks the seeds
  and silently uses OG-Core's default-country values, and fails the resource
  constraint. Regenerate demographics.
- Floor change. Python `>=3.12` (3.11 dropped).

### 0.16.2 (2026-06-15)

- NEW. `output_tables.model_fit_table`.
- BREAKING if inconsistent. `beta_annual` and `chi_b` must have 1 value, J
  values, or a uniform vector; a non-uniform vector of another length raises
  `ValueError`.
- Fixes: UN data with pandas 3, `J=1` reshaping.

### 0.16.1 (2026-06-04)

- NEW. `use_sparse_FOC_jac` (default `true`), about 2x faster TPI. Results
  match to the resource-constraint tolerance.

### 0.16.0 (2026-06-02)

- NEW. `alpha_FA` (foreign aid, share of GDP).
- `fiscal.D_G_path(r, dg_fixed_values, p)`: first argument renamed from
  `r_gov` (positional callers unaffected).

### 0.15.x (2025-12-03 to 2026-05-15)

- 0.15.0 NEW `baseline_theta`. 0.15.1 NEW `c_min` (by good), and BREAKING
  signatures for code that calls household internals: `SS.solve_for_j`,
  `TPI.firstdoughnutring`, `TPI.twist_doughnut`, `household.FOC_savings`,
  `FOC_labor`, `get_cons` take `p_i` (and `get_cons` takes `tau_c` and
  `method`). OG-USA's lifecycle calibration calls `SS.solve_for_j`. 0.15.2 NEW
  `r_gov_DY`, `r_gov_DY2`. 0.15.3 NEW `income_tax_filer`, `wealth_tax_filer`
  (`T x J`; default 1 means everyone files; OG-USA #162 fixed a JSON that set
  0). 0.15.4 `J=1` supported. 0.15.5 more parameter metadata.
- 0.15.6 packaging moved to `uv` (`pyproject.toml`, `uv.lock`); adds
  `infra_investment_leakage_rate` (default 0.0; in the parameter diff, not in
  the CHANGELOG). Python `>=3.11, <3.14`, `numpy>=1.26,<2.4` at this point.
- 0.15.9 `ogcore` logger (`ogcore.config.set_logging_level`).
- 0.15.12 caches `e_long`; tax parameter slices built as arrays (faster, same
  results). `tau_c` may be negative.
- 0.15.13 `mindist_TPI` maximum raised to 0.01.

### 0.14.x (2025-03-16 to 2025-11-24)

- BREAKING 0.14.0. SS and TPI output dictionaries renamed to one set of names
  (see `ogcore/model_variables.json`). Examples, old to new:
  SS `Kss`/`Yss`/`Lss`/`Css`/`rss`/`wss` to `K`/`Y`/`L`/`C`/`r`/`w`;
  `bssmat_splus1` to `b_sp1`; `bssmat_s` to `b_s`; `nssmat` to `n`;
  `cssmat` to `c`; `factor_ss` to `factor`; `r_gov_ss` to `r_gov`;
  `etr_ss` to `etr`; TPI `c_path` to `c`; `n_mat` to `n`; `bmat_splus1` to
  `b_sp1`; `eul_savings` to `euler_savings`; `tax_path` to `hh_taxes`;
  `y_before_tax_mat` to `before_tax_income`. Old pickles do not load with new
  output code.
- BREAKING 0.14.2. `utils.pct_change_unstationarized` replaced by
  `utils.unstationarize_vars`; `output_tables.tp_output_dump_table` renamed
  `time_series_table`; `utils.param_dump_json` renamed `params_to_json`.
- 0.14.3 `HSV` and `GS` tax function estimation changed (re-estimated
  parameters differ). 0.14.4 RESULTS: sign of remittances in the resource
  constraint fixed. 0.14.6 removes `initial_guess_w_SS` (BREAKING if a JSON
  sets it); Python 3.13. 0.14.7 `replacement_rate_adjust` becomes 2-D
  (`T x J`; parameter diff, not in the CHANGELOG). 0.14.9 RESULTS:
  `replacement_rate_adjust` fixed in the SS. 0.14.11 Ethiopia UN codes.
  0.14.12 data used for the pre-time-path population. 0.14.13 RESULTS:
  consumption tax revenue with several goods. 0.14.14 NEW
  `SS.SS_initial_guesses`; reforms start from the baseline SS.

### 0.13.x (2024-09-26 to 2024-12-08)

- 0.13.0 NEW remittances: `alpha_RM_1`, `g_RM`, `alpha_RM_T`, `eta_RM`;
  `aggregates.get_RM`, `household.get_rm`. BREAKING signatures:
  `household.FOC_*`, `get_cons`, `TPI.firstdoughnutring`, `twist_doughnut`
  take `rm`. `RC_SS` 1e-9 to 1e-8, `RC_TPI` 1e-5 to 1e-4.
- 0.13.1 NEW `alpha_bs_G`, `alpha_bs_T`, `alpha_bs_I`; BREAKING signature:
  `SS.SS_solver` takes `Ig_baseline` after `TR`. 0.13.2 KOR, THA, BRA UN
  codes.

### 0.12.0 (2024-08-20)

- Python 3.12 supported (`python_requires=">=3.7.7, <3.13"`).

### 0.11.x (2024-02-06 to 2024-08-18)

- 0.11.0 BREAKING. `chi_n` may vary over time; `e` is time varying
  (`T x S x J`); `household.FOC_*` drop the `e` argument;
  `household.get_y` takes `method`; `aggregates.revenue` takes `e`;
  `demographics` module moves into OG-Core (`get_pop_objs`, `get_fert`,
  `get_mort`, `get_imm_rates`, `get_pop`). Country repos stopped shipping
  their own `demographics.py`.
- 0.11.2 demographics returns series over `T+S`; `get_pop` and
  `get_pop_objs` gain `infer_pop` and related arguments. 0.11.3/0.11.8 UN
  data by CSV, token, or Population-Data repo; `download_path` argument
  (by 0.11.4).
- 0.11.4 `parameter_plots.plot_chi_n(p_list, labels=..., ...)` takes a list
  of parameter objects; `plot_ability_profiles(p, p2=None, ...)`;
  `output_tables.macro_table` and the output plots gain `stationarized`;
  `utils.shift_bio_clock`.
- 0.11.7 NEW `HSV` tax function. BREAKING signatures:
  `txfunc.tax_func_estimate` drops the `baseline`, `reform`, `data`
  arguments; `txfunc_est` adds `params_init`, `global_opt`.
- 0.11.11 NEW `RC_SS`, `RC_TPI`.
- 0.11.13 BREAKING. Pension systems: `pension_system`, `alpha_db`,
  `avg_earn_num_years`, `yr_contrib`, `tau_p`, `k_ret`, `indR`, `vpoint`
  added; `AIME_num_years` renamed `avg_earn_num_years` (OG-USA #120, OG-ZAF
  #60).
- 0.11.17 `alpha_I` extrapolated.

### 0.10.x (2022-09-27 to 2023-10-25)

- 0.10.0 NEW `labor_income_tax_noncompliance_rate`,
  `capital_income_tax_noncompliance_rate`, `io_matrix`, `I`; monotonic tax
  functions (`mono`).
- 0.10.1 BREAKING environment: `mkl` dependency removed; Python `<3.11`.
  Tax function parameters are lists (0.10.7: `etr_params`, `mtrx_params`,
  `mtry_params` are lists so `mono`/`mono2D` can hold functions). OG-USA #69
  updated `calibrate.py` for this.
- 0.10.4 `r_gov_shift` and `r_gov_scale` become 1-D (time varying).
- 0.10.9 time path output length standardized; Python 3.11.
- 0.10.10 BREAKING. `surv_rate` removed; `rho` becomes 2-D (`T x S`)
  (OG-ZAF #48).

### Earlier major breaks

- 0.9.0 (2022-06-30) BREAKING. Multiple industries: `M`, `alpha_c` added; `Z`,
  `cit_rate`, `delta_tau_annual`, `tau_c` become 2-D; `epsilon`, `gamma`,
  `gamma_g` become 1-D (by industry). OG-UK #49 and OG-USA #66 updated JSON
  dimensions. 0.9.1 NEW `inv_tax_credit`, `reform_use_baseline_solution`.
- 0.8.0 (2022-02-18) NEW public capital and a financial intermediary:
  `alpha_I`, `gamma_g`, `initial_Kg_ratio`, `delta_g_annual`,
  `FOC_root_method`, `SS_root_method`.
- 0.7.0 (2021-08-30) first OG-Core release, split from OG-USA.

---

## Functions country repos import: current signatures (0.25.4)

Checked against the code at `v0.25.4`.

- `ogcore.parameters.Specifications(output_base=..., baseline_dir=...,
  baseline=False, num_workers=1)`; `.update_specifications(revision,
  raise_errors=True)` (revision is a dict, a JSON string, or a path; renames
  deprecated names; pops `pension_regimes`).
- `ogcore.execute.runner(p, time_path=True, client=None)`. Unchanged since
  0.10.0.
- `ogcore.SS.run_SS(p, client=None)`; `SS.SS_solver(bmat, nmat, r_p, r, w,
  p_m, Y, BQ, TR, Ig_baseline, FA_baseline, factor, p, client,
  fsolve_flag=False, scattered_p=None)`; `SS.solve_for_j(guesses, r_p, w,
  p_tilde, p_i, bq_j, rm_j, tr_j, ubi_j, factor, j, p_future)`;
  `SS.SS_initial_guesses(p, b_val=None, n_val=None, r_tr_scalars=None)`;
  `SS.scatter_params(p, client)`.
- `ogcore.TPI.run_TPI(p, client=None)`; `TPI.inner_loop(guesses,
  outer_loop_vars, initial_values, ubi, j, ind, p, ss_guesses=None)`.
- `ogcore.demographics.get_pop_objs(E=20, S=80, T=320, min_age=0,
  max_age=99, fert_rates=None, mort_rates=None, infmort_rates=None,
  imm_rates=None, infer_pop=False, pop_dist=None, fert_gradient=None,
  mort_gradient=None, infmort_gradient=None, imm_pctiles=None,
  income_percentiles=None, country_id=..., initial_data_year=...,
  final_data_year=..., GraphDiag=True, download_path=None)`. Returns a dict
  with `omega`, `g_n_ss`, `omega_SS`, `rho`, `g_n`, `imm_rates`,
  `omega_S_preTP`, `imm_rates_preTP`, `rho_preTP`, `g_n_preTP`. The period
  from which the population is held fixed is `int(1.5 * S)` and is not an
  argument (OG-ETH relies on unreleased PSLmodels/OG-Core#1293 for a
  `fixper` argument).
- `demographics.get_fert`, `get_mort` `(totpers=100, min_age=0, max_age=99,
  country_id, start_year, end_year, graph=False, plot_path=None,
  download_path=None)`; `get_imm_rates(totpers, min_age, max_age,
  fert_rates=None, mort_rates=None, infmort_rates=None, pop_dist=None, ...,
  download_path=None)`; `get_un_data(variable_code, country_id, start_year,
  end_year, un_token=None)`.
- `ogcore.txfunc.tax_func_estimate(micro_data, BW, S, starting_age,
  ending_age, start_year=..., analytical_mtrs=..., tax_func_type=...,
  age_specific=..., desc_data=..., graph_data=..., graph_est=...,
  client=None, num_workers=1, tax_func_path=None)`; `txfunc_est(df, s, t,
  rate_type, tax_func_type, numparams, output_dir, graph, params_init=None,
  global_opt=False)`; `get_tax_rates(params, X, Y, wgts, tax_func_type,
  rate_type, analytical_mtrs=False, mtr_capital=False,
  for_estimation=True)`.
- `ogcore.firm.get_w_from_r(r, p, method, m=-1)`, `get_r(Y, K, p_m, p,
  method, m=-1)`, `get_pm(w, Y_vec, L_vec, p, method)`, `get_Y(K, K_g, L, p,
  method, m=-1)`. Unchanged since 0.10.0.
- `ogcore.household.marg_ut_labor(n, chi_n, p)`, `get_bq(BQ, j, p,
  method)`, `get_tr(TR, j, p, method)`, `get_rm(RM, j, p, method)`,
  `get_y(r_p, w, b_s, n, p, method)`.
- `ogcore.aggregates.get_ptilde(p_i, tau_c, alpha_c, method="SS")`,
  `get_RM(Y, p, method)`.
- `ogcore.tax.payroll_tax_rate(p, t, j, method, length=None, hh_ndim=1)`
  (0.25.3).
- `ogcore.output_tables`: `macro_table`, `macro_table_SS`, `npv_table`,
  `ineq_table`, `gini_table`, `wealth_moments_table`, `time_series_table`,
  `dynamic_revenue_decomposition`, `model_fit_table`. No
  `tp_output_dump_table`.
- `ogcore.output_plots`: `plot_aggregates` (default `stationarized=False`
  since 0.19.1), `plot_industry_aggregates`, `plot_gdp_ratio`,
  `ability_bar`, `ability_bar_ss`, `tpi_profiles`, `ss_profiles`,
  `plot_all(base_output_path, reform_output_path, save_path)`,
  `inequality_plot`.
- `ogcore.utils`: `safe_read_pickle`, `mkdirs`, `params_to_json(p,
  path=None)`, `unstationarize_vars`, `Inequality` (class),
  `fetch_files_from_web`, `not_connected`, `get_initial_path`,
  `extrapolate_array`, `shift_bio_clock`, `get_baseline_foreign_aid`. No
  `param_dump_json`, `pct_change_unstationarized` or `read_file`.
- `ogcore.parameter_plots`: `plot_population(p, years_to_plot=..., ...,
  by_J=False)`, `plot_chi_n(p_list, labels=..., ...)`,
  `plot_ability_profiles(p, p2=None, t=None, ...)`,
  `plot_income_data(ages, abil_midp, abil_pcts, emat, t=None, path=None,
  ...)`.

## Parameter shape history (from `default_parameters.json`)

Changes in `number_dims` and keys, from a diff of every tag. "Added" items
are all NEW with defaults that keep earlier results.

| First tag | Change |
|---|---|
| 0.8.0 | added `FOC_root_method`, `SS_root_method`, `alpha_I`, `delta_g_annual`, `gamma_g`, `initial_Kg_ratio`, `initial_guess_w_SS` |
| 0.9.0 | added `M`, `alpha_c`; `Z`, `cit_rate`, `delta_tau_annual`, `tau_c` 1 to 2 dims; `epsilon`, `gamma`, `gamma_g` 0 to 1 |
| v0.9.1 | added `inv_tax_credit`, `reform_use_baseline_solution` |
| v0.10.0 | added `I`, `io_matrix`, `labor_income_tax_noncompliance_rate`, `capital_income_tax_noncompliance_rate` |
| v0.10.4 | `r_gov_scale`, `r_gov_shift` 0 to 1 |
| v0.10.10 | removed `surv_rate`; `rho` 1 to 2 |
| v0.11.11 | added `RC_SS`, `RC_TPI` |
| v0.11.13 | added `alpha_db`, `avg_earn_num_years`, `indR`, `k_ret`, `pension_system`, `tau_p`, `vpoint`, `yr_contrib`; removed `AIME_num_years` |
| v0.13.0 | added `alpha_RM_1`, `alpha_RM_T`, `eta_RM`, `g_RM` |
| v0.13.1 | added `alpha_bs_G`, `alpha_bs_I`, `alpha_bs_T` |
| v0.14.6 | removed `initial_guess_w_SS` |
| v0.14.7 | `replacement_rate_adjust` 1 to 2 |
| v0.15.0 to v0.15.3 | added `baseline_theta`, `c_min`, `r_gov_DY`, `r_gov_DY2`, `income_tax_filer`, `wealth_tax_filer` |
| v0.15.6 | added `infra_investment_leakage_rate` |
| v0.16.0, v0.16.1 | added `alpha_FA`, `use_sparse_FOC_jac` |
| v0.16.3 | added `g_n_preTP`, `imm_rates_preTP`, `rho_preTP` |
| v0.17.0 | added `TPI_outer_method`, `TPI_anderson_m`, `TPI_anderson_beta`, `TPI_trust_radius` |
| v0.18.0 | `omega`, `rho`, `imm_rates` 2 to 3; `omega_SS`, `omega_S_preTP`, `rho_preTP`, `imm_rates_preTP` 1 to 2 |
| v0.19.0, v0.19.1 | added `ndc_growth_rate`, `dir_growth_rate`, `points_growth_rate`, `TPI_stall_window`, `TPI_stall_action` |
| v0.20.1, v0.20.2 | added `r_gov_floor`, `initial_guess_b_SS`, `initial_guess_n_SS`, `initial_guess_b_SS_no_zeta`, `initial_guess_n_SS_no_zeta` |
| v0.20.4 | `tau_payroll` 1 to 2 |
| v0.21.0 | `alpha_db` 0 to 2 |
| v0.22.0 | added `initial_hhwealth_dist`, `initial_wealth_ratio` |
| v0.24.0 to v0.24.2 | added `alpha_bs_FA`, `ndc_mortality`, `ndc_growth_avg_years` |
| v0.24.4 | added `avg_labor_inc_t1_model_units`, `factor1_db_ndc_hybrid`, `factor2_db_ndc_hybrid` |
| v0.24.6 | added `db_earn_cap_factor`, `dc_earn_cap_factor`, `pension_earn_cap`, `ndc_growth_rate_exog_annual`, `dir_growth_rate_exog_annual`; removed (renamed) `factor1_db_ndc_hybrid`, `factor2_db_ndc_hybrid` |
| v0.25.0 | added `fdc_tau`, `fdc_earn_floor_factor`, `r_fdc_wedge`, `fdc_fund_reserve_max_GDPratio` |
| v0.25.2, v0.25.3 | added `pension_FOC_linkage`, `fdc_from_payroll` |

Not in a release at 0.25.4 (open PRs that OG-ETH pins by commit):
`alpha_D_ext`, `r_D_ext_annual` (PSLmodels/OG-Core#1279), `eta` and `eta_RM`
as `T x S x J` (`number_dims` 3, #1297), `phi_FT` (#1298), a `fixper`
argument (#1293), multi-industry `import_shares`, `export_shares`,
`fixed_exports` and related firm/government changes (#1299, #1305-#1310,
tracked in #1308).

---

## Find what changed yourself

Run these in an OG-Core clone with tags fetched (`git fetch --tags`).

1. Read the CHANGELOG between two versions:

   ```bash
   awk '/^## \[0.25.4\]/,/^## \[0.21.0\]/' CHANGELOG.md
   grep -nE 'Breaking|BREAKING|renam|remov|number_dims|must now|signature' CHANGELOG.md
   ```

2. Diff the parameter file between tags. Keys and `number_dims`:

   ```bash
   git diff v0.21.0 v0.25.4 -- ogcore/default_parameters.json | grep -E '^[-+]    "[A-Za-z_]+": \{|number_dims'
   ```

   Or check a country JSON directly against any tag with the script in this
   skill:

   ```bash
   git show v0.25.4:ogcore/default_parameters.json > /tmp/og_0254.json
   python .claude/skills/og-country-ogcore-update/scripts/compare_params.py \
       path/to/ogxxx_default_parameters.json --ogcore-json /tmp/og_0254.json
   ```

   Exit status 1 means unknown keys or values OG-Core would reject.

3. Diff the signature of one function:

   ```bash
   git diff v0.21.0 v0.25.4 -- ogcore/SS.py | grep -A20 '^[-+]def SS_solver'
   git log --oneline -L '/^def get_pop_objs/,+25:ogcore/demographics.py' v0.17.0..v0.25.4
   ```

4. Find removed or renamed public functions. List `def` names at two tags and
   compare:

   ```bash
   for t in v0.13.0 v0.25.4; do git show $t:ogcore/utils.py | grep -oE '^def [a-z_A-Z0-9]+' | sort > /tmp/$t.txt; done
   comm -23 /tmp/v0.13.0.txt /tmp/v0.25.4.txt
   ```

   Then grep the country repo for each name:
   `grep -rnE '\b(ot|op|utils|demog|SS|TPI)\.[a-z_]+\(' ogxxx examples tests`.

5. Find output key renames (SS and TPI output dictionaries):
   `ogcore/model_variables.json` lists the current names.

6. Check floors: `git show v0.25.4:pyproject.toml | grep -E 'requires-python|numpy|scipy|paramtools'`.

7. Read the release notes on PyPI or GitHub releases; Dependabot PRs in the
   country repos copy them into the PR body.
