# OG-Core history: calibration and modeling lessons

This file distills the issue and pull-request history of PSLmodels/OG-Core (formerly OG-USA) for anyone calibrating or changing an OG-Core country model.
Sources: 1,229 of the 1,319 issues and PRs (Feb. 2015 to Dec. 2026; about 90 numbers between #765 and #1312 were not retrieved, so the CHANGELOG and `git log` stand in for them), `CHANGELOG.md` through 0.25.4 (2026-12-15), and the repo's parameters and docs.
Comment threads were not available, only opening posts, so the reasoning comes from issue and PR descriptions and CHANGELOG entries.
Each entry records what was true when it was written. Behavior, names, and shapes change often: check the installed `ogcore` (`ogcore.__version__`, `default_parameters.json`, `CHANGELOG.md`) before acting on an entry.
Links: `#NNN` points to the OG-Core issue or PR; "0.x.y" is a CHANGELOG version.

## Contents

1. [Rules that matter most](#1-rules-that-matter-most)
2. [Parameters: units, shapes, broadcasting, renames](#2-parameters-units-shapes-broadcasting-renames)
3. [Demographics and population](#3-demographics-and-population)
4. [Earnings ability, lifetime income groups, lambdas, J](#4-earnings-ability-lifetime-income-groups-lambdas-j)
5. [Preferences](#5-preferences)
6. [Tax functions and tax parameters](#6-tax-functions-and-tax-parameters)
7. [Fiscal closure, budget, and the government interest rate](#7-fiscal-closure-budget-and-the-government-interest-rate)
8. [Initial conditions of the transition path](#8-initial-conditions-of-the-transition-path)
9. [Open economy and foreign flows](#9-open-economy-and-foreign-flows)
10. [Firms, industries, public capital](#10-firms-industries-public-capital)
11. [Pensions](#11-pensions)
12. [Solver: steady state and transition path](#12-solver-steady-state-and-transition-path)
13. [Output, units, factor, tables and plots](#13-output-units-factor-tables-and-plots)
14. [Development and testing practice](#14-development-and-testing-practice)
15. [Designs tried and rejected (do not re-propose without new evidence)](#15-designs-tried-and-rejected)
16. [Open issues a calibrator should know about](#16-open-issues-a-calibrator-should-know-about)

---

## 1. Rules that matter most

- **A parameter that silently does nothing is the most common trap.** Several parameters were accepted and stored but ignored under some settings: `replacement_rate_adjust` under every pension system but US-style ([#1200](https://github.com/PSLmodels/OG-Core/issues/1200), fixed 0.20.1), time-varying noncompliance and filer rates in revenue ([#1168](https://github.com/PSLmodels/OG-Core/issues/1168), fixed 0.17.0), `alpha_bs_I` on the time path (fixed 0.24.0), `alpha_FA` beyond one year ([#1166](https://github.com/PSLmodels/OG-Core/pull/1166), fixed 0.17.0). After setting any parameter, confirm it moves the solution in the direction expected.
- **Reform-minus-baseline differences hide calibration errors that baseline levels show.** The initial-wealth windfall in OG-PHL ([#1188](https://github.com/PSLmodels/OG-Core/issues/1188)) and the frozen population in fast-aging countries ([#1290](https://github.com/PSLmodels/OG-Core/issues/1290)) mostly cancel in differences. If the baseline path is reported or compared to a fiscal program, check levels too.
- **Check the steady state before the transition path.** Most transition failures trace back to an inconsistent fiscal block or a steady state that barely solved. A diverging TPI is usually a calibration problem, not a solver one ([#1177](https://github.com/PSLmodels/OG-Core/issues/1177), [#1178](https://github.com/PSLmodels/OG-Core/pull/1178)).
- **Every solved run needs its checks on.** Keep `ENFORCE_SOLUTION_CHECKS` on. Do not loosen `RC_TPI` globally to get past a terminal-period spike ([#1210](https://github.com/PSLmodels/OG-Core/issues/1210), [#1216](https://github.com/PSLmodels/OG-Core/issues/1216)). Do not accept NaN as convergence ([#1305](https://github.com/PSLmodels/OG-Core/pull/1305), open).
- **Use the newest ogcore and read the CHANGELOG between your pinned version and it.** Breaking shape changes came often in 2026: `tau_payroll` (0.20.4, 0.25.3), `alpha_db` (0.21.0), `retirement_age`/`retire` (0.22.0), pension cutoff renames (0.24.6).

**Version milestones when upgrading a country repo.** Use the newest release. If a country is pinned older, these are the changes most likely to break it or change its results.

| Version | Date | Change a calibrator must know |
|---|---|---|
| 0.7.0 | 2021-08 | OG-Core split from OG-USA; country logic lives in country repos |
| 0.9.0 | 2022-06 | multiple industries (M) |
| 0.10.0 | 2022-09 | `io_matrix`, noncompliance rates, `mono` tax functions |
| 0.10.7-0.10.8 | 2023 | tax parameters become nested lists `[t][s]` |
| 0.11.0 | 2024-02 | `demographics` module in OG-Core; `e` T x S x J; `chi_n` time-varying |
| 0.13.0 | 2024-09 | remittances; `RC_SS` 1e-8, `RC_TPI` 1e-4 |
| 0.14.0-0.14.2 | 2025-03 | output keys renamed; `unstationarize_vars`, `time_series_table`, `params_to_json` |
| 0.14.4 | 2025-06 | remittance sign fixed in the resource constraint |
| 0.15.4 | 2026-01 | J=1 allowed (shape bugs until 0.16.2) |
| 0.15.6 | 2026-04 | `uv`, `ruff` (line length 79), `pyproject.toml` |
| 0.16.1 | 2026-06 | sparse household Jacobian on by default |
| 0.16.4 | 2026-07 | Anderson TPI option |
| 0.17.0 | 2026-07 | DB and Points pensions first run on real parameters |
| 0.18.0 | 2026-07 | demographics by J; `lambdas` become birth shares |
| 0.19.1-0.19.2 | 2026-08 | stall diagnosis; bequest fix; payroll double count (0.19.1) fixed in 0.19.2 |
| 0.20.0-0.20.1 | 2026-08/09 | `og-token`; `r_gov_floor`; `replacement_rate_adjust` for all systems |
| 0.20.4 | 2026-10 | `tau_payroll` T x J (nested input) |
| 0.21.0 | 2026-10 | `alpha_db` T x J (nested input) |
| 0.22.0 | 2026-10 | `retirement_age` scalar, `retire` (T+S) x S; initial wealth parameters; household failures checked and retried; new TPI guesses |
| 0.23.0 | 2026-10 | `pension_regimes` |
| 0.24.0 | 2026-10 | foreign aid held at baseline level under `baseline_spending` |
| 0.24.1-0.25.1 | 2026-11 | NDC fixes that change benefits; hybrid systems; cutoff renames (0.24.6) |
| 0.25.0-0.25.3 | 2026-11/12 | FDC pillar; `pension_FOC_linkage` default false changes FDC results; `tau_payroll` (T+S) x S x J |
| 0.25.4 | 2026-12-15 | fresh-start retry for failed TPI household solves |

## 2. Parameters: units, shapes, broadcasting, renames

**Annual versus model-period values.**
- Enter `*_annual` parameters as annual rates. `Specifications` converts `beta_annual`, `delta_annual`, `delta_g_annual`, `g_y_annual`, `delta_tau_annual`, and `world_int_rate_annual` to model-period rates using S (one model period is 80/S years). Parameters without the suffix are used as entered. The suffix convention dates from [#191](https://github.com/PSLmodels/OG-Core/pull/191) (`g_y` to `g_y_annual`) and [#450](https://github.com/PSLmodels/OG-Core/issues/450)/[#454](https://github.com/PSLmodels/OG-Core/pull/454) (annual-to-period conversion function). With S < 80, check which parameters are converted before entering a period rate.
- `ndc_growth_rate_exog_annual` and `dir_growth_rate_exog_annual` are annual and converted to `ndc_growth_rate_exog` and `dir_growth_rate_exog` (0.24.6).
- `avg_earn_num_years` and `yr_contrib` are in years. Until 0.21.1 their conversion to model periods dropped one period, so DB benefits averaged one fewer year than stated and `avg_earn_num_years=1` gave NaN (0.21.1).

**Time-path parameters and broadcasting.**
- A list entered for a time-path parameter (`alpha_G`, `alpha_T`, `alpha_I`, `alpha_FA`, `zeta_D`, `zeta_K`, `r_gov_scale`, `r_gov_shift`, `world_int_rate_annual`, `tau_bq`, wealth-tax parameters, `g_RM`) is a path by year from `start_year`. The last value is carried forward to length T+S. A new time-varying parameter must be added to the extrapolation list in `parameters.py`, or a multi-year path stays short and breaks TPI ([#1166](https://github.com/PSLmodels/OG-Core/pull/1166), 0.17.0).
- Industry parameters (`Z`, `cit_rate`, `delta_tau_annual`, `inv_tax_credit`) are (T+S) x M. Enter them nested: `cit_rate: [[0.21]]`, not `[0.21]`.
- `tau_c` is (T+S) x I (by consumption good). Its minimum was lowered to allow subsidies (0.15.12, [#1129](https://github.com/PSLmodels/OG-Core/pull/1129)).
- J-varying parameters (`labor_income_tax_noncompliance_rate`, `capital_income_tax_noncompliance_rate`, `replacement_rate_adjust`, `income_tax_filer`, `wealth_tax_filer`) are (T+S) x J. Since 0.20.4 a single-column value collapses and re-expands when J changes, so you need not re-enter it. The T x S x J demographic and ability arrays still must be re-entered when J changes.
- `tau_payroll` became T x J in 0.20.4 (enter `[[0.124]]`, not `[0.124]`), and is expanded internally to (T+S) x S x J in 0.25.3 so a rate can apply by birth cohort. Code that indexes `p.tau_payroll` directly must be updated; use `tax.payroll_tax_rate`.
- `alpha_db` became T x J in 0.21.0 (enter `[[0.02]]`), then (T+S) x S x J internally once `pension_regimes` can set it (0.23.0).
- `retirement_age` is a single value since 0.22.0, and `p.retire` is a (T+S) x S integer array. A year-varying `retirement_age` list raises an error; use `pension_regimes` for phased changes ([#1235](https://github.com/PSLmodels/OG-Core/issues/1235), [#1262](https://github.com/PSLmodels/OG-Core/pull/1262)).
- `e` is T x S x J since 0.11.0 ([#895](https://github.com/PSLmodels/OG-Core/pull/895)). `rho`, `omega`, `imm_rates` are T x S x J since 0.18.0 ([#1165](https://github.com/PSLmodels/OG-Core/pull/1165)). `chi_n` can vary over the time path since 0.11.0.
- `beta_annual` and `chi_b` carry one value per income group. Since 0.16.2 a wrong-length non-uniform list raises; before that, too many values ran silently on the first J entries ([#1149](https://github.com/PSLmodels/OG-Core/pull/1149)).
- Tax function parameters (`etr_params`, `mtrx_params`, `mtry_params`) are nested lists indexed `[t][s]`, not NumPy arrays, since 0.10.7/0.10.8 ([#819](https://github.com/PSLmodels/OG-Core/pull/819), [#861](https://github.com/PSLmodels/OG-Core/pull/861)); mono and mono2D store callables. Input tax parameters are extrapolated to model dimensions ([#878](https://github.com/PSLmodels/OG-Core/pull/878), 0.10.9). Indexing went from `[S x BW x params]` to `[BW x S x params]` with [#819](https://github.com/PSLmodels/OG-Core/pull/819).

**Defaults are a US calibration.** OG-Core's defaults come from OG-USA. A new country must replace at least: demographics (`rho`, `omega`, `imm_rates`, `g_n`, and the pre-period objects, via `get_pop_objs`), `e`, `lambdas`, `chi_n`, `chi_b`, `beta_annual`, `g_y_annual`, `start_year`, `alpha_G`, `alpha_T`, `alpha_I`, `debt_ratio_ss` (default 2.0), `initial_debt_ratio` (0.78), `initial_foreign_debt_ratio` (0.4), `zeta_D`, `zeta_K`, `world_int_rate_annual`, `r_gov_scale`, `r_gov_shift`, `gamma`, `delta_annual`, `cit_rate`, `delta_tau_annual`, `adjustment_factor_for_cit_receipts`, `c_corp_share_of_assets`, `tau_c`, the tax function parameters and `tax_func_type`, `mean_income_data`, `frac_tax_payroll` or `tau_payroll`, `eta`, the pension system and its parameters (the `AIME_*` and `PIA_*` values are US dollars a month), and `retirement_age`. A parameter left at the US value is a silent calibration choice; list it in the country's calibration notes.

**The steady state uses the final value of every time-path parameter.** A reform that changes a parameter only for some years leaves the steady state unchanged; one that changes the last value moves it. This is why `replacement_rate_adjust` carries a permanent cut into the steady state (0.22.0), and why `pension_regimes` must leave one value per parameter in the final period (0.23.0).

**Quick reference: what you enter and what `Specifications` holds (0.25.4).**
Check `default_parameters.json` and `parameters.py` in the installed version; shapes below are after `compute_default_params`.

| Parameter | Enter as | Held as | Units and notes |
|---|---|---|---|
| `beta_annual`, `chi_b` | 1 or J values | J vector (`beta` per period) | annual discount factor; length checked since 0.16.2 |
| `frisch`, `sigma` | scalar | scalar | 0.2 to 0.62; 1.0 to 2.0 |
| `chi_n` | S vector (or T x S) | (T+S) x S | weight on labor disutility by age |
| `e` | S x J or T x S x J | T x S x J | ability by age and group |
| `lambdas` | J vector | J x 1 | birth shares once demographics vary by J |
| `rho`, `imm_rates`, `omega` | from `get_pop_objs` | (T+S) x S x J; `omega_SS` S x J | mortality, immigration, population shares |
| `g_y_annual` | scalar | `g_y` per period | labor-augmenting growth |
| `alpha_G`, `alpha_T`, `alpha_I`, `alpha_FA` | list by year | T+S | shares of GDP; last value carried forward |
| `debt_ratio_ss`, `initial_debt_ratio` | scalar | scalar | ratios to GDP |
| `tG1`, `tG2` | scalar | scalar | model periods, not years |
| `zeta_D`, `zeta_K` | list by year | T+S | foreign shares |
| `world_int_rate_annual` | list by year | T+S, converted | world rate |
| `r_gov_scale`, `r_gov_shift` | list by year | T+S | used as entered |
| `cit_rate`, `delta_tau_annual`, `inv_tax_credit`, `Z` | `[[...]]` by year and industry | (T+S) x M | |
| `gamma`, `gamma_g`, `epsilon` | M vector | M vector | capital share, public capital share, CES elasticity |
| `io_matrix` | I x M | I x M | rows sum to one |
| `tau_c` | `[[...]]` by year and good | (T+S) x I | can be negative |
| `tau_payroll` | `[[...]]` by year and J | (T+S) x S x J (0.25.3) | use `tax.payroll_tax_rate` |
| noncompliance, filer rates, `replacement_rate_adjust` | `[[...]]` by year and J | (T+S) x J | |
| `alpha_db` | `[[...]]` by year and J | (T+S) x S x J | default 0.0 |
| `retirement_age` | scalar | `retire` (T+S) x S | changes through `pension_regimes` |
| `etr_params`, `mtrx_params`, `mtry_params` | nested lists | lists `[t][s][params]`, T+S by S | from `txfunc`; 12 parameters per DEP function |
| `mean_income_data` | scalar | scalar | currency units of the tax data |

**Renames and removals to know when reading old country code.**
- `r_hh` became `r_p`, the portfolio return of the financial intermediary ([#750](https://github.com/PSLmodels/OG-Core/pull/750), 2021).
- `small_open` was removed; a small open economy is `zeta_K = 1` ([#556](https://github.com/PSLmodels/OG-Core/pull/556), 2020).
- `get_K` became `get_B` for household wealth ([#469](https://github.com/PSLmodels/OG-Core/issues/469), [#471](https://github.com/PSLmodels/OG-Core/pull/471)).
- `surv_rate` was removed; use `1 - rho` ([#886](https://github.com/PSLmodels/OG-Core/pull/886), 0.10.10).
- `initial_guess_w_SS` was removed; the SS wage guess comes from the `r` guess through `firm.get_w_from_r` ([#1039](https://github.com/PSLmodels/OG-Core/issues/1039), 0.14.6).
- `factor1_db_ndc_hybrid`/`factor2_db_ndc_hybrid` became `db_earn_cap_factor`/`dc_earn_cap_factor` (0.24.6). Old names still map, with a `DeprecationWarning`.
- `utils.pct_change_unstationarized` became `utils.unstationarize_vars`; `output_tables.tp_output_dump_table` became `time_series_table`; `utils.param_dump_json` became `utils.params_to_json` (0.14.2).
- SS and TPI output dictionaries were renamed for consistency in 0.14.0 ([#1005](https://github.com/PSLmodels/OG-Core/pull/1005)) and given the same keys in 0.19.1 ([#1152](https://github.com/PSLmodels/OG-Core/issues/1152), [#1185](https://github.com/PSLmodels/OG-Core/pull/1185)). Metadata for output variables lives in `model_variables.json`.
- `demographics.get_pop` returns one object and lost the `pre_pop_dist` keyword (0.16.3, [#1073](https://github.com/PSLmodels/OG-Core/pull/1073)).
- The `age_specific` description in `default_parameters.json` is wrong (it repeats the `analytical_mtrs` text). It means: estimate tax functions by age. A fix is open ([#1291](https://github.com/PSLmodels/OG-Core/pull/1291)).

**Parameter file practice.**
- Ranges in `default_parameters.json` encode what has been found to solve, not economic truth. `frisch` is limited to 0.2 to 0.62 and `sigma` to 1.0 to 2.0 because the model did not solve outside them with default guesses ([#185](https://github.com/PSLmodels/OG-Core/issues/185), [#528](https://github.com/PSLmodels/OG-Core/pull/528)). If a country needs a value outside, expect to retune initial guesses, and raise the range in a PR with a test.
- Ranges also bite on currency scale: `initial_guess_factor_SS` is capped at 500,000, which blocks yen-scale models ([#1292](https://github.com/PSLmodels/OG-Core/pull/1292), open). Nominal UBI ranges were widened for non-dollar currencies ([#966](https://github.com/PSLmodels/OG-Core/pull/966)).
- Setting an attribute directly after `update_specifications` bypasses validation. OG-UK sets `RC_TPI = 0.2`, 20 times its schema maximum, this way ([#1216](https://github.com/PSLmodels/OG-Core/issues/1216)). Prefer `update_specifications` so validators run.
- `default_parameters.json` is about 18 MB and 585,000 lines ([#1232](https://github.com/PSLmodels/OG-Core/issues/1232), open); the `Specifications` object is about 20 MB ([#1080](https://github.com/PSLmodels/OG-Core/issues/1080), open). Do not add large arrays without need.

## 3. Demographics and population

- **Use `ogcore.demographics`, not a country copy.** The module moved into OG-Core in 0.11.0 because every country repo duplicated it ([#896](https://github.com/PSLmodels/OG-Core/pull/896)). It pulls UN World Population Prospects data by UN country code, accepts custom fertility, mortality, immigration, and initial population, and returns T+S paths ([#902](https://github.com/PSLmodels/OG-Core/pull/902)).
- **UN data access.** The UN API needs a token. Since 0.20.0 the token comes from `un_token`, `UN_API_TOKEN`, or a per-user file managed with the `og-token` command ([#1205](https://github.com/PSLmodels/OG-Core/issues/1205), [#1206](https://github.com/PSLmodels/OG-Core/pull/1206)). Without a token, the code falls back to the EAPD-DRB Population-Data archive (0.11.8). A new country needs an entry in `country_dict` for the offline path (ETH [#1067](https://github.com/PSLmodels/OG-Core/pull/1067), JPN and FJI [#1196](https://github.com/PSLmodels/OG-Core/pull/1196), KOR/THA/BRA 0.13.2, SAU 0.20.2), and its data must exist in Population-Data first ([#1196](https://github.com/PSLmodels/OG-Core/pull/1196)). The UN API changed format in 2024 and broke downloads ([#931](https://github.com/PSLmodels/OG-Core/issues/931), [#934](https://github.com/PSLmodels/OG-Core/pull/934), [#936](https://github.com/PSLmodels/OG-Core/pull/936)); downloads moved from JSON to CSV, with pauses between calls, to avoid rate limits (0.11.3, [#906](https://github.com/PSLmodels/OG-Core/pull/906)).
- **Time-varying demographics.** Mortality became time-varying in 0.10.x ([#859](https://github.com/PSLmodels/OG-Core/issues/859), [#871](https://github.com/PSLmodels/OG-Core/pull/871)); fertility only enters `demographics.py`. Since 0.18.0 `rho`, `omega`, and `imm_rates` can vary by income group J ([#1165](https://github.com/PSLmodels/OG-Core/pull/1165)).
- **With J-varying demographics, `lambdas` are birth shares, not population shares.** Code that divides by `lambdas[j]` as if it were a population share is wrong. Bequests in the `use_zeta=False` branch did this and overpaid bequests by 6.5 percent in OG-ZAF, failing the SS resource constraint by about 1 percent of GDP ([#1186](https://github.com/PSLmodels/OG-Core/issues/1186), [#1187](https://github.com/PSLmodels/OG-Core/pull/1187), 0.19.1). Mortality by income must still aggregate to the data's age-specific mortality ([#1136](https://github.com/PSLmodels/OG-Core/issues/1136)).
- **Pre-time-path population.** Savings and bequests in period 0 need the population one year before the start. Inferring it by solving the law of motion backward produced huge negative populations at old ages for Ethiopia ([#1070](https://github.com/PSLmodels/OG-Core/issues/1070)). Since 0.14.12 it comes from data, and since 0.16.3 explicit pre-period mortality, immigration, and growth (`rho_preTP`, `imm_rates_preTP`, `g_n_preTP`) make the step into period 0 consistent ([#1071](https://github.com/PSLmodels/OG-Core/pull/1071), [#1073](https://github.com/PSLmodels/OG-Core/pull/1073)). An alternative that only patched the boundary was not merged ([#1117](https://github.com/PSLmodels/OG-Core/pull/1117)).
- **Immigration rates are a residual.** They are solved so the projected population matches the data and, from `fixper = int(1.5*S)`, so growth equals `g_n_ss`. Large or odd immigration rates mean the population data and mortality disagree; check them before blaming the solver.
- **Fast-aging, low-fertility countries.** The population is frozen at `fixper` (period 120 with S=80) even if it has not converged. For Japan and Korea `g_n` jumps 0.03 pp there, about 25 times the US jump, and OG-JPN shows a one-period resource-constraint error of 1.15e-3 at exactly t=120 ([#1290](https://github.com/PSLmodels/OG-Core/issues/1290), open; [#1293](https://github.com/PSLmodels/OG-Core/pull/1293) adds a `fixper` argument, open).
- **Projection details still open.** The first projected year can use the wrong year's mortality, which breaks the law of motion for one period when mortality changes in the last data year ([#1295](https://github.com/PSLmodels/OG-Core/pull/1295), open). Fertility is held at the last data year forever; for Korea this changes long-run growth from -0.8 to -1.0 percent a year. A `fert_after_data="fade"` option is proposed ([#1300](https://github.com/PSLmodels/OG-Core/pull/1300), open).
- **`pop_base_yr`/data year versus `start_year`.** UK data (Eurostat) came from a base year and had to be aged to `start_year` ([#802](https://github.com/PSLmodels/OG-Core/pull/802), not merged). The UN path handles this inside `get_pop_objs`; with custom data, age the population yourself.
- **Checklist for a new country's demographics.** (1) Confirm the UN code is in `country_dict` and the Population-Data archive has the country. (2) Plot fertility, mortality, immigration, and the population path (`parameter_plots`). (3) Check that implied immigration rates are plausible, especially at old ages. (4) Check `g_n` around the last data year and around `fixper`. (5) Compare the start-year age distribution with the steady state; if they differ a lot, calibrate initial wealth (section 8) and check transfer shares by age (section 7).
- **Demographic plots.** Since 0.20.4 the plotting functions take `by_J`; with `by_J=False` rates are population-weighted across groups. Earlier year indexing in several plots was reversed (fixed 0.20.4).

## 4. Earnings ability, lifetime income groups, lambdas, J

- The default J=7 groups have `lambdas = [0.25, 0.25, 0.2, 0.1, 0.1, 0.09, 0.01]`. OG-USA added top groups (top 0.1 and 0.01 percent) by scaling the top-1-percent profile with Piketty-Saez shares, because no panel covers the very top ([#652](https://github.com/PSLmodels/OG-Core/pull/652)).
- Countries without panel earnings data have approximated the US profiles and rescaled them to match the country's Gini (calibration chapter). Report the income Gini as a fit target; `output_tables.model_fit_table` supports it ([#1138](https://github.com/PSLmodels/OG-Core/pull/1138), 0.16.2).
- **J=1 works only since 0.15.4 and was broken in practice until 0.16.2.** `np.squeeze` on (S, J) arrays turned (S, 1) into (S,), and broadcasting then built (S, S) outer products. Labor, the income factor, tax rates, and before-tax income came out S times too large ([#1057](https://github.com/PSLmodels/OG-Core/issues/1057), [#1062](https://github.com/PSLmodels/OG-Core/pull/1062), [#1143](https://github.com/PSLmodels/OG-Core/issues/1143), [#1145](https://github.com/PSLmodels/OG-Core/pull/1145), [#1146](https://github.com/PSLmodels/OG-Core/issues/1146)). The J=1 test hid it because it used a flat profile and linear taxes. When you write code, never `np.squeeze` an (S, J) array; reshape explicitly, and test with J=1 and a non-linear tax function.
- Immigrants have the native skill distribution; a different one is not supported ([#956](https://github.com/PSLmodels/OG-Core/issues/956), open).
- `e` (ability) can vary over time since 0.11.0. DB, NDC, and points-system code used only the steady-state `e` in some branches for a long time ([#1014](https://github.com/PSLmodels/OG-Core/issues/1014); partly fixed 0.21.1). If you use time-varying `e` with a non-US pension, check the pension branch you use.

## 5. Preferences

- **Frisch and the elliptical utility.** OG-Core approximates CFE disutility of labor with an elliptical function ([#16](https://github.com/PSLmodels/OG-Core/issues/16)); `frisch` sets its curvature. Keep `frisch` within 0.2 to 0.62 ([#185](https://github.com/PSLmodels/OG-Core/issues/185)). The stitching functions at the bounds of the marginal disutility of labor were once wrong and may have caused SS root-finding failures ([#777](https://github.com/PSLmodels/OG-Core/issues/777), 2022). If labor hits `ltilde` or zero, suspect the stitch region.
- **sigma** is limited to 1 to 2 for SS solvability with default guesses ([#528](https://github.com/PSLmodels/OG-Core/pull/528)).
- **beta by income group.** `beta_annual` is a J vector since 2020 ([#655](https://github.com/PSLmodels/OG-Core/pull/655)), to match the wealth distribution and MPCs. Calibration to wealth moments was done by hand in OG-USA; the SS solved for beta from 0.90 to 0.99 but broke near 0.995 ([#660](https://github.com/PSLmodels/OG-Core/issues/660)). A lower average beta lowers the capital stock; report the weighted average.
- **chi_n and chi_b are in "one-good units".** Splitting one consumption good into two identical goods changes the steady state (r by 127 bp, labor by 9.5 percent) unless chi_n and chi_b are rescaled, because the composite price is not 1 when all goods cost 1 ([#1218](https://github.com/PSLmodels/OG-Core/issues/1218), open). When building a multi-good model from a one-good calibration, recalibrate `chi_n` and `chi_b`, or multiply them by the steady-state composite price to the power sigma - 1 (2^0.5 for two equal goods with sigma = 1.5), which restores the one-good solution. The issue proposes dropping the division by `alpha_c` in the composite price instead.
- `chi_n` is age-specific and calibrated to hours by age; it can vary over time since 0.11.0 ([#897](https://github.com/PSLmodels/OG-Core/pull/897)).
- `c_min` (Stone-Geary minimum consumption by good) was added in 0.15.1 ([#1085](https://github.com/PSLmodels/OG-Core/pull/1085)). It is by good only; by-age `c_min` and `alpha_c` are not supported ([#1087](https://github.com/PSLmodels/OG-Core/issues/1087), open). The multi-industry example needs `c_min` set to run (0.22.0).
- Hand-to-mouth households are not modeled ([#1088](https://github.com/PSLmodels/OG-Core/issues/1088), open). Idiosyncratic income shocks are in progress ([#314](https://github.com/PSLmodels/OG-Core/issues/314), [#1258](https://github.com/PSLmodels/OG-Core/pull/1258), both open).
- Bequest motive: `chi_b` by J. Bequests are distributed by `zeta` (age by J) when `use_zeta=True`, otherwise within group ([#438](https://github.com/PSLmodels/OG-Core/pull/438), [#14](https://github.com/PSLmodels/OG-Core/issues/14)).

## 6. Tax functions and tax parameters

**Choosing a functional form.**
- Choices: `DEP` (DeBacker-Evans-Phillips ratio of polynomials), `DEP_totalinc`, `GS` (Gouveia-Strauss, [#364](https://github.com/PSLmodels/OG-Core/pull/364)), `HSV` (Heathcote-Storesletten-Violante, 0.11.7, [#941](https://github.com/PSLmodels/OG-Core/pull/941)), `linear`, `mono` (1D monotone spline, [#819](https://github.com/PSLmodels/OG-Core/pull/819)), `mono2D` (2D monotone spline with pyGAM, [#839](https://github.com/PSLmodels/OG-Core/pull/839)).
- DEP was built so the functions are monotone in labor and capital income and concave, because earlier forms had multiple local optima and multiple equilibria ([#234](https://github.com/PSLmodels/OG-Core/issues/234), 2016).
- Monotone splines were added because DEP's curvature restriction could not fit reforms like the 2020 Biden plan ([#574](https://github.com/PSLmodels/OG-Core/issues/574)). They are hard to make work: `mono2D` needed pyGAM built from source, and estimation failures were reported ([#883](https://github.com/PSLmodels/OG-Core/issues/883), open). pyGAM is now an optional extra (`pygam`) on Python 3.12 to 3.14 (0.23.1).
- GS and HSV estimation was improved in 0.14.3 ([#1029](https://github.com/PSLmodels/OG-Core/pull/1029)): better initial guesses, tighter bounds, and sampling weights for HSV ([#1027](https://github.com/PSLmodels/OG-Core/issues/1027)). Use weights.
- `txfunc.py` is agnostic to the microsimulation model ([#927](https://github.com/PSLmodels/OG-Core/pull/927)); each country repo supplies the micro data (income, ETR, MTRs, weights, age, year) and its own `get_micro_data`. Functions to create and read tax parameters are duplicated across country repos; moving them to OG-Core is open ([#872](https://github.com/PSLmodels/OG-Core/issues/872)).
- For countries without tax microdata, use `linear` or HSV/GS fitted to rates by income from a survey or a microsimulation model. The calibration chapter lists the options for linking a PIT microsimulation model.
- **Outliers in DEP coefficients.** Outlier checks use fit (SSE), not coefficient size; a mild reform produced a `mtry_params` coefficient of about 16,000, past the 10,000 maximum ([#763](https://github.com/PSLmodels/OG-Core/pull/763), max raised to 20,000). If validation rejects estimated parameters, inspect the fit before raising bounds.
- **Extrapolation beyond the data.** Parametric MTRs can be wrong above the observed income range. Parameterizing a top statutory rate is proposed but would add a kink ([#1132](https://github.com/PSLmodels/OG-Core/issues/1132), open).
- Estimating baseline and reform separately can produce noisy differences (UBI example). Fitting the reform-minus-baseline delta was proposed ([#628](https://github.com/PSLmodels/OG-Core/issues/628)) but not adopted.
- Tax function estimation by age uses warm starts since 0.23.0; Dask uses `processes` on Linux and macOS and `threads` on Windows ([#1051](https://github.com/PSLmodels/OG-Core/issues/1051), [#1263](https://github.com/PSLmodels/OG-Core/pull/1263)).

**Non-filers and noncompliance.**
- `income_tax_filer` and `wealth_tax_filer` (J vectors, values 0 to 1) model non-filers by income group (0.15.3, [#1084](https://github.com/PSLmodels/OG-Core/pull/1084)); for example India has about 90 percent non-filers ([#1078](https://github.com/PSLmodels/OG-Core/issues/1078)). A J-vector was chosen over an income threshold to avoid a kink inside a group's optimization. Payroll tax is not affected by filer status.
- `labor_income_tax_noncompliance_rate` and `capital_income_tax_noncompliance_rate` (T x J) correct for tax functions estimated from reported income ([#816](https://github.com/PSLmodels/OG-Core/pull/816), 0.10.0). Until 0.17.0 revenue used year-0 rates even if these varied over time ([#1168](https://github.com/PSLmodels/OG-Core/issues/1168)); SS `etr`/`mtry` diagnostics used the labor rate for capital until 0.17.0 ([#1170](https://github.com/PSLmodels/OG-Core/issues/1170), [#1171](https://github.com/PSLmodels/OG-Core/pull/1171)).

**Payroll taxes.** Two ways exist; do not mix them.
- Embedded: payroll taxes inside the estimated tax functions, split out for reporting with `frac_tax_payroll`.
- Explicit: `tau_payroll` > 0 and payroll taxes excluded from `etr_params`/`mtrx_params`/`mtry_params`.
- Payroll revenue was wrong for the explicit route ([#1023](https://github.com/PSLmodels/OG-Core/issues/1023), fixed by [#1184](https://github.com/PSLmodels/OG-Core/pull/1184) in 0.19.1), and then counted twice, so any model with nonzero `tau_payroll` failed the SS resource constraint (0.19.1 only; fixed in 0.19.2, [#1199](https://github.com/PSLmodels/OG-Core/issues/1199)). Use 0.19.2 or later with `tau_payroll`.

**Other taxes.**
- Consumption taxes `tau_c` by good ([#439](https://github.com/PSLmodels/OG-Core/pull/439)); consumption tax revenue with several goods was wrong until 0.14.13 ([#1074](https://github.com/PSLmodels/OG-Core/pull/1074)); see also [#1059](https://github.com/PSLmodels/OG-Core/pull/1059).
- Wealth tax (`h_wealth`, `m_wealth` > 0, `p_wealth`) ([#464](https://github.com/PSLmodels/OG-Core/issues/464), [#995](https://github.com/PSLmodels/OG-Core/pull/995)); bequest tax `tau_bq` ([#979](https://github.com/PSLmodels/OG-Core/issues/979)).
- An output or gross-receipts tax is not available ([#968](https://github.com/PSLmodels/OG-Core/issues/968), open).

## 7. Fiscal closure, budget, and the government interest rate

**Closure rule.**
- Government spending `G` and transfers `TR` are shares of GDP (`alpha_G`, `alpha_T`) through period `tG1`. From `tG1` to `tG2`, `G` adjusts to bring debt to `debt_ratio_ss`; after `tG2` it is set so debt stays there ([#239](https://github.com/PSLmodels/OG-Core/issues/239), [#254](https://github.com/PSLmodels/OG-Core/issues/254), [#274](https://github.com/PSLmodels/OG-Core/pull/274)). Only the "adjust G" rule works in code; the docs also describe "adjust TR" and "adjust both", which are not implemented ([#783](https://github.com/PSLmodels/OG-Core/issues/783), [#784](https://github.com/PSLmodels/OG-Core/pull/784), [#988](https://github.com/PSLmodels/OG-Core/issues/988), open).
- Do not report years after `tG1` as forecasts; they reflect the imposed closure ([#254](https://github.com/PSLmodels/OG-Core/issues/254)).
- **Inconsistent fiscal blocks cause most diverging transitions.** If `alpha_G + alpha_T` plus pensions and interest exceed revenue by more than growth can carry at `debt_ratio_ss`, `G` must go negative. The stall diagnosis in 0.19.1 says this: a drifting distance is "usually an inconsistent fiscal block (spending, revenue, and `debt_ratio_ss`), which solver settings cannot fix" ([#1178](https://github.com/PSLmodels/OG-Core/pull/1178)). Negative `G` triggers a warning ([#319](https://github.com/PSLmodels/OG-Core/pull/319), [#334](https://github.com/PSLmodels/OG-Core/pull/334)); the TPI warning did not fire until [#1302](https://github.com/PSLmodels/OG-Core/pull/1302) (open).
- `budget_balance=True` balances the budget each period; check that `G` stays positive ([#559](https://github.com/PSLmodels/OG-Core/issues/559)).
- **`baseline_spending=True`** holds the baseline levels of transfers, infrastructure, and foreign aid in the reform, so only `G` closes. The case with `baseline=True` and `baseline_spending=True` crashed until [#786](https://github.com/PSLmodels/OG-Core/pull/786) (2022; [#782](https://github.com/PSLmodels/OG-Core/issues/782)); another bug fixed in [#957](https://github.com/PSLmodels/OG-Core/pull/957). Scale baseline levels with `alpha_bs_G`, `alpha_bs_T`, `alpha_bs_I`, `alpha_bs_FA` (0.13.1, 0.24.0). Until 0.24.0, `alpha_bs_I` did not apply on the transition path and foreign aid moved with reform GDP.
- Fix the initial debt stock, not the ratio, across baseline and reform ([#347](https://github.com/PSLmodels/OG-Core/issues/347)): reform GDP differs, so a ratio would give a different initial stock.

**Government interest rate.**
- `r_gov = r_gov_scale * r - r_gov_shift + r_gov_DY * D/Y + r_gov_DY2 * (D/Y)^2`, floored at `r_gov_floor`. The scale and shift came from [#435](https://github.com/PSLmodels/OG-Core/issues/435); the docs had the parameters reversed until [#841](https://github.com/PSLmodels/OG-Core/issues/841) (2023). Both can vary over time since 0.10.4 ([#852](https://github.com/PSLmodels/OG-Core/pull/852)), to model transitory risk-premium shocks. The debt-dependent terms came in 0.15.2 ([#1037](https://github.com/PSLmodels/OG-Core/pull/1037)).
- The floor was hard-coded at zero until 0.20.1. Japan's real rate on debt is about -0.6 percent; the zero floor raised its debt-stabilizing primary balance by 0.68 pp of GDP ([#1202](https://github.com/PSLmodels/OG-Core/issues/1202)). Set `r_gov_floor` below zero for such countries.
- `r_gov_shift` minimum is -0.3 (0.10.2); maxima of scale and shift were raised in 0.10.1 ([#838](https://github.com/PSLmodels/OG-Core/pull/838)).

**Transfers.**
- `eta` distributes aggregate transfers by age and J; `eta_RM` distributes remittances. Both are fixed over time. In OG-ETH, where the population ages fast, a fixed matrix gave the poorest 85-year-olds about 10 times their intended transfer ([#1297](https://github.com/PSLmodels/OG-Core/pull/1297), open, makes them time-varying). If the age structure changes a lot, check per-person transfers by age.
- UBI parameters are nominal; UBI is a transfer, not only a tax-function change ([#572](https://github.com/PSLmodels/OG-Core/issues/572), [#573](https://github.com/PSLmodels/OG-Core/pull/573), [#715](https://github.com/PSLmodels/OG-Core/pull/715)). Household size for UBI is not parameterized ([#758](https://github.com/PSLmodels/OG-Core/issues/758), open).

**Pension outlays** enter the budget separately from `TR` ([#719](https://github.com/PSLmodels/OG-Core/issues/719)).

## 8. Initial conditions of the transition path

- **Initial government debt** is set by `initial_debt_ratio`, initial public capital by `initial_Kg_ratio`, foreign holdings by `initial_foreign_debt_ratio`.
- **Initial household wealth defaults to the steady-state profile, rescaled so aggregate B(0) equals steady-state B.** For populations far from their stationary age structure this gives a windfall (young population) or a confiscation (old). In OG-PHL the factor was 1.625: consumption jumped 42 percent in one year, investment fell to near zero, and the baseline debt ratio fell about 10 pp below target for decades ([#1188](https://github.com/PSLmodels/OG-Core/issues/1188)).
- Since 0.22.0, set `initial_wealth_ratio` (aggregate household wealth to initial GDP; range 0.8 to 7.0) and optionally `initial_hhwealth_dist` (S x J shares summing to one) ([#1254](https://github.com/PSLmodels/OG-Core/pull/1254), [#1255](https://github.com/PSLmodels/OG-Core/pull/1255)). OG-PHL calibrated 3.35 from PWT capital less IMF public capital, the IIP domestic share, and domestically held debt; the baseline primary balance then matched the government program ([#1189](https://github.com/PSLmodels/OG-Core/pull/1189)). A reform starts from the baseline's first-period wealth.
- `initial_hhwealth_dist` is a share of total wealth per (s, j) cell, but the code once applied it per household; the population weighting was fixed in 0.24.1 ([#1271](https://github.com/PSLmodels/OG-Core/issues/1271), [#1272](https://github.com/PSLmodels/OG-Core/pull/1272)).
- Under `TPI_outer_method="anderson"`, initial wealth is accelerated with prices since 0.24.5 ([#1280](https://github.com/PSLmodels/OG-Core/pull/1280)); before, it slowed convergence several-fold.
- Initial FDC holdings are not rescaled by `initial_wealth_ratio` (0.25.0 docs).

## 9. Open economy and foreign flows

- `zeta_K` is the share of excess capital demand supplied by foreigners; `zeta_K = 1` is a small open economy with `r` fixed at the world rate ([#237](https://github.com/PSLmodels/OG-Core/issues/237), [#249](https://github.com/PSLmodels/OG-Core/pull/249), [#556](https://github.com/PSLmodels/OG-Core/pull/556)). `zeta_D` is the share of new government debt bought by foreigners. Both can vary over time.
- The open-economy accounting (who earns `r`, `r_gov`, or `r_p` on foreign holdings in the resource constraint) was questioned in [#678](https://github.com/PSLmodels/OG-Core/issues/678) and [#685](https://github.com/PSLmodels/OG-Core/issues/685) and reinterpreted with a financial intermediary in [#750](https://github.com/PSLmodels/OG-Core/pull/750): households and foreigners both earn the portfolio return `r_p`. Foreigners do not earn the world rate on capital they own.
- The derivation of foreign capital `K^f` assumes no public capital; with `K_g > 0` it is approximate ([#801](https://github.com/PSLmodels/OG-Core/issues/801), open).
- **Paying foreigners their own rates** (concessional external debt `alpha_D_ext`, `r_D_ext_annual`; foreign capital at the world rate) is proposed in [#1279](https://github.com/PSLmodels/OG-Core/pull/1279) (open, addresses [#1125](https://github.com/PSLmodels/OG-Core/issues/1125)). In OG-ETH it moved interest on external debt from 1.6 to -0.2 percent of GDP and the trade balance toward data.
- **Remittances** (`alpha_RM_1`, `alpha_RM_T`, `g_RM`, `eta_RM`) were added in 0.13.0 ([#971](https://github.com/PSLmodels/OG-Core/pull/971)) as a GDP share growing at `g_RM` to `tG1`, then at the model growth rate. The resource constraint had the sign of `RM` wrong until 0.14.4 ([#1036](https://github.com/PSLmodels/OG-Core/pull/1036)). Use 0.14.4 or later for countries with large remittances (PHL).
- **Foreign aid to the government**, `alpha_FA` (GDP share), came in 0.16.0 ([#1123](https://github.com/PSLmodels/OG-Core/issues/1123), [#1126](https://github.com/PSLmodels/OG-Core/pull/1126)); its path was not extended until 0.17.0.
- **Net family transfers** between households (`phi_FT`) are proposed for countries where the old live on support from children ([#1298](https://github.com/PSLmodels/OG-Core/pull/1298), open).

## 10. Firms, industries, public capital

- **Multiple industries** (M) arrived in 0.9.0 ([#779](https://github.com/PSLmodels/OG-Core/issues/779), [#791](https://github.com/PSLmodels/OG-Core/pull/791)); an I x M `io_matrix` maps production goods into I consumption goods (0.10.0, [#818](https://github.com/PSLmodels/OG-Core/pull/818)). Industry M produces all capital goods, government consumption, and infrastructure, and pays for all foreign flows ([#975](https://github.com/PSLmodels/OG-Core/issues/975), [#985](https://github.com/PSLmodels/OG-Core/issues/985), open). Where M is small in data (construction in Ethiopia), the model makes it far too big: 41 percent of GDP against 16 percent in an eight-industry OG-ETH ([#1309](https://github.com/PSLmodels/OG-Core/pull/1309)). A stack of six open PRs fixes this ([#1308](https://github.com/PSLmodels/OG-Core/issues/1308): [#1299](https://github.com/PSLmodels/OG-Core/pull/1299), [#1305](https://github.com/PSLmodels/OG-Core/pull/1305), [#1306](https://github.com/PSLmodels/OG-Core/pull/1306), [#1307](https://github.com/PSLmodels/OG-Core/pull/1307), [#1309](https://github.com/PSLmodels/OG-Core/pull/1309), [#1310](https://github.com/PSLmodels/OG-Core/pull/1310)); [#1192](https://github.com/PSLmodels/OG-Core/pull/1192) is the earlier start.
- **Order industries with care.** The TPI starting guess used the last industry's factor shares for the whole economy; with construction last (capital share 0.51 against 0.18), the guessed r was 16.5 percent against 2.7 ([#1299](https://github.com/PSLmodels/OG-Core/pull/1299), open). Until that merges, put an industry with factor shares close to the economy's last, or check the starting guess.
- With several industries, `w` and `r` come from industry M's FOCs alone and M absorbs every market gap during iteration, which slows convergence when M is small ([#1306](https://github.com/PSLmodels/OG-Core/pull/1306), open).
- GDP with several industries is the price-weighted sum of industry output relative to the composite price ([#972](https://github.com/PSLmodels/OG-Core/issues/972)).
- **CES production.** `epsilon` is the elasticity of substitution (1 is Cobb-Douglas). With `epsilon < 1` a zero input gives inf or NaN; guards were added for OG-UK's heterogeneous `epsilon` 0.40 to 1.30 ([#1096](https://github.com/PSLmodels/OG-Core/pull/1096), 0.15.x). `firm.get_MPx` had a bug (`np.any(x) == 0`) fixed there.
- **Public capital** (infrastructure) enters production with share `gamma_g` (0.8.0, [#722](https://github.com/PSLmodels/OG-Core/pull/722)); investment is `alpha_I` of GDP ([#966](https://github.com/PSLmodels/OG-Core/pull/966)). `infra_investment_leakage_rate` models waste ([#1094](https://github.com/PSLmodels/OG-Core/pull/1094)). Time-varying `delta_g_annual`, for war or disaster damage, is proposed ([#1317](https://github.com/PSLmodels/OG-Core/pull/1317), open).
- **Investment tax credit** is applied to a proxy for investment, `delta * K`, because firms rent capital and do not choose investment; applying it to actual investment broke market clearing ([#810](https://github.com/PSLmodels/OG-Core/pull/810), [#814](https://github.com/PSLmodels/OG-Core/pull/814), 0.9.2). Expect approximation error on the transition path.
- **Tax depreciation.** `delta_tau_annual` is the tax depreciation rate by industry. The tax basis of capital is not tracked separately from the economic stock ([#332](https://github.com/PSLmodels/OG-Core/issues/332), open).
- **Productivity.** `Z` is total factor productivity by industry and year ((T+S) x M); it is the only production parameter that can vary over time. Long-run growth comes from `g_y_annual`, not from `Z`.
- **Business taxes.** `cit_rate` is statutory; `adjustment_factor_for_cit_receipts` and `c_corp_share_of_assets` reconcile it with revenue. Calibrate them so CIT revenue matches data.
- Dynamic firms with adjustment costs are not merged ([#406](https://github.com/PSLmodels/OG-Core/issues/406), [#457](https://github.com/PSLmodels/OG-Core/pull/457), [#874](https://github.com/PSLmodels/OG-Core/pull/874), open). Production parameters cannot vary over time except `Z` ([#1137](https://github.com/PSLmodels/OG-Core/issues/1137), open).

## 11. Pensions

**Systems.** `pension_system` is `US-Style Social Security` (default), `Defined Benefits`, `Notional Defined Contribution`, `Points System` (0.11.13, [#946](https://github.com/PSLmodels/OG-Core/pull/946)), `Hybrid DB-NDC` (0.24.4, [#1273](https://github.com/PSLmodels/OG-Core/pull/1273)), or `Hybrid DB-FDC` (0.25.2, [#1288](https://github.com/PSLmodels/OG-Core/pull/1288)). A funded DC pillar (`fdc_tau` > 0) can run alongside any of them (0.25.0, [#1283](https://github.com/PSLmodels/OG-Core/pull/1283) to [#1286](https://github.com/PSLmodels/OG-Core/pull/1286)).

**History of the non-US systems: assume nothing works until tested.**
- DB and Points crashed on any real `Specifications` object until 0.17.0, because time-varying `retire` and `e` were passed where scalars were expected ([#1014](https://github.com/PSLmodels/OG-Core/issues/1014), [#1075](https://github.com/PSLmodels/OG-Core/issues/1075), [#1167](https://github.com/PSLmodels/OG-Core/pull/1167)). OG-BRA was the first country to use DB and found this. NDC could not run until 0.19.0 because its growth-rate settings were not parameters ([#1169](https://github.com/PSLmodels/OG-Core/issues/1169), [#1190](https://github.com/PSLmodels/OG-Core/pull/1190)). Tests had used mock objects with pre-cleaned inputs, so they missed it. Since then each system has a steady-state solve test ([#1194](https://github.com/PSLmodels/OG-Core/pull/1194)).
- NDC annuity survival timing was wrong (overstated benefits) until 0.24.1 ([#1268](https://github.com/PSLmodels/OG-Core/issues/1268), [#1269](https://github.com/PSLmodels/OG-Core/pull/1269)). NDC rates compound by period since 0.24.2; `'Curr GDP'` did not work before 0.24.2. Balances are credited through the retirement period since 0.25.1, which raised NDC benefits by about 3 percent ([#1287](https://github.com/PSLmodels/OG-Core/pull/1287)).
- **`alpha_db` defaults to 0.0.** Switching to `Defined Benefits` without setting it pays zero pensions ([#1200](https://github.com/PSLmodels/OG-Core/issues/1200)).
- **`replacement_rate_adjust`** works under all systems only since 0.20.1 ([#1200](https://github.com/PSLmodels/OG-Core/issues/1200), [#1201](https://github.com/PSLmodels/OG-Core/pull/1201)), and entered the TPI household problem squared until 0.22.0 ([#1234](https://github.com/PSLmodels/OG-Core/issues/1234), [#1261](https://github.com/PSLmodels/OG-Core/pull/1261)). The steady state uses its last value, so a permanent cut carries into the steady state.
- **`baseline_theta=True`** keeps the baseline US-style replacement rate in a reform (0.15.0, [#1077](https://github.com/PSLmodels/OG-Core/pull/1077)). Without it, `theta` is recomputed from reform earnings.
- The US PIA formula in code is cumulative by bracket with a cap (min) and a floor; the docs were fixed to match ([#1236](https://github.com/PSLmodels/OG-Core/issues/1236), [#1237](https://github.com/PSLmodels/OG-Core/pull/1237)). The `PIA_*` and `AIME_*` parameters are US dollars per month; for another currency, scale them with `mean_income_data` or anchor the model in that currency ([#1292](https://github.com/PSLmodels/OG-Core/pull/1292)).

**Reforms by cohort.** `pension_regimes` (0.23.0, [#1262](https://github.com/PSLmodels/OG-Core/pull/1262), [#1265](https://github.com/PSLmodels/OG-Core/pull/1265)) is a list of dicts with a calendar `year`, an optional `max_age_at_start`, and new values for `retirement_age`, `alpha_db`, `avg_earn_num_years`, `yr_contrib`, `tau_p`, `k_ret`, `indR`, and later `db_earn_cap_factor`, `dc_earn_cap_factor`, `fdc_tau`, `fdc_earn_floor_factor`, `r_fdc_wedge`, `tau_payroll`. Use it for phased retirement-age increases that exempt older cohorts. The final period must have one value of each parameter, and a regime cannot raise a cohort's retirement age after it retires.

**Earnings caps and bands.** `pension_earn_cap=True` caps benefit-earning income under pure DB and NDC at `db_earn_cap_factor` and `dc_earn_cap_factor` times `avg_labor_inc_t1_model_units` (0.24.6, [#1282](https://github.com/PSLmodels/OG-Core/pull/1282)). The cap applies to benefits, not to the payroll tax base. Capped contribution bases create kinks in the labor FOC; a smooth effective rate is proposed ([#1313](https://github.com/PSLmodels/OG-Core/pull/1313), open).

**FDC pillar.** `pension_FOC_linkage` (default false since 0.25.2) controls whether labor FOCs value the extra benefit a contribution buys. **This changed FDC results from 0.25.0 and 0.25.1**; set it true to reproduce them. `fdc_from_payroll=True` routes contributions through the government (0.25.3). With the hybrid DB-FDC kink, the default `hybr` household solver fails; tests use `FOC_root_method="lm"` (0.25.2).

**Open questions.** Whether pension benefit derivatives belong in the Euler equations ([#980](https://github.com/PSLmodels/OG-Core/issues/980), open). Parameter names (`tau_p` versus `tau_payroll`) are confusing ([#1021](https://github.com/PSLmodels/OG-Core/issues/1021), open).

## 12. Solver: steady state and transition path

**Steady state.**
- The SS outer loop guesses `r`, `TR`, `factor` (and `BQ`, `p_m`); `w` follows from `r`. Pass better guesses through `initial_guess_r_SS`, `initial_guess_TR_SS`, `initial_guess_factor_SS`, and since 0.20.2 `initial_guess_b_SS`/`initial_guess_n_SS` (and `_no_zeta` versions) ([#662](https://github.com/PSLmodels/OG-Core/pull/662), [#1007](https://github.com/PSLmodels/OG-Core/issues/1007), [#1227](https://github.com/PSLmodels/OG-Core/pull/1227)). Adjusting the `r` guess alone usually works ([#662](https://github.com/PSLmodels/OG-Core/pull/662)).
- A robust routine tries a grid of `r` and `TR` guesses when the first fails ([#831](https://github.com/PSLmodels/OG-Core/issues/831)); it was extended to reforms in 0.14.14 because a reform SS failed in OG-ZAF while its baseline solved ([#843](https://github.com/PSLmodels/OG-Core/issues/843), [#1061](https://github.com/PSLmodels/OG-Core/pull/1061)). `reform_use_baseline_solution=True` starts the reform from the baseline SS.
- The factor guess must match the currency scale. In yen, the default guess never converged in ten minutes; a guess near the solved factor converged in 90 iterations ([#1292](https://github.com/PSLmodels/OG-Core/pull/1292), open, raises the cap).
- `g_y_annual = 0` once failed to solve ([#269](https://github.com/PSLmodels/OG-Core/issues/269)); the minimum is now -0.01.
- Tolerances: `mindist_SS` 1e-9, `RC_SS` 1e-8 (raised from 1e-9 in 0.13.0). A proposal to loosen defaults to 1e-3/1e-4 for OG-UK speed was not merged ([#1082](https://github.com/PSLmodels/OG-Core/pull/1082)); loosen in the country run script if needed, and say so.
- Root finders use `scipy.optimize.root` with selectable `SS_root_method` and `FOC_root_method` ([#767](https://github.com/PSLmodels/OG-Core/pull/767)). Results differ across operating systems and Python versions at test precision ([#837](https://github.com/PSLmodels/OG-Core/issues/837), open), so tests compare with tolerances.

**Transition path.**
- The TPI outer loop iterates on `r_p`, `r`, `w`, `p_m`, `BQ`, `TR` with damping `nu` (default 0.4; range up to 0.5). A split into `xi_ss` and `xi_tpi` is open ([#1099](https://github.com/PSLmodels/OG-Core/issues/1099), [#1224](https://github.com/PSLmodels/OG-Core/pull/1224)). `mindist_TPI` 1e-5 (max raised to 0.01 in 0.15.13); `RC_TPI` 1e-4 (raised from 1e-5 in 0.13.0); `maxiter` 250.
- **Cycling versus diverging.** Since 0.19.1 a stall check (`TPI_stall_window`, `TPI_stall_action`) says which ([#1177](https://github.com/PSLmodels/OG-Core/issues/1177), [#1178](https://github.com/PSLmodels/OG-Core/pull/1178)). Bounded oscillation: lower `nu` or use Anderson. An OG-PHL multi-industry reform cycled for 200 iterations at `nu=0.4` and converged in 23 at `nu=0.2`. Monotone drift: fix the fiscal block.
- **Anderson acceleration.** `TPI_outer_method="anderson"` (0.16.4, [#1164](https://github.com/PSLmodels/OG-Core/pull/1164)) with a trust region anchored to the damped step. A stiff multi-industry reform converged in 53 iterations against 126. Plain Anderson diverged to 1e7 on hard cases, which is why it is anchored. Default stays `picard`.
- **Household solve failures were silent until 0.22.0.** Residuals of cohorts alive at t=0 were never checked; 76 of 546 problems in the default baseline had failed with residuals 0.3 to 2, and wrong results were baked into test fixtures. Since 0.22.0 all residuals are checked, failures retry with Levenberg-Marquardt, and the error message names the worst (period, age, group) (0.22.0). Since 0.25.4 a failed household also retries from a fresh steady-state start ([#1318](https://github.com/PSLmodels/OG-Core/pull/1318)).
- **Initial guesses.** The TPI path guesses use a quadratic shape since 0.22.0. Starting a reform from the baseline's period-0 capital stocks diverged in the multi-industry example (0.22.0, [#1250](https://github.com/PSLmodels/OG-Core/pull/1250)). Early TPI initial-guess work: [#190](https://github.com/PSLmodels/OG-Core/issues/190), [#453](https://github.com/PSLmodels/OG-Core/issues/453).
- **Sparse household Jacobian** (`use_sparse_FOC_jac=True`, 0.16.1, [#1144](https://github.com/PSLmodels/OG-Core/pull/1144)) cuts Jacobian cost about 20 times. Its pattern cache leaked across runs and systems and gave slightly wrong answers (0.21.2) or slow solves ([#1276](https://github.com/PSLmodels/OG-Core/pull/1276), 0.24.5); clear it per run ([#1249](https://github.com/PSLmodels/OG-Core/pull/1249)). A non-converged sparse solve is not retried dense ([#1294](https://github.com/PSLmodels/OG-Core/pull/1294), open). If a run is unexpectedly slow or a cohort has Euler errors of 0.1 or more, try `use_sparse_FOC_jac=False`.
- **Negative consumption roots** can satisfy the extended FOCs and pass the constraint checker, which watches a different consumption object ([#1197](https://github.com/PSLmodels/OG-Core/issues/1197), open; [#1301](https://github.com/PSLmodels/OG-Core/pull/1301) makes them fail, open). Check `c` in output.
- **NaN passes convergence checks** (any comparison with NaN is false), so a NaN run can be saved as solved ([#1305](https://github.com/PSLmodels/OG-Core/pull/1305), open). Check for NaN in saved output.
- **Terminal-period resource-constraint spike.** OG-UK has an RC error of about 0.16 at t=T-1 under both outer methods; interior periods are below 1e-4 ([#1216](https://github.com/PSLmodels/OG-Core/issues/1216)). The only remedy is a global `RC_TPI`, which also hides interior errors ([#1210](https://github.com/PSLmodels/OG-Core/issues/1210)); [#1225](https://github.com/PSLmodels/OG-Core/pull/1225) (open) adds `RC_TPI_terminal`. Since 0.20.1 the error message gives the size, period, and tolerance ([#1213](https://github.com/PSLmodels/OG-Core/pull/1213)). A violation at the start or end is usually a boundary artifact; one spread across the path is a real problem.
- S and J are general since 2016 ([#42](https://github.com/PSLmodels/OG-Core/issues/42), [#231](https://github.com/PSLmodels/OG-Core/pull/231)), but default guesses and tolerances were tuned at S=80, J=7. With small S or J, expect to retune guesses; [#231](https://github.com/PSLmodels/OG-Core/pull/231) noted a last-period RC error of 1e-3 at S=30, J=2.
- Choose T large enough that the economy reaches the SS well before T; T=320 is the default.

**Symptom to first check.** Each row comes from a case in the history.

| Symptom | First check | Evidence |
|---|---|---|
| SS `RuntimeError: Steady state equilibrium not found` | change `initial_guess_r_SS` first, then `TR`; check `frisch`, `sigma` ranges | [#662](https://github.com/PSLmodels/OG-Core/pull/662), [#831](https://github.com/PSLmodels/OG-Core/issues/831), [#528](https://github.com/PSLmodels/OG-Core/pull/528) |
| SS fails the resource constraint by about 1% of GDP with J-varying mortality | bequest denominators; use 0.19.1 or later | [#1186](https://github.com/PSLmodels/OG-Core/issues/1186) |
| SS fails the resource constraint with `tau_payroll` > 0 | payroll double count in 0.19.1; upgrade | [#1199](https://github.com/PSLmodels/OG-Core/issues/1199) |
| SS solves for baseline but not reform | robust guesses for reforms (0.14.14) | [#843](https://github.com/PSLmodels/OG-Core/issues/843) |
| SS slow or never converges in a non-dollar currency | `initial_guess_factor_SS` near the solved factor | [#1292](https://github.com/PSLmodels/OG-Core/pull/1292) |
| J=1 model explodes (K huge, r negative) | ogcore before 0.16.2; `np.squeeze` on (S, J) | [#1145](https://github.com/PSLmodels/OG-Core/pull/1145) |
| TPI distance bounces without settling | lower `nu`, or `TPI_outer_method="anderson"` | [#1177](https://github.com/PSLmodels/OG-Core/issues/1177), [#1164](https://github.com/PSLmodels/OG-Core/pull/1164) |
| TPI distance drifts upward | fiscal block: `alpha_G`, `alpha_T`, `debt_ratio_ss`, revenue | [#1178](https://github.com/PSLmodels/OG-Core/pull/1178) |
| TPI fails the RC check only at t = T-1 | terminal boundary; report it, do not hide interior errors | [#1216](https://github.com/PSLmodels/OG-Core/issues/1216), [#1210](https://github.com/PSLmodels/OG-Core/issues/1210) |
| TPI RC error at exactly t = 1.5*S | population frozen at `fixper` | [#1290](https://github.com/PSLmodels/OG-Core/issues/1290) |
| Large first-year jump in C, investment near zero | initial wealth rescaling; set `initial_wealth_ratio` | [#1188](https://github.com/PSLmodels/OG-Core/issues/1188) |
| Euler errors of order 0.1 to 1 for a few cohorts | sparse Jacobian; try `use_sparse_FOC_jac=False`, `FOC_root_method="lm"` | [#1294](https://github.com/PSLmodels/OG-Core/pull/1294), [#1276](https://github.com/PSLmodels/OG-Core/pull/1276) |
| Benefit change has no effect | which pension system reads the parameter | [#1200](https://github.com/PSLmodels/OG-Core/issues/1200) |
| Multi-industry TPI fails from the start | starting guess uses the last industry's factor shares | [#1299](https://github.com/PSLmodels/OG-Core/pull/1299) |
| CES model gives NaN early in the solve | zero input with `epsilon` < 1; guards since [#1096](https://github.com/PSLmodels/OG-Core/pull/1096) | [#1096](https://github.com/PSLmodels/OG-Core/pull/1096) |
| Run hangs with no output at scatter | Dask broadcast and memory manager | [#1314](https://github.com/PSLmodels/OG-Core/issues/1314) |
| Output contains NaN but run "converged" | NaN passes comparisons | [#1305](https://github.com/PSLmodels/OG-Core/pull/1305) |

**Dask and performance.**
- Scatter the parameters once per solve ([#911](https://github.com/PSLmodels/OG-Core/pull/911), [#925](https://github.com/PSLmodels/OG-Core/pull/925), [#1048](https://github.com/PSLmodels/OG-Core/pull/1048), [#1214](https://github.com/PSLmodels/OG-Core/pull/1214)); serial runs with `client=None` crashed in TPI until [#1212](https://github.com/PSLmodels/OG-Core/pull/1212) (0.20.1). Broadcast scatter can hang because Dask's memory manager deletes replicas ([#1314](https://github.com/PSLmodels/OG-Core/issues/1314), open; [#1316](https://github.com/PSLmodels/OG-Core/pull/1316) open).
- Choose workers by memory as well as CPU ([#414](https://github.com/PSLmodels/OG-Core/issues/414), [#562](https://github.com/PSLmodels/OG-Core/issues/562)). macOS Sequoia 15.4.1 and later caused Dask memory and network trouble ([#1032](https://github.com/PSLmodels/OG-Core/issues/1032)). Use `threads` on Windows ([#1051](https://github.com/PSLmodels/OG-Core/issues/1051)).
- Caching `e_long` gave a 3x TPI speedup on OG-ETH, bit-for-bit identical ([#1128](https://github.com/PSLmodels/OG-Core/pull/1128)).

## 13. Output, units, factor, tables and plots

- **`factor` converts model units to currency.** It is solved in the SS as `mean_income_data / average model income`. `mean_income_data` is mean income from the tax microdata (or survey) in current currency units. The ratio of model income to GDP depends on debt, growth, and openness, so first-period levels may not match measured aggregates ([#289](https://github.com/PSLmodels/OG-Core/issues/289)). Use ratios to GDP for calibration targets, and the factor only to express dollar amounts and to place tax-function income.
- Tax functions are estimated on currency income, so `factor` links them to the model. A wrong `mean_income_data` (wrong currency, year, or unit of observation) shifts everyone along the tax schedule.
- **Plots default to unstationarized values** since 0.19.1 ([#1133](https://github.com/PSLmodels/OG-Core/issues/1133), [#1141](https://github.com/PSLmodels/OG-Core/pull/1141), [#1183](https://github.com/PSLmodels/OG-Core/pull/1183)). Use `utils.unstationarize_vars` for levels. Percentage changes in stationarized and unstationarized terms agree only if growth rates are the same in baseline and reform.
- `output_tables.npv_table` (0.20.1, [#1131](https://github.com/PSLmodels/OG-Core/issues/1131)) takes a local-currency conversion since 0.20.2 ([#1221](https://github.com/PSLmodels/OG-Core/pull/1221)). `output_tables.model_fit_table` compares model and data moments ([#1138](https://github.com/PSLmodels/OG-Core/pull/1138)). Dollar tables were requested early ([#642](https://github.com/PSLmodels/OG-Core/issues/642)).
- `macro_table` percentage changes over the budget window should be times 100 ([#609](https://github.com/PSLmodels/OG-Core/issues/609)).
- Household-level (T x S x J) pension benefits and taxes by type are in the output since 0.14.9; `hh_taxes` was renamed `hh_net_taxes` because it nets out transfers ([#1017](https://github.com/PSLmodels/OG-Core/issues/1017), [#1054](https://github.com/PSLmodels/OG-Core/pull/1054)).
- SS and TPI output keys match since 0.19.1; `model_variables.json` holds labels ([#1005](https://github.com/PSLmodels/OG-Core/pull/1005), [#1185](https://github.com/PSLmodels/OG-Core/pull/1185)). Output is still pickled; moving away is open ([#1025](https://github.com/PSLmodels/OG-Core/issues/1025)).
- The example script output is sparse at default logging ([#1108](https://github.com/PSLmodels/OG-Core/issues/1108), open); set verbose logging explicitly ([#1229](https://github.com/PSLmodels/OG-Core/pull/1229)).

## 14. Development and testing practice

What a merged OG-Core PR looks like (from the CHANGELOG and merged PRs):
- **Version bump in two places**, `pyproject.toml` and `ogcore/__init__.py`, plus a dated `CHANGELOG.md` entry under Added, Changed, Fixed, or Updated, and a compare link at the bottom. Version bumps are routine: about 240 commit messages mention a version or a bump. Larger changes are minor bumps (0.24.6 to 0.25.0); fixes are patch bumps.
- **CHANGELOG entries are detailed.** They say what changed, why, which signatures broke, and whether results change, in bold if they do ("**Model results change:**" in 0.25.1; "**This changes FDC results**" in 0.25.2). Breaking signature changes are listed by function.
- **Tests with every Python change.** Bug fixes add a test that fails on master and passes on the branch ([#1299](https://github.com/PSLmodels/OG-Core/pull/1299)). Tests must use a real `Specifications` object, not mocks with pre-cleaned inputs: the DB/NDC/Points crashes hid behind mock-based tests ([#1167](https://github.com/PSLmodels/OG-Core/pull/1167)). Test J=1 and non-linear tax functions for shape code ([#1145](https://github.com/PSLmodels/OG-Core/pull/1145)).
- **Why the test culture is strict.** Early runs changed checked-in results by amounts nobody could judge ([#107](https://github.com/PSLmodels/OG-Core/issues/107), [#115](https://github.com/PSLmodels/OG-Core/issues/115)); this led to regression tests with stated tolerances ([#232](https://github.com/PSLmodels/OG-Core/issues/232), [#309](https://github.com/PSLmodels/OG-Core/issues/309), [#316](https://github.com/PSLmodels/OG-Core/pull/316)) and a resource-constraint check on every solution ([#70](https://github.com/PSLmodels/OG-Core/issues/70)). Write new checks the same way: a stated tolerance and a reason for it.
- **Mark slow tests `local`.** CI runs `pytest -m "not local"` (about 40 minutes); the full suite can take more than 6 hours. Other markers: `benchmark`, `distributed`, `memory`, `performance`, `slow`, `real`, `platform`.
- **Regenerate expected-result pickles only when the change is meant to move results**, and say so. Fixtures generated under buggy code kept failing after a fix ([#1145](https://github.com/PSLmodels/OG-Core/pull/1145)) and hid failed household solves (0.22.0). Keep large test files under 25 MB ([#623](https://github.com/PSLmodels/OG-Core/issues/623), [#688](https://github.com/PSLmodels/OG-Core/pull/688)).
- **Formatting.** `black` from 2022 ([#804](https://github.com/PSLmodels/OG-Core/issues/804)); since 0.15.6 `ruff` with line length 79, run through `uv` ([#1093](https://github.com/PSLmodels/OG-Core/pull/1093)). CI checks with `check_ruff.yml`.
- **Packaging.** `uv` and `pyproject.toml` replaced conda and `setup.py` in 0.15.6. Keep `uv.lock` updated; changes to `**.lock` trigger CI (0.15.8). Dependabot bumps are folded into the lock file (many PRs since 0.15.7). Pin a dependency ceiling only with a reason, and lift it when tests pass ([#1240](https://github.com/PSLmodels/OG-Core/pull/1240), NumPy, 0.20.3). `requires-python` is >=3.12, <3.16 as of 0.25.4 (3.15 added in 0.23.1).
- **Docs.** Theory in `docs/book/content/theory/*.md`; parameter docs built from `default_parameters.json` by `make_params.py` ([#963](https://github.com/PSLmodels/OG-Core/pull/963)). Update theory, docstrings, and parameter descriptions with the code; docs and code have diverged on `r_gov` ([#841](https://github.com/PSLmodels/OG-Core/issues/841)), pensions ([#1236](https://github.com/PSLmodels/OG-Core/issues/1236)), and pension outlays ([#719](https://github.com/PSLmodels/OG-Core/issues/719)).
- **Large changes come as stacked PRs** with one commit each and a tracking issue ([#1308](https://github.com/PSLmodels/OG-Core/issues/1308)), or as numbered parts ([#1251](https://github.com/PSLmodels/OG-Core/pull/1251) to [#1254](https://github.com/PSLmodels/OG-Core/pull/1254); FDC parts 1 to 5).
- **Defaults keep old results.** New features are off by default (`TPI_outer_method="picard"`, `initial_wealth_ratio=None`, `fdc_tau=0`), and the PR shows that default results are unchanged.
- GitHub Actions run only on pushes and PRs to `master` of PSLmodels/OG-Core (0.20.3). Codecov is skipped for Dependabot PRs ([#1111](https://github.com/PSLmodels/OG-Core/pull/1111)).

## 15. Designs tried and rejected

- **Initial wealth anchored to initial-period GDP inside the outer loop** drove initial cohorts into negative-consumption roots in [#1189](https://github.com/PSLmodels/OG-Core/pull/1189); that PR anchored to SS GDP instead. Neither [#1189](https://github.com/PSLmodels/OG-Core/pull/1189) nor the alternatives [#1209](https://github.com/PSLmodels/OG-Core/pull/1209) and [#1220](https://github.com/PSLmodels/OG-Core/pull/1220) merged; the merged design (0.22.0) updates `B[0]` toward `initial_wealth_ratio * Y[0]` each iteration, and Anderson accelerates it (0.24.5).
- **Starting the reform TPI from the baseline's period-0 capital** diverged in the multi-industry example (0.22.0).
- **Unanchored Anderson** overshot to 1e7 on stiff reforms ([#1164](https://github.com/PSLmodels/OG-Core/pull/1164)).
- **Loosening default SS tolerances** to 1e-3/1e-4 for speed was not merged ([#1082](https://github.com/PSLmodels/OG-Core/pull/1082)).
- **A scalar income threshold for tax filing** was rejected for a J-vector filer share, to avoid kinks ([#1084](https://github.com/PSLmodels/OG-Core/pull/1084)).
- **ITC on actual investment** broke market clearing ([#814](https://github.com/PSLmodels/OG-Core/pull/814)).
- **Patching only the pre-time-path boundary** ([#1117](https://github.com/PSLmodels/OG-Core/pull/1117)) lost to the fuller fix in [#1073](https://github.com/PSLmodels/OG-Core/pull/1073).
- **Separate small-open boolean** was replaced by `zeta_K = 1` ([#556](https://github.com/PSLmodels/OG-Core/pull/556)).

## 16. Open issues a calibrator should know about

Status as of 2026-12-15. Check whether each has since closed.

**Solver and checks**
- [#1210](https://github.com/PSLmodels/OG-Core/issues/1210), [#1216](https://github.com/PSLmodels/OG-Core/issues/1216), [#1225](https://github.com/PSLmodels/OG-Core/pull/1225): terminal-period RC spike (about 0.16 in OG-UK); no separate terminal tolerance yet. Do not raise `RC_TPI` globally without reporting interior errors.
- [#1197](https://github.com/PSLmodels/OG-Core/issues/1197), [#1301](https://github.com/PSLmodels/OG-Core/pull/1301): negative-consumption roots can pass checks. Inspect `c`.
- [#1305](https://github.com/PSLmodels/OG-Core/pull/1305): NaN counts as converged. Inspect output for NaN.
- [#1294](https://github.com/PSLmodels/OG-Core/pull/1294): a non-converged sparse-Jacobian household solve is not retried dense.
- [#1314](https://github.com/PSLmodels/OG-Core/issues/1314), [#1316](https://github.com/PSLmodels/OG-Core/pull/1316), [#1211](https://github.com/PSLmodels/OG-Core/issues/1211): Dask broadcast scatter can hang at random.
- [#837](https://github.com/PSLmodels/OG-Core/issues/837): SciPy root finders differ across platforms.
- [#1099](https://github.com/PSLmodels/OG-Core/issues/1099), [#1224](https://github.com/PSLmodels/OG-Core/pull/1224): `nu` will split into `xi_ss` and `xi_tpi` (breaking rename).

**Demographics**
- [#1290](https://github.com/PSLmodels/OG-Core/issues/1290), [#1293](https://github.com/PSLmodels/OG-Core/pull/1293): population frozen at `fixper = 1.5*S` before convergence in fast-aging countries.
- [#1295](https://github.com/PSLmodels/OG-Core/pull/1295): first projected year uses the wrong year's mortality.
- [#1300](https://github.com/PSLmodels/OG-Core/pull/1300): fertility held constant after the data ends.
- [#956](https://github.com/PSLmodels/OG-Core/issues/956): immigrants share the native skill distribution.

**Households and preferences**
- [#1218](https://github.com/PSLmodels/OG-Core/issues/1218): splitting a good changes the SS unless `chi_n` and `chi_b` are rescaled.
- [#1297](https://github.com/PSLmodels/OG-Core/pull/1297): `eta` and `eta_RM` fixed over time distort per-person transfers when the age structure shifts.
- [#1298](https://github.com/PSLmodels/OG-Core/pull/1298): no family transfers between households.
- [#1087](https://github.com/PSLmodels/OG-Core/issues/1087): consumption preferences cannot vary by age. [#1088](https://github.com/PSLmodels/OG-Core/issues/1088): no hand-to-mouth households. [#314](https://github.com/PSLmodels/OG-Core/issues/314), [#1258](https://github.com/PSLmodels/OG-Core/pull/1258): no idiosyncratic shocks yet. [#961](https://github.com/PSLmodels/OG-Core/issues/961): EGM with progressive taxes.

**Taxes**
- [#883](https://github.com/PSLmodels/OG-Core/issues/883): monotone spline estimation problems. [#1132](https://github.com/PSLmodels/OG-Core/issues/1132): MTRs above the data range. [#968](https://github.com/PSLmodels/OG-Core/issues/968): no output tax. [#332](https://github.com/PSLmodels/OG-Core/issues/332): tax basis of capital not tracked. [#260](https://github.com/PSLmodels/OG-Core/issues/260): corporate average and marginal rates.

**Fiscal and open economy**
- [#988](https://github.com/PSLmodels/OG-Core/issues/988): only the "adjust G" closure is implemented.
- [#1279](https://github.com/PSLmodels/OG-Core/pull/1279), [#1125](https://github.com/PSLmodels/OG-Core/issues/1125): foreign lenders and owners earn the domestic portfolio rate; no concessional external debt.
- [#801](https://github.com/PSLmodels/OG-Core/issues/801): `K^f` derivation ignores public capital.
- [#758](https://github.com/PSLmodels/OG-Core/issues/758): UBI household size not parameterized.

**Industries and firms**
- [#1308](https://github.com/PSLmodels/OG-Core/issues/1308) and its parts [#1299](https://github.com/PSLmodels/OG-Core/pull/1299), [#1305](https://github.com/PSLmodels/OG-Core/pull/1305), [#1306](https://github.com/PSLmodels/OG-Core/pull/1306), [#1307](https://github.com/PSLmodels/OG-Core/pull/1307), [#1309](https://github.com/PSLmodels/OG-Core/pull/1309), [#1310](https://github.com/PSLmodels/OG-Core/pull/1310); [#975](https://github.com/PSLmodels/OG-Core/issues/975), [#985](https://github.com/PSLmodels/OG-Core/issues/985), [#1192](https://github.com/PSLmodels/OG-Core/pull/1192): the last industry supplies all investment, government purchases, and foreign flows; starting guess uses its factor shares.
- [#1137](https://github.com/PSLmodels/OG-Core/issues/1137): production parameters (other than `Z`) cannot vary over time. [#406](https://github.com/PSLmodels/OG-Core/issues/406), [#874](https://github.com/PSLmodels/OG-Core/pull/874): no adjustment costs or dynamic firms. [#1317](https://github.com/PSLmodels/OG-Core/pull/1317): time-varying public capital depreciation.

**Pensions**
- [#1014](https://github.com/PSLmodels/OG-Core/issues/1014): some pension branches still use steady-state `e`. [#980](https://github.com/PSLmodels/OG-Core/issues/980): pension derivatives in Euler equations. [#1021](https://github.com/PSLmodels/OG-Core/issues/1021): confusing names. [#1313](https://github.com/PSLmodels/OG-Core/pull/1313), [#1315](https://github.com/PSLmodels/OG-Core/pull/1315): contribution caps create kinks.

**Parameters and infrastructure**
- [#1291](https://github.com/PSLmodels/OG-Core/pull/1291): wrong `age_specific` description. [#1292](https://github.com/PSLmodels/OG-Core/pull/1292): `initial_guess_factor_SS` capped at 500,000. [#1098](https://github.com/PSLmodels/OG-Core/issues/1098), [#1223](https://github.com/PSLmodels/OG-Core/pull/1223): unfinished parameter metadata. [#1232](https://github.com/PSLmodels/OG-Core/issues/1232), [#1080](https://github.com/PSLmodels/OG-Core/issues/1080), [#1083](https://github.com/PSLmodels/OG-Core/pull/1083): parameter file and object size. [#1025](https://github.com/PSLmodels/OG-Core/issues/1025): pickle output. [#948](https://github.com/PSLmodels/OG-Core/issues/948): proposed rename of `b` to `a`. [#1319](https://github.com/PSLmodels/OG-Core/issues/1319): proposed move to SHA-256 Git repositories. [#1108](https://github.com/PSLmodels/OG-Core/issues/1108): sparse example output.
