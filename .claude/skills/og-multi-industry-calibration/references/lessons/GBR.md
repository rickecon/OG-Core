<!-- Copied from EAPD-DRB/Model-tools docs/og-lessons/GBR.md (b9c3ead) with additions made in OG-Core on 2026-12-15.
     Edit here, then copy the lessons folder to og-multi-industry-calibration
     (see .claude/skills/README.md). -->

# United Kingdom (GBR): lessons behind the OG skills

What happened behind lessons in the OG skills that come from OG-UK (PSLmodels/OG-UK). The skills
teach the method; these are one country's choices, kept here so the skills stay general. They
record what was true when written; check the repo before relying on any of them.

Where the links point: PSLmodels/OG-UK `main` at 29f0992 (read 2026-11-26), file
`oguk/industry_params.py` and its test `oguk/tests/test_industry_params.py`. The single-industry
entries (all sections after the multi-industry one) were read at the same commit (29f0992,
2026-10-09) on 2026-12-15, with the repo's git history and its issues and pull requests; "the
JSON" there is `oguk/oguk_default_parameters.json`, and "the API" is `oguk/api.py`. OG-UK's
single-industry history: a 2021-2022 build on OpenFisca-UK (renamed PolicyEngine-UK in 2023)
that mostly ran on US values, then a rebuild from February 2026 on the PolicyEngine API with UK
fiscal and structural parameters, then a series of fixes in 2026 to the marginal rates, the
dependencies and the transition checks.

Contents (by the skill file each entry backs; search a file for its `###` headings)
- og-multi-industry-calibration/references/inputs.md
- og-country-calibration/references/bootstrap.md
- og-country-calibration/references/taxes-informality.md
- og-country-calibration/references/households-demographics.md
- og-country-calibration/references/macro-open-economy.md
- og-country-calibration/references/fiscal-consistency.md
- og-country-ogcore-update/SKILL.md
- og-solver-diagnosis/references/failure-taxonomy.md

## og-multi-industry-calibration/references/inputs.md

### Productivity (Z): a unit-free residual, pinned by a test

- **Lesson:** (inputs.md, Capital by industry and productivity, Units) with `gamma` differing by
  industry the residual depends on the units of K and L; shares of each aggregate are scale-free;
  test the invariance.
- **What happened:** `_sector_tfp` converts K and L to shares of their own aggregates before the
  aggregator (Cobb-Douglas or CES), so `Z` does not depend on whether they are in pounds or
  thousands of jobs, then normalises the value-added-weighted mean of `Z` to 1 (not the last
  industry). `test_sector_tfp_is_unit_invariant` rescales K and L and checks `Z` is unchanged.
- **Evidence:** `oguk/industry_params.py` (`_sector_tfp`) and
  `oguk/tests/test_industry_params.py` at 29f0992.
- **When:** read 2026-11-26.

### Capital by industry: net capital stocks from the national accounts

- **Lesson:** (inputs.md, Capital by industry and productivity, Examples) where the national
  accounts publish net capital stocks by industry, use them.
- **What happened:** OG-UK takes ONS "Capital stocks and fixed capital consumption" (net capital
  stock at current replacement cost by SIC 2007 section, 2022), workforce jobs by industry (JOBS02)
  and value added from the Blue Book. Its capital shares are ONS income-approach shares shrunk
  toward the UK mean (about 0.35) for solver stability.
- **Evidence:** `oguk/industry_params.py` docstring and constants at 29f0992.
- **When:** read 2026-11-26.

### What the table does not identify: epsilon by industry from published elasticities

- **Lesson:** (inputs.md, What the table does not identify) `epsilon` is 1 unless the country has
  estimates by industry.
- **What happened:** OG-UK sets `epsilon` by industry from the literature (Chirinko 2008; Knoblach
  et al. 2020): energy 0.5, construction 0.7, trade and transport 1.0, information and finance 1.2,
  real estate 0.4, business services 1.3, public and other 0.9, manufacturing 0.8.
- **Evidence:** `_EPSILON` in `oguk/industry_params.py` at 29f0992.
- **When:** read 2026-11-26.

## og-country-calibration/references/bootstrap.md

### Inherited US values: what OG-UK carried until 2026

- **Lesson:** (bootstrap.md, De-siblinging a bootstrap copy) audit every inherited value, and
  remember that deleting a parameter from the country JSON does not remove it: OG-Core's default,
  which is US-shaped, takes its place.
- **What happened:** OG-UK's first JSON (2021) carried US values: `debt_ratio_ss` 2.0,
  `initial_debt_ratio` 0.78 and `alpha_T` 0.09 (the figures in OG-USA's macro chapter), `alpha_G`
  0.05, the US Social Security bend points, and the US `e` and `lambdas` that were OG-Core's
  defaults. The February 2026 rebuild replaced the fiscal values with ONS and OBR numbers and
  removed "9 US-specific Social Security parameters (AIME/PIA)" from the JSON, which leaves
  OG-Core's US defaults in force, together with OG-Core's default `pension_system`, "US-Style
  Social Security". At 29f0992 `e` and `lambdas` are still the US ones
  ([OG-UK#79](https://github.com/PSLmodels/OG-UK/issues/79), open), `zeta_D` 0.4 and `zeta_K` 0.1
  are OG-Core defaults ([OG-UK#67](https://github.com/PSLmodels/OG-UK/issues/67), open), and
  `chi_b` is 80 for all seven types.
- **Evidence:** [4ee55ef](https://github.com/PSLmodels/OG-UK/commit/4ee55ef5201efa5b338fec713627cdd5f0487699)
  (first JSON);
  [a3b59e4](https://github.com/PSLmodels/OG-UK/commit/a3b59e48109ddc43ce5d75a21ef55a3f032dac8f)
  (rebuild; commit message lists the removal); the JSON at 29f0992.
- **When:** 2021-06 to 2026-02; read 2026-12-15.

## og-country-calibration/references/taxes-informality.md

### Tax functions from PolicyEngine-UK: the pipeline

- **Lesson:** (taxes-informality.md, The income-tax form) a microsimulation model gives
  effective rates by person; record the dataset, the model version, the income definitions and
  every cleaning rule with the estimates, because each one moves the fit.
- **What happened:** `_get_micro_data` runs a PolicyEngine-UK simulation on the Enhanced FRS
  (since policyengine-uk 2.89, the `populace_uk_*` datasets) for each of three budget-window
  years, and keeps adults only. Labour income is employment plus self-employment income; capital
  income is dividends, private pensions, property income and savings interest (only savings
  interest was used before February 2026, mean £148 against £1,057 of dividends and £2,915 of
  pensions). The ETR is income tax plus National Insurance over market income, clipped to
  [−1, 1.5]. Cleaning sets zero capital income to a random £5-100 (OG-Core's filter drops capital
  income below £5, which removed about 75% of UK records), keeps ETRs at or below 0.65 and above
  their 5th percentile, and the same for the MTRs; it kept about 57,000 of 92,000 records against
  21,000 with OG-Core's own cleaning. The fit is GS by differential evolution, pooled over ages by
  default (four age brackets or each age are options), one set per year.
  `mean_income_data` is the weighted mean market income per adult (58,645 in the JSON), a
  per-person unit where OG-USA's is per tax unit.
- **Evidence:** `oguk/api.py` (`_get_micro_data`, `_clean_tax_data`, `_estimate_tax_functions`,
  `calibrate`) at 29f0992;
  [8673765](https://github.com/PSLmodels/OG-UK/commit/86737652bef4a99f2cf544326b8ab54163e30a42).
- **When:** 2026-02; read 2026-12-15.

### The tax-function form: DEP would not solve, linear understated reforms, GS fitted

- **Lesson:** (taxes-informality.md, The income-tax form) move from a model that solves to the
  full one a step at a time, and judge a form by the direction and size of a known reform, not
  only by whether it solves.
- **What happened:** in 2021-2022 the model solved with OG-Core defaults, with the UK JSON, with a
  linear fit and with GS, but not with DEP
  ([OG-UK#26](https://github.com/PSLmodels/OG-UK/issues/26),
  [OG-UK#43](https://github.com/PSLmodels/OG-UK/issues/43)); `initial_guess_r_SS` was moved to
  get solves on some machines ([OG-UK#50](https://github.com/PSLmodels/OG-UK/pull/50),
  [OG-UK#53](https://github.com/PSLmodels/OG-UK/pull/53)). On the linear fit a cut in corporation
  tax from 19% to 15% moved GDP by about 0.1-0.3%, which the person who ran it found small
  ([OG-UK#52](https://github.com/PSLmodels/OG-UK/issues/52)). In 2026 DEP gave flat ETRs near 6%
  against actual rates of 8-36%, and a 1p basic-rate change produced output swings near 20% as
  the optimiser landed in different minima; GS (three parameters) gave the right direction. MTR
  parameters estimated separately also jumped between minima (one parameter from 0.65 to 0.04
  for a 1pp change), so the API reuses the ETR parameters for both MTRs, since the GS marginal
  rate is the derivative of the GS average rate. The engine's MTRs therefore enter only through
  the cleaning filters ([OG-UK#80](https://github.com/PSLmodels/OG-UK/issues/80); an opt-in flag
  to fit them is in [OG-UK#82](https://github.com/PSLmodels/OG-UK/pull/82), open). The JSON still
  says `tax_func_type` "DEP"; the API overrides it with "GS".
- **Evidence:** the issues and PRs named;
  [8673765](https://github.com/PSLmodels/OG-UK/commit/86737652bef4a99f2cf544326b8ab54163e30a42),
  [26c41f8](https://github.com/PSLmodels/OG-UK/commit/26c41f86b26e78598f5c42b85e0d2ab75d88cdd9);
  `oguk/api.py` (`_build_specs`) and the JSON at 29f0992.
- **When:** 2021-07 to 2026-02.

### Marginal rates from the microsimulation: five silent bugs and the test that pins them

- **Lesson:** (taxes-informality.md, Effective rates size reforms) test finite-difference
  marginal rates against a band you can compute by hand (for UK basic-rate earners, 20% income
  tax plus 8% employee NICs); a wrong MTR rarely raises an error.
- **What happened:** the bugs found, in order. Universal Credit's childcare element gave 39
  households very negative MTRs when a £1 rise put every adult in work; MTRs were then clipped
  ([OG-UK#33](https://github.com/PSLmodels/OG-UK/issues/33)). Net income was measured as total
  income less income tax, missing NICs and the UC taper; it became HBAI household net income
  (df43418). Combining a reform policy with the perturbation policy silently dropped the reform's
  parameters, so reform MTRs were computed at baseline rates; before the fix a 1pp basic-rate rise
  showed an 11.5% output change, after it −0.12% (26c41f8). From policyengine-uk 2.89 the £1
  perturbation of `employment_income` reached only about 20% of records, because the dataset's
  values had moved to another variable. And the household change in net income was not divided
  among the adults, so `1 − Δnet` was negative for multi-adult households and clipped to zero:
  80% of £25-35k earners had a labour MTR of 0.000; after the fix their median was 0.279 and the
  all-adult mean rose from 0.080 to 0.247
  ([OG-UK#69](https://github.com/PSLmodels/OG-UK/pull/69)). A fixed policy name also let the
  engine reuse cached simulations across code changes. #69 added a test that the mid-band labour
  MTR median lies in [0.20, 0.45], which fails under both silent modes.
- **Evidence:** the issues and PRs named;
  [df43418](https://github.com/PSLmodels/OG-UK/commit/df434183c85e2f2fb5252a66319a91df8d457840),
  [26c41f8](https://github.com/PSLmodels/OG-UK/commit/26c41f86b26e78598f5c42b85e0d2ab75d88cdd9);
  `oguk/tests/test_get_micro_data.py` (`test_labor_mtr_bites_for_midband_earners`) at 29f0992.
- **When:** 2021-11 to 2026-08.

### National Insurance: employee NICs in the ETR, employer NICs as a statutory payroll rate

- **Lesson:** (taxes-informality.md, Payroll tax) a payroll tax that is already in the estimated
  ETR stays out of `tau_payroll`; one that is not needs an effective rate, and `frac_tax_payroll`
  should report the payroll share.
- **What happened:** OG-UK's ETR numerator includes employee NICs, but the API fills
  `payroll_tax_liab` with zeros, so `frac_tax_payroll` is computed as 0 and all NIC revenue is
  reported as income tax (the JSON's 0.47 path is overwritten). Separately the JSON sets
  `tau_payroll` = 0.15, the statutory employer rate from April 2025, which OG-Core charges on all
  labour income on top of the tax function, while the statutory rate applies only above the
  employer threshold. An open PR adds a flag to compute `frac_tax_payroll` from person-level NICs
  and keeps NICs inside the ETR, since OG-Core's ETR is a combined income and payroll schedule and
  the UK NIC schedule is not flat ([OG-UK#80](https://github.com/PSLmodels/OG-UK/issues/80),
  [OG-UK#82](https://github.com/PSLmodels/OG-UK/pull/82)). Compare PHL.md "Payroll is additive on
  top of the ETR function" and USA.md "Payroll tax inside the tax function".
- **Evidence:** `oguk/api.py` (`calibrate`, `_estimate_tax_functions`), `oguk/macro_params.py`
  (`get_uk_tax_rates` comments) and the JSON at 29f0992; OG-Core `ogcore/tax.py` (`T_P`).
- **When:** 2026-02; read 2026-12-15.

### Other taxes set as effective rates to match OBR revenue

- **Lesson:** (taxes-informality.md, Revenue OG-Core has no line for) and (The bequest tax) set
  each instrument to an effective rate and fold taxes OG-Core lacks into the nearest instrument,
  saying which.
- **What happened:** to bring model revenue to about 40% of GDP (OBR, November 2025) OG-UK set:
  `cit_rate` 0.27 (the 25% main rate plus about 2pp for business rates; the 2022 JSON had 19%
  rising to 25%, [OG-UK#51](https://github.com/PSLmodels/OG-UK/pull/51)); `tau_c` 0.19 (VAT at
  about 10% effective plus excise and other indirect taxes); `tau_bq` 0.08 (the 40% inheritance
  tax after the nil-rate band and reliefs); `p_wealth` 0.025 as a proxy for council tax (about
  1.7% of GDP), stamp duty and capital gains tax; and `delta_tau_annual` 0.05 to match economic
  depreciation "so business tax revenue is positive". The comments in `get_uk_tax_rates` give
  the sources; that function is used by `scripts/refresh_calibration.py`, not by the API, which
  reads the JSON.
- **Evidence:** `oguk/macro_params.py` (`get_uk_tax_rates`), the JSON, CHANGELOG 0.3.0 at
  29f0992;
  [a02b0fb](https://github.com/PSLmodels/OG-UK/commit/a02b0fb24201a01d3975ea4a8ca8b4070834d657).
- **When:** 2026-02.

## og-country-calibration/references/households-demographics.md

### Pensions: retirement_age 46 is an age, not a model period

- **Lesson:** (households-demographics.md, Pensions) `retirement_age` is an age in years; OG-Core
  subtracts `starting_age` itself. Check the period it produces.
- **What happened:** the JSON has `retirement_age` = [46], dating from the first JSON in 2021.
  The 2026 refresh script labels it "46 (age 66)", and `macro_params.get_uk_tax_rates` comments
  "In model periods: 66 - starting_age(20) = 46". OG-Core's parameter description is "Age at which
  agents can collect" benefits, and `parameters.py` computes the retirement period as
  `(retirement_age - starting_age) * S / 80 - 1` (the same in v0.17.0, the version OG-UK's pin
  admits), so with `starting_age` 20 UK households start collecting at about 46. As read on
  2026-12-15 this has not been raised in OG-UK's issues or PRs.
- **Evidence:** the JSON, `oguk/macro_params.py` and `scripts/refresh_calibration.py` at 29f0992;
  [4ee55ef](https://github.com/PSLmodels/OG-UK/commit/4ee55ef5201efa5b338fec713627cdd5f0487699);
  OG-Core `ogcore/parameters.py` and `default_parameters.json` (`retirement_age`) at v0.17.0.
- **When:** 2021-06; read 2026-12-15.

### Pensions: a US system scaled to UK spending with one factor

- **Lesson:** (households-demographics.md, Pensions) validate pensions against pension spending as
  a share of GDP, and fix the system before scaling it; a scalar that matches the total can hide
  a wrong age or a wrong formula.
- **What happened:** with US PIA brackets (90%, 32%, 15%) pension outlays came to 15.9% of GDP;
  with `alpha_T` at 0.15 (all social protection) mandatory spending exceeded revenue and `G` went
  negative. The fix set `replacement_rate_adjust` = 0.35 "to match UK state pension spending
  (~5.5% of GDP)" and cut `alpha_T` to non-pension transfers (0.04, then 0.06). The system is
  still OG-Core's US-style one with US default bend points, and the retirement age reads as 46
  (entry above), which may account for part of the 15.9%. Compare JPN.md "Pensions: validate
  against pension spending as a share of GDP".
- **Evidence:** [7c08e43](https://github.com/PSLmodels/OG-UK/commit/7c08e43824c3ad62913ffc4bb2d6d117399e967c)
  (commit message); the JSON (`replacement_rate_adjust` 0.35, `alpha_T` 0.06) at 29f0992.
- **When:** 2026-02.

### Demographics: immigration as a residual, and its UK data problems

- **Lesson:** (households-demographics.md, Demographics: the country code and the data source)
  net immigration backed out as a residual amplifies every inconsistency in the population,
  fertility and mortality data; check newborns and the oldest ages by hand.
- **What happened:** the 2021 build backed out immigration rates from Eurostat population totals
  (Eurostat stopped publishing UK migration by age after Brexit). Applying the latest fertility
  rates to earlier years left newborns 40,000 short, which the residual read as a 7% net
  immigration rate of babies against about 0.7%; actual births were used instead. Rates above 90
  reached 19% at age 99, from small denominators, and were replaced by the mean for 80-89; a
  three-year moving average removed spikes
  ([OG-UK#17](https://github.com/PSLmodels/OG-UK/issues/17)). The repo then moved to UN data
  ([OG-UK#57](https://github.com/PSLmodels/OG-UK/pull/57)) and in 2026 to OG-Core's
  `get_pop_objs` with country code 826 and a window from the start year to two years later
  (2026-2028 by default, UN projection years), giving `g_n_ss` = 0.0013. An open issue suggests
  ONS migration by single year of age, which shows the peak at 18-25 that the UN series smooths
  ([OG-UK#67](https://github.com/PSLmodels/OG-UK/issues/67)).
- **Evidence:** the issues and PRs named; `oguk/api.py` (`calibrate`) and the JSON (`g_n_ss`) at
  29f0992.
- **When:** 2021-05 to 2026-02.

### Earnings: US ability profiles under UK data, and the upgrade they block

- **Lesson:** (households-demographics.md, Earnings across ages and income groups) the ability
  types are a calibration block, not a default; their percentile cuts must come from the same
  distribution as `e`, and since ogcore 0.18 they also shape the demographic arrays.
- **What happened:** OG-UK's `lambdas` and `e` are OG-USA's (`J` = 7)
  ([OG-UK#79](https://github.com/PSLmodels/OG-UK/issues/79)). `calibrate()` calls `get_pop_objs`
  without `income_percentiles`; on ogcore 0.17 that is fine, but from 0.18 it returns J = 1 arrays
  that fail to reshape against `J` = 7
  ([OG-UK#76](https://github.com/PSLmodels/OG-UK/issues/76)). #79 proposes estimating `e` from
  UK microdata (HMRC Survey of Personal Incomes for the top, ONS ASHE for age shapes, the Enhanced
  FRS already loaded) and validating wealth against the Wealth and Assets Survey; OG-Core has no
  `e` estimator, so this lives in the country repo, as in OG-USA (USA.md "Earnings (the e
  matrix)").
- **Evidence:** the issues named; `oguk/api.py` (`calibrate`) and the JSON at 29f0992.
- **When:** 2026-08; read 2026-12-15.

## og-country-calibration/references/macro-open-economy.md

### Structural parameters from UK sources, openness left at defaults

- **Lesson:** (macro-open-economy.md, The world interest rate) and (Foreign capital) source each
  structural parameter to a national institution and record it; list the ones still at defaults.
- **What happened:** [OG-UK#66](https://github.com/PSLmodels/OG-UK/pull/66) set `frisch` 0.35
  (Blundell, MaCurdy and Meghir 1999), `g_y_annual` 0.011 (OBR potential output growth),
  `delta_annual` 0.065 (ONS capital consumption over the net stock excluding dwellings, 2022),
  `beta_annual` 0.965 for all types (to the household saving ratio) and `world_int_rate_annual`
  0.02 (the 10-year real gilt yield). The government rate is `r` less 2pp (`r_gov_scale` 1,
  `r_gov_shift` 0.02). `zeta_D` 0.4 and `zeta_K` 0.1 remain OG-Core's defaults; an open issue
  notes the UK's persistent current-account deficit of 3-4% of GDP and foreign holdings of about
  30% of gilts ([OG-UK#67](https://github.com/PSLmodels/OG-UK/issues/67)).
- **Evidence:** the JSON and `oguk/api.py` (`_build_specs` docstring) at 29f0992;
  [8cbf521](https://github.com/PSLmodels/OG-UK/commit/8cbf5210e09bfd5370271fe1da91395ec557daa7).
- **When:** 2026-03 to 2026-04.

## og-country-calibration/references/fiscal-consistency.md

### alpha_G set to the steady state's residual, separately in each scenario

- **Lesson:** (fiscal-consistency.md, The closure: tG1, tG2, rho_G) setting `alpha_G` to the
  steady state's `G/Y` makes the transition start consistently; doing it again for the reform
  makes the reform a tax-and-spend package from the first year.
- **What happened:** the fiscal targets follow the OBR November 2025 outlook: `initial_debt_ratio`
  and `debt_ratio_ss` both 0.95, the closure from `tG1` = 4 (2029-30, the fiscal rules' year) to
  `tG2` = 20 with `rho_G` 0.6. Before each transition the API solves the steady state and sets
  `alpha_G` to `G_ss/Y_ss` for the whole path; for a reform it repeats this with the reform's
  steady state. So a tax rise raises government spending in every year, not only after the
  closure starts; the 8-sector results reported that "Public and Other goes positive (more tax
  revenue -> government spending)" ([OG-UK#63](https://github.com/PSLmodels/OG-UK/pull/63)). The
  JSON's `alpha_G` (0.209, from the ONS) is overwritten each run.
- **Evidence:** `oguk/api.py` (`run_transition_path`, lines 1250-1291) and the JSON at 29f0992;
  [ea999c1](https://github.com/PSLmodels/OG-UK/commit/ea999c164221b0b5aaad1e30ffcc576da639095e).
- **When:** 2026-02; read 2026-12-15.

## og-country-ogcore-update/SKILL.md

### OG-UK pinned below ogcore 0.18; the blocker was a calibration gap

- **Lesson:** (og-country-ogcore-update SKILL.md, Steps) find the real reason for a pin before
  lifting it; it can be a calibration block the new release needs, not a bug.
- **What happened:** OG-UK pins `ogcore>=0.15.6,<0.18`, with a comment that 0.18 made
  `income_percentiles` effectively required in `get_pop_objs`. That assert was fixed in OG-Core
  0.18.1, and an open PR would floor at 0.18.1
  ([OG-UK#70](https://github.com/PSLmodels/OG-UK/pull/70)). An issue then claimed the cap excluded
  the sparse FOC Jacobian and Anderson acceleration
  ([OG-UK#73](https://github.com/PSLmodels/OG-UK/issues/73)); it was closed as wrong (both shipped
  before 0.18) and replaced by the real blocker, the J = 1 demographic arrays against `J` = 7
  ([OG-UK#76](https://github.com/PSLmodels/OG-UK/issues/76)), which needs UK ability types
  ([OG-UK#79](https://github.com/PSLmodels/OG-UK/issues/79)). When read, OG-Core's newest tag was
  v0.25.4.
- **Evidence:** `pyproject.toml` at 29f0992; the issues and PRs named.
- **When:** 2026-08; read 2026-12-15.

### The microsimulation is a dependency too: PolicyEngine pins and dataset names

- **Lesson:** (og-country-ogcore-update SKILL.md, Fragile steps) pin the microsimulation through
  the package that owns its data manifest, and test dataset resolution without the engine so a
  rename fails in CI.
- **What happened:** policyengine 4.3.0's data manifest matched only policyengine-uk 2.88.0, so
  OG-UK pinned that version (fb53661). Version 2.89 renamed the datasets
  (`enhanced_frs_*` to `populace_uk_*`), which broke the calibration for users of newer versions
  ([OG-UK#68](https://github.com/PSLmodels/OG-UK/issues/68)); #69 resolved dataset keys by year
  suffix, with unit tests for both schemes. A separate floor on policyengine-uk then let pip
  install rules that did not match the manifest (`uk_latest` reports the manifest's version, not
  the installed one), so OG-UK now depends on `policyengine[uk]>=5.0,<6`
  ([OG-UK#74](https://github.com/PSLmodels/OG-UK/issues/74),
  [OG-UK#77](https://github.com/PSLmodels/OG-UK/pull/77)). Neither PR could run a full calibration
  against the new versions in CI, which lacks the microdata.
- **Evidence:** `pyproject.toml` and `oguk/tests/test_get_micro_data.py` at 29f0992;
  [fb53661](https://github.com/PSLmodels/OG-UK/commit/fb53661e9cf44935d923800ab1382dd407ec0751);
  the issues and PRs named.
- **When:** 2026-04 to 2026-08.

## og-solver-diagnosis/references/failure-taxonomy.md

### A short T made a terminal resource-constraint error, and a loose tolerance hid the rest

- **Lesson:** (failure-taxonomy.md, I. Transition-path resource-constraint error, read by when it
  occurs) read the error by period before loosening `RC_TPI`; a scalar tolerance applies to every
  period, and a terminal error can come from `T` being short relative to `S`.
- **What happened:** to cut run time `T` went from 160 to 60 (aa2af22), below `S` = 80. The
  transition then failed with a resource-constraint error of about 0.109 at the last period, and
  the API set `RC_TPI` = 0.2 (20 times the validator's maximum of 0.01, assigned after
  `update_specifications`), which also waived interior errors up to 0.2
  ([OG-UK#72](https://github.com/PSLmodels/OG-UK/issues/72)).
  [OG-UK#75](https://github.com/PSLmodels/OG-UK/pull/75) measured four production paths: 6.7e-3
  at t = 0, about 1e-7 at t = 1, 6.3e-4 at t = 2, at most 3e-6 after, and 0.158 at t = T−1. The
  terminal gap comes from investment in T−1 formed against a steady-state capital stock and
  shrinks as `T` grows relative to `S` (4.4e-6 at T = 160, S = 40). #75 added a check after each
  solve: non-finite errors raise, t = 0 against 1e-2, the interior against 5e-3, the last period
  exempt. Its measurements also corrected the comment that all other periods were "well within
  1e-4".
- **Evidence:** `oguk/api.py` (`_build_specs`, `_check_interior_resource_constraint`) and
  `oguk/tests/test_resource_constraint.py` at 29f0992;
  [aa2af22](https://github.com/PSLmodels/OG-UK/commit/aa2af228ad8f0b20f3266bf8115f5812a5ced5d4),
  [ea999c1](https://github.com/PSLmodels/OG-UK/commit/ea999c164221b0b5aaad1e30ffcc576da639095e).
- **When:** 2026-03 to 2026-10.

### Anderson acceleration halved the single-industry transition

- **Lesson:** (failure-taxonomy.md, C. Oscillation / slow outer-loop convergence) before tuning
  `nu`, try OG-Core's Anderson outer loop and check that it reaches the same path.
- **What happened:** at OG-UK's shape (S = 80, J = 7, T = 60, M = 1, pooled GS, ogcore 0.17.0)
  damped Picard at `nu` 0.4 took 16 outer iterations (about 95 seconds) and Anderson 8 (about 47
  seconds), for both a baseline and a corporation-tax reform; the paths differed by at most 3.7e-5
  relative, inside `mindist_TPI`. The trust-region guard fired once per run and recovered. The API
  uses Anderson for one industry and keeps Picard for eight, where there was no evidence
  ([OG-UK#78](https://github.com/PSLmodels/OG-UK/pull/78)).
- **Evidence:** `oguk/api.py` (`tpi_outer_method`) and `oguk/tests/test_outer_method.py` at
  29f0992; [OG-UK#78](https://github.com/PSLmodels/OG-UK/pull/78).
- **When:** 2026-08.
