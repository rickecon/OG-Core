<!-- Written in OG-Core's .claude/skills on 2026-12-15 from OG-USA's history; not yet in
     EAPD-DRB/Model-tools. Edit here, then copy the lessons folder to
     og-multi-industry-calibration (see .claude/skills/README.md). -->

# United States (USA): lessons behind the OG skills

What happened behind lessons in the OG skills that come from OG-USA (PSLmodels/OG-USA, package
`ogusa`). OG-USA is the oldest and most data-rich OG-Core calibration: tax functions estimated on
Tax-Calculator microdata, earnings and lifetime-income groups from IRS panel data, transfers and
bequests from the PSID, wealth from the SCF, hours from the CPS, macro parameters from FRED and the
CBO, and a US-style Social Security system. The skills teach the method; these are one country's
choices and numbers, kept here so the skills stay general. They record what was true when written;
check the repo before relying on any of them. Do not copy US values into another country's
calibration: most of them are US data, and some are US assumptions.

Where the links point: PSLmodels/OG-USA `master` at c225f85 (2026-10-12, version 0.6.2, `ogcore`
floor 0.21.0, `uv.lock` resolving ogcore 0.21.0 and taxcalc 6.8.4), read 2026-12-15, with its
git history and its issues and pull requests. Files cited are at that commit unless a commit is
named. "The JSON" is `ogusa/ogusa_default_parameters.json`.

Contents (by the skill file each entry backs; search a file for its `###` headings)
- og-country-calibration/SKILL.md
- og-country-calibration/references/taxes-informality.md
- og-country-calibration/references/households-demographics.md
- og-country-calibration/references/macro-open-economy.md
- og-country-calibration/references/fiscal-consistency.md
- og-country-calibration/references/solving-tuning.md
- og-country-calibration/references/validation-dashboard.md
- og-country-ogcore-update/SKILL.md
- og-pr-tests/references/country-test-patterns.md
- og-solver-diagnosis/references/failure-taxonomy.md

## og-country-calibration/SKILL.md

### Borrowing from OG-USA: the methods travel, the values do not

- **Lesson:** (SKILL.md, How the work has gone well) a data-poor country can borrow OG-USA's
  methods and its code structure; it should not borrow the values, which are US data or US
  assumptions, and every value left unset in a country JSON falls back to an OG-Core default that
  is itself US-shaped.
- **What happened:** what has travelled well from OG-USA: the `Calibration` class that assembles
  every block into one dictionary (`ogusa/calibrate.py`); the microsimulation-to-tax-function
  pipeline (`get_micro_data.py`, see the taxes entries); a script that pulls the macro series and
  writes the JSON (`macro_params.py`, `update_baseline.py`); the `chi_n` inversion and the nested
  `beta`/`chi_b` calibration (`calibrate_lifecycle.py`); and checked-in moment data with a module
  that computes them (`compute_moments.py`). What does not travel: the earnings matrix `e` and the
  group shares `lambdas` (IRS panel, US top tail), `eta` and `zeta` (PSID), the Social Security
  bend points (US dollars), `chi_b`, and the macro shares. OG-UK ran for years on US `e`,
  `lambdas` and US-style pensions, and its open issue on this says that "a UK model
  with UK demographics, UK tax rules and UK fiscal aggregates is assigning American age-earnings
  shapes to British cohorts". The same trap appears for JPN ("anything you do not set stays
  American").
- **Evidence:** `ogusa/calibrate.py`, `ogusa/income.py`, `ogusa/transfer_distribution.py`,
  `ogusa/bequest_transmission.py` at c225f85;
  [OG-UK#79](https://github.com/PSLmodels/OG-UK/issues/79); GBR.md "Inherited US values".
- **When:** read 2026-12-15.

## og-country-calibration/references/taxes-informality.md

### Tax functions from a microsimulation model: the OG-USA pipeline

- **Lesson:** (taxes-informality.md, The income-tax form) where a tax microsimulation model
  exists, generate effective and marginal rates for every record and fit OG-Core's tax functions
  to them; record the data file, the model version and the functional form with the estimates.
- **What happened:** `get_micro_data.taxcalc_advance` runs Tax-Calculator for every year from the
  start year to `taxcalc.Policy.LAST_BUDGET_YEAR` (one Dask task per year). For each tax unit it
  keeps: market income (`expanded_income` less `benefit_value_total`); an ETR equal to combined
  income and payroll tax liability (`combined`, less any UBI) over market income; the labour MTR as
  the wage- and self-employment-weighted combined (income tax plus FICA) marginal rate; and the
  capital MTR as the income-weighted average of the combined marginal rates on interest,
  dividends, IRA and pension income, short- and long-term gains, partnership and S-corporation
  income, with the Schedule E rate applied to rents and royalties. The data can be the public CPS
  file, the IRS PUF or the TMD file, or a user file with its own growth factors and weights
  ([OG-USA#114](https://github.com/PSLmodels/OG-USA/pull/114)); with the CPS, 6.587% of capital
  gains are imputed as short-term (the 2012 SOI share). The fitted parameters, the Tax-Calculator
  version and the form are pickled, and a later run can read them back instead of re-estimating:
  estimation by age took about an hour, so a path to a saved estimate was wired into the
  `Calibration` class ([OG-USA#53](https://github.com/PSLmodels/OG-USA/issues/53),
  [OG-USA#54](https://github.com/PSLmodels/OG-USA/pull/54)). Alternative policy baselines
  (`iit_baseline`) came in [OG-USA#106](https://github.com/PSLmodels/OG-USA/pull/106).
- **Evidence:** `ogusa/get_micro_data.py` and `ogusa/calibrate.py`
  (`get_tax_function_parameters`, `read_tax_func_estimate`) at c225f85;
  `docs/book/content/calibration/tax_functions.md`.
- **When:** pipeline since 2021; read 2026-12-15.

### The tax-function form is a solve-ability choice: DEP, then GS, then HSV

- **Lesson:** (taxes-informality.md, The income-tax form) choose the form that both fits and lets
  the model solve, and keep `tax_func_type` in the JSON in step with the parameters it ships;
  a form name that does not match the parameter arrays is silently wrong.
- **What happened:** with Tax-Calculator 3.4.1, DEP parameters from the 2023 update stopped the
  steady state from solving, and the `mono` and `mono2D` forms failed to estimate. GS solved but
  steady-state time went from about 45 seconds to 15 minutes, with heavy garbage collection
  ([OG-USA#96](https://github.com/PSLmodels/OG-USA/issues/96), still open). The repo moved to
  HSV (two parameters per age and year, fitted by weighted OLS in OG-Core). The 2025 update
  ([OG-USA#140](https://github.com/PSLmodels/OG-USA/pull/140)) shipped HSV parameters with
  `tax_func_type` still "DEP"; [OG-USA#141](https://github.com/PSLmodels/OG-USA/pull/141) and
  release 0.3.1 fixed the label. The docs' tax-function chapter still calls DEP the default.
- **Evidence:** JSON at c225f85 (`tax_func_type` "HSV"; `etr_params` 320 × 80 × 2);
  [5a3fa43](https://github.com/PSLmodels/OG-USA/commit/5a3fa43d706fbd7d66017da84c93c92fc88c3e81);
  CHANGELOG 0.3.1; `docs/book/content/calibration/tax_functions.md`.
- **When:** 2023-10 to 2025-09.

### Payroll tax inside the tax function, with its share from the microdata

- **Lesson:** (taxes-informality.md, Payroll tax) when the microsimulation's liability includes
  payroll tax, set `tau_payroll` to zero (or it is charged twice) and set `frac_tax_payroll` to
  the payroll share of the combined liability from the same data.
- **What happened:** OG-USA's ETRs and MTRs use Tax-Calculator's combined (income tax plus
  payroll) liability, so the JSON has `tau_payroll` = 0 and `frac_tax_payroll` taken from the
  estimation (`tfunc_frac_tax_payroll`, payroll liability over combined liability by year,
  extended flat past the budget window): 0.386 in the first year, falling slowly. This is the
  opposite case to PHL, where a separate `tau_payroll` was charged on top of a flat ETR
  (PHL.md "Payroll is additive on top of the ETR function"), and to OG-UK, where `frac_tax_payroll`
  is computed as zero (GBR.md).
- **Evidence:** `ogusa/calibrate.py` lines 432-436; `get_micro_data.py` (`payroll_tax_liab`,
  `total_tax_liab`); JSON at c225f85 (`tau_payroll` [[0.0]], `frac_tax_payroll` 400 entries).
- **When:** read 2026-12-15.

### The income split: labour plus capital income should equal market income

- **Lesson:** (taxes-informality.md, The income-tax form) check in a test that the labour and
  capital income columns handed to OG-Core's estimator add up to market income; the estimator
  uses their sum as the income axis and drops records on each.
- **What happened:** as read at c225f85, `taxcalc_advance` sets
  `total_labinc = sey + e00200` and `total_capinc = market_income - sey + e00200`, which adds wages
  back rather than subtracting them, so `total_labinc + total_capinc` equals market income plus
  wages. OG-Core's estimator uses `X + Y` as income for the HSV and GS fits and drops records with
  capital income below its minimum. The expression has been unchanged since the scripts were
  checked in (2021). We did not find it raised in OG-USA's or OG-Core's issues or pull requests;
  confirm it in the code before relying on this entry, and test the identity in any country that
  copies the pipeline.
- **Evidence:** `ogusa/get_micro_data.py` (`tax_dict` in `taxcalc_advance`) at c225f85, and
  `git log -L` on those lines (first in bb52ba3, 2021-02-01); OG-Core `ogcore/txfunc.py`
  (`income = X + Y`; the `MIN_INCOME` filter on `total_capinc`).
- **When:** read 2026-12-15.

## og-country-calibration/references/households-demographics.md

### Earnings (the e matrix): lifetime-income groups from an IRS panel

- **Lesson:** (households-demographics.md, Earnings across ages and income groups) sort people by
  lifetime income, not current income, fit an age profile within each group, and extrapolate the
  ages the data do not cover with a stated rule.
- **What happened:** OG-USA's `e` comes from the IRS Continuous Work History Sample, a 1-in-5000
  panel of tax filers 1991-2009 (333,381 filer-years after dropping earned income below $1,250,
  hourly wages below $5 or above $25,000). Missing years are imputed from a cubic in age with
  household fixed effects, by household type. Lifetime income is the present value at 4% of the
  hourly wage times 4,000 hours from 21 to 80, per adult. Groups are the percentiles
  0-25, 25-50, 50-70, 70-80, 80-90, 90-99 and the top 1%; a cubic in age is fitted within each.
  Ages 80-100 use an arctan function that matches the level and slope at 80 and reaches 0.5 of the
  age-80 value at 100 (0.7 for the second-highest group, which otherwise fell below the third).
  `get_e_interp` rescales so the population-weighted mean is 1 and interpolates linearly to other
  `S` and `lambdas` (cubic splines gave too much curvature). An open issue notes the 4,000-hour
  endowment should be larger for couples
  ([OG-USA#22](https://github.com/PSLmodels/OG-USA/issues/22)).
- **Evidence:** `docs/book/content/calibration/earnings.md`; `ogusa/income.py`
  (`get_e_orig`, `get_e_interp`, `arctan_fit`) at c225f85.
- **When:** method from DeBacker et al.; read 2026-12-15.

### Earnings: top groups beyond the data are scaled copies of the top 1%

- **Lesson:** (households-demographics.md, Earnings across ages and income groups) ability groups
  finer than the data are assumptions; write the scaling down, and expect the wealth moments of
  those groups to say whether it is right.
- **What happened:** the default `J` = 10 splits the top 1% into 99-99.5, 99.5-99.9, 99.9-99.99 and
  the top 0.01%. Their profiles are the estimated top-1% profile times Piketty-Saez top-income
  ratios (0.459, 0.847, 2.714, 18.749) times further multipliers (2.75, 3.5, 3.5, 4.0), and the
  90-99 group is the estimated one times 1.25; the matrix is then rescaled to mean 1. At age 45 the
  JSON's `e` runs from 0.37 (bottom quarter) to 8.46 (99-99.5) and 503 (top 0.01%). The lifecycle
  calibration found the 99-99.5 group's SCF wealth share short by 42-51% in every run, even with
  its `beta` at the ceiling; the plan notes its ability is 8.5 times the mean at 45 while the SCF
  bin holds 18 times the mean wealth.
- **Evidence:** `ogusa/income.py` lines 258-283 (from 1a7e1b4, 2021); JSON `e` and `lambdas` at
  c225f85; `LIFECYCLE_CALIBRATION_PLAN.md` (Phase 4 and 5 results).
- **When:** 2021; read 2026-12-15.

### Transfers by group (eta): smoothing across groups sent transfers up the income scale

- **Lesson:** (households-demographics.md, Transfers by age along the transition) check `eta` per
  person, divided by `lambdas` (and by age weights), not as a share; smoothing a group-by-age
  table across groups moves transfers between groups of very different size.
- **What happened:** `get_transfer_matrix` sums PSID welfare and unemployment benefits (SSI is
  left out because Social Security is modelled separately; a comment notes the PSID's
  "total transfers" variable goes more to the high-income and old) by age and the seven
  lifetime-income groups, smooths it with a kernel density (bandwidth 0.5) over that 80 × 7 grid,
  and for `J` = 10 splits the top-1% column by `lambdas`. In the JSON at c225f85 the shares by
  group are 0.089 for the bottom quarter and 0.064 for the top 1% combined, so per person the top
  1% receive about 6.4 times the average transfer and the bottom quarter about 0.36 times.
  Whether that is the PSID or the smoothing has not been checked in the repo; an open issue asks
  for transfers by group from PolicyEngine-US instead
  ([OG-USA#148](https://github.com/PSLmodels/OG-USA/issues/148)).
- **Evidence:** `ogusa/transfer_distribution.py` at c225f85; JSON `eta` (shares by group computed
  from the array: 0.0888, 0.1637, 0.1829, 0.1739, 0.1766, 0.1502, 0.0320, 0.0256, 0.0058, 0.0006).
- **When:** read 2026-12-15.

### Bequests: a distribution matrix that the default run does not use

- **Lesson:** (households-demographics.md, Preferences: sigma, the subsistence floor, Frisch,
  bequests) say which bequest-distribution rule the run uses; a calibrated `zeta` matters only
  with `use_zeta` = true.
- **What happened:** `bequest_transmission.get_bequest_matrix` builds `zeta` from PSID
  inheritances by age and lifetime-income group (the code notes the result "is very different from
  what Rick has found with the SCF"). The JSON ships `zeta` but `use_zeta` = false, so OG-Core
  leaves each group's bequests within the group and `zeta` is unused. The docs' bequest chapter
  is a TODO stub, and an open PR moves the SCF wealth tools toward a new bequest calibration
  ([OG-USA#157](https://github.com/PSLmodels/OG-USA/pull/157)).
- **Evidence:** `ogusa/bequest_transmission.py`, JSON (`use_zeta` false),
  `docs/book/content/calibration/bequests.md` at c225f85; OG-Core `ogcore/aggregates.py`
  (`get_BQ`).
- **When:** read 2026-12-15.

### Hours of work (chi_n): an exact inversion to CPS hours by age, near the cap at old ages

- **Lesson:** (households-demographics.md, Hours of work by age) with one `chi_n` per age and one
  hours target per age the problem is exactly identified: invert the labour first-order condition
  at fixed prices, then re-solve the equilibrium. An intensive-margin model reads the old-age fall
  in participation as rising disutility, so `chi_n` climbs toward its validator cap.
- **What happened:** OG-USA targets CPS ASEC weekly hours by single year of age 20-79, divided by
  a 112-hour week (16 waking hours times 7). `invert_chi_n` reached a maximum log gap of 6e-4 in
  about 4 seconds at fixed prices. CPS hours fall from 0.30 of the endowment at 50 to 0.04 at 75;
  with Frisch 0.4 the elliptical utility has upsilon about 2.86, so `chi_n` must rise about
  60-fold. The shipped profile is about 70 over ages 30-45, 157 at 60, 392 at 65, 1,566 at 70,
  5,331 at 75 and 7,182 at 79, and reaches 9,971 (just under the 10,000 cap) from age 92. The
  previous profile ran from about 20 to 40 at all ages. The earlier SMM attempt had fitted a
  10-knot spline and got three quarters of its objective from ages 70-79.
- **Evidence:** `ogusa/calibrate_lifecycle.py` (`invert_chi_n`),
  `ogusa/estimate_lifecycle_params.py` (`HOURS_IN_TIME_ENDOWMENT`),
  `docs/book/content/calibration/matching_lwi.md`, JSON `chi_n` at c225f85;
  [OG-USA#152](https://github.com/PSLmodels/OG-USA/pull/152).
- **When:** 2026-09.

### Patience by type and the bequest motive: nested calibration to SCF wealth

- **Lesson:** (households-demographics.md, Preferences) and (macro-open-economy.md, Patience)
  `beta` by type and `chi_b` both raise a type's wealth; use moments that separate them (wealth
  shares by type, wealth over income, old-age wealth tilts, a bequest flow), report the
  parameters that sit on a bound, and say which gaps need a model the repo does not have.
- **What happened:** [OG-USA#152](https://github.com/PSLmodels/OG-USA/pull/152) calibrates
  `beta_annual` for ten types (the bottom types tied, because the SCF bottom-quarter share is
  negative and cannot be matched) and `chi_b` in five groups, by bounded least squares at fixed
  prices inside an outer general-equilibrium loop. The shipped values: `beta` 0.953 (types 1-2),
  0.959 (types 3-4), 0.933, then 0.9999 (the ceiling) for types 6-9 and 0.997 for the top 0.01%;
  `chi_b` 9.1 (types 1-3), 24.7, 20.0, 33.1 and 75.9 (types 7-10). The final run took 7 outer
  passes and 30 minutes serially. Remaining gaps: wealth over income 5.4 against 8.4
  (pre-transfer income; 7.0 on SCF total income), bequest flow 0.030 against 0.017, the 99-99.5 share 49% short, and the rich do
  not run down wealth in old age (model tilt 1.0 against 0.76 for the 90-99 bin). The
  overidentification statistic was 2,234 on 6 degrees of freedom; the plan reads this as needing
  return heterogeneity or a stronger top-end bequest motive. It also found that the model's income
  (`r_p B + w L`) is 0.78 of output while SCF pre-transfer income is about 0.62 of GDP, so the
  8.4 wealth-to-income target is inflated by an accounting mismatch.
- **Evidence:** `LIFECYCLE_CALIBRATION_PLAN.md` (Phases 4-6), JSON `beta_annual` and `chi_b` at
  c225f85, CHANGELOG 0.6.0.
- **When:** 2026-09.

### Demographics: UN data through OG-Core, on a two-year window

- **Lesson:** (households-demographics.md, The data window sets long-run population growth) state
  the window; OG-USA's is the start year and the year before.
- **What happened:** `Calibration(estimate_pop=True)` calls OG-Core's `get_pop_objs` (the module
  moved from OG-USA into OG-Core in [OG-USA#86](https://github.com/PSLmodels/OG-USA/pull/86))
  with `initial_data_year = start_year - 1` and `final_data_year = start_year`, and, since
  [OG-USA#153](https://github.com/PSLmodels/OG-USA/pull/153), `income_percentiles` from
  `lambdas`, giving (T, S, J) arrays. The JSON (start year 2026) has `g_n_ss` = -0.0013 with
  `g_n` starting near 0.0086. A second call with 80-period lives supplies the age weights for
  `e`.
- **Evidence:** `ogusa/calibrate.py` lines 155-178; JSON (`g_n_ss`, `g_n`) at c225f85.
- **When:** read 2026-12-15.

### Pensions: dollar bend points need a year and a normalisation

- **Lesson:** (households-demographics.md, Pensions) pension parameters in currency units carry a
  year; update them with the start year, and state how they relate to model units.
- **What happened:** OG-USA uses OG-Core's "US-Style Social Security" with `AIME_bkt_1` = 1,174,
  `AIME_bkt_2` = 7,078, PIA rates 0.9, 0.32 and 0.15, and `PIA_maxpayment` = 4,555. The bend
  points were updated to 2024 values in [OG-USA#107](https://github.com/PSLmodels/OG-USA/pull/107)
  for a 2025 start; the start year is now 2026 and they were not moved. An open issue asks whether
  `PIA_maxpayment` (it looks like the 2023 maximum benefit at age 70, not a maximum PIA) is meant
  as a PIA cap, and how the dollar bend points relate to stationarised model earnings
  ([OG-USA#158](https://github.com/PSLmodels/OG-USA/issues/158)).
- **Evidence:** JSON at c225f85; [OG-USA#107](https://github.com/PSLmodels/OG-USA/pull/107);
  [OG-USA#158](https://github.com/PSLmodels/OG-USA/issues/158).
- **When:** 2024-08; issue 2026-09.

### The income scale: mean_income_data is a mean over tax units in the microdata

- **Lesson:** (households-demographics.md, The income scale) `mean_income_data` comes from the
  same records as the tax functions; its unit (tax unit, person, household) and data file set the
  model's dollar scale, so record both with the value.
- **What happened:** `Calibration` takes `mean_income_data` from the tax-function estimate
  (`tfunc_avginc`, the weighted mean market income of the Tax-Calculator records). It was 69,794
  before the 2025 update and 100,522 after. A full baseline regeneration in April 2026
  (b52cb1d, start year 2027) produced 81,168 and an `initial_debt_ratio` of 0.982; two days later
  that JSON was rolled back to the 2025 values (78020b5, "roll base default params"). The repo does
  not record why.
- **Evidence:** `ogusa/calibrate.py` line 432;
  [b52cb1d](https://github.com/PSLmodels/OG-USA/commit/b52cb1d737152a4036896b11dbc2c2f6754d5b3d),
  [78020b5](https://github.com/PSLmodels/OG-USA/commit/78020b5edda4596bbe283e7e11b1c77fd8edf3ad),
  [e766245](https://github.com/PSLmodels/OG-USA/commit/e76624546b7bf6b7140c3cb0c6fc1e9623b29d97).
- **When:** 2025-09 to 2026-04.

## og-country-calibration/references/macro-open-economy.md

### Macro parameters from FRED by script, with the spending split audited

- **Lesson:** (macro-open-economy.md, Cash transfers) build `alpha_T` and `alpha_G` from series
  whose contents you have checked; a component already inside one series is double counted when
  subtracted again.
- **What happened:** `macro_params.get_macro_params` pulls FRED series (debt held by the public,
  nominal GDP, total transfer payments, Social Security payments, federal expenditures, government
  investment, interest payments, the labour share, BAA and 10-year Treasury rates, real GDP per
  capita) and evaluates them at a baseline date (2025-12-31 now). `alpha_T` is transfers less
  Social Security over GDP, since Social Security is modelled through the pension system. From
  July 2023 (dc69074) until August 2024 `alpha_G` subtracted Social Security again from
  expenditures after subtracting total transfers, which already contain it;
  [OG-USA#107](https://github.com/PSLmodels/OG-USA/pull/107)
  removed the second subtraction ("SS payments alread in transfers"), and `alpha_G` became
  "significantly larger". The script moved from `pandas-datareader` to `fredapi` with an API key
  in [OG-USA#146](https://github.com/PSLmodels/OG-USA/pull/146); its tests are marked so CI can
  skip them without the key.
- **Evidence:** `ogusa/macro_params.py` at c225f85;
  [6944944](https://github.com/PSLmodels/OG-USA/commit/694494427de194fc68a11dc3c85bede91001ce39).
- **When:** 2024-08.

### Public investment computed, then set to zero

- **Lesson:** (macro-open-economy.md, Public capital) if `alpha_G` excludes public investment,
  `alpha_I` must carry it, or public investment drops out of spending altogether.
- **What happened:** since 2023 `macro_params` subtracts government investment from `alpha_G` and
  returns it as `alpha_I` (0.0344 in the 2023 JSON). A later JSON update set `alpha_I` to 0.0
  (52e8364, "update default params"), and the JSON at c225f85 still has `alpha_I` = 0 with
  `gamma_g` = 0 and `initial_Kg_ratio` = 0. As read, public investment is in neither `alpha_G`
  nor `alpha_I` unless `alpha_G` paths set by hand include it; the repo does not say.
- **Evidence:** `ogusa/macro_params.py` (`alpha_G`, `alpha_I`) and JSON at c225f85;
  [52e8364](https://github.com/PSLmodels/OG-USA/commit/52e83643985c7eba6f50c03cafdabae21d0c27ff).
- **When:** 2023-08; read 2026-12-15.

### r_gov: a regression in the code, a hand-set path in the JSON, and a units slip

- **Lesson:** (macro-open-economy.md, The government's interest rate) know what `r_gov_scale` and
  `r_gov_shift` do to the level (`r_gov = scale × r − shift`), check the units (decimals, not
  percentage points), and say whether the JSON follows the script.
- **What happened:** `macro_params` regresses the 10-year Treasury rate on the BAA corporate rate
  over the last 50 daily observations and returns the slope and minus the intercept (2024 JSON:
  scale 0.8472, shift 0.01175). Before July 2023 the code returned slope and intercept in each
  other's slots and ran on rates in percentage points over the whole sample (dc69074, "fix r_gov
  parameter estimates"). In June 2024 the JSON was set by hand to `r_gov_scale` = 0 and
  `r_gov_shift` = [0.5, 0.7, 0.9, 1] (887afb7), which in OG-Core's formula is a government rate of
  −50% to −100% before the floor; two weeks later it became [−0.005, −0.007, −0.009, −0.01]
  (69604bf, "update interest rates and openness"). With scale 0 the government rate is fixed at
  0.5% rising to 1.0% whatever the return on capital; that is the shipped value.
  `update_baseline.py` would overwrite it with the regression if run with `get_macro_params`.
- **Evidence:** `ogusa/macro_params.py`, `ogusa/update_baseline.py`, JSON at c225f85;
  [887afb7](https://github.com/PSLmodels/OG-USA/commit/887afb7a4e5f29d16d06edbd249a02416ed73898),
  [69604bf](https://github.com/PSLmodels/OG-USA/commit/69604bfb33673a6a7a11b8326caa351b0e980a6a);
  OG-Core `ogcore/fiscal.py` (`get_r_gov`).
- **When:** 2024-06.

### g_y and the capital share from long averages

- **Lesson:** (macro-open-economy.md, Growth of productivity) and (The capital share) say which
  growth concept and window `g_y` uses; OG-USA uses GDP per capita, not per hour.
- **What happened:** `g_y` is the mean four-quarter growth of real GDP per capita since 1947
  (JSON 0.0197); `gamma` is one minus the mean labour share in FRED's Penn World Table series
  (JSON 0.38). The macro chapter of the docs still gives 3% for `g_y` and 0.35 for `gamma`.
- **Evidence:** `ogusa/macro_params.py`; JSON (`g_y_annual`, `gamma`);
  `docs/book/content/calibration/macro.md` at c225f85.
- **When:** read 2026-12-15.

### Openness: zeta_K moved from 0.1 to 0.5 without a recorded source

- **Lesson:** (macro-open-economy.md, Foreign capital) a `zeta_K` changed without a source is a
  placeholder; tune it to the measured foreign-owned share and record the change.
- **What happened:** the docs give `initial_foreign_debt_ratio` = 0.4 and `zeta_D` = 0.4 from the
  Financial Accounts of the United States (2019), and `zeta_K` = 0.1 with no source. In August
  2024 `zeta_K` became 0.5 when the openness parameters moved from the example script into the
  JSON (a973a1f); no source is given and the docs still say 0.1.
- **Evidence:** `docs/book/content/calibration/macro.md`; JSON at c225f85;
  [a973a1f](https://github.com/PSLmodels/OG-USA/commit/a973a1fe90bd0b47dd3ef3e7d22d6ad2166552c6).
- **When:** 2024-08.

## og-country-calibration/references/fiscal-consistency.md

### Debt anchor and spending paths: a measured start, a chosen anchor, paths for the first decades

- **Lesson:** (fiscal-consistency.md, The baseline fiscal stance and the debt anchor) and
  (Spending as a path when outlays move) the starting debt is measured, the anchor is a choice, and
  where outlays are projected to move, `alpha_T` and `alpha_G` are paths.
- **What happened:** the 2025 update set `initial_debt_ratio` = 1.017 (debt held by the public
  over GDP), `debt_ratio_ss` = 1.9 (2.0 before), closure from `tG1` = 20 to `tG2` = 256 with
  `rho_G` = 0.1, and `alpha_T` as a 30-year path from 0.087 to 0.100 and `alpha_G` as a 21-year
  path from 0.059 to 0.050. An early issue asked that `alpha_G` and `alpha_T` follow CBO budget
  projections rather than history ([OG-USA#31](https://github.com/PSLmodels/OG-USA/issues/31)),
  and `utils.read_cbo_forecast` reads the CBO long-term budget and economic projections (copies
  of the 2025 workbooks are checked in); the repo does not record how the shipped paths were
  built from them.
- **Evidence:** JSON at c225f85;
  [e766245](https://github.com/PSLmodels/OG-USA/commit/e76624546b7bf6b7140c3cb0c6fc1e9623b29d97);
  `ogusa/utils.py` (`read_cbo_forecast`).
- **When:** 2025-09.

## og-country-calibration/references/solving-tuning.md

### Preferences tuned while income taxes were switched off

- **Lesson:** (solving-tuning.md, Settle the inputs, then tune) every tuned parameter is fitted
  against the fiscal inputs below it; when one of those is corrected, re-run the tuning or say that
  it was not re-run.
- **What happened:** [OG-USA#146](https://github.com/PSLmodels/OG-USA/pull/146) (merged
  2026-04-04) added the new `income_tax_filer` parameter at 0, which collects no income tax
  revenue. The lifecycle calibration of `beta_annual`, `chi_b` and `chi_n`
  ([OG-USA#152](https://github.com/PSLmodels/OG-USA/pull/152)) wrote its estimates into that JSON
  on 2026-09-28 (8ca7093), with `income_tax_filer` still 0.
  [OG-USA#162](https://github.com/PSLmodels/OG-USA/pull/162) (2026-10-13) set it to 1 and changed
  nothing else; the preference values at c225f85 are the ones from 8ca7093. The repo does not
  record a re-run with income taxes on.
- **Evidence:** JSON at 38fb055, 8ca7093 and c225f85 (`income_tax_filer` [[0.0]], [[0.0]],
  [[1.0]]; `beta_annual` unchanged between the last two);
  [387be22](https://github.com/PSLmodels/OG-USA/commit/387be22dba5bd0c8c3dffc463ea7b88ab804cec1);
  CHANGELOG 0.6.2.
- **When:** 2026-04 to 2026-10.

### The SMM that never ran: moment design before the optimiser

- **Lesson:** (solving-tuning.md, The tuning loop) before optimising, check what each moment can
  move, where the objective's weight sits, and that the driver runs; a noisy Jacobian or a
  near-zero target can dominate the result.
- **What happened:** the first branch estimated `beta` by type, `chi_b` by type and a 10-knot
  `chi_n` spline jointly against about 130 moments, solving the full equilibrium at each
  evaluation. A review found: three quarters of the objective came from hours at ages 70-79,
  which the model cannot produce; `beta` and `chi_b` were not separately identified by the
  moments; relative deviations exploded on near-zero moments (the negative bottom-quarter wealth
  share, mean wealth at 20-24); income Gini and variance of log wealth barely depend on the
  parameters; the DFO-LS driver had never run (a bounds bug), and saved results came from an
  L-BFGS-B run that stopped after three iterations. After the redesign, SciPy's relative
  `diff_step` fell back to about 1.5e-8 because the transformed parameters start at zero, far
  below the household solve's reproducibility, so the Jacobian was mostly solver noise; an
  absolute step fixed it.
- **Evidence:** `LIFECYCLE_CALIBRATION_PLAN.md` (Background, Phase 6); CHANGELOG 0.6.0 (Fixed);
  [OG-USA#152](https://github.com/PSLmodels/OG-USA/pull/152).
- **When:** 2026-06 to 2026-09.

### A household-only solve at fixed prices as the inner loop

- **Lesson:** (solving-tuning.md, The tuning loop) when tuning household parameters, re-solve only
  the households at fixed prices, transfers and bequests, and return to general equilibrium in an
  outer loop with warm starts.
- **What happened:** `partial_equilibrium_ss` re-solves every type's Euler equations at the prices
  of an OG-Core steady state in well under a second serially (against 1,028 seconds for a full
  solve with five Dask workers). The outer loop re-solves the equilibrium warm-started (10-20
  seconds against about 150 seconds cold) and damps the parameter update. The final run: 7 passes,
  30 minutes, parameter changes 5.7, 1.9, 0.20, 0.089, 0.014, 0.0049, 0.0024. The parameter
  tolerance was loosened to 0.01 because `beta` and `chi_b` wander along a ridge that does not
  move the moments. Baseline and reform (35% corporate rate) transitions at the calibrated values
  converged in about 8 minutes each with Euler errors near 3e-12.
- **Evidence:** `ogusa/calibrate_lifecycle.py`; `LIFECYCLE_CALIBRATION_PLAN.md` (Phases 2, 5, 6);
  `examples/validate_lifecycle_time_path.py` at c225f85.
- **When:** 2026-09.

## og-country-calibration/references/validation-dashboard.md

### Wealth data: the SCF's top and bottom, and what "wealth" means

- **Lesson:** (validation-dashboard.md, Where the data come from) say which wealth concept and
  which survey years the wealth moments use; the choice moves group shares by more than any
  tuning will.
- **What happened:** the SCF excludes the Forbes 400 by design, so studies add them back
  ([OG-USA#47](https://github.com/PSLmodels/OG-USA/issues/47), open). With the ten default groups
  the SCF 2019 top bin rests on about 87 households and the bottom-quarter share is negative
  (−0.005). An open PR defines wealth as net worth with negative holdings set to zero (and allows
  subtracting foreign assets); on SCF 2019 and 2022 that moved the bottom group's share from
  −0.003 to 0.034 and the top-1% group's from 0.361 to 0.243
  ([OG-USA#157](https://github.com/PSLmodels/OG-USA/pull/157)). The moment data (CPS and SCF
  extracts) are checked into the repo with a module that computes them
  ([OG-USA#150](https://github.com/PSLmodels/OG-USA/pull/150)), so the targets do not change
  when a website does.
- **Evidence:** `LIFECYCLE_CALIBRATION_PLAN.md` (On J); `ogusa/compute_moments.py`,
  `ogusa/wealth.py` at c225f85; the PRs and issue named.
- **When:** 2021 to 2026-09.

### Docs that describe an older calibration

- **Lesson:** (validation-dashboard.md, Keeping numbers in docs true to the run) generate the
  docs' parameter values from the JSON; prose typed by hand goes stale.
- **What happened:** at c225f85 the macro chapter gives `g_y` 3%, `gamma` 0.35, `zeta_K` 0.1,
  initial debt 0.78 (2019) and transfers from the FY2017 OMB tables, against JSON values of
  0.0197, 0.38, 0.5 and 1.017 from FRED; the tax-function chapter calls DEP the default (the JSON
  uses HSV); the earnings chapter describes `J` = 7 (the JSON has 10). The exogenous-parameters
  table, by contrast, is built from the JSON by script since
  [OG-USA#146](https://github.com/PSLmodels/OG-USA/pull/146).
- **Evidence:** `docs/book/content/calibration/macro.md`, `tax_functions.md`, `earnings.md`,
  `exogenous_parameters.md` and the JSON at c225f85.
- **When:** read 2026-12-15.

## og-country-ogcore-update/SKILL.md

### OG-USA's ogcore migrations: renamed parameters, (T, S, J) demographics, nested pension arrays

- **Lesson:** (og-country-ogcore-update SKILL.md, Steps) an ogcore release can break a country's
  JSON without touching its code; pin while migrating, then raise the floor and re-test.
- **What happened:** ogcore 0.11.13 rejected the JSON with "Unknown field: AIME_num_years"
  ([OG-USA#119](https://github.com/PSLmodels/OG-USA/issues/119); OG-ZAF hit the same). ogcore
  0.13.0 added `eta_RM`, which OG-USA had to supply at its own `J` even with no remittances
  ([OG-USA#126](https://github.com/PSLmodels/OG-USA/pull/126)). ogcore 0.18.0 changed demographic
  objects to (T, S, J); a pin to ≤0.17.0 was proposed
  ([OG-USA#154](https://github.com/PSLmodels/OG-USA/pull/154),
  [OG-USA#155](https://github.com/PSLmodels/OG-USA/issues/155)) and
  [OG-USA#153](https://github.com/PSLmodels/OG-USA/pull/153) migrated: `income_percentiles` from
  `lambdas` in both `get_pop_objs` calls, `omega_SS` summed over J for `get_e_interp`, and the
  demographic arrays regenerated. Release 0.6.2 raised the floor to ogcore 0.21.0 and nested
  `tau_payroll` and `alpha_db` one level deeper to match it. At c225f85 the floor and the lock are
  ogcore 0.21.0, while OG-Core's newest tag was v0.25.4 when this was read.
- **Evidence:** `pyproject.toml`, `uv.lock`, CHANGELOG (0.2.1, 0.5.0, 0.6.2) at c225f85; the
  issues and PRs named; OG-Core tags.
- **When:** 2024-07 to 2026-10.

## og-pr-tests/references/country-test-patterns.md

### A filer switch at zero shipped for six months: no test pinned it

- **Lesson:** (country-test-patterns.md, Rules that come from these repos) a new parameter added to
  the packaged JSON gets a pin test with its meaning; a fast test that the baseline collects
  income-tax revenue would have caught this.
- **What happened:** `income_tax_filer` = 0 entered with
  [OG-USA#146](https://github.com/PSLmodels/OG-USA/pull/146) (2026-04-04) and left with
  [OG-USA#162](https://github.com/PSLmodels/OG-USA/pull/162) (2026-10-13). The changelog says the
  value "results in no tax revenue". The tests at c225f85 (`test_calibrate.py` and others)
  construct objects and check types; none reads `income_tax_filer` or checks revenue. A preference
  calibration ran in between (see "Preferences tuned while income taxes were switched off").
- **Evidence:** `tests/` at c225f85 (no match for "filer"); CHANGELOG 0.6.2;
  [387be22](https://github.com/PSLmodels/OG-USA/commit/387be22dba5bd0c8c3dffc463ea7b88ab804cec1).
- **When:** 2026-04 to 2026-10.

## og-solver-diagnosis/references/failure-taxonomy.md

### Reforms that hang after re-estimating tax functions

- **Lesson:** (failure-taxonomy.md, L. Slow steady state from parameters re-sent to workers, and O.
  Stall or slowdown from Dask's memory manager) when a reform hangs after its tax functions are
  estimated, suspect the size of what is sent to the workers before the model.
- **What happened:** the example's baseline solved in about 53 minutes; the reform estimated its
  tax functions, printed "Sending large graph of size 224.31 MiB", made its output folders and hung
  ([OG-USA#128](https://github.com/PSLmodels/OG-USA/issues/128)). The same hang returned in 2025
  ([OG-USA#142](https://github.com/PSLmodels/OG-USA/issues/142), open), where the reporter
  suspected that the memory passed to each worker doubles for reforms. Earlier work set
  `threads_per_worker=1` and fewer workers for memory
  ([OG-USA#102](https://github.com/PSLmodels/OG-USA/pull/102),
  [OG-USA#103](https://github.com/PSLmodels/OG-USA/pull/103)).
- **Evidence:** the issues and PRs named; CHANGELOG 0.1.6.
- **When:** 2024-04 to 2025-10.
