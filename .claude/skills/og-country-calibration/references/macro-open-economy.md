# Macro and open-economy block

Contents
- The start year
- Government debt: measured start, chosen anchor
- Debt held abroad
- The capital stock: private, and on one price basis
- Public capital
- The capital share
- Foreign capital (zeta_K), gross or net
- The world interest rate
- Growth of productivity (g_y)
- The government's interest rate
- Remittances and aid
- Initial household wealth
- Patience (beta_annual)
- Cash transfers (alpha_T)

Sections follow the lesson parts and tags described in SKILL.md. Parameter names and formulas follow
OG-Core; confirm each in your ogcore (`default_parameters.json` gives descriptions, defaults and
valid ranges). The `K/Y` closed form used below is in method.md.

## The start year

**Principle.** The start year is the latest year the calibration observes, not a projection year:
the anchors (initial debt, remittances, collections, the capital stock) are then observations.

**Warnings.** A start one year past the data turns observed levels into extrapolations and makes
the packaged initial debt the wrong year's. Changing the start year regenerates the demographics
and everything derived from them. [PHL]

**Check.** For each anchor, say whether it is observed or extrapolated in the start year;
`initial_debt_ratio` is the debt at the start of that year.

## Government debt: measured start, chosen anchor

**Principle.** `initial_debt_ratio` is a measurement; `debt_ratio_ss` is a modelling anchor
(choosing it: fiscal-consistency.md). One debt concept throughout, paired with the interest paid on
that same concept.

**Applies when** the government also holds large financial assets (a funded pension reserve, a
sovereign fund): OG-Core's government has no assets beyond any funded-pension fund it models. Gross
debt with the assets and their income left out has worked; expect solved `G/Y` below the data by
about that income. Keep the income out of `alpha_FA`, which is foreign aid and also enters the
resource constraint. [KOR]

**Check.** A jump in the debt ratio is real deterioration, not a valuation effect of a currency
move.

## Debt held abroad

**Principle.** `initial_foreign_debt_ratio` is the measured foreign share of the debt stock;
`zeta_D`, the foreign share of new issues, is normally set equal to it, or to a projected
medium-term flow where the recent flow is a crisis outlier. In the steady state the foreign share
equals `zeta_D` by construction: an input, not a moment to score.

**Applies when** much public debt is owed to official lenders abroad on concessional terms, and
your ogcore models debt contracted abroad at its own rate (`hasattr(Specifications(),
"alpha_D_ext")`).

**Examples.** That debt as its own stock at its own real rate (the foreign-currency rate less
foreign inflation, plus expected real depreciation), with market debt, `debt_ratio_ss` and `zeta_D`
covering the rest; a decision on what happens after the sustainability analysis's last year (held
at a share of GDP with a rate below growth, it is a permanent inflow from abroad). [ETH]

**Warnings.** Without its own rate, concessional debt earns the household return and the interest
paid abroad is overstated several times over (history: ETH).

**Check.** Interest paid abroad on public debt against the balance of payments.

## The capital stock: private, and on one price basis

**Principle.** OG-Core has one good, so capital, investment and depreciation are consistent only at
one set of prices, and its `K` is private. The `K/Y` target, `delta_annual` and the investment
share are therefore all private and all at current national prices, the prices of the national
accounts' shares:

```
private K/Y = total K/Y − public K/Y
delta       = (total CFC − government CFC)/Y ÷ private K/Y
delta_g     = government CFC / public capital     (parameter delta_g_annual)
```

**Examples.** A net stock at current national prices over GDP at current prices: the national
accounts' own stock table, or a cross-country source with national-price detail (the Penn World
Table's main-table stock is at PPPs; its national-price stock is in the capital-detail file).
Public capital in nominal terms over nominal GDP, from the national accounts or the IMF's
investment and capital stock dataset (national-currency series).

**Warnings.**
- PPP and national-price ratios differ by up to a third, in either direction, because capital
  goods' relative price differs across countries and over time. Compute the PPP ratio only to show
  how much the choice matters. [ETH, KOR, ZAF]
- A devaluation revalues the national-price stock at replacement cost: average several years, or
  say why one year is used.
- If the national-price ratio implies an implausible return, look first at depreciation on another
  basis, resource rents or product taxes left in the capital share, private against total capital,
  and pre-tax against after-tax returns. A sibling's PPP choice that "matched" the return evidence
  rested on offsetting errors of this kind (history: ETH).
- Scoring OG-Core's private `K` against total capital sends patience after a gap that is not there.
- In a slow-growth economy `(g + delta)·K/Y` makes depreciation nearly the only source of
  investment demand, so OG-Core's 0.05 default (a US value) sets investment. [JPN]

**Check.** On one basis, steady-state investment `(e^{g_y}(1+g_n) − 1 + delta)·K/Y` is close to the
measured private investment share (a trend in the relative price of capital goods opens a gap
here), and the return on capital is plausible (the capital share, below); all use the same `K`.
After a rebasing, every stock and flow is on one GDP basis.

## Public capital

**Principle.** `initial_Kg_ratio` is the measured public stock (nominal, as above). The steady state
follows OG-Core's law of motion,

```
K_g/Y = (1 − infra_investment_leakage_rate)·alpha_I / (e^{g_y}(1 + g_n) − (1 − delta_g))
```

so a measured stock far above it (a state-built boom) starts high and depreciates. The inefficiency
of public investment belongs in one place: the leakage rate and the measured stock carry it; the
output elasticity `gamma_g` comes from estimates of the return to public capital and is not
discounted again.

**Warnings.**
- Inefficiency counted in both the leakage and the elasticity discounts public capital twice. [ETH]
- The working-paper and published versions of a standard elasticity differed: cite the published
  one (history: ETH).
- A nonzero `gamma_g` needs a nonzero `initial_Kg_ratio` (the validator rejects it otherwise), and
  with `epsilon` ≤ 1 OG-Core drops `gamma_g` from production wherever the public stock is zero,
  including the steady state when `alpha_I` is zero.

## The capital share

**Principle.** `gamma = 1 − labour share − gamma_g`, with the labour share on the model's GDP basis
(validation-dashboard.md: a share of market-price GDP converts to the model's `Y`). It is a
measured property of the economy, decided once before tuning; it is not a lever for a `K/Y` gap.

**Applies when** much of the economy is informal or agricultural (mixed income is booked as
capital), or natural-resource rents are large: adjust the labour share for self-employment income
and take the rents out.

**Examples.** A range with a centre from non-circular evidence: the direction of the
self-employment bias, the country's institutions (for example state-owned land), and the return
check below. Gollin's adjustments are the usual starting point; which one fits depends on whether
employee pay represents the self-employed. [ETH, THA]

**Warnings.**
- An unadjusted labour share overstates capital in informal economies; a share moved to fit `K/Y`
  chases the wrong lever and can push `r` below the world rate. [ETH, THA]
- A curated `gamma` on the live-data path can be overwritten: with `update_from_api=True` a
  refreshed `1 − labour share` replaces it. Curated values belong off the live path, not behind a
  flag. [ETH]

**Check.**
- The labour share the model implies, `1 − gamma − gamma_g` at `epsilon` 1 where public capital is
  positive, against the data on the same basis.
- The return on capital against evidence of the same kind. Pre-tax evidence (PWT `irr`,
  Caselli-Feyrer) against the model's pre-tax return, `gamma·Y/K − delta` plus the public-capital
  rent before tax. PWT's `irr` divides capital income net of depreciation (nominal GDP less labour
  income less natural-resource rents) by the net stock at current national asset prices, and covers
  all fixed capital, public included. After-tax evidence (FDI income over the FDI stock) against
  the owners' return OG-Core pays, `r + (1 − tau_b)·MPK_g·K_g/K` (`aggregates.get_r_p`), never
  against `r_p`, which also averages in government debt at `r_gov`.

## Foreign capital (zeta_K), gross or net

**Principle.** `zeta_K` is the share of excess capital demand that foreigners fill; no dataset
measures it. It is tuned to one moment, the foreign-owned share of private capital `K_f/K` from the
international investment position, once gross or net is decided. Net exports are a check.

**Gross or net.** OG-Core has `K = K_d + K_f` with `K_d = B − D_d` (plus funded-pension balances
where that pillar is on): households hold domestic capital and domestic government debt only. So
`K_f/K` is the gross foreign-owned share: inward direct and portfolio equity, over GDP, over private
`K/Y`. `K_f` is not clamped, so a negative value reads as a net creditor position, but the model has
no household foreign assets. Calibrating to gross, checking the sign of the country's net position
and stating what is missing (its foreign portfolio and that income) has worked. [JPN, KOR]

**Warnings.**
- A placeholder (0.9, or OG-Core's 0.10 default left untouched) shows as a foreign share far from
  the data; at high values `K_d` can turn negative and OG-Core floors it ("K_d has negative
  elements") while `K_f` keeps the unfloored value, breaking the capital split.
  [PHL, BRA, ZAF, JPN]
- A higher `zeta_K` buys investment only as foreign-owned capital, arriving as a first-year jump and
  paid the owners' return: not a lever for an investment gap. [ETH]
- **Tuned to the first-year stock, `zeta_K` can reverse the flow.** Foreign-owned capital is
  `zeta_K` times the gap between the capital firms would use at the world interest rate and what
  domestic savers own; that gap closes as domestic wealth grows and the domestic return falls toward
  the world rate, so a larger `zeta_K` raises the first-year stock and enlarges the outflow that
  follows. On one model foreign investment was negative in every year against measured FDI inflows
  of 2% of GDP, and separate inflow and outflow shares would not have fixed it, since the gap
  itself closed within a few years [ETH] (history: ETH). In a multi-industry model the gap also
  moves with the industry mix. Where stock and flow cannot both be matched, say so and report both.
- With `zeta_K` at 1, OG-Core sets `r` to the world rate.

**Check.** Solved `K_f/K` against the target, re-tuned after any tax or sourced-input change, since
domestic saving moves the share at a fixed `zeta_K` [PHL]; with it, foreign investment and the
current account in the first years against the balance of payments.

## The world interest rate

**Principle.** The world rate is the return foreign capital requires. At high `zeta_K` it sets `r`,
so an unsourced default decides the interest rate. [JPN]

**Examples.** An open, investment-grade economy: the world risk-free rate plus the sovereign
spread. A near-closed or distressed one (no spread for a sovereign in default or restructuring):
the benchmark (OG-Core's 0.04), with country risk carried by a low `zeta_K` and the debt premium.
Say which you used and why.

**Applies when** your ogcore can pay foreign-owned capital the world rate
(`foreign_capital_paid_world_rate` on): the rate is then also what foreigners are paid, so it is
measured, not chosen. The realised real return on every claim the foreign-owned share counts,
debt claims included (intercompany loans, private loans and bonds) as well as equity: their
investment income in the balance of payments over the previous year-end investment-position stocks,
inflation taken off the interest part only, over recent years. [PHL] (history: PHL)

**Warnings.** If a high-saving creditor's domestic return at the data's `K/Y` is at or below the
world rate, no `zeta_K` gives a positive gross share. Keeping the sourced rate and `K/Y`, setting
`zeta_K` from an openness prior with a reason and reporting the miss has worked. [ZAF, KOR]

**Check.** The world rate sets the sign of `K_f`: above the solved domestic return, capital flows
out at any `zeta_K`. Solve and confirm the sign the target needs. With foreign capital paid the
world rate, compare the model's payments on it with the balance-of-payments income on the same
claims, both net of the inflation part of interest.

## Growth of productivity (g_y)

**Principle.** `g_y` is labour-productivity growth per hour over a window chosen with a reason,
consistent with the growth the debt anchor assumes (GDP growth ≈ `g_y` + `g_n_ss`).

**Examples.** Real GDP over persons engaged times average hours (for example from PWT); a window
after a structural break, before the latest shock, without unrepeatable booms. Where the anchor
rests on a plan built on a medium-term recovery, that recovery's productivity growth (medium-term
GDP growth less `g_n_ss`).

**Warnings.** Steady-state hours per worker are constant, so a falling-hours trend measured per
worker understates productivity growth; a stagnant window paired with a stabilisation anchor is
internally inconsistent and debt will not hold. [JPN, ZAF]

**Check.** The window is a named constant with its rationale; hours-per-worker and participation
trends are both stripped or both kept; long-run GDP growth in the model matches the growth behind
`debt_ratio_ss`.

## The government's interest rate

**Principle.** `r_gov = max(r_gov_scale·r − r_gov_shift + r_gov_DY·D/Y + r_gov_DY2·(D/Y)²,
r_gov_floor)` multiplies the whole stock, so it is the average effective real rate: interest paid
÷ debt, less expected inflation, from the treasury's own reports. Keeping the cross-country slope
and setting the shift to that rate has worked. Where real rates are negative, `r_gov_floor` (if
your ogcore has it) goes below that rate.

**Debt-elastic premium.** Centred on the anchor `D̄`, the quadratic is zero in the steady state and
prices any departure of debt from it, below as well as above: `r_gov_DY = −2·r_gov_DY2·D̄` and
`r_gov_shift = base − r_gov_DY2·D̄²`. Where the premium is evaluated on total debt including debt
contracted abroad, centre it on the long-run total.

**Warnings.** The cross-country intercept over-predicted what treasuries pay by 0.5 to 3 points; a
marginal or ten-year yield is new-issue cost, not the average; a clipped negative rate moves `pb*`
and so spending. [ZAF, PHL, JPN]

**Check.** Solved steady-state `r_gov` equals the effective rate; a reported `r_gov` equal to
`r_gov_floor` means the floor clipped it; a live-data refresh does not rewrite the shift.

## Remittances and aid

**Applies when** remittances or aid are material: without them a low-income economy shows a
spurious trade surplus and a fiscal squeeze.

**Principle.** Remittances are household income from abroad; aid to the government goes in
`alpha_FA`. Both are on one GDP denominator, and remittances reach households in proportion to
who actually receives them.

**How OG-Core uses them.** Remittances start at `alpha_RM_1·Y`; until `tG1`, `get_RM` compounds
them by `(1 + g_RM)/(e^{g_y}(1 + g_n))`; from `tG1` they blend linearly toward `alpha_RM_T·Y`,
which holds from period `tG2 − 1` and in the steady state. Before `tG1`,
`g_RM[t] = e^{g_y}(1 + g_n[t−1]) − 1` holds remittances constant in model units, a path regenerated
with the demographics. `g_RM` is in model growth units, not a nominal currency growth rate.
Households receive `eta_RM·RM/omega` with your own population.

**Examples.** Level: personal remittances (BPM6). Distribution, best first: survey evidence on who
receives remittances by income group and age; at least the country's own `omega_SS` × `lambdas`.
[PHL]

**Warnings.**
- A central bank's headline ratio is often the narrower cash series, about a point of GDP lower.
- OG-Core's default `eta_RM` (identical to the default `eta`) is US population age shares times
  `lambdas`; with a young population it hands old households several times the average.

**Check.** Remittances over GDP along the transition stay where intended; the receiving share by
income group matches the survey.

## Initial household wealth

**Principle.** The first households start with the wealth the country actually holds, in level and
shape. Where your ogcore allows it, `initial_wealth_ratio` (household wealth over GDP in the first
year, valid 0.8 to 7) and `initial_hhwealth_dist` (each age and group's share, an `S×J` matrix of
cell totals summing to one) carry it. Unset, OG-Core scales the steady-state profile so starting
wealth equals steady-state wealth: a windfall for the first households when today's population is
younger than the stationary one, a confiscation when older.

**The level.** The model holds `B = K_d + D_d`, so the capital-side measure fits it:

```
(private K/Y) × (1 − foreign-owned share) + (domestic-held share of debt) × D/Y
```

Household balance sheets are a cross-check; they usually run lower because they undercount real
property. Write down which you used. [ETH, PHL, ZAF]

**The shape, examples.** The National Transfer Accounts' asset income by age, split across groups
by the steady-state split. With no data, the shape households choose in the first period of the
transition, fed back part of the way each round at life-cycle ages only (the oldest cohorts'
savings are mostly bequests), until start and first period agree; report the gap that remains and
keep the shape smooth across any age cutoff. [PHL, ETH] (history: PHL)

**Warnings.**
- Loans that state enterprises owe abroad are neither government external debt nor foreign direct
  investment; uncounted, they sit in household wealth. Treating such enterprises as part of the
  state, or adding the loans to the foreign capital target (OG-Core then pays them the owners'
  return), are the options seen. [ETH]
- Asset income is not wealth: it is credited to household heads, and older people earn more on
  what they own (land rents, family businesses), so an asset-income shape overstates their wealth
  against a wealth survey. A survey reports wealth by household: spread it over everyone of the
  head's age, and say so, since crediting it to the head alone raises the old-age level. [PHL]
- A one-to-two-year consumption spike in ages 60 and over, an investment collapse and a debt
  paydown signal a wrong initial condition; rule out unsolved start cohorts first
  (og-solver-diagnosis). Reform-minus-baseline tables hide it, since both share the start.
- Any `alpha_G` path was fitted against the old revenue path: re-fit it afterwards. [PHL]

**Check.**
- Solved first-year wealth over GDP equals the target, and the outer-loop distance falls; if it
  stalls with the level anchored inside the loop, compare with the level fixed before the solve.
  [KOR]
- Minimum household consumption is positive, and the start cohorts' first-order conditions hold
  (og-solver-diagnosis, class M): builds without the start-cohort fix leave them out of the
  reported Euler error, and the constraint checker only logs a warning. [KOR]
- The first-year foreign-owned share `K_f(0)/K(0)` against the investment position; it is not
  targeted, and where model `K/Y` exceeds the data, measured wealth and the measured foreign share
  cannot both hold. [PHL]

## Patience (beta_annual)

**Principle.** Patience sets how much households save; today's returns are nearly fixed by the
capital share, depreciation and the measured stock. It is fitted to a saving moment within the
bounds the return evidence sets, and stops at a bound rather than crossing it.
- The saving moment: private `K/Y` in the steady state where the population is near stationary and
  the stock reliable; where starting wealth is measured and the population is far from stationary,
  private consumption and investment in the first transition years. (history: PHL)
- The bounds: the owners' long-run return on capital stays within the return evidence; for a
  capital-importing economy, foreign-owned capital stays non-negative in the steady state (a net
  creditor: see the world rate).

Return evidence describes today; applying it to the long run is a judgment, so state it as one. A
binding bound means `beta_annual` held there as a documented constant and the saving gap reported
with its measured causes.

**Warnings.**
- Fully matching first-year investment needed a long-run return below the return evidence [ETH];
  where the bounds allow it, matching the first years is right [PHL]. Tuned to a long-run firms'
  return at the world rate, patience saved far less than the national accounts show; judged on
  the first years within the bounds, it closed most of the gap (history: ETH, JPN).
- A fit that wants patience above one, at its lower limit or past a bound is a signal, not a
  setting: high curvature with fast productivity growth, a target the bounds cannot reach, or
  group targets (wealth shares by income) that one discount factor per group cannot carry. Keep
  such targets as checks.
- OG-Core's default (0.96 for every group) is not a country's value; leaving it is a choice to
  document.

**Check.**
- One transition probe at a candidate value, reading the first years against the data: where
  starting wealth differs from what households at that patience want to hold, the first years move
  far more than the steady state.
- `beta` is one of many levers on `K/Y` (method.md); list them before moving it, and re-ask after
  any change to `gamma`, `delta` or `g_y`.

## Cash transfers (alpha_T)

**Principle.** `alpha_T` is cash transfers only. Health, care and education provided in kind are
government consumption, in `alpha_G`.

**Examples.** Social spending split into cash and in kind from OECD SOCX or the national
social-security accounts. [JPN]

**Warnings.** In-kind spending in `alpha_T` hands households income they do not have and inflates
consumption.
