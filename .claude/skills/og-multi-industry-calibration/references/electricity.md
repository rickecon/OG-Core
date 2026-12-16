# Electricity

For work that involves electricity, or a multi-industry model that will be coupled with CLEWs
through MUIOGO. Research that does not touch electricity can skip this file; nothing here is a
requirement of a multi-industry calibration as such.

Contents
- Why the electricity cells matter
- Electricity as its own industry and its own good
- Checking the electricity inputs by industry
- The electricity industry's own column; power sold abroad or to data centres
- Households' electricity
- Correcting the cells and reporting a range
- What else coupling depends on
- Checks

## Why the electricity cells matter

**Principle.** OG-Core's industries produce from capital, labour and public capital only; no
industry buys electricity. A coupled run therefore brings a CLEWs electricity price into the model
in two parts: a cost push on each industry, sized by the electricity it buys per unit of its
output, and a price change on the household good that holds electricity. The electricity each
industry buys per unit of its output, in value, is called here the **electricity inputs by
industry**. Those sizes come from a few cells of the table, so those cells largely decide coupled
results.

**Evidence.**
- The cost push carried almost all of the coupled GDP effect; the household part moved GDP little
  and carries the household price response and who bears it [PHL] (history: PHL).
- Swapping the table's vintage, with nothing else changed, almost doubled the coupled GDP effect,
  and the electricity inputs by industry alone reproduced the swap. For an economy-wide tax reform
  the same swap hardly mattered [PHL] (history: PHL).

So treat the electricity inputs by industry as a calibrated input with its own evidence and range,
not as whatever one table says.

## Electricity as its own industry and its own good

What coupling needs, conceptually (check what the coupling tool you use reads):
- **An industry that is electricity alone.** Fused with water or other utilities, an electricity
  price has no industry to land on, and the energy channels cannot attach. ISIC 35 includes piped
  gas and steam, which tables rarely separate; that is usually acceptable, but say so.
- **A household good that holds electricity**, ideally its own good. A broader energy good works,
  but then electricity's share of it (its `io_matrix` cell, below) sets how much of the price reaches
  households.
- **Electricity inputs for each model industry**, on the same industries and aggregation as the
  model. Make sure the coupling uses the calibrated values; if it recomputes them
  from a raw table file shipped with the package, the checking below never reaches the results.
  It also reads the mapping from the installed package: where branches diverge (industries merged
  on one of them), check which branch the coupling installs and that its mapping keeps electricity
  separate (history: PHL).
- **A solved baseline transition** (see "What else coupling depends on").

Check the table first: does it isolate electricity as an industry and a product? Many do (OECD
tables, IFPRI and UNU-WIDER SAMs, IBGE, BEA detail); some fuse it with water (several African supply
and use tables) or with gas and water (BEA summary) [MSL] (history: MSL). structure.md
covers choosing the industry and goods set.

## Checking the electricity inputs by industry

**Principle.** The objective is electricity cells that reflect the economy and give OG and CLEWs the
same electricity sizes. No single source has been reliable: each table checked was right somewhere
and 30–40% wrong somewhere else [PHL, IDN] (history: PHL, IDN). Physical use per unit of real
output is the stable part; the money value moves with prices and with how the table was compiled:

    electricity bought / output = kWh per unit of real output × price the industry pays / output price

**Examples, best first:**
1. **A national survey of businesses** that records the electricity bill next to sales or output.
   It has served as the referee between two vintages of one SAM (history: PHL), and India's and
   Indonesia's surveys gave similar checks [IDN] (history: IDN, MSL); recompute it on your table. Needs: the survey's electricity cost item and
   output, mapped to the model's industries. Surveys miss small firms, so agreement within about 15%
   is as close as such checks show.
2. **World Bank Enterprise Surveys** (cost of electricity over sales, by firm) where no national
   survey exists, the direct measure most low-income countries have. Check them against a table or
   a national survey of the same year where one exists, and report the agreement (history: MSL).
3. **A table that agrees with a survey or with another table of the same year.** Two tables of the
   same year differ by about 15% in these cells; that is the floor any method can be shown to reach
   (history: MSL).
4. **Level from utility revenue, split from the energy balance**, where no survey is reachable
   and no trusted weight exists (common in low-income countries). The level: the utilities' sales
   revenue by user class (and power exports); the split: the energy balance's user classes
   (households, industry, commerce and public, transport) priced at what each class pays, with the
   table's pattern kept inside each class. It needs utility annual reports and the balance. It is
   a weaker rung (the split inside a class is still the table's); report it as such, with a range
   [ETH] (history: ETH).
5. **Carrying a trusted weight forward** to the model year: weight × (GWh used by that industry,
   ratio) × (average electricity price, ratio) / (industry output, ratio), all from published annual
   data (UN energy statistics, national accounts). Across 60 countries this matched the
   disagreement between two same-year tables for industry and services in middle- and high-income
   countries; it did not help agriculture, households or low-income countries (history: MSL).
   Energy use without the price did worse than leaving the old table.
6. **A table alone**, checked with the warning flags below and reported with a wide range.

**Warnings.**
- **Tariffs are the wrong price level** for firms. Large users buy on contract or wholesale
  markets: in one country manufacturers paid about two-thirds of the published industrial tariff
  (history: PHL). Use what firms paid (a survey) or an average price from sales and revenue.
- **The implied price per kWh** (a table's electricity purchases over the energy balance's GWh for
  that user) **and differences between vintages are flags, not corrections.** They point at a cell
  to check against a direct measure.
- **A wrong level is not a wrong split.** Compare the table's whole electricity row with what the
  utilities sold. Where the row is several times utility sales, the level is wrong and utility
  revenue sets it (rung 4); one SAM's row implied about five times the utility's average price per
  kWh [ETH] (history: ETH). Where the level is roughly right, resetting the split across industries
  from the energy balance made tables worse: it beat leaving the table alone in only 42% of cases
  (history: MSL).
- **Own generation is invisible.** Electricity a firm generates for itself is fuel and capital in the
  table, not an electricity purchase; Indonesian manufacturers generated about a quarter of what they
  used [IDN] (history: IDN). Where self-generation or diesel back-up is common, the cost push on those
  industries is understated, and CLEWs may count that generation elsewhere. Say which.
- **In low-income countries no table-based method has been validated**: tables there disagree
  most. Use a direct measure (rung 1 or 2), or rung 4 where none is reachable (history: MSL, ETH).

## The electricity industry's own column; power sold abroad or to data centres

- **The industry's own column can be implausible**: value added about 10% of output, inputs mostly
  finance and machinery, no power trade [ETH] (history: ETH). Check its cost structure and power
  trade against utility accounts. Where the column is implausible, set its value-added share from
  the utilities' audited accounts or from peer utilities of the same technology (a hydro-based
  utility's costs are mostly depreciation and interest, so value added is most of output); state
  the assumption and its range, and enter it through the rebalancing. This share also sets the
  household good's electricity content (below).
- **Power exports**: a table may record none while the balance shows cross-border sales. They are
  exports in the table; without trade by industry, OG-Core has no export demand of its own
  (structure.md).
- **Electricity sold to data miners or data centres**, often paid in foreign currency, can be a
  large share of generation (a quarter in one country [ETH], history: ETH). Treat it as exports
  (output leaves the country), as an input of a domestic industry, or outside the model; the choice
  changes the electricity industry's size and whether OG and CLEWs count the same demand. Decide it
  with the CLEWs side and say which.

## Households' electricity

Where the household cell should come from is unsettled; the evidence points both ways.
- **From the energy balance** (household GWh × the price households pay): where tables are compiled
  from household surveys, moving the household cell with its GWh and price cut the error sharply
  (IFPRI SAMs, Eurostat tables), but not on tables that estimate these cells (OECD) (history:
  MSL). Unlike firms, households mostly pay the published residential tariff, so the implied price
  per kWh is a usable check here; compute it on your table (history: PHL).
- **Keep the table's value**: a later 60-country test of carrying the cell forward with energy and
  price data found no gain for households over the old table (history: MSL).

When the work is coupled with CLEWs, taking households' electricity from the same energy balance
CLEWs is calibrated to keeps the two models consistent on household demand; weigh that against
what the table evidence says for this country (how the table was compiled, its implied household
price against residential tariffs). Report which you chose and why.

The household good's **electricity content** is its `io_matrix` cell for the electricity industry,
and it sizes the household price change in a coupled run. With a traced `io_matrix` (inputs.md), the
electricity good's row spreads over the industries that supply electricity's inputs, so the cell is
roughly the electricity industry's value-added share of its output: small where the table's column
is implausible, larger once it is corrected (history: ETH). Recompute it on your table. Decide whether the CLEWs price stands for the whole delivered
price of household electricity (then the cell understates it) or for the electricity industry's own
cost, and check the cell before a coupled run.

The **subsistence floor** on the electricity good (`c_min`, inputs.md) sets how household electricity
demand responds to price and income: with a floor, electricity behaves as a necessity and a price
rise falls harder on poorer households; with no floor (the whole floor on food), its demand moves in
proportion to spending above the floor. Where Engel curves by good exist, set it from them; any floor
must sit below every group's baseline electricity consumption.

## Correcting the cells and reporting a range

- **Corrections enter through the rebalancing** (data.md): hold the checked cells fixed inside the
  balancing rather than overwriting them afterwards, which unbalances the table.
- **Report a range** for the electricity inputs by industry (about 20% between tables a few years
  apart, more between vintages of one SAM) (history: MSL) and show the coupled result at both
  ends, with the sources behind each.
- Keep the evidence (survey tables, implied prices, the carry-forward inputs) with the calibration,
  so the next update can redo the check.

## What else coupling depends on

- **A baseline transition.** Coupling compares a reform transition with a baseline transition, year
  by year, and uses baseline prices and quantities. A multi-industry model that solves only its
  steady state is not ready. With no shock, the coupled baseline should reproduce the calibration's
  own baseline.
- **The last industry.** Its choice changes how an electricity price reaches the other
  industries; check it as structure.md ("Which industry goes last") describes before a coupled run.
- **The CLEWs side uses the energy balance.** CLEWs electricity demand by sector is calibrated to the
  national energy statistics [PHL] (history: PHL). Wherever the OG side uses physical quantities
  (implied prices, carrying a weight forward), take them from the same balance, so the two models
  count the same electricity for each user.

## Checks

- Electricity is its own industry, and its own good or a stated share of one.
- The electricity inputs by industry are anchored on a direct measure or on a table that agrees
  with one, with each source named.
- Implied prices per kWh by user are computed and compared with what that user pays; any large gap is
  explained or the cell corrected through the rebalancing.
- The table's electricity row is compared with utility sales (level), separately from the split.
- The electricity industry's value-added share is checked against utility accounts or peers.
- Own generation, power trade and sales to data miners are noted, with their treatment.
- The household cell's source is stated, and its implied price compared with residential tariffs.
- The electricity good's `io_matrix` cell for the electricity industry is reported and its meaning
  decided.
- The range of the electricity inputs by industry and its effect on the coupled result are
  reported.
- The coupled baseline reproduces the calibration's baseline.
