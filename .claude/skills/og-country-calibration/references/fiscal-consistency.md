# Fiscal consistency and the near-term fiscal path

Contents
- The budget identity at the debt anchor
- The steady state hides a fiscal error; the transition shows it
- Revenue by instrument, before trusting the balance
- The baseline fiscal stance and the debt anchor
- The closure: tG1, tG2, rho_G
- The interest-growth differential
- The near-term fiscal path
- Spending as a path when outlays move
- An early spike points elsewhere

Sections follow the lesson parts and tags described in SKILL.md. Formulas follow OG-Core's
`fiscal.py`; confirm them in your ogcore. Ratios here are to the model's `Y`; compare with data on
one GDP basis (validation-dashboard.md).

## The budget identity at the debt anchor

**Principle.** Spending shares, transfers, public investment, pensions and revenue satisfy the
steady-state budget at `debt_ratio_ss`; government consumption comes from that identity, not from a
sibling or today's outturn.

```
pb* = (r_gov − g)·debt_ratio_ss,        g = e^{g_y}(1 + g_n_ss) − 1

G/Y = (revenue + aid + net FDC payments)/Y − (TR + I_g + pensions + UBI)/Y − pb*
```

Revenue is total tax revenue; aid is `alpha_FA`; net FDC payments (funded defined-contribution fund
to the government, possibly negative) are zero unless that pension system is on. Starting `alpha_G`
from the data, solving once, then setting it from the identity has worked.

**Warnings.** The steady-state closure sets `G` to whatever balances the budget, so a wrong input
does not stop the steady state from solving. An identity that omits public investment or pensions
overstates `alpha_G` by their share of GDP [PHL]; only the transition shows the error [JPN].
Cross-country expense series are not household transfers: the World Bank's "subsidies and other
transfers" includes grants to local governments and subsidies to state firms. Build `TR` from the
programmes that pay households (social assistance, and contributory benefits other than old-age
pensions) and keep the model general-government, so grants between levels of government drop out;
on one model `alpha_T` fell from 4.5% to 1.6% of GDP [PHL] (history: PHL).

**Check.**
- After every steady-state solve, rebuild `G/Y` from the saved output (`total_tax_revenue`,
  `foreign_aid`, `fdc_fund_revenue`, `fdc_fund_transfer`, `TR`, `I_g`, `agg_pension_outlays`, `UBI`,
  `D`, `r_gov`, `Y`) to four decimals; solved `G` is positive.
- Solved `G/Y` against the steady-state `alpha_G` entered: a gap no adopted plan explains is a
  fiscal error the transition will carry.
- The gap between solved `G/Y` and observed government consumption is about the country's primary
  balance less `pb*`, plus measurement differences: the consolidation the stable-debt steady state
  embeds. Name it in the docs. [PHL, ZAF]
- `alpha_I` is itself sourced.

## The steady state hides a fiscal error; the transition shows it

**Principle.** When the steady state solves but the baseline transition diverges or overshoots, the
budget identity is the first suspect, before any solver setting. On the transition `alpha_T` holds
throughout and `alpha_G` until `tG1`; only then does the closure move `G`. A real fiscal runaway is
not a convergence problem, and no damping or acceleration fixes it. [ZAF]

**Check.** Debt-to-GDP over the first `tG1` years of the baseline: a climb the adopted plan does not
have is a spending-revenue gap (or a near-term interest-growth gap; below). With a debt-elastic
premium on (`r_gov_DY`, `r_gov_DY2`), the climb feeds the premium and the path runs away.

## Revenue by instrument, before trusting the balance

**Principle.** Each revenue line is scored against collections by instrument: personal income tax,
corporate tax, consumption taxes (`tau_c` covers all indirect taxes, not VAT alone), payroll,
bequest and wealth taxes. Non-tax revenue has no OG-Core line: fold it into a named tax or net it
against spending, and state which (taxes-informality.md).

**Warnings.** A rate set too high, or a tax left over from a sibling, raises revenue that hides
spending above revenue, and the model looks stable until that tax is fixed. Switching a flat income
tax to a progressive one exposes such a gap, because progressive revenue moves more along the
transition; check the balance before blaming the tax form. [ZAF]

**Check.** Every nonzero tax parameter in the JSON maps to a collection line; a tax the docs call
zero is zero in the JSON.

## The baseline fiscal stance and the debt anchor

**Principle.** The baseline is the country's normal operation under current policy: outturns for
past years, the adopted budget, and the government's own medium-term plans where budgeted and
financed. Reforms are measured against how the country actually runs. A program not adopted as
policy, an international forecast or an aspirational target is a scenario; its documents are
sources of data.

**The debt anchor.** OG-Core needs a stable debt ratio in the long run; it is a modelling anchor,
not a claim that the country will consolidate. Candidates, in the order they have been preferred:
an anchor adopted in law or the medium-term framework (a fiscal rule); the ratio current plans
stabilise at; today's ratio. A program or lender anchor is a scenario. Say which you used.
[JPN, PHL, ZAF]

**Check.** For each path in the baseline, the document that commits the government to it (budget
law, medium-term framework); if there is none, it is a scenario. The debt is in a currency and on
terms that make a stable ratio meaningful; the `pb*` the anchor implies against the country's
recent primary balances.

## The closure: tG1, tG2, rho_G

**How OG-Core closes.** The closure moves only `G`. For `t < tG1`, `G = alpha_G·Y`; for
`tG1 ≤ t < tG2`, `G` closes a fraction `rho_G` of the gap between debt and `debt_ratio_ss` each
year; from `tG2`, it holds debt at the anchor. `TR` follows `alpha_T·Y` throughout (or the baseline
level under `baseline_spending`) and becomes the residual only when `budget_balance` is on.
Defaults: `tG1` 20, `tG2` 256, `rho_G` 0.1. With an FDC fund, the fund pays its whole reserve to the
government at `tG1 − 1`.

**Principle.** `tG1` covers the years of adopted plans and makes the hand-over believable: by `tG1`
the `alpha_G` path is near `pb*`, so the closure does not impose a consolidation the country has
never made. This is a judgment; state it.

**Check.** The primary balance's largest one-year move after `tG1` against the largest sustained
consolidation in the country's record (excluding one-off years). If it is larger, lengthen the
path to `pb*` before `tG1` or lower `rho_G`. [PHL] (history: PHL)

## The interest-growth differential

**Principle.** Both legs of `r_gov − g` are checked before accepting the `pb*` they imply: `r_gov`
against the treasury's effective real rate (interest paid ÷ average debt, less inflation on the GDP
deflator); `g` against the country's own recent and planned growth.

**Warnings.** A model differential hotter than the country's inflates `pb*` and pushes consistent
spending below real spending; a cross-country wedge or a stagnant growth window are the usual
causes (macro-open-economy.md). [ZAF, PHL]

## The near-term fiscal path

**Principle.** In the steady state debt equals the anchor chosen; only the transition starts from
the measured debt, and next year's data can falsify the path. A fiscal path panel (debt, primary
balance, revenue and public investment over the first ten to fifteen years against outturns and
adopted plans) is built with the steady-state dashboard and ships in the docs, generated from the
run, sources in the caption.

**Warnings.**
- `initial_debt_ratio` is gross debt at the end of the year before the start year, on the same
  basis and debt concept as `r_gov` and `debt_ratio_ss`; a wrong value is invisible in the steady
  state and obvious in the first year of the panel. [JPN]
- Primary balance right, debt wrong: the gap is interest and growth. Compare the model's near-term
  real `r_gov` and growth with the plan years' own, and report the cause or set a near-term rate
  path. [THA]

**Check.**
- Primary balance from `TPI_vars.pkl` on the data's concept (usually including grants):
  (`total_tax_revenue` + `foreign_aid` + `fdc_fund_revenue` − `fdc_fund_transfer` −
  `total_primary_government_outlays`)/Y.
- Revenue against the plan's revenue line, with one stated concept bridge (general government
  accrual against central government cash) held constant.
- Axis limits show the whole model path; each path's minimum and maximum reported with their years.

## Spending as a path when outlays move

**Applies when** the adopted plan consolidates gradually, or pensions or other outlays change a lot
over the transition: where today's primary balance is below `pb*`, a flat identity value makes the
model consolidate in year one, years ahead of the plan, or run surpluses that pay debt far below the anchor before the closure starts.
[PHL, KOR]

**Examples.** `alpha_G` as a path for `t < tG1`:

```
alpha_G(t) = [revenue(t) + aid(t) + net FDC(t) − TR(t) − I_g(t) − pensions(t) − UBI(t)]/Y(t) − pb_plan(t)
```

with each term from a baseline run's own paths and `pb_plan` on the model's concept (grants
included). Where the plan is a debt path, OG-Core's timing gives
`pb_plan(t) = (1 + r_gov,t)·d(t) − (1 + g_t)·d(t+1)`, with `d(t)` debt at the start of year `t` over
that year's GDP (published ratios are end of year), `g_t` the model's own growth in levels,
`e^{g_y}(1 + g_n[t])·Y(t+1)/Y(t) − 1` with the saved, detrended `Y` (not the trend `g` above), and `r_gov,t` from the baseline
run. This avoids bridging the plan's revenue concepts to the model's. Beyond the plan's years, hold
at `pb*`.

**Check.** The baseline's primary balance follows the plan year by year and debt stays inside the
plan's band; the steady state is unchanged (the closure ignores `alpha_G` there). Re-fit after any
change to the initial-wealth condition, which moves the revenue path.

## An early spike points elsewhere

A one-to-two-year pulse in consumption or consumption-tax revenue at the start of the baseline is an
initial-condition problem, not fiscal dynamics: the start cohorts' solution (og-solver-diagnosis)
and the initial-wealth condition (macro-open-economy.md) come first, and fiscal parameters are not
tuned against it.
