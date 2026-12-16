---
name: og-multi-industry-calibration
description: >-
  Helps with multi-industry (M>1) work in OG-Core country models: building, updating, reviewing or
  researching a calibration from a SAM, supply-use or input-output table. Use when deriving
  alpha_c, io_matrix, capital shares by industry, productivity by industry, taxes by good or
  industry, or electricity inputs; when choosing industries and goods; when solving or validating a
  multi-industry model; when relating it to a single-industry model; or when preparing it for
  coupling with CLEWs through MUIOGO.
---

# Multi-industry work in OG-Core

This skill helps with whatever multi-industry task the user sets: a new calibration, an update, a
review, research that stands on its own, or a single-industry model derived from a multi-industry
one. It gives what has been learned: how OG-Core treats industries, the data and methods
that have worked, the evidence from each country tried, the traps, and checks that tell good work
from bad. The user sets the task. Read the country's data and its model first, then the history:
the history's numbers come from particular tables and can anchor a judgment before the data are
seen. Then decide.

Everything here comes from explorations (OG-PHL, OG-ZAF, OG-BRA, OG-ETH, OG-IDN, OG-UK, the
mini-SAM library, the OG-CLEWS link). None is a reference implementation; each got some things
right and some wrong. A tag such as `[PHL]` records where a lesson was learned, not where it
applies; `(history: PHL)` points to the case, with its numbers and evidence, in
`references/lessons/PHL.md` (start from [lessons/INDEX.md](references/lessons/INDEX.md); source in
Model-tools [`docs/og-lessons/`](https://github.com/EAPD-DRB/Model-tools/tree/main/docs/og-lessons)).
Codes that are not countries: `MSL` the mini-SAM library, `OGC` OG-Core issues and placebo runs,
`GBR` OG-UK. A tag on the country you are working on is a claim to verify on its material, not a
finding.

## What a good multi-industry calibration is

Unless the user sets another task, the aim is a model whose base year looks like the country's
data:
- **Every industry price is 1 in the table's year** (the year the table describes, once brought to
  the model's start year), so the table's values are the model's quantities. A base year priced
  away from 1 can make the fit look better than it is (inputs.md, "Capital by industry and
  productivity").
- **Industry structure, spending and the foreign accounts, stocks and flows, match the data,**
  valued at industry prices (alignment.md, "Validation").
- **Remaining gaps are reported with their measured causes,** not closed by scaling every industry.

Economy-wide values come from the country calibration (og-country-calibration). A
single-industry model is a reference; agreeing with one is a context with its own rules
(alignment.md).

## How OG-Core treats industries

Check these against the ogcore you run.

- `M` industries produce with capital, labour and public capital; `I` consumption goods are
  fixed-coefficient bundles of industry output (`io_matrix`, I × M, rows sum to 1); households buy
  goods with budget shares `alpha_c` above a subsistence quantity of each good `c_min` (a linear
  expenditure system).
- By default the last industry is the numeraire. Unless your ogcore can split them across
  industries, it also supplies all private investment, government consumption, public investment
  and net capital outflows, and its balance is reduced by remittances and foreign aid (inflows, not
  demand); see [structure.md](references/structure.md), "Which industry goes last". Where several
  industries make capital goods, the capital bundle is the numeraire instead; with trade by
  industry, exports have a demand by industry. Check which your ogcore has.
- One wage and one depreciation rate for the economy; households do not choose an industry.
- Public capital is non-rival: every industry uses the whole stock, so each industry's total
  capital share must be at least its `gamma_g` (inputs.md, "Capital shares").
- The composite consumption price is not normalised: with several goods it carries a units
  constant, so preference weights calibrated in a single-good model need converting.

## Common situations

The task decides which of these matter; none is required.

- **Agreeing with a single-industry model**, in either direction: what must be equal, what may
  differ, and how to carry values across ([alignment.md](references/alignment.md)).
- **Coupling with CLEWs through MUIOGO**: electricity as its own industry and good, the electricity
  cells measured carefully, a baseline transition ([electricity.md](references/electricity.md)).
- **Research that stands alone**: the data and structure choices still apply; the alignment ones
  apply only if comparing.
- **Reviewing a calibration**: a verdict per intended use (industry tax work, coupling, aggregate
  results), with what must hold for each ([alignment.md](references/alignment.md), Validation).

## Where to look

| File | For |
|---|---|
| [data.md](references/data.md) | Choosing and checking the table; benchmark or update; rebalancing to current totals; mappings that cover every code |
| [structure.md](references/structure.md) | Which industries and goods; which industry goes last; real estate and rents; goods with no supply |
| [inputs.md](references/inputs.md) | Budget shares, imports, io_matrix, capital shares, employment, productivity, taxes, public capital, subsistence by good |
| [electricity.md](references/electricity.md) | The electricity cells, the electricity inputs by industry, what coupling needs |
| [alignment.md](references/alignment.md) | Packaging, carrying values from or to a single-industry model, the preference conversion, solving, validation |
| [og-run-rules.md](references/og-run-rules.md) | Before any solve |

## The traps that cost the most

- **Scaling every industry to hit an aggregate at the model's own industry mix** (its first-year
  value-added shares, against the table's), when the mix is off because something else is
  (investment, exports) (inputs.md, "Capital shares by industry").
- **An export composition from an old table** where your ogcore has trade by industry, and items
  mapped one-to-one where they cover several goods (data.md).
- **Tuning `zeta_K` to the foreign-owned stock while the foreign-capital flow goes the wrong way**
  (alignment.md, "Validation").

## Related skills

`og-country-calibration` (the single-industry calibration and the calibration PR), `og-run`
(running solves), `og-solver-diagnosis` (a solve that fails or looks wrong), `og-scenario-report`
(presenting results), `og-clews-linked-run` in MUIOGO-AI (coupled runs). If one is not available,
do the job directly and say which skill would have covered it.

## Additions in OG-Core

Added in this repository's copy (not in Model-tools); the text above is unchanged. Confirm the
country repo targets the newest ogcore first (og-country-ogcore-update): the multi-industry code
paths have changed often. OG-Core's history for firms, industries and public capital is in
og-country-calibration's `references/og-core-history.md`; the lessons folder here also carries the
USA file and the 2026-12-15 additions. A PR that changes Python code adds tests (og-pr-tests).
