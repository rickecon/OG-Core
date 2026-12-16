# The table: choosing it, checking it, bringing it up to date

The multi-industry inputs come from one table (a SAM, a supply-use table or an input-output table)
plus a few satellite series. This file covers choosing that table, checking it against the national
accounts, rebalancing an old one, reading its accounts correctly, shipping it, and mapping its
codes. Deriving `alpha_c`, `io_matrix`, `gamma`, `Z`, taxes and employment by industry from it is
in inputs.md; choosing the industries and goods is in structure.md.

Contents
- What the table is for
- Choosing the table
- Checking it against the national accounts
- Bringing an old table to current totals
- Reading the table's own accounts
- Shipping the data
- Mapping codes to industries and goods

## What the table is for

**Principle.** The table gives structure: who buys what from whom, how each industry's value added
splits between factors, what households buy. Totals (GDP and its parts, value added by industry)
come from the national accounts the work uses (the single-industry model's, when there is one).
When the two disagree, the national accounts set the size and the table sets the shares within it,
after the totals for small industries have been checked (next sections).

Only one OG-Core input needs supply-chain information: `io_matrix`. `alpha_c`, the pattern of
`gamma` across industries and `Z` can be built from national accounts, a household budget survey,
employment by industry and a capital-output ratio when no table exists. A SAM adds nothing OG-Core
uses beyond what a supply-use or input-output table holds. [MSL]

## Choosing the table

**Principle.** Take the newest table compiled from the country's own benchmark data, then check
it. A newer table is not automatically better, and a table someone rolled forward is not a new
benchmark.

**Examples, best first** (what has worked, and what each needs):

1. **Statistics office or central bank supply-use or input-output tables.** Enough on their own;
   the make/use algebra runs on them directly. Some series publish the domestic use table and a
   domestic Leontief inverse ready made, which removes the import assumption altogether. [BRA]
2. **Research SAMs built on the official tables:** IFPRI's Nexus SAMs (standardised, about 40
   activities, labour by education, land and capital rows, ten household groups) and UNU-WIDER's
   country SAMs (with technical notes). Read the technical note for the official table underneath
   and its year. [PHL, ZAF, ETH, IDN]
3. **Multi-regional databases**, marked lower confidence: OECD ICIO (free), ADB MRIO (free, Asia
   and Pacific), Eora (free only for degree-granting academic institutions), GTAP (licensed). Their
   balancing departs from the national accounts and most lack household and factor detail.
4. **A donor structure**: a similar country's coefficients rebalanced to the target's own totals.
   Other countries' purchase patterns transfer poorly; the first round of purchases by each good's
   main producers should come from the country's own data, even a few numbers from an industrial
   survey (history: MSL).
5. **Uniform**: one `gamma`, `Z` = 1, and `io_matrix` from the direct producers of each good,
   with no supply chain (worst cell 32–45 points off on four tables, inputs.md). A floor to say
   you are on, not a calibration.

What matters is that the structure comes from the country's own compiled data; a research SAM is
as good as the official table it rests on.

**Benchmark or publisher's update.** Most statistics offices compile a full table only every five
to ten years and roll it forward in between. An agency's own annual update uses more information
(annual surveys at full detail) than you can, so prefer it to your own update of the same base. But
it carries the benchmark's structure forward: read it as the benchmark year's structure with newer
totals, not as fresh evidence on structure [BRA] (history: MSL). A research SAM labelled with a
recent year may carry a much older benchmark's production structure; its data paper says which
(history: ETH).

**Warnings**
- **Two tables of one country can differ more by compilation than by economics.** A new product
  list, margins routed differently or informal activity measured anew can move cells by tens of
  points between vintages; on one pair, household electricity went from 0.04% to 2.7% of household
  spending in four years [ZAF] (history: ZAF). Read a large jump between benchmarks as a method
  change first.
- **A research SAM can misplace an industry that tables built closer to the official data
  resolve**: one SAM put mining at 0.8% of value added against 2.7% in an input-output series built
  from the statistics office's tables, which placed petroleum extraction correctly [BRA] (history:
  BRA).

**Check.** Record which rung, the table's year, the official table and national-accounts base it
rests on, and whether its year is a benchmark or an update.

## Checking it against the national accounts

**Principle.** Before reading anything off the table, show that it describes the economy the
work's national accounts describe (the single model's, when there is one).

**Checks**
- **Value added by broad sector** against the statistics office's GDP by industry. A good table lands
  within about half a point on primary, secondary and tertiary [ZAF] (history: ZAF).
- **Employment shares** against the labour force survey, on the same industry boundaries
  (inputs.md, Employment by industry).
- **The household basket** against household final consumption by purpose: the services share,
  food, energy. List the major products with zero or tiny household purchases (fuel, fish,
  medicines, electricity); each needs an explanation, checked against another vintage or the
  household survey. On one SAM households bought no fuel and no fish (history: PHL).
- **The expenditure split** (household and government consumption, investment, net exports) against
  the national accounts the work uses. This is where a superseded base shows.
- **A research table against the official one** where both exist: household consumption by product,
  value added by industry [BRA].

**Applies when the national accounts were rebased after the table was built.** A rebasing can
revise numerators, not only GDP: investment, informal activity, services. The table then describes
a smaller, differently shaped economy than the rebased accounts, and it can move industries by
multiples (on one rebasing, investment went from 20% to 35% of GDP and mining from under 1% to
about 6% of value added) (history: ETH). Compare at the finest published detail, not only by broad
sector. Use the table for structure and rebalance it to the rebased totals (next section); compare
the model with the rebased shares, not the table's.

**Official totals for a small industry can be wrong.** Before imposing one, check it against
administrative data (utility sales and accounts, regulators' reports): one rebasing put electricity
and water value added at several times what the utilities sold (history: ETH). Say which totals you
imposed, and where you departed from them, why.

**Check.** A table that misses the sector structure is the wrong vintage, on the wrong base or
mis-aggregated. Fix that before building inputs.

## Bringing an old table to current totals

**Principle.** Keep the old table's structure and replace its totals with the current national
accounts, at whatever detail they are published. This is what statistics offices do between
benchmarks. Replace the starting table when a new benchmark appears.

**Examples**
- **Cross-entropy** (Robinson, Cattaneo and El-Said 2001): the old table is the prior; find the
  table closest to it that meets the new totals. Handles totals at mixed detail and known cells.
- **RAS, or SUT-RAS for supply-use tables** (Temurshoev and Timmer 2011): scale rows and columns in
  turn until the new margins hold.
- **Proportional update then RAS** [MSL]: each industry keeps its product mix and input
  pattern, rescaled to its new output and input-to-output ratio; household purchases and the
  domestic share of supply move with the new data; RAS to input use by industry group. Tested on
  many pairs of benchmark tables: it removes half to two thirds of the staleness error in `io_matrix`
  (history: MSL).

**What the current year must provide, in order of value:** output and intermediate consumption by
industry at ISIC section level or finer; household spending by product (purposes at least); imports
by product (broad is enough). Between benchmarks on one base, value added alone barely beats the
old table, and totals only at the model's 7 or 8 industries lose most of the gain (history: MSL).
After a rebasing that multiplies industries, value-added totals are what makes the table describe
the economy at all.

**Mechanics that decide whether it works:**
- **Keep signs.** Cross-entropy and RAS keep every cell's sign; additive least squares (a quadratic
  approximation) turns cells negative when an industry grows many-fold (dozens of cells on one
  table) (history: ETH).
- **Start from a proportional prior**: rescale each activity's column to its new value added and
  the final-demand columns to their totals, then balance.
- **Make the targets consistent to the last digit.** Published tables of the same accounts can
  differ slightly (production and expenditure sides by a rounding amount); take each total from
  one side, or the problem is infeasible.
- **Hold corrected cells fixed inside the balancing** (the electricity cells set from evidence,
  electricity.md, or exports by product from current trade data), rather than overwriting them
  afterwards. Cells held at imposed values move the cells around them: with value added held by its
  targets, gold exports came partly out of mining's sales to construction on one table, because the
  table treats mining as one product [ETH] (history: ETH). Compare the balanced table with and
  without the newly imposed cells, and report what moved.

**Warnings**
- **It cannot recover a compilation change** inside the table: a new product list, margins
  handled differently, informal activity newly measured. The method updates totals, not how they
  were measured (history: MSL, ZAF).
- **The electricity cells do not update.** The electricity inputs by industry stayed about as
  wrong after updating as before, even with the later table's own totals (history: MSL). Set them
  from direct evidence instead (electricity.md).
- **A table where an industry buys more inputs than it produces** makes the supply chain explode.
  It has happened in a published SAM; check the spectral radius before and after rebalancing.
- **Growth rates, not levels,** when moving cells with published aggregates: definitions (basic or
  factor cost, currency) differ between the accounts and the table. Never take a growth rate
  across a change of currency label or national-accounts series.

**Check.** The rebalanced table balances (rows equal columns), meets each published total, and its
value-added and expenditure shares now match the national accounts. Say which totals bound it and at
what detail.

## Reading the table's own accounts

**Principle.** Know what each account holds and at what prices before computing anything from it.
Most silent errors in the explorations came from an account read as something it is not.

**What to establish, and how**
- **Make structure.** Compute the make matrix's off-diagonal share (exactly 0 means one producer
  per commodity) and the median number of producers per commodity. IFPRI SAMs are diagonal,
  UNU-WIDER's rectangular; the general make/use algebra covers both (inputs.md). [PHL, ZAF]
- **Domestic or total use.** A domestic use table spares the proportional-import assumption. Most
  SAMs give total use only.
- **Totals and labels.** Drop "total" rows and columns explicitly, and any stray numeric label,
  or every sum doubles. Treat as activities only accounts that sell commodities: a prefix rule takes
  tax accounts (`atax`, `atx`) for activities. [MSL] (history: MSL)
- **Balance.** Row and column totals agree for every account, and each activity's output equals
  intermediate use + value added + production taxes. On IFPRI-style SAMs activity output includes
  home consumption (the activity → household cells), so output from the make matrix alone fails
  the check. Judge it relative to the table's total: rounded SAMs leave tiny accounts out by a unit.
- **Prices.** SAMs and use tables usually value household and intermediate purchases at purchasers'
  prices: each commodity's column holds domestic output, imports, trade and transport margins, and
  taxes on products. To trace value added at basic prices, take the taxes out and give the margins
  to the industries that supply them (the margins account's column says which: in IFPRI SAMs, trade
  and a little transport). Left in, the margins are credited to the good's producer. [ETH, PHL]
- **Home consumption.** IFPRI SAMs book own-farm consumption as activity-to-household cells, outside
  the commodity rows; how to read it is in inputs.md, Budget shares.
- **Factor rows.** Which rows are labour, land and capital, and whether mixed income is separate.
  IFPRI and UNU-WIDER SAMs have no mixed-income row, so self-employment income is already split
  between labour and capital inside them, or booked whole to one; read the technical note and the
  pattern by industry (inputs.md).
- **Final-demand columns.** Government consumption, investment and exports by commodity; they decide
  which industry should go last (structure.md).

**Warnings**
- **Where the margins go matters, most for imported goods.** Traced at purchasers' prices, margins
  go to the good's producer, and the margins earned selling imports vanish with the imports. A
  basic-price trace with margins given to trade keeps them as the domestic value added they are. On
  one table that moved 37 points of the durables row to trade and transport [ETH] (history: ETH).
  Choose purchasers' or basic prices, say which, and use the same prices in every input built from
  the table.
- **Taxes on products are a source, not noise.** Taken out for the trace, they are the per-good
  consumption tax rates (inputs.md).

**Check.** Rebuild total value added from the traced final demand: households, government,
investment and exports together should give back the table's value added to within a percent or
so [ETH]. A larger gap means an account read wrongly: on one table a purchasers'-price trace
overshot by 8%, and a basic-price trace with home consumption gave it back exactly (history: PHL).

## Shipping the data

**Fragile step: keep the source unchanged and the build reproducible.** Ship a compact extract with
the package (the cells the build reads, as small CSVs), and record publisher, technical note, year,
URL, licence and retrieval date beside it. Keep a raw workbook out of git, with a fetch script and an
extractor that asserts the layout it expects [BRA]. A build that reads the publisher's file at run
time needs a network connection and breaks when the file moves [ZAF]. Check the licence before
redistributing: some databases allow use but not bulk redistribution.

## Mapping codes to industries and goods

**Fragile step: the mapping partitions the data.** Every activity and commodity code in exactly one
group, and no code in the mapping that the data lack. Test it, and assert it at run time, since a
new vintage can bring codes the test fixture lacks.
An existing mapping in a repo is something to audit, not reuse: check
where it puts electricity, water and each good before building on it.

**Why.** Filtering and grouping by code skip what they cannot match, with no error. A misspelled
code drops out of every sum; two of three repos shipped such a mapping [PHL, ZAF] (history: PHL,
ZAF).

**Also map**
- **The employment survey's sections** to the same industries, with the same boundaries
  (inputs.md).
- **Tax classifications** (corporate tax by sector) with their own concordance (inputs.md).
- **Nested classifications** by code prefix, when they nest (5-digit product to 4-digit activity);
  check that every product is covered. [BRA]
- **Items from another source** (exports by product from the central bank, spending by purpose
  from a survey) onto the table's goods. Read the source table's notes first: a broad item often
  covers several goods ("other services": communication, insurance, finance and business
  services), and one mapped whole to a single good can make that good export or use most of its
  output, with balancing filling the gap through implausible imports [ETH] (history: ETH). Split
  such an item over the goods it covers, in the table's proportions where nothing better exists.

**Check.** The partition test passes; the number of mapped codes equals the table's activity and
commodity counts; the mapped totals equal the table's totals; no good imposed from another source
exports or uses an implausible share of its own output; each broad item's source note read and its
split recorded.
