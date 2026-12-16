<!-- Copied from EAPD-DRB/Model-tools docs/og-lessons/INDEX.md (b9c3ead) with additions made in OG-Core on 2026-12-15.
     Edit here, then copy the lessons folder to og-multi-industry-calibration
     (see .claude/skills/README.md). -->

# Lessons by situation

Find the features your country shares with others, then read those countries' cases. Each line
names a country file and the heading of the entry in it (search the file for the heading). The
cases record what happened and the numbers; the method they back is in the skill.
Lines starting `og-core-history.md` point to a section of
[../og-core-history.md](../og-core-history.md), OG-Core's own issue and PR history.

Contents
- Economy and data
- Public finance
- Households and demographics
- Running, tuning and validating
- Multi-industry

## Economy and data

**Large informal or self-employed sector**
- ETH: Capital share (gamma): triangulate the labour share for an informal economy
- ETH: Informality: the maturity ladder: graded household non-compliance ("Option A")
- IDN: Informality: the maturity ladder: a structural two-sector demo ("Option B")
- BRA: Capital share (gamma): split mixed income per industry first
- BRA: Informality: the maturity ladder: BRA is at "narrative only"
- ETH: Capital share: inefficiency counted once, side implications checked, published sources

**Subsistence consumption, fast growth, thin credit markets**
- ETH: Preferences: a subsistence floor instead of a high sigma
- ETH: Patience: one discount factor to the long-run return when the state finances investment (superseded)
- ETH: Patience: as much saving as the return evidence allows, judged on the first years
- ETH: A cross-country table value was a formula applied out of sample
- ETH: The poorest group's bequest weight broke a reform

**Investment financed by the state or state enterprises**
- ETH: An investment gap: decompose it with the financing identity before choosing a lever
- ETH: State enterprises' foreign loans sit in household wealth unless counted
- ETH: Investment gap: the data side of the financing identity
- ETH: zeta_K tuned to the stock can reverse the flow
- ETH: Patience: one discount factor to the long-run return when the state finances investment (superseded)

**National accounts rebased, or ratios on a mixed GDP basis**
- PHL: GDP price basis: ratios to market-price GDP
- ETH: Capital stock on one GDP basis after a rebasing
- ETH: Capital stock at current national prices; public capital in nominal terms
- ZAF: Capital stock: a PPP stock with national-price depreciation

**Data newer than the model's start year, or fiscal years that differ from calendar years**
- PHL: start_year: a start one year past the latest data
- PHL: r_gov base wedge: news stories mislabel fiscal years
- KOR: The data window: the last usable year is one before the last data year
- ZAF: Opening debt: a previous-year stock needs the current year's GDP

**A high-denomination currency**
- KOR: Pensions: a high-denomination currency needs income in millions

**Starting from a sibling repo**
- KOR: De-siblinging a bootstrap copy: grep for the sibling and audit every inherited value
- KOR: De-siblinging a bootstrap copy: replace the sibling's example reform
- THA: (entries under og-country-calibration/references/bootstrap.md)
- JPN: The mental model: anything you do not set stays American
- ETH: Bootstrap from OG-ZAF: inherited spending shares and a rand income scale
- GBR: Inherited US values: what OG-UK carried until 2026
- USA: Borrowing from OG-USA: the methods travel, the values do not

**Growth below trend for decades; productivity paths**
- ZAF: Productivity: a fitted Z path is a scenario, not a test

**Data sources and live APIs**
- ZAF: Live data paths that broke, and the switch to packaged values
- ETH: Global data sources that do not cover the country, or return an old year
- ZAF: Reading UN population data: forecast variants, SSL and the 80-age rebinning
- IDN: Growth of productivity (g_y): the averaging window moved three times
- PHL: The connected run: an IMF pull returned alpha_T = 0 and crashed the steady state
- IDN: The connected run overwrote documented values on every call

**Starting a new country calibration**
- og-core-history.md: 2. Parameters: units, shapes, broadcasting, renames (US defaults that must be replaced; shape table)
- og-core-history.md: 3. Demographics and population (new-country checklist; UN token and country_dict)

## Public finance

**Distressed or sub-investment-grade sovereign; negative real interest rates; financial repression**
- ZAF: world_int_rate_annual: say which rule you applied to a sub-investment-grade sovereign
- JPN: r_gov floor: a negative real sovereign rate was clipped to zero
- PHL: r_gov base wedge: the LMWW intercept over-predicts what the treasury pays (also ZAF)
- ZAF: r_gov base wedge: effective r_gov levels (also PHL)
- ZAF: g_y_annual: g_y consistent with the debt anchor
- ZAF: A hot interest-growth differential forces spending too low
- ZAF: r_gov: where the slope came from, and why a live recompute undoes the level
- ZAF: Debt-elastic premium: a centred square has no slope at the target
- IDN: r_gov: the wedge has no Indonesian input; a centered debt-elastic premium

**Large concessional or official external debt**
- ETH: External debt at its own interest rate

**Large foreign-owned capital; payments abroad that matter**
- PHL: World interest rate: when foreign capital is paid it, the realised return on the same claims
- PHL: Payments abroad: the row follows the model option, and the data are nominal
- ZAF: Foreign-owned capital: the gross IIP share as an upper bound
- IDN: zeta_K and the world rate: a 0.9 placeholder, Chinn-Ito as the prior, the IIP as the target

**Government holds large financial assets; net creditor country**
- KOR: Debt: a government that owns large financial assets
- KOR: Two traps when adding rows: a trade surplus with a positive NIIP
- JPN: K_f gross vs net: calibrate to the gross IIP share and state the omitted portfolio
- JPN: The mental model: `K_f/K` is first-tier, and gross vs net decides its sign

**A fiscal program or consolidation path to compare against**
- PHL: Transfers: WDI's "subsidies and other transfers" is not household cash
- PHL: Transition-path validation against the fiscal program: compare the baseline paths
- PHL: The alpha_G glide: a flat alpha_G pays debt far below target
- KOR: The alpha_G glide: a path from the transition, with pb from the debt path
- ZAF: Fiscal consistency: the budget must balance at the debt target (proven by TPI simulations)
- JPN: Validation priority: the near-term fiscal path caught a wrong `initial_debt_ratio`
- PHL: The budget identity: alpha_I belongs in it
- ZAF: The budget identity: frame the residual honestly
- JPN: The budget identity: pension outlays are a primary outlay
- PHL: The closure hand-over: the rule's first balance barely moves with the phase-in end point
- ZAF: The fiscal path: the plan's first years, then the budget rule, without planned consolidation
- ZAF: Opening debt: a previous-year stock needs the current year's GDP
- IDN: alpha_G on a narrower basis than revenue and debt: baseline debt went negative before tG1
- IDN: Government debt: an inherited 1.2, then 0.4, 0.5 and 0.4; the legal ceiling is not the anchor
- PHL: Government debt anchor: 1.2, 1.0, 0.8, 1.1, then 0.6 on main
- PHL: The debt path tamed by moving spending and tax levels off their sources

**Taxes: progressive income tax, payroll, non-tax revenue, bequests**
- PHL: Payroll is additive on top of the ETR function
- PHL: Progressive-fit recipe: φ2 carries the effective-rate wedge (also ZAF)
- ZAF: Progressive-fit recipe (GS): tune φ2 to collections (also PHL)
- PHL: Capturing non-tax and residual-tax revenue: leaving it out forces spending too low
- PHL: Capturing non-tax and residual-tax revenue: property-type taxes on the wealth tax
- PHL: Statutory-for-effective errors bias reforms: a CIT cut's effect doubled
- PHL: Standing check: the bequest tax at a statutory rate collected 17x actual estate revenue
- BRA, ETH, IDN: Standing check: the bequest tax
- PHL: Sourcing hierarchy: the OECD Revenue Statistics country note
- JPN: Audit each instrument's base, not just its yield
- ZAF: Every instrument to collections: six taxes and the bases they land on
- ZAF: Brackets indexed to model income: a phi2 path
- ZAF: GS has no tax-free band, and filer status is by lifetime group
- IDN: Linear income taxes without microdata: rates tuned to the debt path, docs left at statutory
- USA: Payroll tax inside the tax function, with its share from the microdata
- GBR: National Insurance: employee NICs in the ETR, employer NICs as a statutory payroll rate
- og-core-history.md: 6. Tax functions and tax parameters

**Remittances or aid that matter**
- PHL: Remittances: a nominal growth rate in the g_RM slot
- PHL: Remittances: the cash-measure trap
- PHL: Remittances: zeroed for a release because the steady state failed the resource constraint

**A tax microsimulation model to estimate from**
- USA: Tax functions from a microsimulation model: the OG-USA pipeline
- GBR: Tax functions from PolicyEngine-UK: the pipeline
- USA: The income split: labour plus capital income should equal market income
- GBR: Marginal rates from the microsimulation: five silent bugs and the test that pins them
- GBR: The tax-function form: DEP would not solve, linear understated reforms, GS fitted

## Households and demographics

**Old or fast-ageing population**
- JPN: The data window sets the long-run growth rate
- JPN: Discontinuities: the frozen window and `fixper`
- JPN: Income-differentiated demographics: high-income countries are out of scope
- KOR: Discontinuities: both breaks are OG-Core bookkeeping, not economics
- KOR: Initial household wealth: test an initial-wealth build on your country before adopting it
- KOR: Pensions: a young pension system needs two checks
- ETH: Transfer shares fixed over time overpaid the oldest
- ZAF: Demographics in 0.3.0: the data window set population growth, and measured income gradients
- og-core-history.md: 3. Demographics and population (fixper freeze, fertility after the data ends)

**Family support between generations; consumption by age**
- ETH: Consumption by age: the consumption adults carry, and the model's age convention

**Young, fast-growing population; initial wealth far from the steady state**
- PHL: Initial wealth: the released parameters, a data shape, and beta tuned to the first year
- PHL: Initial household wealth: the old default scale was a windfall
- ETH: Initial wealth distribution by a damped burn-in
- KOR: Initial household wealth: the default level matched the data by luck
- ETH: Starting wealth smooth across an age cutoff
- ETH: The freeze came too soon after a long data window
- PHL: Initial wealth: survey wealth by age, the attribution, and a smooth curve through the bands

**No wealth survey, or thin household balance sheets**
- PHL: Initial household wealth: balance-sheet ratios run low (also ZAF, ETH)
- ETH: Initial household wealth: the balance-sheet ratio and the capital-side number
- KOR: Moments most often tuned for but never scored: wealth by age
- ETH: Initial wealth distribution by a damped burn-in
- ZAF: Initial household wealth: set to the capital stock, not the balance sheet (0.3.0)

**Earnings data: national transfer accounts, income shares**
- ETH: Earnings (the e ability matrix): ETH used the Gini tilt, then replaced it
- JPN: Earnings: the NTA age-shape half of the method
- KOR: Earnings (the e ability matrix): the NTA age-shape port
- PHL: Earnings: the single-scalar Gini tilt
- ZAF: Earnings normalised by joint age-income weights once demographics vary by group
- USA: Earnings: top groups beyond the data are scaled copies of the top 1%
- GBR: Earnings: US ability profiles under UK data, and the upgrade they block

**Hours and labour supply**
- PHL: Labour supply calibrated to hours per person by age
- JPN: Labour supply (chi_n): check total labour input against the US before borrowing
- ETH: Labour units: scale the earnings matrix, not productivity
- ETH: Hours by age: an extrapolated target double-counted the fall in pay
- ETH: A sourced value is not a tuning lever
- PHL: Frisch elasticity: the JSON moved to 0.25, one paragraph still says 0.4
- USA: Hours of work (chi_n): an exact inversion to CPS hours by age, near the cap at old ages

**Pensions**
- PHL: Pensions: old-age benefits only, coverage by group, phase-in from life expectancy
- PHL: The income scale: mean_income_data was family income
- JPN: Pensions: validate against pension spending as a share of GDP
- ETH: Pensions: the factor seed sits exactly at the validator cap
- IDN: Pensions: the factor seed is pinned at the validator cap
- ZAF: The income scale: GDP per capita of another year
- IDN: The income scale: GDP per capita through an inverted exchange rate
- IDN: Pensions: OG-Core's US-style system, with no payroll tax
- GBR: Pensions: retirement_age 46 is an age, not a model period
- USA: Pensions: dollar bend points need a year and a normalisation
- og-core-history.md: 11. Pensions

**High unemployment**
- ZAF: Unemployment: carried in the earnings matrix, not in chi_n

**A rich wealth survey; patience by income group**
- USA: Patience by type and the bequest motive: nested calibration to SCF wealth
- USA: Transfers by group (eta): smoothing across groups sent transfers up the income scale

## Running, tuning and validating

**Runs outside the user's path**
- ETH: Leads come from installer copies too: hand-built probe paths produced invalid tuning rounds
- ETH: Running against an unreleased ogcore: ETH's main pins ogcore by commit
- KOR: Running against an unreleased ogcore: pin by commit, and check the build carries the PR
- ETH: Publishing while the repo pins an unreleased ogcore
- OGC: A reform starts from its baseline

**Slow, stalled or failing solves**
- ETH: A stall and a slowdown from Dask's memory manager
- ETH: A timing gap was mostly run-to-run noise
- KOR: C. Oscillation: Anderson stalls just above mindist_TPI
- KOR: H. Cold-start seed failure: an inconsistent seed set, not a far one
- KOR: M. Unsolved start cohorts (households alive in the first year)
- PHL: N. Slow transition from a straggler worker
- PHL: Initial-guess fragility: nearness is not solvability
- JPN: Triage an RC_error by where in time it happens
- JPN: Warm-starting the steady state
- KOR: The in-model tuning loop: warm-start every solve
- PHL: A one-off hang in a parallel transition: rerun before diagnosing
- ZAF: A resource-constraint spike in 2145 blamed on the tax schedule
- PHL: Stale packaged guesses after a recalibration: a 30-minute sweep or no solve at all
- GBR: A short T made a terminal resource-constraint error, and a loose tolerance hid the rest
- og-core-history.md: 12. Solver: steady state and transition path (symptom table)

**Tuning order and completeness**
- JPN: Tuning-loop order: sourced parameters first
- JPN: Finding every lever on a moment: the `K/Y` miss, the `beta` that failed, and the world rate
- JPN: Completeness: a dial moved to close a residual is a free parameter
- JPN: Dashboard completeness: every tuned dial needs its own scored moment
- PHL: The in-model tuning loop: real solves are cheap
- ETH: zeta_K raises investment only through foreign ownership
- ETH: zeta_K tuned to the stock can reverse the flow
- ETH: Gaps ranked by importance before tuning
- ETH: The country's own record read before a diagnosis
- ETH: A matching path rested on OG-Core #801
- ETH: A planned fix checked statically, and a rerun stated before it is spent
- ETH: Compare return evidence with the return on capital to owners, not the portfolio return
- ETH: Exploring: one probe per idea, watch the run, one finished calibration
- ETH: Waiting on a run by a name pattern matched the waiting shell
- ZAF: The calibration's working files: plan, targets, tuning script, scorecard
- PHL: Settle the inputs: an input whose role changes is unsettled again
- PHL: Patience: the target was total investment while the budget set public investment
- ZAF: A full baseline refresh overwrote calibrated macro values
- IDN: The standard reform after recalibration: the same CIT cut, different answers
- USA: Preferences tuned while income taxes were switched off

**Scenarios**
- ETH: War damage to infrastructure as a path of public-capital depreciation

**Validation and tests**
- ETH: The steady-state dashboard: a data-comparison table in macro.md
- ETH: Fast value-pinning test: test_default_parameters.py
- ETH: Prevent doc/JSON drift with glue: the taxes chapter
- JPN: Completeness: score the first years, not only the steady state
- JPN: Two traps when adding rows: NX is the trade balance, not the current account
- JPN: Consumption is a residual: decompose its gap, and compare like with like
- PHL: Verify both tails of every path: the min-only debt check
- KOR: Two traps when adding rows: use the model's own K concept
- ETH: Consumption with a subsistence floor: score `C_i`, not `C`
- ETH: Docs numbers typed by hand went through six audits
- ETH: The calibration PR as a fit report
- ETH: Score a multi-industry run at prices
- ETH: Model numbers the repo's tooling cannot produce stay out of the docs
- ZAF: The calibration's working files: plan, targets, tuning script, scorecard
- PHL: Review passes before publishing: three found 5, 6 and 2 problems
- ZAF: Tests that run what users run: import smoke, offline mode, examples and docs cells
- ETH: Tests removed to turn CI green, and the untested function broke
- USA: A filer switch at zero shipped for six months: no test pinned it
- og-core-history.md: 14. Development and testing practice

**Keeping current with OG-Core releases**
- ZAF: Keeping current with OG-Core: each release that broke the repo, and the fix
- ETH: A Python floor below ogcore's kept the lock off the current ogcore
- ETH: A new OG-Core demographic convention: regenerate, and check the new seeds are the country's
- IDN: ogcore 0.16.3: a JSON on the old demographic convention ran on another country's period-0 values
- IDN: OG-Core schema changes broke the packaged JSON three times
- PHL: Keeping up with ogcore: 0.16.3 and 0.18
- PHL: Releasing: publish to PyPI only from tags while main may pin unreleased OG-Core
- GBR: OG-UK pinned below ogcore 0.18; the blocker was a calibration gap
- og-core-history.md: 1. Rules that matter most (version milestones table)

**Baseline levels look wrong in the first years**
- og-core-history.md: 8. Initial conditions of the transition path

**Before proposing a design change**
- og-core-history.md: 15. Designs tried and rejected; 16. Open issues a calibrator should know about

## Multi-industry

Entries filed under og-multi-industry-calibration. `MSL` is the mini-SAM library, `OGC` OG-Core
itself, `GBR` OG-UK.

**Choosing a table, an old or rebased table, compilation changes**
- MSL: What the table is for: one input needs the supply chain
- MSL: Choosing the table: the ladder, a donor's purchase patterns, and the uniform floor
- MSL: Benchmark or publisher's update: a rolled-forward table carries the benchmark's structure
- MSL: Bringing an old table to current totals: what the update recovers, and what it needs
- BRA: Choosing the table: a research SAM misplaced mining
- ZAF: Two vintages compiled differently: household electricity 0.04% to 2.7%
- ZAF: Finding the data: SAM vintage checked against the national accounts
- ETH: Checking the table: a rebasing moved investment from 20 to 35% of GDP
- ETH: Benchmark or update: the 2022 SAM carries the 2010/11 structure
- ETH: Checking the table: a rebasing moves industries by multiples
- ETH: Official totals: the rebased electricity and water total
- ETH: Rebalancing to the rebased accounts: signs, prior, consistent targets, fixed cells
- ETH: Fixed cells in a cross-entropy rebalance move other cells
- PHL: Checking the table: the 2018 SAM's household zeros and electricity column

**Reading the table and mapping its codes**
- MSL: Reading the table: totals, labels and tax accounts
- ETH: Reading the table: margins on imported goods, and rebuilding value added
- PHL: Reading the table: the purchasers'-price trace overshot value added by 8%
- PHL: Concordances: unchecked mappings ship silently wrong
- ZAF: Concordances: misspelled codes drop out of every sum (also PHL)
- ETH: Read the source table's notes before mapping items

**Choosing industries and goods; which industry goes last**
- PHL: An activity listed twice in PROD_DICT
- MSL: One worked set: the OG-CLEWS industries and goods
- PHL, ZAF, BRA: Defining industries and goods (utility splits, household goods, real estate)
- ZAF: Water and waste: waste carries most of the workforce
- ZAF: Fuels: the energy good left refined petroleum out
- ETH: Household energy and housing in household spending
- ETH: Household fuels without a survey split
- IDN: An informal industry as an illustration
- ETH: Which industry goes last: construction supplies investment
- ETH: Which industry goes last: an export-driven industry stays undersized
- ETH: Mining grouped with manufacturing: no demand to size an export industry
- ETH: Exports by industry from current trade data (supersedes the two entries above where trade by
  industry exists)
- ZAF: Which industry goes last: manufacturing last inflated manufacturing
- PHL: Which industry goes last: the static check favoured services, not construction
- PHL: zeta_K: the multi-industry model needs its own value
- og-core-history.md: 10. Firms, industries, public capital; 5. Preferences (#1218 chi rescaling)

**Budget shares, imports and io_matrix**
- ETH: Budget shares: home consumption is 17% of household spending
- PHL: Budget shares: the builder reads commodity rows only
- MSL: Imports: the proportional assumption at every round
- ZAF: Imports: imported intermediates traced as domestic
- MSL: io_matrix: how deep the supply chain must go
- PHL: Finding the data: check the make matrix; ZAF: Finding the data: make-matrix structure
- PHL: io_matrix: trace household energy through the Leontief inverse
- ZAF: io_matrix: traced household energy goes to electricity (also PHL)
- BRA: io_matrix: tracing moved food off manufacturing
- ETH: Budget shares from the household columns, not from total minus a row

**Capital shares, employment and productivity; a large informal or self-employed sector**
- BRA: gamma_m: the mixed-income split, phi = 0.428
- PHL: Capital shares (gamma): a per-activity build from the single model's own pieces
- PHL: Capital shares (gamma): the uniform rescale against the per-activity build, by industry
- PHL: gamma_m: a high share needed its column checked (formerly "below 0.9 solve fine")
- ETH: Capital shares (gamma): a uniform rescale goes negative
- ETH: Capital shares (gamma): rung 2 needs a high cap and a floor
- ETH: The capital-share scale goes stale when the single model moves
- ETH: Productivity (Z): income-based K and L against headcounts
- ETH: Productivity at the long-run solution mispriced the base year and flattered the fit
- ETH: The capital-share level at the table's mix when the target is the data
- ETH: Capital shares (gamma): the SAM books self-employment differently by industry
- PHL: Capital shares (gamma): the SAM books self-employment differently by industry (also ETH)
- BRA: gamma_m: rescale target taken from the table, not the single model
- ZAF: Employment: coverage that differs from the concordance
- BRA: Employment: the table's occupations row
- ZAF: Z units: the residual depended on the units of K and L
- PHL: Z_m: thousands to persons reversed the ranking
- GBR: Productivity (Z): a unit-free residual, pinned by a test
- GBR: Capital by industry: net capital stocks from the national accounts
- BRA: Z_m: K_m allocated by all mixed income while gamma takes only phi

**Taxes, public capital and parameters by industry**
- BRA: Tax rates by industry and good (per-good `tau_c`; the base CIT factors discount twice)
- BRA: Public capital: BRA sets it in the overlay from IMF PIMA
- OGC: Public capital: gamma, gamma_g and epsilon are not broadcast across industries
- GBR: What the table does not identify: epsilon by industry from published elasticities
- ETH: Subsistence by good: a food-cost floor goes on food
- ETH: Taxes by good: additive shift to the base's tau_c
- PHL: Taxes: flat rates, low household product taxes, and an implausible activity-tax row

**Electricity and coupling with CLEWs**
- PHL: Why the electricity cells matter: the cost push carries the coupled effect, and the table's vintage nearly doubled it
- MSL: Electricity as its own industry: which tables isolate it
- MSL: Checking the electricity inputs: surveys, same-year tables, carrying forward
- PHL: Checking the electricity inputs: the business survey as referee, and tariffs as the wrong price
- IDN: Checking the electricity inputs: the survey, the tables, and own generation
- ETH: The electricity industry's own column and row
- ETH: Electricity level: the 2022 SAM's row is about five times utility sales
- ETH: Electricity sold to data miners
- MSL: Households' electricity: the energy balance helps where tables come from surveys
- PHL: Households' electricity: implied prices in the two SAMs
- PHL: Electricity as its own industry: the coupling reads the installed branch's mapping and SAM
- ETH: Households' electricity: the electricity good's electricity content
- MSL: Reporting a range for the electricity inputs
- PHL: What else coupling depends on: CLEWs household demand matches the energy balance

**Packaging the overlay and agreeing with a single model**
- ETH: The target is the country's data, not the single model
- PHL: Packaging: the overlay carried solver settings that differed from the base
- ZAF: Packaging: overlay values that repeat or override the base
- IDN: Packaging: a self-contained multi file drifted from the base
- PHL: Packaging: docs quoting an older build, and two branches holding parts of the calibration
- PHL: How OG-Core treats industries: the composite-price units constant
- PHL: The chi units conversion: before and after
- PHL: The chi conversion: 31 of 80 ages at the chi_n cap
- ETH: Preference conversion: about half the ages clip at the chi_n cap
- ETH: Equivalence test: one tau_c for every good
- OGC: The preference conversion: the identical-industry placebo
- PHL: The productivity level: the convention already matched factor
- ZAF: The Z level: a common Z multiplier aligns factor
- ZAF: The productivity level: a common rescale is not price-neutral

**Solving and validating a multi-industry model**
- PHL: Reaching the steady state: wide relative prices defeat a cold solve
- BRA: Reaching the steady state: prices span 0.13–2.09, so continuation
- PHL: Solving: a typed anchor went stale; the anchor starts from the shipped seed
- PHL: Solver settings: Anderson with nu 0.2 on a stiff transition
- PHL: Solving: a converged steady state tripped the resource-constraint check
- BRA: Checking the solved model: labour allocation vs the table, correlation 0.86
- PHL: Checking the solved model: run the same reform in both examples
- PHL: Validation: the coupled baseline reproduces the calibration's
- PHL: Validation: never solved on record, and a verdict per use
- BRA: Tests worth having: nothing tests the continuation solve or the calibrated steady state
