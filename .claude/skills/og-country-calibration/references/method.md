# Method: moments, levers and the dashboard

Contents
- Write the equations down before touching a parameter
- Finding every lever on a moment
- Sweep the defaults you did not source
- Diagnosing a gap that will not close
- A path that matches can rest on a bug
- Why the baseline transition matters

Sections follow the lesson parts and tags described in SKILL.md.

## Write the equations down before touching a parameter

**Principle.** Convention names one lever per moment; the equations OG-Core evaluates (`firm.py`,
`aggregates.py`, `household.py`, `fiscal.py`, `tax.py`) usually show several. A moment × lever
table, built from them, lists for each target moment its closed form, every parameter in it marked
sourced / tuned to a named moment / defaulted with a reason, and the other moments that share those
parameters. It is also a tuning order: sourced levers first, then tuned dials, then a re-check of
what shares a lever with what moved.

**Example, `K/Y`** (single industry, `epsilon` = 1, output price 1). From `firm.get_r`,
`r = (1 − tau_b)·MPK − delta + tau_b·delta_tau + inv_tax_credit·delta`, so

```
K/Y = (1 − tau_b)·gamma / (r + delta − tau_b·delta_tau − inv_tax_credit·delta)

  gamma            sourced (capital share)
  delta            sourced (private CFC / private K)
  tau_b            = cit_rate × c_corp_share_of_assets × adjustment_factor_for_cit_receipts
                     (only the product is identified)
  delta_tau        tax depreciation (default a US value)
  inv_tax_credit   default 0
  r                not a parameter: households' saving and the open-economy block set it.
                     Households earn r_p, an average of the owners' return on capital
                     r + (1 − tau_b)·MPK_g·K_g/K and the government rate r_gov on debt
                     (aggregates.get_r_p). So beta, sigma, g_y, debt_ratio_ss,
                     r_gov_scale and r_gov_shift, zeta_K and world_int_rate all move K/Y.

  shares levers with: I/Y, C/Y, K_f/K, r
```

**Warnings.** The tax terms can move the ratio by more than ten percent; `gamma/(r + delta)` points
at the wrong lever. Convention names patience for `K/Y`; the table has about a dozen. [JPN]

**Check.** Each solved moment reproduces from its closed form to four decimals; a mismatch means the
wrong equation was read.

## Finding every lever on a moment

**Principle.** Every parameter ends in one of three states: sourced; tuned to a named moment;
defaulted with a written reason. A placeholder is open work (a marker such as `NEEDS TUNING`,
`TODO` or `PLACEHOLDER` fails a test before release). Two moments that move together are one
gap: too little capital means too little investment, and consumption, the residual, absorbs it.

**Warnings.**
- A lever that runs out of road (a value that will not solve, or one outside its plausible range)
  is the wrong lever, not proof that the gap is structural. A parameter stuck at its bound usually
  means another input is wrong or a mechanism is missing; read it economically (units first, then
  the economics) before widening the bound or asking for an OG-Core change.
- A capital-output miss written up as a family trait was a foreign-capital share left at a
  placeholder for fourteen rounds; setting it from data closed most of that gap and of a separate
  consumption gap (history: JPN). A labour-disutility bound that looked binding was units; a
  patience bound was a real signal (history: ETH).

## Sweep the defaults you did not source

**Principle.** Relevance depends on settings chosen later: the world rate is invisible at a low
`zeta_K` and sets `r` at a high one. After the inputs settle, perturbing each unsourced parameter
and recording which target moments move shows which need a source or an explicit declaration.
[JPN]

## Diagnosing a gap that will not close

**Principle.** Identities the model and the data share decompose a gap before any lever moves:
investment = domestic saving + net foreign financing; the current account from flows against the
change in foreign liabilities. The missing half names the lever (saving: patience and preferences;
foreign financing: `zeta_K`, external debt, payments abroad). Candidate channels are measured in
today's data, not in the country's history, then each probed once, at a bound, on the transition, recording what it buys and what
it costs on the other moments.

**Warnings.** A misread consumption series made a saving gap look like a financing gap; a week went
to the capital share, the state, `zeta_K` and state-enterprise loans before the decomposition showed
it was household saving. [ETH]

On the data side the balance of payments completes the identity: national saving is domestic
saving plus net income and transfers from abroad, and national saving less investment is the
current account. Compare saving by sector on one interest basis: the model counts real interest,
so with a negative real rate on government debt its government saves more, and households less,
than the nominal accounts show [ETH] (history: ETH).

**Check.** The identities close on both sides (validation-dashboard.md) before any lever moves.

## A path that matches can rest on a bug

**Principle.** A tuned dial absorbs whatever is wrong where it was tuned, a bug included. A path
that matches the data may match for the wrong reason, and a fix to the model (an OG-Core change, a
corrected input) then shows up as a new gap. Before accepting a path, name what each tuned dial
is absorbing; after a model fix, retune the dials that touched the affected moments.

**Warnings.** A single-industry model's slow, plausible decline in foreign-owned capital came from
an OG-Core defect that leaves public capital out of the capital demanded at the world rate
(OG-Core issue #801), doubling the gap foreign capital follows (0.94 against 0.42 of GDP in the
first year); a `zeta_K` tuned in the first year absorbed it [ETH] (history: ETH).

**Check.** For each tuned dial, the moment it was tuned to and the mechanism behind its value; a
value that only makes sense with the defect present is retuned once it is fixed. Does your ogcore
carry a fix for #801?

## Why the baseline transition matters

The steady state uses one number from each time-varying path (its last value), so a whole
mis-specified path is invisible to it, and so is the measured starting point (debt, wealth,
population). The baseline transition, with the fiscal path panel and the early-year dashboard rows,
is where these show. A wrong demographic window survived eleven steady-state rounds with every
fiscal moment within 0.2 points of GDP; one transition run caught it. [JPN]
