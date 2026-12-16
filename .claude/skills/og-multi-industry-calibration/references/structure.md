# Industries and goods: choosing the structure

How many industries and goods, which codes go where, and which industry goes last. These choices
come before any input is derived, and they decide what the model can answer. Reading the table is
in data.md; deriving the inputs for the chosen structure is in inputs.md.

Contents
- Choosing industries and goods for the task
- One worked set: the OG-CLEWS industries and goods
- Splitting out electricity, water and fuels
- Which industry goes last
- Real estate, imputed rent and resource rents
- Goods with little or no domestic supply
- Household energy: fuels and biomass
- Keeping goods split that users need

## Choosing industries and goods for the task

**Principle.** Split what the questions need and the data identify; group the rest. Each industry
needs a value-added share, a capital share, employment and a productivity the data can support, and
each good a budget share, a row of `io_matrix` and possibly a tax rate. A split the data cannot
fill only adds parameters set by assumption.

What drives the choice:
- **The questions.** A tax on one good needs that good on its own (`tau_c` is per good); a policy
  for one industry needs that industry (`cit_rate`, `gamma`, `Z` are per industry); energy work
  needs electricity on its own on both sides.
- **The table's detail.** A split is only as clean as the table's codes: an industry the table
  bundles with another cannot be separated without outside data (below).
- **Solving.** More industries with widely different capital shares and productivities spread
  relative prices, and the steady state then needs continuation (alignment.md).

**Check.** For each industry and good, name the question it serves or the reason it is grouped, and
the table codes it holds. Every table activity sits in exactly one industry (a test): an activity
listed twice in the map from industries to table codes is counted twice in every sum over it,
silently [PHL] (history: PHL).

## One worked set: the OG-CLEWS industries and goods

One set has been used across countries for work that couples OG-Core with CLEWs, and as a common
basis for comparing tables (history: MSL). It is an example, not a requirement:

- **Industries (8):** Agriculture, Mining, Electricity, Water, Construction, Trade and transport,
  Services, Manufacturing.
- **Goods (6):** Food, Electricity, Fuels, Other non-durables, Durables, Services.

Rationale: electricity is its own industry and its own good, so an electricity price from CLEWs
reaches producers and households directly rather than diluted in a utilities bundle; water is
separate so that it does not dilute electricity and can answer water questions; mining holds the
primary fuels; construction is separate as the main supplier of investment; fuels are their own
good so household fuel spending responds on its own. The set put
manufacturing last by convention; see "Which industry goes last" before copying that. Earlier
calibrations used five goods (Food, Energy, Non-durables, Durables, Services) [PHL, ZAF] or seven
with water and fuels split [BRA] (history: PHL, ZAF, BRA).

A country model may add detail its questions need (an informal industry, a large export crop). An
informal industry with no corporate tax, no consumption tax and low capital intensity has been
built as an illustration; it stays illustrative until anchored to revenue [IDN] (history: IDN).

## Splitting out electricity, water and fuels

**Principle.** A split industry or good holds whatever its codes hold. Know what rides along before
you name it.

**Warnings**
- **Electricity usually carries gas distribution and steam.** ISIC 35 is one division, and most
  tables have one product for it, so "Electricity" is an electricity-dominated network-utility bundle
  [BRA, PHL] (history: BRA). Separating pure power needs revenue data from the regulator or utilities.
- **Water usually carries sewerage and waste.** ISIC 36-39 together. Waste is labour-intensive, unlike
  water supply: on one table waste had eight times water supply's workforce [ZAF] (history: ZAF).
  Keep output and employment on the same boundary (data.md).
- **Some tables bundle electricity with water** (some African supply-use series) or with gas and
  water (summary US tables). Such a table cannot give an electricity industry on its own; say so,
  and treat any result read off that industry as a proxy.
- **Fuels are rarely their own product.** Refined petroleum often sits with chemicals or mining in
  SAMs; a "Fuels" good built from such a product carries the rest of it. One build's energy good
  left refined petroleum out entirely [ZAF] (history: ZAF).

**Check.** List the codes in each split industry and good and their shares of its value added or
spending; state what is not the named product.

## Which industry goes last

**How OG-Core treats it.** By default the last industry is the numeraire (prices are divided by its
price; with several industries making capital goods the capital bundle is the numeraire instead and
the last industry's price is not 1),
and, unless your ogcore can split them across industries, it supplies all private investment,
government consumption, public investment and net capital outflows; remittances and foreign aid
are inflows that reduce its required output (`Y − C − I − I_g − G − NCO + RM + aid` in the
resource constraint). The other industries produce consumption goods only. Check your ogcore: are
these placed on the last industry alone, or does the input-output structure carry rows saying which
industries supply them?

**Principle.** Choose so the model's industries are sized like the economy's. A static check on
your table decides, not a rule.

**Examples, best first**
1. **Your ogcore lets several industries supply these demands.** Fill each supply row your ogcore
   has from the table's final-demand columns, traced to industries like household demand:
   government consumption from the government column, investment from the investment column. Any
   demand still placed on the last industry alone (private investment, if only government rows
   exist) decides the choice as in rung 2.
2. **It does not.** Compute the static check for each candidate and choose the smallest gap: trace
   household demand to value added, put all other demand on the candidate, and compare the
   value-added shares with the table's (sum of absolute gaps). The industry that supplies most of
   investment (construction, or manufacturing where machinery is made at home) is one candidate;
   where government and exports outweigh investment, another can do better (services on one
   table, construction on another) (history: PHL, ETH). Without trade by industry OG-Core has no
   gross exports, only net flows; say how the check treats exports. Report the distortion that
   remains.
3. **Comparing with an existing calibration** that put manufacturing last: keep it for the
   comparison, and report the misallocation it carries.

**Warnings**
- **"Manufacturing last" is an inherited convention**, chosen as the "capital-goods-like" industry
  and never tested against a table. It can inflate the last industry several-fold and starve the
  industries that supply investment and government (history: ZAF, ETH), but no candidate is right
  by default: the result depends on the table, its vintage and rebalancing, so recompute it.
- **Large remittances or aid shrink the last industry** in the model, since they are netted against
  its output; include them in the static check where they are large.
- **Exports: does your ogcore have trade by industry?** Without it, OG-Core has no export demand of
  its own, so an industry that sells mostly abroad (mining of gold or oil, an export crop) is
  undersized whichever industry goes last; report the gap, which is not a reason to change the last
  industry. Grouping such an industry with a neighbour moves the gap into the neighbour rather than
  closing it [ETH] (history: ETH). With trade by industry, exports are demand: take their
  composition from the current year's trade data, not the table's, since an old table can miss an
  export boom, and map the items as data.md describes [ETH] (history: ETH).
- **Where the build normalises by the last industry,** `Z` and prices are relative to it. Code
  that normalises by position (`Z / Z[-1]`) changes the numeraire silently if someone reorders the
  mapping; assert the last industry's name.
- **For CLEWs coupling:** where the last industry's price is the numeraire, a cost push on it shows
  up in factor prices rather than its own price, and the choice changes how an electricity price
  reaches the other industries. Run the same electricity price with each candidate before settling
  (electricity.md).

**Check.** The static check for every candidate, with how exports were treated; solved value-added
shares by industry against the data, with the gap on the last industry stated; for CLEWs work, the
electricity cost push under each candidate. Report with results that the last industry's nominal
output share holds all non-consumption demand, net of remittances and aid, and is not a
value-added share.

## Real estate, imputed rent and resource rents

**Principle.** OG-Core has two private factors, capital and labour, so land and resource rent
count as capital, and the imputed rent of owner-occupied housing is all operating surplus. An
industry whose value added is mostly such income gets a capital share near 1, which is degenerate
for the solver and meaningless for policy.

**Examples**
- **Fold real estate into a broader services or finance group.** Every multi-industry build has done
  so; an earlier draft that kept it separate found a capital share of 0.98 [BRA] (history: BRA).
  Folding it dilutes that group's effective corporate tax (imputed rent sits in the denominator but
  is not taxed); say so.
- **The same for any activity whose surplus is mostly rent**, unless the questions need it on its
  own. Shares above 0.9, driven by imputed or resource rent, break solves. A solve is no evidence
  that a high share is right: it may come from an implausible column (inputs.md, Capital shares,
  Check).
- **Housing on the goods side** stays in the services good. It is a large part of household spending
  where rents are imputed for owner-occupiers (13% in one table); check that the table imputes
  it the same way as the national accounts' household consumption.

**Check.** No industry's capital share above about 0.9; where rent-heavy activities were folded,
say into what, and what that does to the group's capital share and tax rate. Where land rent stays
in agriculture and mineral rent in mining, the capital-share lesson in inputs.md applies.

## Goods with little or no domestic supply

**Principle.** `io_matrix` holds the domestic value added in each good. In OG-Core households buy
only domestic output, so a good that is mostly imported keeps only its domestic part: the
distribution margins and whatever domestic production there is.

**Warnings**
- **A fully imported good has nothing to trace.** With margins left on the producer, its row is all
  zeros and cannot be normalised (division by zero gives NaN), and the bad row can reach a solve
  (inputs.md, the `io_matrix` check).
- **A mostly imported good is mostly margins.** Traced at basic prices with margins given to
  trade, its row lands largely on trade and transport; traced at purchasers' prices, on the few
  domestic producers (data.md, Prices). Machinery, vehicles and refined fuels are the usual cases in
  economies without those industries.

**Examples, by situation**
- The good's domestic content is its distribution: trace at basic prices with margins on trade and
  transport, and say that the good's row is mostly margins.
- The good is small and the questions do not need it: fold it into a neighbouring good.
- The questions need it (a fuel price or tax) and it is fully imported: keep it, with its row on
  distribution, and note that OG-Core cannot represent its import price.

**Check.** Every `io_matrix` row sums to 1 with no NaN; for each good, the domestic share of its
supply and what its row is made of.

## Household energy: fuels and biomass

**Applies when** households cook and heat mostly with wood and charcoal, as in most low-income
countries.

**Principle.** Household energy is what households burn, not only what utilities sell. Where
biomass dominates, an energy or fuels good built from electricity and refined products misses most
of household energy, and an electricity price reaches a small share of the budget.

**Warnings**
- **Biomass sits in forestry**, partly as home consumption (activity-to-household cells, inputs.md).
  In one table, forestry products were about 6% of household consumption against 0.7% for
  electricity [ETH] (history: ETH).
- **Refined fuels sit with chemicals or mining** and are mostly imported in economies without
  refineries (above).

**Examples**
- For CLEWs work, put wood and charcoal in the fuels good with refined products, so the good that
  substitutes for electricity holds what households actually substitute. This needs the forestry
  product split between fuelwood and other forestry; where the table does not split it, use the
  household survey's spending on firewood and charcoal.
- **No survey split of fuels at hand:** state an assumption (for example, all household forestry
  purchases as fuel, a share of the petroleum-and-chemicals product as household fuel) with a
  range, and show how much the fuels good's budget share and `io_matrix` row move across it
  [ETH] (history: ETH).
- For fiscal work, where fuel taxes matter and biomass is untaxed, a fuels good of refined products
  alone may serve better; say what is left out.

**Check.** The energy goods' share of household spending against the household survey's energy
spending (purchased and own-produced), and what each energy good holds.

## Keeping goods split that users need

**Principle.** A model is used by people who ask about particular goods: an electricity tariff, a
fuel subsidy, value-added tax on food, water charges. A good merged into another cannot carry its own
tax rate or price response. Keep split the goods its users will ask about, even when small, as
long as the table isolates them.

**Warnings**
- **Merging is hard to undo for users.** A training or policy audience given a five-good model cannot
  run an electricity-tax scenario, and rebuilding the structure means a new calibration.
- **A small good costs little data.** Each extra good adds a budget share, a row of `io_matrix` and
  possibly a tax rate, all read from the table. One build kept water at under 1% of spending as its
  own good [BRA] (history: BRA).

**Check.** List the policy instruments the users have named and the good or industry each acts on;
each should map to one good or industry, not part of one.
