# The inputs by industry and good

Each section is one input: what a good value is, the methods that have worked by the data
available, the traps seen, and what a good answer passes. The table itself (choice, vintage,
rebalancing, concordances) is in [data.md](data.md); which industries and goods, and which goes
last, in [structure.md](structure.md); carrying values to or from a single-industry model, the
preference conversion and packaging, in [alignment.md](alignment.md).

Contents
- Budget shares (`alpha_c`)
- Imports
- The consumption-to-industry map (`io_matrix`)
- Capital shares by industry (`gamma`)
- Employment by industry
- Capital by industry and productivity (`Z`)
- Taxes by good and by industry (`tau_c`, `cit_rate`)
- Public capital (`gamma_g`)
- Subsistence by good (`c_min`)
- What the table does not identify

## Budget shares (`alpha_c`)

**Principle.** `alpha_c` is how households divide spending above the floor across goods, at the
prices they pay. With `c_min` = 0 it equals the observed budget shares; with a floor it is the
marginal budget share (see Subsistence by good).

**Examples.**
- A SAM: sum the household columns over each good's rows, at purchasers' prices, and add home
  consumption: the cells where an activity pays a household directly (own-farm output eaten at
  home). Normalise to 1. [ETH]
- An input-output or supply-use table: household final consumption at purchasers' prices by
  product [BRA].
- No table: household consumption by purpose from the national accounts or ICP, mapped to goods.

**Warnings.**
- Reading only commodity rows misses home consumption, and builders that read commodity rows
  only are common (history: PHL). On one SAM it was 17% of household consumption, almost all food,
  so a commodity-only `alpha_c` understates food (history: ETH); on another it barely moved.
  Count it in the producing activity's output too: output measured from the make matrix alone
  understates farm output.
- Total commodity supply, or intermediate use, is not household demand.

**Check.** Sums to 1; the food and services shares agree with household final consumption in the
national accounts the work uses; home consumption counted once.

## Imports

**Principle.** OG-Core's industries are domestic, so `io_matrix` describes domestic value added.
Imports leave at every stage: from household demand and from the intermediate inputs that every
round of the supply chain buys.

**Examples**, best first.
1. Published domestic use tables or a domestic Leontief inverse: imports are already out, with no
   assumption [BRA].
2. Imports by commodity in the table: take the domestic share of each commodity's supply,
   `s = domestic output / (domestic output + imports)`, and scale both household demand and every
   intermediate-use row by it before inverting (the proportional-import assumption) [PHL, MSL].
3. No import detail: imports by product from trade statistics (goods) and the balance of payments
   (services), applied the same way.

**Warnings.**
- Removing imports from household demand only treats imported inputs as domestic production. On
  ZAF, applying the import share before inversion moved `io_matrix` shares by up to 7 points
  (history: ZAF, MSL).
- The proportional assumption gives every user of a commodity the same import share. In most
  developing-country tables the domestic/import split is itself modelled, so it is the weakest
  link in the trace; say which rung you used.
- A good bought mostly abroad (fuels in many low-income countries) keeps only its domestic content
  in `io_matrix`: trade and transport margins, some processing. OG-Core then produces all of it at
  home. Say so when that good matters to the question.

**Check.** Report the imported share of household demand and of intermediate use; the trace
applies the domestic share before inverting.

## The consumption-to-industry map (`io_matrix`)

**Principle.** `io_matrix` (I × M, rows sum to 1) says which industries' value added one unit of
each good contains, through the whole domestic supply chain. Build it by tracing household demand
for each good back through a domestic Leontief inverse at the table's full detail, then summing
activities into industries:

```
value added by activity, for good c  =  v ∘ ( L · D · f_c )
  f_c  household demand for good c's commodities, domestic part (at basic or purchasers' prices)
  D    market shares: which activities make each commodity (make / commodity output)
  L    domestic Leontief inverse (I − D·B*)^-1, with B* = diag(s) · use / activity output
  v    value added per unit of activity output
sum activities into industries; normalise each row to 1
```

One engine covers both table shapes. A diagonal make (one activity per commodity) is the case
`D` = identity; a rectangular make (several producers per commodity) needs `D`. Check which you
have: the make matrix's off-diagonal share (exactly 0 on an IFPRI SAM, over half on a UNU-WIDER
one) (history: PHL, ZAF).

**Valuation.** Households pay purchasers' prices; industries earn basic prices. Choosing between
them is in data.md (Prices). If tracing at basic prices:
- take product taxes out of `f_c` (they become `tau_c`, below);
- move trade and transport margins to the commodities that supply them (an IFPRI SAM books them
  through a margin account), so the trade and transport industries get their value added;
- enter home consumption as demand on the producing activity, at producer prices.
A trace at purchasers' prices credits the margins to the producers of goods; say which you did.

**How deep the chain must go.** All the way, at full detail. The supply chain behind a good
carries a quarter to three fifths of its value added (food is bought from processors whose value
added is largely farming). Tests on four SAMs [PHL, ZAF, IDN, ETH] at 4–8 industries, as the
largest error in any share (history: MSL):
- direct producers only: 32–45 points;
- one round of input purchases: 8–16; two rounds: 3–6; three: 1–3;
- a perfect but aggregated industry-by-industry table: up to 47 points on ETH, because average
  "manufacturing" purchases are dominated by food processing, so durables pick up farm content
  (48% instead of 1%);
- another country's purchase patterns with the country's own totals: 15–29 points.
So the first round must come from the country's own producers of each good; later rounds matter
less. Without a use table, the minimum is the cost structure of each good's main producers (an
economic census or industrial survey).

**Warnings.**
- The naive direct-use matrix (commodity rows × activity columns, normalised) is not an accounting
  identity and puts most goods on manufacturing. On one table tracing moved the food row's
  manufacturing share from 73% to 28% (history: BRA, PHL, ZAF).
- The diagonal shortcut on a rectangular make is wrong.
- OG-Core uses `io_matrix` as fixed quantity coefficients, in the price equation
  `p_i = io_matrix · p_m` and the quantity equation `Y_m = io_matrixᵀ · C_i` (output demanded of
  each industry by consumption). A matrix built from value shares reproduces the table's value
  content of each good only where the solved industry prices are close together; otherwise
  industry m's value share in good i is `io_matrix[i,m] · p_m / p_i`. Report it from the solved
  model.

**Check.** The table balances (data.md, Balance); the spectral radius of `D·B*` is below 1; rows sum to 1 (OG-Core describes
but does not enforce it); the import treatment is the one above. The electricity row has its own
check in [electricity.md](electricity.md).

## Capital shares by industry (`gamma`)

**Principle.** An industry's capital share is the share of its value added that pays reproducible
private capital (`gamma_m`), plus public capital's share (`gamma_g`), on whatever boundary the
work uses. OG-Core has two private factors, so self-employed income, family labour on farms, land,
mineral rent and pure profits each have to be counted as labour or as capital; the boundary says
which, and it is the same in every industry. When the work should agree with a single-industry
model, use that model's boundary: what it counts as labour or rent is counted the same way in
every industry, and the value-added-weighted mean of `gamma_m` equals its `gamma`.

Tables book these incomes differently industry by industry, so read the factor rows one industry
at a time before choosing a method.

**Examples**, from the best the data allow:
1. **A published mixed-income row: split it per industry** [BRA]. With `phi` the economy's
   capital share of the unambiguous income (operating surplus over operating surplus plus
   compensation): `cap_m = OS_m + phi · mixed_m`, `lab_m = comp_m + (1 − phi) · mixed_m`. This is
   Gollin's (2002) second adjustment (mixed income split in the proportions of the rest of the
   economy). Needs a mixed-income row (some supply-use tables have
   one; IFPRI and UNU-WIDER SAMs do not). Weakness: one `phi` for every industry (history: BRA).
2. **A table plus employment by status and industry: build each activity's shares** (built for
   one single-industry model; that country's multi-industry build kept rung 4) (history: PHL). Labour
   is employee pay scaled up for the self-employed, `L_a · (1 + rho · m_a)`, where `m_a` is
   self-employed per employee in the activity's industry (employment by status and ISIC section,
   e.g. ILOSTAT from the labour force survey) and `rho` is solved so the economy's labour share
   equals the target (the economy-wide share from the country calibration, or the single model's
   when the work agrees with one); the addition is capped (at half the activity's capital income on
   one table); activities where the table already imputes family labour (crops) are left alone.
   Where the table's share is far above the target, a low cap cannot reach it, and a high one can
   push industries below `gamma_g` (one table, 0.58 against 0.26, needed a cap of 0.9 and two
   industries then went negative) (history: PHL, ETH).
   Rents go where they arise: land in crops, resource rent in mining, urban land in real estate.
   Pure profits, where the boundary removes them, go to the corporate activities. The remainder is
   reproducible capital; less `gamma_g`, that is `gamma_m`. The aggregate matches the target by
   construction, and a test pins it (history: PHL). Needs status by industry, measured rents
   and a profit share; `rho`, the cap and the profit allocation are judgment, so give them a
   sensitivity range.
3. **The table only: correct the industries known to be booked differently**, then rescale the
   rest to the level.
4. **Nothing better: a uniform rescale** of the raw shares so the value-added-weighted mean equals
   the target, keeping the cross-industry pattern [ZAF, PHL]. State its bias: it keeps every
   booking difference and spreads rents in proportion to the raw shares.

Carve public capital out after setting the total: `gamma_m = total_m − gamma_g`.

**Feasibility.** Public capital is non-rival: with `gamma_g` the same in every industry (needed
for `Z` to normalise, below), every industry uses the whole stock, so each industry's total capital
share must be at least `gamma_g`. Where a method gives less, floor it; for example, floor the private
share at a small positive value and hold the floored industries fixed while re-solving the scaling
(`rho`, or the rescale) so the aggregate still holds [ETH] (history: ETH). State the floor and its
range.

**Warnings.**
- **A uniform rescale spreads rents and can push industries below zero**, where the table's
  share is far above the target and some industries' shares are low because the table imputes
  family labour there (crops on one SAM ended at −0.04 to −0.07 after the carve-out) (history:
  ETH). It also keeps owner income and resource rent wherever the table books them as capital;
  compare it with a rung 2 build industry by industry on your table, since the largest gaps need
  not be where expected (history: PHL).
- **Valuing the self-employed at the employee wage (Gollin's third adjustment) fails where
  employee pay is unrepresentative.** With about three quarters self-employed it gave a labour
  share of 19%, below even the table's 34% (history: ETH). Where employees are few, use it as a test
  of the boundary, not as the method.
- **A table may book self-employment differently across industries**: one SAM imputes family
  labour in crops (labour 55–77% of crop value added) but leaves owner income in capital in trade,
  construction and livestock (labour 17–22%); others show the same pattern. One
  economy-wide correction then misplaces it (history: ETH, PHL).
- **Odd industries.** Public administration should be close to compensation plus depreciation; a
  large capital share there (about two thirds on one SAM) is a booking to check against the national
  accounts. A
  standalone real estate industry has a share near 1 from imputed rent ([structure.md](structure.md)).
- **A target taken from the table while the single model uses another source** leaves a gap
  between the two models (history: BRA).
- **The mean at the table's mix is not the mean the model runs at.** The table's mix is the
  industries' value-added shares in the table; the solved mix is the model's, in the year scored
  (the first year where the target is the data). Where they differ, shares that average the target
  at one average something else at the other, and the aggregates follow. Read the gap before acting
  on it: with base-year prices at 1 (productivity, below), a mix away from the table's is usually a
  symptom of another gap (too little investment shrinks the industry that makes capital goods;
  missing export demand shrinks an export industry), not of the capital shares. Two choices have
  been made:
  - **The target is the data:** keep the mean at the table's mix, where the data define it, and
    work on the gap that moves the mix [ETH] (history: ETH).
  - **Agreeing with a single model,** or where OG-Core's structure forces the mix far from the
    table's (one industry supplying all investment): scale every share by one factor so the
    economy's share at the solved mix equals the single model's. Found by solving; on one model it
    brought r, K/Y, C/Y and I/Y within 0.1 point of the single model (history: ETH). It inflates or
    deflates every industry to cover a gap elsewhere; say so.
  Say which mix the target holds at, and why.

**Check.**
- The value-added-weighted mean equals the target exactly (a test), at the mix you chose (the
  table's or the solved model's), stated.
- When the mean is held at the solved mix (agreeing with a single model), after any change to the
  single model or the structure: a scale found by
  solving holds only for the solution it was found on, so recompute the mean on the new solve
  before rebuilding [ETH] (history: ETH).
- Income stays where it arises: land rent in farming, mineral rent in mining, self-employment in
  the industries that have it, and no rent in manufacturing (a test, as PHL's).
- Every private share is positive (every total at least `gamma_g`) and `gamma_m + gamma_g` is
  below 1 (OG-Core validates each between 0 and 1). A high share is a column to check, not a sign
  of capital intensity: compare the industry's inputs (fuel, for a power industry) and value-added
  share of output with another vintage, utility accounts or peers. One electricity column had fuel
  at 7% of output against 26% in the next vintage (history: PHL). 0.9 and above usually means
  imputed or resource rent.
- `gamma_g` as in the single model when agreeing with one.
- Where capital by industry is measured independently, the implied returns by industry are
  plausible. Where it is not, compare the implied capital-output ratios (capital income over the
  cost of capital, `r + delta`, per unit of value added) with peers or the national ratio.
- Value added per worker by industry is consistent with the status ratios used: an industry with
  few self-employed and high value added per worker keeps a high capital share, and that number
  can decide the result.
- The judgment parameters have a sensitivity range.

## Employment by industry

**Principle.** The model solves its own `L_m`; employment by industry is a check on the solved
model, and enters the productivity residual only when `Z` is built from headcounts (next section).
Either way it must count the same activities as the industry's output and value added.

**Examples**, best first.
1. The table's own employment satellite by activity, which matches its output by construction
   (UNU-WIDER workbooks carry headcounts by activity and education) [ZAF] (history: ZAF).
2. A labour force survey by industry for the table's year, mapped with the same concordance. Say
   whether it counts persons or jobs, and how it counts informal and farm work [PHL, ZAF].
3. ILOSTAT employment by economic activity. Drop the modelled estimates (they group sections and
   run into projections); some countries report only ISIC Rev.3; watch for series breaks.
4. The table's labour rows or occupations when nothing else exists [BRA] (history: BRA).

**Warnings.**
- **Coverage must match the output concordance.** Workers whose output is mapped to one industry
  and whose headcount sits in another inflate one industry's productivity and deflate the other's.
  ZAF's build put sewerage and refuse in Water & Waste on the output side but left their workers in
  services, leaving that industry with about a sixth of its workforce (history: ZAF).
- **A survey coarser than the industries** (electricity, gas and water together) needs a split: use
  the table's labour compensation of the pieces, not output or a guess [ZAF].
- Persons or jobs: a survey by main job puts secondary jobs (often farming) in the wrong industry.
- OG-Core has one wage, so the solved `L_m` follows labour income, not heads; see `Z` for what
  that means for the residual.

**Check.** Employment shares by industry agree with the survey after mapping, and with the table's
own satellite where it has one; the solved employment shares are compared with both headcount and
labour-compensation shares.

## Capital by industry and productivity (`Z`)

**Principle.** `Z_m` is a residual: what each industry's value added needs beyond its capital,
labour and the public stock it uses. Under Cobb-Douglas, with public capital non-rival (every
industry uses the whole stock `K_g`),

```
Z_m = Y_m / ( K_m^gamma_m · L_m^(1 − gamma_m − gamma_g) · K_g^gamma_g )
```

Relative `Z_m` do not depend on the `K_g` term when `gamma_g` is the same in every industry, but the
level does. Dividing by the last industry's `Z` (a common convention) keeps relative values and
throws the level away; see the first example for when the level matters.

**Units.** With `gamma` different across industries the residual depends on the units of K and L:
rescaling K by c changes relative `Z_m` by `c^(gamma_last − gamma_m)`, and L the other way (on ZAF
a factor of 1,000 changed construction's `Z` 4.5-fold) (history: ZAF). Put K and L in the model's
units: each industry's share of the aggregate times the model's aggregate (the single model's
solved K and L when agreeing with one). Shares alone (aggregate = 1) are scale-free [GBR]
(history: GBR), but they differ from model units by `(K/L)^(gamma_last − gamma_m)`. A ranking
read off a residual in arbitrary units is not economics: on one model, counting workers in persons
instead of thousands reversed it (history: PHL).

**Examples.**
- **K and L from income** at common factor prices in the model's units: labour = labour income /
  `w`, capital = capital income / (`r + delta`), at the single model's solved `w` and `r` when
  agreeing with one [ETH] (history: ETH). Keep the `K_g^gamma_g` term, at the single model's
  solved `K_g`, and do not normalise by the last industry. With one wage and one return in OG-Core,
  this puts every industry price at 1 at those factor prices, so `io_matrix`'s value shares equal
  its quantity coefficients (no drift, below), `Z` stays in OG-Core's range, and a cold solve starts
  near its solution. Trade-off: it gives up productivity differences seen in headcounts, which
  OG-Core, with one wage, can show only as price differences anyway.
- **Then bring prices to 1 in the table's year.** The step above puts prices at 1 only at the
  factor prices it uses. The ones that matter are those of the year the table describes, after the
  table has been brought to the model's start year (data.md). Where that year is the transition's
  first (a growing economy calibrated to its start), the long-run `w` and `r` differ from it, and
  prices come out away from 1 there by capital intensity. Multiply each `Z_m` by its solved
  first-year price and repeat until those prices are 1, dividing the scales by their
  value-added-weighted geometric mean so the economy-wide productivity level stays where it was
  (to first order). Prices respond more than one for one, because the wage moves with them:
  measure the response `k` from the first rescale (`log p_after = (1 − k) log p_before`) and step
  by `p^(1/k)` [ETH] (history: ETH). This is the usual base-year
  normalisation of models built on a social accounting matrix.
- **L from headcounts** (employment by industry): with one wage, an industry whose workers earn
  less per head (farm, informal) shows a low `Z`, and the model then sets its price high to pay the
  one wage, so pay differences become price differences; on one table it broke OG-Core's cap (13.4
  for mining) (history: ETH). Keep headcount productivity as a reported check.
- **Capital by industry.** Where the national accounts publish net capital stocks by industry, use
  them [GBR]. Otherwise allocate the national stock (a capital-output ratio, e.g. Penn World Table
  for the table's year, times value added) by capital income [PHL, ZAF, BRA].
- **Allocate capital by the same income that defines `gamma`.** If `gamma` takes only part of
  mixed income, so does the allocation (BRA's took all of it) (history: BRA).
- **Rebuild `Z` whenever `gamma` moves.**

**Warnings.**
- **A mispriced base year can flatter the fit.** With first-year prices 0.85 to 1.21, a
  capital-intensive industry priced 10% high supplied the table's quantity of capital goods at
  more than the table's value, and its value-added share looked right for the wrong reason; with
  prices at 1 the gaps showed (history: ETH). Judge the industry fit only once prices are 1.
- **Rescaling each `Z_m` by its price alone changes the economy's productivity level,** moving the
  wage against the world interest rate and the foreign-owned share with it (on one model the real
  wage fell 11%). Divide the scales by their weighted geometric mean (above).
- Establishment-survey capital stocks omit informal capital and can invert the ranking (PHL tried
  one and dropped it) (history: PHL).
- OG-Core validates `Z` between 0 and 5; a small industry with a bad employment number breaks it
  first. Look at that number before rescaling.
- A `Z` built without the public stock and then divided by the last industry's (one draft) put
  industry prices 50 to 120 times off at the starting guess, and the first solve returned NaN
  (history: ETH).
- Moving the level of every `Z` together is not neutral for relative prices; whether and how to
  do it is in [alignment.md](alignment.md) (The productivity level).
- From a value table, `Z_m` and the unit of industry m's output are not separately identified, and
  the residual sets relative prices. Widely spread solved prices (highest 8–16 times the lowest on
  two models) make cold solves fail and the value-share `io_matrix` drift (above); income-based K
  and L avoid this (history: PHL, BRA).

**Check.**
- **The construction:** at the factor prices it used (the single model's solved `r`, `w` and
  `K_g` when agreeing with one), OG-Core's own firm functions (`firm.get_Y`, `firm.get_pm`,
  `firm.get_r`) give every industry a price of 1 and a return of `r`. That confirms the build, not
  the base year.
- **The base year:** in the table's year, from the solved run, every industry price is within about
  1% of 1. Refresh the scales after any change that moves them (a new structure, new data rows, a
  retuned single model), since a test of the overlay cannot see them go stale.
- Invariant to rescaling the source units of K or L (a test, as OG-UK's); the numeraire at 1 (the
  last industry when the level is a convention; the capital bundle where several industries make
  capital goods); all within OG-Core's range; the ranking makes sense for the economy, with
  outliers traced to a cause; the solved base-year relative prices are reported.

## Taxes by good and by industry (`tau_c`, `cit_rate`)

**Principle.** OG-Core takes `tau_c` as T × I and `cit_rate` as T × M; scalars broadcast. Keep
heterogeneity to what the data show. When the work should agree with a single-industry model, the
aggregates reproduce its revenue: consumption-weighted `tau_c` equals its `tau_c`, and CIT revenue
over GDP equals its.

**Examples.**
- **`tau_c` by good** = product taxes on household purchases / (household purchases at purchaser
  prices − those taxes), from the table's product-tax rows (sales tax, excise, import duties)
  [BRA]. Where taxes are booked on a commodity's total supply, apply each commodity's rate to
  household purchases; home consumption carries none. On BRA energy goods come out high and
  services low (history: BRA).
- **`cit_rate` by industry** = corporate tax collected by industry (a few years' mean; BRA used
  IRPJ plus CSLL by CNAE section) / the industry's operating surplus, mapped with its own
  concordance [BRA].
- No sector data: the single model's scalars.

**Warnings.**
- **The base's CIT factors discount twice.** OG-Core taxes firms at
  `cit_rate × c_corp_share_of_assets × adjustment_factor_for_cit_receipts`. A rate computed as
  collections over surplus is already effective; leaving the base's factors in place cut BRA's
  average from about 9% to about 2%, against about 7% in the single model (history: BRA). Set both
  factors to 1 in the overlay, or express the industry pattern as multipliers on the single
  model's statutory rate.
- Imputed rent in a group's surplus dilutes its effective CIT.
- **Activity (production) tax rows** have no OG-Core instrument of their own and can be
  implausible: on one SAM the row exceeded value added for several farm activities (history: PHL).
  Check them against the national accounts' other taxes on production before using them; leaving
  them out is a choice to state.
- **The base's `tau_c` can collect taxes the table books elsewhere** (product taxes on
  intermediates and investment, which OG-Core can levy only on consumption), so it sits well above
  the table's household rates. Scaling the table's rates multiplicatively to the base's mean can
  explode the high ones (durables at 58% on one table); an additive shift keeps the table's
  differences in points (history: ETH). Taxes on intermediates reach every good through its content,
  closer to uniform than to the household pattern. State the choice and the reason.

**Check.** The two aggregates above; agriculture's effective CIT is low; per-industry rates within
OG-Core's range.

## Public capital (`gamma_g`)

**Principle.** `gamma_g` is public capital's output share in each industry. With `gamma_g > 0`
OG-Core requires `initial_Kg_ratio > 0`, and the stock needs the investment that sustains it
(`alpha_I`, `delta_g_annual`). When the work should agree with a single-industry model, use its
`gamma_g` in every industry and its public-capital settings, which then stay in the base.

**Fragile step: one value per industry.** OG-Core does not broadcast `gamma`, `gamma_g` or
`epsilon` across industries (the firm code reads `gamma_g[m]` for each industry m), so with
M > 1 each needs M values in the overlay, even when every value equals the base's. Have the
overlay builder write the base value M times (`[base gamma_g] * M`), or pin it to the base with
a test, so the overlay copy cannot drift from the base silently (history: OGC).

**Examples.** Inherited from the base [PHL]; set in the overlay from the IMF public investment
management assessment [BRA] (history: BRA); zero [ZAF].

**Warnings.** A `gamma_g` that differs by industry no longer cancels in the `Z` normalisation, and
it breaks the exact equivalence of identical industries with the single model
([alignment.md](alignment.md)).

**Check.** Same value and settings as the single model when agreeing; M values, each equal to the
base's unless the data say otherwise; `gamma_m + gamma_g` below 1.

## Subsistence by good (`c_min`)

**Principle.** OG-Core's per-good `c_min` is a linear expenditure system: each household buys
`c_min_i` of every good, then spends the rest in shares `alpha_c`
(`c_i = alpha_c_i · c · p_tilde / ((1 + tau_c_i) p_i) + c_min_i`), and the floor costs
`sum_i (1 + tau_c_i) p_i c_min_i`. Where the floor sits sets each good's income elasticity, so it
decides how household demand for each good, electricity among them, responds to income and prices.

**Examples.**
- **Income elasticities by good are available** (Engel curves from a household survey): CGE
  practice (e.g. IFPRI). In an LES the marginal budget share is `alpha_c_i = eta_i · w_i` (`w_i`
  the budget share, `eta_i` the income elasticity, scaled so the shares sum to 1), and each good's
  floor spending is `w_i · X − alpha_c_i · (X − F)`, with X total spending and F the total floor.
  Scale F to the total floor the work uses (when agreeing, the single model's floor cost).
- **No elasticities:** put the floor on the goods it is defined over; a floor defined as the cost
  of an energy-sufficient diet goes on food, sized to that cost (history: ETH).
- No floor: `c_min` = 0, and `alpha_c` equals the budget shares.

**Warnings.**
- With a floor, `alpha_c` is the marginal budget share. Keeping the table's average shares while
  adding a floor counts the floor twice: food's share of spending rises above the data.
- A food-only floor gives every other good an income elasticity above 1, so household electricity
  demand moves more with income than it would with a floor spread across goods. That matters for
  coupled energy work.
- `c_min` is in units of each good, valued at the solved prices, which differ from the single
  model's; check the floor's cost at the solved prices, not the parameter value.
- The floor's share of mean consumption differs between the single model's steady state and its
  first year (8.3% against 9.8% on one model) and sets the marginal shares; choose one and state it
  (history: ETH).

**Check.** The floor's cost at solved prices matches the total the work uses (as a share of mean
consumption); the poorest group clears it at every age; budget shares at mean spending reproduce
the table's; each good's floor spending is non-negative.

## What the table does not identify

Set these the same in every industry and say so:
- `epsilon` (substitution among private capital, public capital and labour): 1, Cobb-Douglas,
  unless the country has estimates by industry (OG-UK set them from published elasticities)
  [GBR] (history: GBR). M values, as for `gamma_g`.
- The depreciation rate: OG-Core has one, `delta_annual`, for all industries; keep the single
  model's.
- Tax rates by good or industry when no sector data exist (above), and the other per-industry tax
  settings: `delta_tau_annual` (tax depreciation) and `inv_tax_credit` take a value per industry
  (a scalar broadcasts); keep the single model's unless the data differ by industry.
