---
name: og-country-calibration
description: >-
  Helps with single-industry calibration work on an OG-Core overlapping-generations country model
  (OG-USA, OG-UK, PHL, ZAF, IDN, BRA, ETH or a new country): building, updating, reviewing or researching
  it. Use when setting or checking macro and open-economy parameters, the capital stock and capital
  share, the earnings matrix, demographics, preferences, pensions, initial wealth, taxes or
  informality; when porting the model to a new country or updating it to new data; when validating
  a steady state or transition against country data; or when writing a calibration PR.
  Multi-industry work is og-multi-industry-calibration; launching runs is og-run; a failing solve
  is og-solver-diagnosis.
---

# Calibrating an OG-Core country model

This skill helps with whatever calibration task the user sets: a new country, an update to new
data, a review, one block (taxes, demographics, the capital stock), or research on a calibration
choice. It gives what has been learned across the OG-Core country models: how OG-Core uses each
input, the data and methods that have worked, the traps, and checks that tell a good answer from a
bad one. The user sets the task and decides the targets, the sources and when to stop. Read the
country's data, its repo and the installed ogcore first, then the history: the history's numbers
come from other countries and can anchor a judgment before the data are seen. Read the country's
own record too (its open pull requests, review notes, decision logs and earlier sessions' notes):
what looks new has often been found before, with a decision attached [ETH]. Say what was decided
and where the work stands, then decide, and bring the user each real choice with a
recommendation and its evidence.

Everything here comes from explorations (OG-PHL, ZAF, IDN, BRA, ETH, JPN, KOR, THA and others). None
is a reference implementation. Each lesson in the references gives the principle, when it applies,
the methods that have worked (examples, best first), the traps seen (warnings) and what a good
answer passes (check). A tag such as `[PHL]` records where a lesson was learned, not where it
applies; `(history: PHL)` points to the case, with its numbers and evidence, in
`references/lessons/PHL.md` (start from [lessons/INDEX.md](references/lessons/INDEX.md); source in
Model-tools [`docs/og-lessons/`](https://github.com/EAPD-DRB/Model-tools/tree/main/docs/og-
lessons)). A tag on the country you are working on is a claim to verify on its material, not a
finding. Parameters appear, get renamed or change shape between ogcore releases: check each name,
default and valid range in your ogcore's `default_parameters.json`.

## Running the model

These steps are fragile: a slip makes a result impossible to reproduce or compare, or spends hours
of compute. Follow them exactly.

- Install each model with OG-Core's installer, one copy per commit, and run the repo's example
  script unchanged from that copy's environment; tuning uses the repo's own tuning script, and tests
  run in such a copy. A run outside this path does not count as evidence; to investigate, read its
  saved output.
- Solver settings live in the packaged parameters: Anderson (`TPI_outer_method = "anderson"`) with
  `nu` 0.2 or lower. One model job on the machine at a time.
- Respect cost limits: long campaigns, batteries of runs or full baseline-plus-reform runs that are
  not already part of the task the user agreed wait for the user's go; propose them with their
  expected run time. Before a rerun after a small change, state the effect you expect from the
  numbers that moved; often it shows the run is not needed [ETH] (history: ETH).
- Report with every result the repo, commit, ogcore version, script and whether it ran online.

Detail: [og-run-rules.md](references/og-run-rules.md) and the og-run skill.

## What a good calibration is

- **The baseline is the country's normal operation** in the start year (the latest year with data)
  under current, adopted policy; programs and forecasts are scenarios run against it
  (fiscal-consistency.md).
- **The packaged `og<xxx>_default_parameters.json` is the calibration.** `Calibration(p,
  update_from_api=False)` fetches nothing; an example that calls `update_from_api=True` when online
  can overwrite curated values. Read the example before trusting a hand-set value.
- **Every parameter is sourced, tuned to a named moment, or defaulted with a written reason.**
  Anything not set is OG-Core's default, mostly US values (`delta_annual`, `beta_annual`,
  `mean_income_data` in dollars, the US pension system, `cit_rate`, `eta`, `chi_b`, `chi_n`, the
  `initial_guess_*` seeds): diff the JSON against your ogcore's defaults to see what is
  unexamined (history: JPN).
- **One GDP basis** (market prices, one national-accounts vintage) for every ratio
  (validation-dashboard.md).
- **Effective, not statutory, quantities:** each rate is collections over the model's own base
  (taxes-informality.md).
- **One capital price basis:** the stock, investment and depreciation all private and at current
  national prices (macro-open-economy.md).
- **The model against the data, in the steady state and the first transition years,** fiscal rows
  first; remaining gaps are reported with their measured causes.

## How the work has gone well

Not a procedure: the order that has saved the most rework, and the reason for it. Adapt it to the
task; an update or a review touches only some of it.

- **Look for existing work first:** open PRs and branches touching the block, and the current
  solve's gaps with their sign. Existing work can turn a build into a review.
- **Write the equations before touching a parameter.** For each target moment, the model's closed
  form and every parameter in it ([method.md](references/method.md)). Convention names one lever per
  moment; the equations usually show several.
- **Settle sourced inputs before tuning, one decision at a time,** each logged with its source and
  the alternatives considered, starting with the national institution that owns the number. A
  choice made by another model or institution is evidence only with its reasoning. Then tune the
  dials (the income-tax scale, `tau_c`, the corporate factor, `p_wealth`, `tau_bq`, `r_gov_shift`,
  `zeta_K`, patience) against their own measured moments. Every dial is fitted against the inputs
  below it, so a later input change means retuning: after a tax change `zeta_K` moves; after a
  sourced input changes, the tax dials, then `zeta_K`, then patience.
- **Rank the gaps before tuning,** by what they drive, not by size alone. Gaps that move others
  (saving and investment, the foreign-capital path, the budget) come first; small deviations (a
  ratio a tenth of a point off, prices within 1%) are tidied once, at the end, so they are not
  retuned after every larger change [ETH] (history: ETH).
- **Each block has rungs from minimal to ideal:** use the highest the data support and say when
  you take a lower one. A documented fallback is a legitimate calibration; an undocumented
  placeholder is not.
- **Validate on the transition, not only the steady state.** The steady state hides a wrong
  starting point, a wrong demographic window and a budget that does not balance (method.md).
- **Stop when the remaining gaps are small or need a model the repo does not have;** say which
  gaps remain and why. Call diminishing returns when you see them.
- **Keep a lasting record:** a decision log with evidence, a warm-start seed from the first
  converged solve, tests that pin decided values, docs generated from the final run.

An update follows the same logic: start from what the repo ships, list what the new data change,
re-settle only those inputs, then one retune.

When a check fails, going back before moving on has saved the most time: if the packaged JSON fails
to solve on its own, the overrides just folded in are the first suspect; if the transition's
resource-constraint error is not small outside the known population breaks, triage it by period
(og-solver-diagnosis) before any tuning.

What a new country usually covers, and where each lives:

| Block | Points that have mattered | File |
|---|---|---|
| Bootstrap | replace every inherited value, the example made offline | bootstrap.md |
| Dimensions, demographics | the UN code as a named constant with a test; the window to the last usable year; `g_n_ss` against the UN projection | households-demographics.md |
| Earnings | the country's age shape and group spread, one income concept | households-demographics.md |
| Macro, open economy | start year, debt and debt abroad, world rate, `g_y` per hour, `r_gov`, remittances and aid, initial wealth, cash transfers only | macro-open-economy.md |
| Capital | private `K/Y` and `delta` at national prices; the capital share decided once | macro-open-economy.md |
| Taxes, budget | effective rates by instrument; `alpha_G` started from the data, solved once, then set from the identity | taxes-informality.md, fiscal-consistency.md |
| Pensions, hours, transfers | pensions in local currency; `chi_n` on the survey's own ages; `eta` from the country | households-demographics.md |
| Preferences | `sigma`, a floor if relevant, Frisch, `chi_b` sourced; patience last, within the return bounds | households-demographics.md, macro-open-economy.md |
| Validation | dashboard, steady state and first years, first-year cohorts solved; a final solve of the packaged JSON with no overrides | validation-dashboard.md, method.md |

## Releasing work

Fragile, because it leaves the machine or changes what others build on: calibrate, edit and
commit locally freely; pushes and PRs wait for the user's go, asked separately; never merge. Keep
`uv.lock` and `.python-version` out of a calibration diff unless the change is the point. The
single-industry default keeps working; a multi-industry overlay ships as its own file.

## Reporting

Plain language: model against data in tables and figures, with the names the data use. Say what is
measured, what is assumed and what is a check; compute a mechanism from the saved output before
stating it. Every model number in docs and PRs comes from code, from the final run and the
packaged JSON, through the repo's existing tooling or the saved output; add new code only when the
user asks or nothing existing can produce the number, and say so first (validation-dashboard.md).
Internal labels (round names, "dials", "official run") stay out of reports. The
calibration PR is a fit report ([calibration-pr.md](references/calibration-pr.md)).

## Where to look

| File | For |
|---|---|
| [method.md](references/method.md) | The moment × lever table, finding every lever, decomposing a gap that will not close, why the transition matters |
| [bootstrap.md](references/bootstrap.md) | Copying a sibling repo for a new country |
| [macro-open-economy.md](references/macro-open-economy.md) | Start year, debt and debt abroad, the capital stock and its price basis, public capital, the capital share, `zeta_K`, world rate, `g_y`, `r_gov`, remittances and aid, initial wealth, patience, `alpha_T` |
| [households-demographics.md](references/households-demographics.md) | Dimensions, earnings matrix, demographics, pensions, hours by age, transfers by age, family support, preferences |
| [fiscal-consistency.md](references/fiscal-consistency.md) | The budget identity, the baseline fiscal stance and debt anchor, the closure, the fiscal path panel |
| [taxes-informality.md](references/taxes-informality.md) | Any tax rate, the corporate block, the income-tax form, informality, non-tax revenue |
| [validation-dashboard.md](references/validation-dashboard.md) | The dashboard, the GDP basis, reading output, the expenditure identity, numbers in docs |
| [solving-tuning.md](references/solving-tuning.md) | The tuning loop, spending runs while exploring, the environment |
| [calibration-pr.md](references/calibration-pr.md) | Writing the calibration PR |
| [provenance.md](references/provenance.md) | Tracing where an existing value came from |
| [og-run-rules.md](references/og-run-rules.md) | How to run the model |
| [lessons/INDEX.md](references/lessons/INDEX.md) | Your country has a feature another has dealt with: the cases by situation, with their evidence |

Helpers worth knowing (examples, not requirements; any source that measures the same concept will
do): EAPD-DRB/Population-Data (UN population data, OG-Core's fallback), EAPD-DRB/Demographic-Gradients
(fertility and mortality by income), the National Transfer Accounts (age profiles), the Penn World
Table (capital, labour share, returns), the World Inequality Database (income shares), the IMF's
fiscal and capital-stock data, the OECD Revenue Statistics, and a country repo's own tuning and
documentation scripts.

Related skills: og-run, og-solver-diagnosis, og-multi-industry-calibration, og-scenario-report. If
one is not available, do the job directly and say which skill would have covered it. When your
country teaches something new, record it as Model-tools' `docs/og-skills-maintenance.md` describes.

## The traps that cost the most

- **The budget does not balance at the debt target:** the transition runs away while the steady
  state looks fine (fiscal-consistency.md).
- **Statutory rates in effective slots:** `tau_bq`, payroll on top of the income-tax function
  (taxes-informality.md).
- **Capital on mixed price bases** (a PPP stock with national-price depreciation and investment), or
  total capital against the model's private `K` (macro-open-economy.md).
- **Tuning before the inputs are settled:** every later correction costs a retune.
- **Patience judged on the steady state where the population is far from stationary,** or pushed
  past the long-run return bound (macro-open-economy.md).
- **The wrong consumption series or GDP basis:** with a subsistence floor OG-Core's `C` leaves the
  floor out; score `C_i`, on market prices, and check that the expenditure shares add up
  (validation-dashboard.md).
- **`zeta_K` left at a placeholder, or used to close an investment gap:** tune it to the measured
  foreign-owned share, then check the foreign-investment flow in the first years against the
  balance of payments. A `zeta_K` that hits the stock can reverse the flow; where both cannot
  match, report both (macro-open-economy.md).
- **Wrong `initial_debt_ratio`:** invisible in the steady state, obvious in the first year.
- **Transfer shares fixed while the population ages:** the oldest are overpaid many times over;
  check transfers per person by age along the transition.
- **An old-age hours target extrapolated with an income profile:** the fall in pay counted twice;
  fit the survey's own ages.
- **A cross-country table value used out of sample:** check whether it is an estimate or a formula.
- **A consumption spike in the first years:** rule out unsolved first-year cohorts
  (og-solver-diagnosis) before blaming the initial wealth.
- **A short demographic window:** it sets long-run population growth silently.
- **Live data overwriting a curated value:** take curated parameters off the live path.
- **Remittances or aid left out where they matter:** a spurious trade surplus and a fiscal squeeze.

## Additions in OG-Core

Added in this repository's copy (not in Model-tools); the text above is unchanged.

- **Newest ogcore first.** Before calibrating, confirm the country repo targets the newest ogcore
  release; if not, run og-country-ogcore-update first, so calibration effort goes into the model
  people will run. New ogcore features can replace a workaround (pension systems, income-group
  rates, solver safeguards): check its CHANGELOG for them.
- **OG-Core's own history.** [og-core-history.md](references/og-core-history.md) distils OG-Core's
  issues, pull requests and CHANGELOG into what they settled about each block (parameters and
  units, demographics, earnings, preferences, tax functions, the fiscal closure, the open economy,
  firms, pensions, the solver), plus the open issues a calibrator should know about. Read the
  section for a block before deciding something there.
- **More countries.** `references/lessons/` adds `USA.md` (OG-USA: the microdata-rich reference
  calibration, and what data-poor countries can and cannot borrow from it) and new entries in
  `GBR.md`, `PHL.md`, `IDN.md`, `ZAF.md` and `ETH.md` from those repos' issue, PR and commit
  histories (read 2026-12-15). `lessons/INDEX.md` lists them by situation.
- **Tests with every code change.** A calibration PR that changes Python code or a packaged value
  adds tests (og-pr-tests): value pins for curated values, with their sources.
