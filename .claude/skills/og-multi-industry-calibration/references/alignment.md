# Packaging, alignment, solving and validation

How a multi-industry calibration is shipped, how it relates to a single-industry model when the
work calls for that, how to get it to solve, and how to tell a good solved model from a bad one.
The inputs themselves are in inputs.md; the choice of industries and of the last industry in
structure.md.

Confirm every OG-Core fact below in the ogcore you run: parameter descriptions and valid ranges
are in its `default_parameters.json`.

Contents
- Packaging: the overlay
- Relating to a single-industry model
- The preference conversion (chi_n, chi_b)
- The productivity level and `factor`
- Solving
- Validation
- Interpretation caveats
- Tests worth having

## Packaging: the overlay

**Principle.** The multi-industry calibration is a lean overlay loaded after the single-industry
base (two `update_specifications` calls: base, then overlay). It holds only what the multi-industry
calibration changes, so everything economy-wide has one home, the base, and a base recalibration
reaches the multi-industry model at load time.

**Examples.**
- What usually belongs in the overlay: `M`, `I`, `alpha_c`, `io_matrix`, `gamma`, `gamma_g`,
  `epsilon`, `Z`, `c_min` by good, `chi_n` and `chi_b` (converted, below), and `tau_c` or
  `cit_rate` only where they differ by good or industry. [PHL] [ZAF] [BRA] `gamma_g` and
  `epsilon` appear even when equal to the base, because OG-Core does not broadcast them across
  industries (inputs.md, Public capital).
- A builder writes the overlay: every value computed from the table and from the base (the chi
  conversion reads `sigma`, `chi_n` and `chi_b` from the base), nothing typed. Rebuild it when the
  base or the data change; the model run only reads it. [PHL] [ZAF]
- Solver settings (`nu`, `TPI_outer_method`, the `initial_guess_*` seeds, any warm-start state)
  live in the base, as og-run-rules.md says; the overlay repeats none of them. (history: PHL, ZAF)

**Warnings.**
- A self-contained multi-industry file (a full copy of the base with the industry keys merged in)
  drifts as soon as the base moves: on IDN 28 keys no longer matched the base, demographics and
  fiscal targets among them. (history: IDN, ZAF)
- An overlay that repeats a base value overrides the base silently when the base moves: ZAF's
  overlay kept `tau_c` at 0.18 after the base moved to 0.1586. (history: ZAF)
- Loaded alone, the overlay falls back to OG-Core's own defaults (a US calibration) for everything
  it omits, with no error. (history: ZAF)

**Check.**
- Every overlay key either differs from the base or is structural (`M`, `I`, `alpha_c`,
  `io_matrix`, and the per-industry copies of `gamma_g` and `epsilon`); list any other key that
  equals the base value and justify it or drop it.
- The packaged overlay equals the builder's output, key for key.
- Every script and notebook that loads the overlay loads the base first.

## Relating to a single-industry model

**Applies when** the work should agree with a single-industry model, in either direction: the
multi-industry model is built from a trusted single-industry one, a single-industry model is set
from a trusted multi-industry one, or results from both will be compared. Research that stands on
its own does not need this section; the overlay still keeps one home per value.

**Principle.** The two models describe one economy. What is economy-wide is shared and equal; what
the table identifies by industry or good may differ, and aggregates back to the shared value. Each
value has one owner; the other model derives from it.

**What is economy-wide** (equal in both, held in the base): demographics, earnings (`e`),
preferences (`beta`, `sigma`, and `chi_n`, `chi_b` up to the conversion below), fiscal ratios and
anchors, tax functions and statutory rates, open-economy dials (`zeta_K`, `zeta_D`, world rate,
government rate terms), `g_y`, public capital settings (`gamma_g`, carried into the overlay once
per industry, and `initial_Kg_ratio`), `delta`, solver settings and seeds. A difference here is a bug, not a modelling choice.

**Examples: carrying the single to the multi.**
- `gamma_m`: the table's dispersion, with the single model's level (inputs.md).
- `Z_m`: relative values from the data; the level is discussed below.
- `chi_n`, `chi_b`: unchanged if goods are measured so the composite price carries no units
  constant; otherwise converted (below).
- Per-good and per-industry tax rates: differentiated where the data support it, aggregating to
  the single model's collections (inputs.md). What the data do not identify stays uniform at the
  single model's value.

**Examples: carrying the multi to the single.**
- `gamma`: the value-added-weighted arithmetic mean of `gamma_m` (shares aggregate additively).
- `Z`: decide which model owns the level. If the multi-industry level is a convention (last
  industry = 1), keep the single model at its own `Z` and treat the multi as the side that adjusts.
  If the multi-industry level was anchored to data, set the single model's `Z` to the
  value-added-weighted geometric mean of `Z_m`.
- Differentiated rates: aggregate with matching weights (CIT by capital income, `tau_c` by
  consumption), so collections are unchanged.
- The single model then re-solves from its own seeds, and every dial tuned against the old value
  (tax scale, `beta`, `zeta_K`) is re-tuned in the single-industry calibration's usual order
  (og-country-calibration).

**Warnings.**
- Two owners make two economies: a level set independently in each model (of `Z`, `gamma`, a tax
  rate) drifts apart at the next update. [PHL]
- Recalibrating one model without rebuilding the other leaves every number one model's docs quote
  about the other stale. Rebuild and re-solve both in the same change. [PHL]
- **Branches that each hold part of the calibration** (the multi-industry pieces on one, newer
  single-industry inputs or a different mapping on another) are two economies, and merging them is
  not mechanical. Know which branch each consumer (the docs, a coupling) installs (history: PHL).

**Check.** The economy-wide keys are identical across the two loaded `Specifications`; the
aggregates of the per-industry values reproduce the single model's (VA-weighted `gamma`, total
collections); every number the docs quote equals the parameter JSON or the builder's output; the
comparison dashboard under Validation.

## The preference conversion (chi_n, chi_b)

**Principle.** Check how your ogcore prices composite consumption
(`inspect.getsource(ogcore.aggregates.get_ptilde)`). Where it divides each good's price by its
budget share, `p_tilde = prod_i ((1+tau_c_i) p_i / alpha_c_i)^alpha_c_i`, the index carries a units
constant `k = prod_i alpha_c_i^(−alpha_c_i)`: 1 with one good, above 1 with several. Splitting one
good into several shrinks the unit of composite consumption by `k` and raises its price by `k`,
while `chi_n` and `chi_b` stay fixed numbers in one-good units. The marginal utility of consumption
per unit of income moves by `k^(σ−1)`; the labour and bequest terms do not. So the same
preferences behave differently: households work more and save less. Scaling `chi_n` and `chi_b` by
`k^(σ−1)` restores the first-order conditions exactly. It is a units conversion, derived from
`alpha_c` and `sigma`, not a fitted value.

**Applies when** `I > 1` and the preference weights were calibrated in one-good units (always the
case when they come from a single-industry model). If your ogcore normalises the index (no
division by `alpha_c`), drop the conversion from every overlay in the same change, or it corrects
twice.

**Examples**, best first.
1. **Measure goods so the constant disappears.** Take each good's unit as `1/k` of its bundle:
   divide every `io_matrix` row by `k` (rows sum to `1/k`) and multiply each `c_min` by `k`.
   Industry demand `io_matrixᵀ·C` is unchanged, goods prices become `p/k`, and the composite price
   equals the single model's, so `chi_n` and `chi_b` stay the single model's values and nothing is
   clipped. On one model the identical-industry test then reproduced the single model to 1e-13,
   where the conversion missed by 2% in output (history: ETH). Check first that your ogcore uses
   `io_matrix` only in `p_i = io_matrix·p_m` and `Y = io_matrixᵀ·C` and does not require rows to
   sum to 1 (its validator bounds entries); report consumption as `Σ p_i C_i`, since quantities are
   in the new units.
2. **Convert the preferences.** Computed by the builder from the overlay's `alpha_c` and the base's
   `sigma`, written to the overlay, pinned by a test. [PHL] [ZAF] [BRA] On one model it closed
   about half or more of each aggregate gap with the single model (`r`, the foreign-owned share,
   wealth); the rest was composition (history: PHL).
3. **An ogcore with a normalised composite price,** where available: no conversion at all.

**Warnings.**
- OG-Core caps `chi_n` (check the validator maximum in your ogcore). Ages already at or pushed
  past the cap cannot be scaled; clip them at the cap, and the conversion is then inexact at those
  ages. Count them and report the count (history: PHL).
- **When many ages clip** (about half, on one model), the conversion no longer restores the
  single model's behaviour: on one model hours at the clipped ages ran 13-16% high and output 2%
  (history: ETH). The goods-units rung above avoids it; otherwise measure the effect with the
  placebo below, or re-fit `chi_n` inside the multi-industry model to the same labour targets. Say
  which (history: PHL, ETH).
- Differences remain after the conversion, and they are real economics rather than error:
  aggregate labour and `factor` move by a few percent. [PHL]
- **The bequest is valued in the numeraire, consumption in the composite.** Neither the conversion
  nor the goods units remove the effect of the basket's price relative to the last industry's: the
  bequest weight then means something different from the single model's. On one model the basket
  cost 0.87 of the numeraire in the steady state (0.56 in the first year) against 1.045 in the
  single model; valuing bequests in composite units (`chi_b` times the price ratio to the power
  `sigma − 1`, a steady-state equivalent) moved r by 13 basis points (history: ETH). Measure it;
  a constant `chi_b` cannot follow the price level along the transition.

**Check.** The identical-industry placebo separates the units effect from everything else: two
identical industries with one good, then with the good split into equal shares. With `chi` as
calibrated the split moves the economy (on OG-Core's defaults `r` rose 127bp and labour 9.5%); with
`chi` converted, or with a normalised index, it matches the one-good run to every printed digit.
(history: PHL, OGC)

## The productivity level and `factor`

**Principle.** Last industry = 1 pins relative productivity and leaves the level free, but the
level is not a free normalisation in an open economy. With the world interest rate as an anchor,
scaling every `Z_m` moves the wage relative to the world return, hence saving against foreign
capital, `r` and the foreign-owned share. With `gamma` differing by industry it also moves relative
prices, since labour-intensive and capital-intensive industries respond differently to the changed
wage. `factor` (`mean_income_data` / model mean income) is a units conversion that sets where the
progressive tax functions are evaluated, not an independent data moment.

**Applies when** the work compares with a single-industry model and the two `factor`s differ
materially. Without that comparison, leave the level at the convention.

**Examples.**
- No rescale, when the two solved `factor`s already agree (history: PHL).
- A common rescale of all `Z_m`, found by a root-find on the solved `factor` (log-log, two or three
  solves), when the gap is large. [ZAF] (history: ZAF)

**Warnings.**
- The level is a weak and sometimes wrong-signed lever on `r` or the foreign-owned share (on one
  model a common rescale moved `r` the wrong way). Check the chi conversion first (history: PHL).
- A common rescale is not price-neutral: on ZAF a 1% rise in every `Z_m` moved relative industry
  prices by −0.3% to +0.5%. (history: ZAF)
- A rescale can push the highest industry past OG-Core's cap on `Z` (inputs.md).

**Check.** After a rescale: the two `factor`s, the relative prices before and after, and the
solved value-added shares against the data (Validation).

## Solving

**Principle.** A multi-industry steady state solves cold when relative prices stay near 1. When
they spread, approach it by continuation from an economy OG-Core can solve. OG-Core starts every
industry price at 1, and its fallback rescales the `r` and `TR` guesses only; it has no homotopy.

**Examples** (a ladder):
1. **Cold solve** from the base seeds. It works when prices stay near 1. [ZAF] (history: ZAF)
2. **Continuation** when it fails. The anchor is any flat economy that solves: one `gamma` in every
   industry and `Z` = 1, so all prices are 1. When there is a single model, use its private
   `gamma`, so the anchor is the single-industry economy. Solve it as the baseline, warm-started
   from a solved state (the single model's shipped solved state if the repo keeps one, since flat
   seeds can fail after a large recalibration). Then walk `gamma` and `Z` jointly toward their
   calibrated values, `x(t) = (1−t)·anchor + t·target`; each step is a reform whose baseline is the
   last good step, so the previous steady state starts the next. An adaptive step has worked:
   start near 0.125, grow by 1.5 after a success (cap 0.25), halve after a failure, stop with an
   error below about 0.01. Two models whose highest solved price was 8–16 times the lowest needed
   this (history: PHL, BRA).

**Exact steps, because they are fragile.**
- **Derive the anchor's values from the calibration's own constants**, not typed numbers: a typed
  anchor goes stale when the capital share is recalibrated, and continuation then starts from an
  economy other than the one intended. (history: PHL)
- **Walk only the industry parameters** (`gamma`, `Z`, and any other per-industry value that must
  move). Take demographics, `chi_n` and the other economy-wide arrays from the target at the first
  step. Blending population arrays breaks the stationary population: the root solve converges but
  OG-Core's resource-constraint check fails. Blending `chi_n` in logs overshoots the cap at the last
  step by rounding. (history: PHL)
- **The baseline transition reuses the continuation's steady state.** The calibrated steady state
  cannot be re-solved cold, so a runner that re-solves it diverges. Place the final steady state as
  the baseline's (with its parameters) and run only the transition; the reform then warm-starts
  from the baseline in the usual way. [PHL] [BRA]

**Solver settings** are in [og-run-rules.md](og-run-rules.md) and live in the base. Stiff
multi-industry transitions are where they matter most: with a larger `nu` the reform transition
stalled [PHL] (history: PHL). Neither setting fixes a fiscal runaway (og-solver-diagnosis).

**Warnings.**
- A steady state can converge (root solve and household conditions tight) and still trip OG-Core's
  post-solve resource-constraint check by a small margin. Before loosening that gate or the
  tolerance, show the residual is intrinsic: it does not shrink with a tighter `mindist_SS` or a
  fresh solve. Loosen only as far as needed, only for that run, and report it. (history: PHL)
- A failed cold solve says nothing against the calibration: use continuation, not seed tuning.
- **The transition's starting path.** Check how your ogcore builds the first guess of `w` and `r`
  for the transition (`TPI.run_TPI`, before the iteration loop). On master and the builds seen it
  applies the last industry's factor shares to aggregate output, capital and labour; where the last
  industry's capital share differs much from the economy's, the guess is far off in every period,
  including the steady-state tail, and the first iteration explodes (one model: guessed `r` 17%
  against 3.6% in its steady state; an iteration took eight minutes and the distance was 1,700).
  Read the paths a one-iteration probe saves before blaming the calibration; the fix is a guess
  from the last industry's own output, labour and capital (history: ETH, OGC).

**Check.** The anchor solves, with every price 1; when the work compares with a single model, it
also reproduces that model's steady state (same `r` and `factor`). The continuation log shows every
step and the final `t` = 1; the run follows og-run-rules.md.

## Validation

**Principle.** A solved multi-industry model is checked three ways: its plumbing (does it
reproduce the single-industry economy when industries are identical?), its structure against the
data (are industries sized like the economy's?), and, when the work compares, its agreement with
the single-industry model.

**Examples.**
- **Structural checks after every solve:** every `Y_m`, `K_m`, `L_m`, `p_m` positive; the
  numeraire's price 1 (the last industry by default; the capital bundle where several industries
  make capital goods); `r` and `K/Y` in a plausible band; output shares sum to 1. [PHL] [BRA]
- **Equivalence test.** Identical industries (flat `gamma`, `Z` = 1, `epsilon` = 1, `gamma_g` = 0,
  one `cit_rate`, `delta_tau_annual` and `inv_tax_credit` for all, and one `tau_c` for every good,
  since per-good rates change the composite price and revenue) with the overlay's `alpha_c`
  and `io_matrix` and the converted `chi` reproduce the M=1 economy to
  solver precision: `r`, `w`, total `K` and `L`, nominal consumption (`p_tilde·C`), every `p_m` = 1
  (BRA: relative 1e-8). It holds exactly only at `gamma_g` = 0: public capital enters every
  industry, so with `gamma_g` > 0 industry scale matters. It proves the overlay, the mapping and the
  conversion are right, and separates calibration effects from structure. Running it with one good
  and with several isolates the units effect. Where ages sit at the `chi_n` cap, expect small
  differences, or test with a profile below the cap. (history: BRA)
- **Solved shares against the data:** value-added and employment shares by industry, the
  consumption basket, and the fiscal moments the single model targets. Measure what remains on the
  last industry as structure.md ("Which industry goes last") describes; whether it is acceptable
  depends on the policy question. A further check that has worked: correlate the model's labour by
  industry with the table's labour income by industry. (history: ZAF, BRA)
- **Value everything at prices:** consumption as each good's quantity times its price, government
  consumption and infrastructure at their composite prices, value added as each industry's price
  times its output. A dashboard written for one good sums quantities and reports nonsense once
  there are several [ETH] (history: ETH). A bug in the repo's own scoring is fixed or reported
  there; a number the repo has no route for follows og-country-calibration's validation guidance.
- **Score spending and the foreign accounts** in the first years: consumption, investment,
  government, exports and imports, and the foreign accounts as stocks and flows (foreign-owned
  capital, foreign investment, the current account). A `zeta_K` tuned to the foreign-owned stock
  can reverse the flow (og-country-calibration, macro-open-economy.md).
- **Dashboard against the single model**, when the work compares (when the target is the data,
  this is a reference, and a gap from the single model is read, not closed):
  - *equal* (targets and policy): `D/Y`, `D_f/D`, tax rates, transfer and spending shares;
  - *close* (single-digit percent): `K/Y`, `p_tilde·C/Y`, aggregate `L`, `factor`;
  - *ballpark with a written reason* (1–2pp on rates, 10–15% on ratios): `r`, `r_p`, `K_f/K`,
    `B/Y`. The multi usually sits a little higher on `r` and the foreign-owned share; know why;
  - *not comparable raw:* `Y`, `w`, `C` levels (different units), raw `C/Y` in the multi, the last
    industry's nominal output share. [PHL]
- **The same reform through both models,** when comparing: same signs, similar magnitudes in the
  percent-change tables. Different reforms in the two examples make the comparison impossible.
  (history: PHL)
- **A coupled baseline reproduces the calibration's own,** when another tool (a coupling with CLEWs,
  for example) builds the baseline: its steady state matches the reference run to solver precision.
  (history: PHL)
- **The shipped calibration has a solve on record**, from a fresh install of the commit under
  review. A review that cannot solve reads saved runs with their provenance (commit, ogcore,
  environment) and calls their numbers indications when these differ from what is shipped.

**Fit for this use.** A review gives a verdict per intended use, with what must hold for each:
- *Industry results for tax research:* industries sized like the economy (structure.md, the
  static check, reported with results); capital shares at rung 2 or better (inputs.md); `Z` built
  without unit artefacts; tax rates by good or industry where the reform differs by them.
- *Coupling with CLEWs:* the electricity checks in electricity.md, a baseline transition, and the
  coupling reading the calibrated values and mapping.
- *Aggregate results:* the dashboard against the single model.
Until the conditions hold, say which results are not reportable (history: PHL).

**Fault-finding,** when comparing with a single model:
- `r` and the foreign-owned share both high in the multi: the chi conversion first.
- `K/Y` off: the `gamma` level or its weights.
- `C/Y` off: a raw `C/Y` comparison, or the `alpha_c`/`tau_c` mapping.
- `factor` off: a level misalignment upstream; settle it before anything else.
- Everything off after a recalibration: a shared value did not propagate (packaging).
- One industry's `Z` far out of line: its employment coverage (inputs.md).

## Interpretation caveats

State these with results:
- The last industry's nominal output share holds all non-consumption demand, net of remittances
  and aid (structure.md).
- `L_m` is in efficiency units, not workers; one wage holds across industries.
- Exact agreement with M=1 holds only at `gamma_g` = 0.
- The chi conversion is inexact at ages clipped at the `chi_n` cap; say how many.
- Industry results inherit the table's vintage and the structure choices (structure.md).

## Tests worth having

- The overlay holds exactly the intended keys; the packaged overlay equals the builder's output.
- Base then overlay leaves economy-wide values equal to the base's.
- `chi_n` and `chi_b` equal base × `k^(σ−1)`, clipped at the cap; the count of clipped ages.
- `alpha_c` sums to 1; every `io_matrix` row sums to 1; the last industry's `Z` is 1; every `Z`
  within OG-Core's range; `gamma_g` and `epsilon` have M values, `gamma_g` equal to the base's.
- Aggregates reproduce the single model where they should (VA-weighted `gamma`, collections).
- Numbers and tables quoted in the docs equal the builder's output.
- The equivalence test (mark it local if slow).
- Whether the repo tests the continuation solve, the example, and the calibrated steady state
  against data. Where it does not, say so where the work is presented rather than implying
  coverage. (history: BRA)
