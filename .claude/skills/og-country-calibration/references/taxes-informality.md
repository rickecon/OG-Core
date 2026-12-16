# Taxes and informality

Contents
- Every rate is an effective rate
- Payroll tax
- The bequest tax
- The corporate tax block
- The income-tax form
- Fitting a progressive form to the schedule (GS, HSV)
- Informality
- Revenue OG-Core has no line for
- Effective rates size reforms

Sections follow the lesson parts and tags described in SKILL.md. Confirm parameter shapes in your
ogcore's `default_parameters.json` (`number_dims`) and formulas in `tax.py`, `txfunc.py` and
`aggregates.py`.

## Every rate is an effective rate

**Principle.** For every instrument, rate = collections ÷ the model's own base for that instrument:
personal income tax, `tau_c` (VAT and all other indirect taxes on household consumption), the
corporate tax (through the block below), `tau_payroll`, `tau_bq` and the wealth tax. Statutory
rates collect well above what countries raise, sometimes many times over; the excess hides
spending above revenue (fiscal-consistency.md) and mis-sizes every reform.

**Examples.** Collections by instrument from the national revenue authority, the OECD Revenue
Statistics country note, or the IMF fiscal tables, on one GDP basis. `tau_c` = consumption-tax
collections ÷ household consumption at producer prices, with VAT collected on government purchases
or investment netted out or the choice stated.

**Warnings.** An informality adjustment applied to one instrument and not another (income tax
discounted, payroll left statutory) leaves the second one too high. [BRA]

**Check.** Model revenue by instrument against collections, each its own dashboard row.

## Payroll tax

**Principle.** `tau_payroll` (by year and income group where its `number_dims` is 2; an older
flat-list value may not load) is levied on wages on top of the income-tax function, so it belongs
only where the income-tax function excludes payroll. Functions estimated from microdata (OG-USA)
already include it and `tau_payroll` stays zero. Otherwise, social contributions over the covered
groups' wage bill.

**How revenue is reported** (check `aggregates.get_payroll_tax_revenue` in your build): with
`tau_payroll` nonzero, payroll revenue is computed directly and `frac_tax_payroll` is ignored; with
`tau_payroll` zero, `frac_tax_payroll` splits the income-tax total into income tax and payroll. Its
default (about 0.47, from OG-USA) then reports almost half your income tax as payroll; it belongs
at 0 when the function is income tax only.

**Warnings.** A statutory payroll rate on the whole wage bill collected a hidden 5.8% of GDP on top
of the income tax, reported on the income-tax line. [PHL]

**Check.** `frac_tax_payroll` is 0 unless the income-tax function includes payroll;
`payroll_tax_revenue`/Y against contributions; the combined household take against
income tax plus contributions.

## The bequest tax

**Principle.** `tau_bq` = estate and gift tax collections ÷ the model's bequest flow; usually close
to zero, since deductions, exemptions and non-filing put effective estate taxation one to two orders
of magnitude below statutory.

**Warnings.** Copied statutory values collected 1–4% of GDP against almost nothing in the data.
[ZAF, PHL, IDN, ETH, BRA]

**Check.** Grep the JSON: a `tau_bq` equal to a statutory rate, or copied from a sibling, is the
error.

## The corporate tax block

**Principle.** OG-Core's business tax rate is `cit_rate × c_corp_share_of_assets ×
adjustment_factor_for_cit_receipts`; only the product is identified by collections. Keeping
`cit_rate` statutory, setting `c_corp_share_of_assets` from data (or leaving it with a stated
reason) and tuning the adjustment factor to corporate tax collections from ordinary business has
worked. `delta_tau_annual` (tax depreciation, a US 0.027 by default) and `inv_tax_credit` come from
the country's tax law; they enter the firm's return (method.md).

**Applies when** resource revenue is large: royalties, petroleum taxes and state oil-company
profits are rents, not a tax on the saving and investment margin.

**Warnings.** Loaded onto the adjustment factor, resource revenue raises the tax on all capital,
depresses `K/Y` and mis-sizes corporate tax reforms. Options seen: a resource industry
(og-multi-industry-calibration), or netting it against spending and saying so.

**Check.** Model business tax over GDP against corporate collections excluding resource taxes;
`delta_tau_annual` and `inv_tax_credit` documented.

## The income-tax form

**Principle.** The highest form the data support:
1. A flat (`linear`) rate from collections over the base: a first pass.
2. A progressive parametric form fitted to the statutory schedule and to collections; it needs only
   the schedule and a collections total. GS (Gouveia-Strauss) has been the default.
3. Functions estimated from tax microdata by age and year (OG-USA via Tax-Calculator), where a
   microsimulation model and filer data exist; this wins where it is available.

**Warnings.** GS's effective rate is positive for positive parameters and income and tends to zero
at low incomes. HSV's is negative below `y = λ^(1/τ)`, a subsidy that drains revenue: on one country
it added to a debt runaway whose root cause was a budget that did not balance. [ZAF]

## Fitting a progressive form to the schedule (GS, HSV)

Both forms use the same parameters for `etr_params`, `mtrx_params` (the marginal rate on labour
income) and `mtry_params` (on capital income), varying by year and age, not by income group. Incomes
enter in currency through `factor`, so scale parameters carry income units: re-expressing
`mean_income_data` in thousands or millions rescales GS's `φ2` by `unit^φ1` and nothing else.

**GS** (`tax_func_type = "GS"`, parameters `φ0, φ1, φ2`): `T(y) = φ0·(y − (y^−φ1 + φ2)^(−1/φ1))` on
total income; the effective rate rises from near zero toward `φ0`.
- `φ0` anchored at the statutory top marginal rate. If no `φ2` reaches collections, a small,
  documented lift of `φ0` is the fallback, said as a departure from the law's top rate. [ZAF]
- `φ1` (curvature) fitted to the schedule's shape.
- `φ2` (scale) tuned in the model to income-tax collections; the informality wedge enters here or
  through a compliance scale (Informality), not both. Revenue responds less than proportionally to
  `φ2` (top incomes pay near `φ0` whatever `φ2` is), so expect two or three iterations. [PHL]

**HSV** (`tax_func_type = "HSV"`, parameters `[λ, τ]`): `ETR = 1 − λ·y^(−τ)`. `τ` (progressivity)
does not depend on income units, so it is fitted to the schedule's shape; `λ` does, so it is tuned
to collections. Suited where the bottom-end subsidy is harmless.

**Check.** The fitted effective rate against the schedule at several incomes (well below the
threshold, at it, at the median, near the top) and revenue against collections; the bottom rate
pinned in a test as a bound, not an equality.

## Informality

**Principle.** Effective rates far below statutory have a reason; the rung the data support
represents it, and the docs say which.

**Examples**, lowest first.
1. A stated informality reason for low effective rates, with no mechanism.
2. Household non-compliance graded by lifetime-income group:
   `labor_income_tax_noncompliance_rate` and `capital_income_tax_noncompliance_rate`, by year and
   group, with the informal employment share setting how many bottom groups do not pay. The paying
   groups' tax reaches collections through `φ2` or a scale on the compliance shape, not both. [ETH]
3. An informal industry in a multi-industry model (no corporate or consumption tax, its own capital
   intensity and consumption share); illustrative unless anchored to revenue. With it, firm-side
   informality comes out of the corporate adjustment factor. [IDN]

**Warnings.**
- The non-compliance rate is the share of tax owed that is not paid: OG-Core multiplies the income
  tax by one minus it. The parameter's description in `default_parameters.json` says the opposite;
  the code governs.
- Non-compliance and `income_tax_filer` do not reduce payroll tax: `tau_payroll` by group, zero for
  the groups that do not contribute.
- Non-compliance and `income_tax_filer` = 0 act the same way in the income-tax arithmetic; the
  choice documents the reason (tax owed but not paid, or legally below the threshold). [ZAF]
- For a reform that changes compliance over time, transition revenue moves with it; if it tracks
  the baseline while labour supply moves, your ogcore applies the first year's compliance to the
  whole path.

**Check.** Revenue against collections with the compliance settings in place.

## Revenue OG-Core has no line for

**Principle.** Recurring non-tax revenue and residual taxes (often several percent of GDP) belong
in the model, on the instrument that prices the same margin, tuned to collections; left out, the
budget identity pushes model spending too low. [PHL]

**Examples.**
- Property-type taxes (recurrent property tax, transaction and stamp duties, local levies) on the
  wealth tax, made flat: `h_wealth = 1` and `m_wealth` small next to wealth in model units but
  positive (zero divides 0/0 at zero wealth, which entrants hold), `p_wealth` tuned.
- Government capital income from ordinary business (dividends of state enterprises and the central
  bank, interest income) and unallocable income taxes (final withholding) on the corporate
  adjustment factor.
- Fees and charges on `tau_c`.
- Or a stream netted against spending, said so (fiscal-consistency.md).

**Warnings.**
- One-offs (privatisation, fund transfers, concession fees) are not recurring.
- Estate and gift taxes are classed under property taxes (OECD heading 4300), and inside an "other"
  residual in some country notes: net them out so they do not count twice against `tau_bq`.
- Total income tax can exceed personal plus corporate income tax; the gap (OECD 1300, not
  allocable between persons and companies) is real revenue for the capital side.

## Effective rates size reforms

A statutory cut moves the business tax rate by the cut × `c_corp_share_of_assets` × the adjustment
factor. When the factor rose to carry true collections, the same corporate rate cut's steady-state
GDP effect roughly doubled. A calibration that misstates an instrument's effective rate mis-sizes
every reform that runs through it. [PHL]
