# Households and demographics

Contents
- Model dimensions and the age convention
- Earnings across ages and income groups (the e matrix)
- Demographics: the country code and the data source
- The data window sets long-run population growth
- The two population breaks and the run's tolerance
- Income gradients in fertility and mortality
- Pensions
- The income scale (mean_income_data)
- Hours of work by age (chi_n)
- Transfers by age along the transition (eta, eta_RM)
- Family support and consumption by age
- Preferences: sigma, the subsistence floor, Frisch, bequests
- Values from cross-country tables
- Values from cross-country tables

Sections follow the lesson parts and tags described in SKILL.md. Confirm parameter names, defaults
and valid ranges in your ogcore's `default_parameters.json`.

## Model dimensions and the age convention

**Principle.** OG-Core's dimensions (`starting_age` 20, `ending_age` 100, `S` 80 one-year periods,
`J` 7 groups with shares `lambdas`, `T` 320) serve most countries; changing `starting_age` or `S`
re-derives every age-indexed input (`e`, `chi_n`, `eta`, tax-function ages, retirement). With
one-year periods, model row `s` is completed age `starting_age + s`, and every by-age target uses
that convention. Legal ages map the same way: OG-Core pays pensions from row
`round((R − starting_age)·S/80) − 1`, completed age `R − 1`.

**Warnings.** A target labelled one year off shifted every by-age fit. [ETH]

**Check.** The by-age targets are aligned on the same ages; `J` and `lambdas` match the earnings
data's groups; a legal age entered as a parameter gives the intended row.

## Earnings across ages and income groups (the e matrix)

**Principle.** `e` carries the country's own age shape and its own spread across groups, measured
on one income concept, the same as the reference matrix you start from.

**Examples**, best first.
1. Age shape from the National Transfer Accounts' labour income by age, country against the
   reference country, same variable and type, normalised over ages 20 to 64, the ratio capped where
   both are near zero; group spread from income shares by group (for example the World Inequality
   Database's pre-tax shares). The NTA data come through a web form, not an API; the ETH and JPN
   cases show working fetches. [ETH, KOR, JPN]
2. The reference matrix with one exponential tilt, `e·exp(a·e)`, with `a` solved so the tilted
   matrix's Gini relative to the reference's equals the country's Gini relative to the reference
   country's. Several repos implement it (`get_e_interp`, US anchor 41.5, World Bank income
   concept). It keeps the reference country's age profile. [PHL, IDN, BRA]
3. The reference matrix unchanged, said plainly.

**Warnings.**
- A consumption Gini set against an income Gini understates inequality. [ETH]
- Where hours are calibrated, `e` is earnings per hour: labour income per person divided by hours
  per person by age before taking the ratio, or hours count twice, in `e` and in `n`.

**Check.** One income concept on both sides; `factor` is solved in the steady state, not set.

## Demographics: the country code and the data source

**Principle.** Demographics come from `ogcore.demographics` (UN fertility, mortality and the
immigration residual); the one country input is the UN M49 code, kept in one named constant used at
every call site.

**Warnings.**
- Files copied from a sibling kept the sibling's code twice in one repo (history: ETH). A test
  that asserts the literal code ("231", "608"), not only that the call uses the constant, catches
  it.
- Without UN API access (a token; how to supply one: og-run), ogcore falls back to the
  EAPD-DRB/Population-Data archive, which covers a set list of countries: a new country missing
  from it fails with an error that names the country code, not the cause.
- ogcore refetches the series on every call, which is slow and makes the endpoint fail
  intermittently; cache the processed arrays.

## The data window sets long-run population growth

**Principle.** `get_pop_objs` holds fertility, mortality and immigration at `final_data_year`
forever, so the window sets long-run population growth, and with it `pb*`, saving and the whole
steady state. The window runs to the last usable year of the projection.

**Warnings.**
- On an ageing country a two-year window more than doubled the long-run population decline.
  [JPN, KOR]
- The last usable year is one before the last year of data you have (immigration is inferred from
  the year after), and the fallback archive can end earlier than the API. Too late a year fails
  far from the cause (in the builds seen, an `UnboundLocalError` in `pop_rebin`).

**Check.** The model's `g_n_ss` against the growth the UN projection itself implies; a value well
outside it is a short window, not a demographic fact. The year is a named constant with its reason.

## The two population breaks and the run's tolerance

**Principle.** The transition's population has two bookkeeping breaks: where the rates freeze (the
last data year), and at `fixper = int(1.5·S)`, where ogcore swaps in the stationary population in
one period. They show as resource-constraint errors in those periods and are kept out of the
tuning. Check whether your ogcore phases the population into the stationary one (`get_pop_objs`'
signature and the code around `fixper`); a local phase-in removed most of the error. [KOR]

**Examples**
1. **Your ogcore's `get_pop_objs` accepts `fixper`** (check the signature): hold the population
   from a period by which it has settled, such as the last period of the time path. On one model
   the break disappeared and every period before the last solved to a few parts in a million
   [ETH] (history: ETH).
2. **It does not:** keep the break out of the tuning and report it [KOR].

**Warnings**
- A sibling's JSON carried an `RC_TPI` a hundred times the default with no record of why. [PHL,
  KOR, JPN]
- **A long data window brings the freeze closer.** The population starts settling only when the
  rates stop changing, at the last data year. With projections to 2100 and a start in the 2020s,
  `int(1.5·S)` falls about 45 years later, too soon for a population still changing: a young
  country with no break on a short window had one with the UN projections [ETH] (history: ETH).
- **The held distribution is the steady state's.** ogcore takes the steady-state age distribution
  from the population at `fixper` and adjusts immigration to hold it still, so moving the freeze
  moves the long-run age structure and long-run net immigration; age-by-year allocations that
  follow the population (`eta`, `eta_RM`) then run to the new freeze. Whatever was tuned or built
  on the old solution needs checking again. [ETH] (history: ETH)

**Check.**
- The years between the last data year and `fixper`, and the change in the age shares in the
  period before the freeze (or their distance from the stable distribution of the final rates).
- The stored rates reproduce the stored population,
  `omega[t+1, s+1](1 + g_n[t]) = omega[t, s](1 − rho[t, s]) + imm_rates[t, s+1]·omega[t, s+1]`, to
  about 1e-15 except at the break periods.
- A loosened `RC_TPI` (OG-Core's default is 1e-4) comes with a table: the error at each break, at
  the last period, the largest elsewhere and in the first ten years, re-tabulated after any
  calibration change.

## Income gradients in fertility and mortality

**Applies when** your ogcore's `get_pop_objs` accepts `income_percentiles`, `fert_gradient`,
`mort_gradient` and `infmort_gradient` (check the signature), and the country is inside the
gradients' coverage.

**Principle.** Measured gradients across income percentiles (fertility by age, adult mortality,
infant mortality), with the model's own `lambdas` as the percentiles, in the units your ogcore
expects.

**Examples.** [EAPD-DRB/Demographic-Gradients](https://github.com/EAPD-DRB/Demographic-Gradients),
whose `AGENTS.md` maps each ogcore input to a file, states the unit conversions and lists the
traps; it is the maintained source of these rules. [JPN]

**Warnings.** High-income countries are outside its general gradient's income range: leave them
unset and say so. A missed unit conversion is a silent 100-fold error. Fertility entered by age
keeps the timing gap between rich and poor.

## Pensions

**Principle.** The pension system the country has, in its currency. `pension_system` offers
US-style Social Security (the default), Defined Benefits, Notional Defined Contribution, Points
and hybrids; `mean_income_data` sets the currency scale (The income scale, below),
`avg_earn_num_years` the averaging rule, `alpha_db` the accrual rate of a defined-benefit scheme.

**Applies when** the scheme is maturing: the steady state is a mature system, so steady-state
outlays are scored against the scheme's long-run actuarial projection and the first year against
today's spending. Where the first year runs well above today's, phasing `alpha_db` in as a path has
worked better than cutting the mature value; re-fit any `alpha_G` path after. [KOR, THA] Take the
phase-in length from the covered groups' life expectancy at pension age, from the model's own
mortality, not from a sibling model [PHL] (history: PHL).

**Warnings.**
- Left at the defaults, the model applies the US benefit formula to US-dollar earnings; `alpha_db`
  defaults to 0, which pays nothing. A pension result from an uncalibrated port is arithmetic, not
  evidence.
- Old-age replacement rates leave out survivors' and disability pensions, which the single pension
  block pays too, and `alpha_db` is sensitive to the productivity growth behind the earnings
  averaging. [JPN]
- In a high-denomination currency `factor` runs to millions: `mean_income_data` in thousands or
  millions keeps the factor seed inside its validator (at most 500,000), with the income-tax scale
  rescaled to match (taxes-informality.md). A seed exactly at the cap was clipped. [KOR, IDN, ETH]

- Pension spending lines mix benefit types: a social-security fund's total benefits include
  survivors', disability, maternity and sickness benefits, and its retirement line can include lump
  sums. OG-Core's pension block pays from the retirement age, so benefits paid before it belong in
  transfers; say which benefits the target holds [PHL] (history: PHL).
- One `tau_payroll` on every group charges contributions where there is no benefit. Where coverage
  differs by lifetime-income group, `tau_payroll` and `replacement_rate_adjust` take a value per
  year and group (T × J): contributions and benefits by coverage, and in the Social Security system
  a benefit ceiling through `replacement_rate_adjust` by group [PHL] (history: PHL).

**Check.** Outlays against public pension spending as a share of GDP, not against the replacement
rate entered; pension outlays enter the budget identity (fiscal-consistency.md).

## The income scale (mean_income_data)

**Principle.** `mean_income_data` sets `factor`, which turns model income into the country's currency
wherever a currency amount enters: the income-tax schedule, pension formulas and ceilings. In the
baseline OG-Core sets `factor` to `mean_income_data` over the model's population-weighted factor
income per person, `r_p·b + w·e·n` (no transfers, pensions or remittances); check `SS.py` in your
build. The data counterpart is the same concept: GDP per adult times the model's own household
factor income over GDP at market prices, from the latest solved steady state, recomputed each
tuning round. Then put the converged value in code, so the packaged JSON reproduces it and a test
pins it. [PHL, ETH]

**Warnings.** Household or family income from a survey is the wrong unit: with several adults per
family it put one model's currency scale about 41% high [PHL]. GDP per adult alone runs high by
the model's income share, about 20% on one model [ETH] (history: PHL).

**Check.** The ratio is stable between the last two rounds, and the model's output per person times
`factor` matches the data's GDP per adult.

## Hours of work by age (chi_n)

**Principle.** `chi_n` makes the model's hours per person by age follow the labour force survey
(employment rate × hours of the employed; the model has no participation margin). The profile
matters, not only the total.

**Examples.** Rescale each age's `chi_n` by the ratio of marginal disutility at the model's and the
target's hours, re-solve, repeat, warm-starting each solve from the last. Inside an open top age
band, the decline with age from a household survey's own age bands, anchored to the labour force
survey's level. [PHL, ETH]

**Warnings.**
- An old-age target extrapolated with labour income per person already contains the fall in pay
  that `e` applies again, so it asks for too few hours; with a low Frisch elasticity and a
  subsistence floor, the poorest households then work more as pay falls, and `chi_n` runs to its
  bound (10,000). Workarounds chained on top (an end to working life, special support, a raised
  cap) each broke the steady state or the transition (history: ETH). A workaround that converges
  is not therefore right.
- A right total can hide a model that works as much at 75 as the data do at 50. [PHL, JPN]
- OG-Core's packaged default rises about fourfold to the oldest age, and US-fitted values approach
  the bound only past 90. The bound at ages where the survey still shows substantial hours means
  something is missing: read it before scaling anything. Ages at the bound cannot reach the target;
  report the gap.
- If `chi_n` hits the bound at most ages, check units first. Scaling the earnings matrix by `k` is
  an exact normalisation only if every level parameter in model units scales with it: `chi_n` by
  `k^(1−sigma)`, `c_min` and the wealth-tax level parameters by `k`. Scaling productivity `Z` is
  not neutral (capital demand at the world rate uses a wage computed without public capital, and
  `Z` is capped). Confirm with one steady state that ratios are unchanged. [ETH]
- In a multi-industry model `chi_n` and `chi_b` also take a units conversion
  (og-multi-industry-calibration).

**Check.** Hours by age against the target at every age; an idea tested on one household's lifetime
solve from saved prices and on the transition before it is called done; if a second workaround is
needed on top of the first, stop and re-diagnose from the saved output (og-solver-diagnosis).

## Transfers by age along the transition (eta, eta_RM)

**Principle.** `eta` shares government transfers, and `eta_RM` remittances, across age and income
cells; households receive `eta·TR/omega`. The shares come from the country: program rules or
survey evidence where they exist, at least the country's own population, and say which.

**Warnings.**
- OG-Core's defaults are US population age shares times `lambdas`.
- With `eta` fixed, transfers per person move inversely with each cell's population share: where
  today's population is younger than the one `eta` was built for, the old are overpaid in the early
  decades, by five to over a hundred times in one case (history: ETH). Family transfers, also
  divided by the population, behave the same way.

**Examples.** If your ogcore accepts `eta` by year (`number_dims` 3 in `default_parameters.json`),
build it from each year's population.

**Check.** Transfers per person by age and group in the first years and a few decades into the
transition, not only the aggregate.

## Family support and consumption by age

**Applies when** many older people or young adults live on support from relatives, and your ogcore
has net family transfers (`hasattr(Specifications(), "phi_FT")`); without them, report the
consumption-by-age gap rather than forcing another parameter.

**Principle.** `phi_FT` by age and group makes consumption per adult by age follow a target,
netting to zero within each group. OG-Core's households start at `starting_age` and have no
children, so the target is each adult's consumption plus that of the children they support.

**Examples.** A survey that links children to parents. Where none exists, a cross-country model of
the NTA profiles (consumption by age predicted from log GDP per head at PPP and the old-age
dependency ratio), with children's consumption assigned to parents by fertility by age and spousal
age gaps; the ETH case cites one build. Where a survey exists, the cross-country model is a check.

**Warnings.** The NTA own-consumption profile hands young adults transfers that go to their
children.

**Check.** The target averages one over the base ages (for example 30 to 49); transfers sum to zero
within each group every year; consumption by age against the target, reported as a fit by
construction that treats every difference from the target as family support. [ETH]

## Preferences: sigma, the subsistence floor, Frisch, bequests

**Principle.** `sigma`, Frisch and the floor are sourced from evidence, not tuning levers: if fitting
hours or saving needs them moved, something else is missing. Patience is the one tuned preference
(macro-open-economy.md); `chi_n` is fitted to hours by age (above).

**Examples.**
- `sigma` near OG-Core's default (1.5; valid 1 to 2), inside the published range for the
  intertemporal elasticity (Havranek 2015).
- Where subsistence consumption is common, the floor `c_min` rather than a high `sigma` for
  everyone: only consumption above the floor enters utility, so the effective curvature is
  `sigma / (1 − c_min/c)`, high for the poor and near `sigma` for the rich. Source the floor (for
  example the cost of an energy-sufficient diet) as a share of consumption per person, in model
  units, capped at what the poorest group can afford at its lowest-consumption age; it rises with
  productivity (growth-adjusted units). [ETH]
- Frisch from bias-corrected micro evidence (about 0.25 for total hours: Elminejad, Havranek,
  Horvath and Irsova 2023), within OG-Core's valid range (0.2 to 0.62); a lower estimate (0.15 to
  0.16 in a low-income setting, Goldberg 2016) cannot be entered, so record the evidence and the
  value used.
- `chi_b`: OG-Core's default (80 for every group) is not calibrated; check old households' wealth
  by group against surveys (validation-dashboard.md).

**Warnings.**
- A high `sigma` for everyone with fast productivity growth made richer households borrow against
  future income and pinned patience at its bound; the floor fixed it. [ETH]
- A bequest weight that made the poorest group hoard wealth into old age broke a reform's
  transition; its wealth and transfers by age showed it. [ETH]
- Where saving is mostly precautionary (a household survey's credit and savings modules show it),
  patience stands in for a motive the model lacks; say so.

**Check.** Patience inside its valid range; the poorest group above the floor at every age and in
the first years; the effective curvature by group reported.

## Values from cross-country tables

**Principle.** A country's value in a cross-country table may be a direct estimate or a formula
applied to it, possibly outside the sample the formula was fitted on. An outlier against comparable
countries is a question, not a finding.

**Warnings.** A "country estimate" of the intertemporal elasticity that implied `sigma` above 19
was a fitted formula applied out of sample; it cost days and an OG-Core change that was then
dropped. Use the model's existing levers before drafting an OG-Core change to widen a bound. [ETH]

**Check.** The table's notes or method section; the value against the same table's neighbours.
