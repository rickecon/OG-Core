<!-- Copied from EAPD-DRB/Model-tools docs/og-lessons/MSL.md (b9c3ead).
     Edit here, then copy the lessons folder to og-multi-industry-calibration
     (see .claude/skills/README.md). -->

# The mini-SAM library (MSL): lessons behind the OG skills

What happened behind lessons in og-multi-industry-calibration that come from the mini-SAM library,
not from one country model. mini-SAM builds OG-Core's industry inputs (`alpha_c`, `io_matrix`,
`gamma`, `Z`) for any country from SAMs, supply-use and input-output tables, and tests the methods
by pretending a country with a table has none and measuring the error. It is an exploration, not a
reference implementation; the numbers below are its tests, kept here so the skill stays general.

Where the links point. The repository is marcelolafleur/mini-SAM (local checkout `mini-SAM`),
head 6621c7a (2026-11-05) when written; it was not published then. The findings log is
`docs/FINDINGS.md` (dated entries, newest first); the methods are in `docs/METHODOLOGY.md` and
`docs/methods/` (`roll-forward.md`, `og-clews.md`, `electricity-weights.md`). Run records for the
OG-PHL experiments are in `~/Projects/og-runs/minisam-expD2/` and `minisam-expE/` (local).

Contents (by the skill file each entry backs; search a file for its `###` headings)
- og-multi-industry-calibration/references/data.md
- og-multi-industry-calibration/references/structure.md
- og-multi-industry-calibration/references/inputs.md
- og-multi-industry-calibration/references/electricity.md

## og-multi-industry-calibration/references/data.md

### What the table is for: one input needs the supply chain

- **Lesson:** (data.md, What the table is for) only `io_matrix` needs supply-chain information; a
  SAM adds nothing OG-Core uses beyond a supply-use or input-output table.
- **What happened:** of OG-Core's four industry inputs, `alpha_c`, `gamma` and `Z` can be built
  from national accounts by purpose and by industry, ILOSTAT employment and a PWT capital-output
  ratio; only `io_matrix` needs a use table.
- **Evidence:** `docs/METHODOLOGY.md`, section 1 (table of inputs and fallbacks).
- **When:** 2026-11.

### Choosing the table: the ladder, a donor's purchase patterns, and the uniform floor

- **Lesson:** (data.md, Choosing the table) take the country's own compiled data; other countries'
  purchase patterns transfer poorly, and the uniform rung is a floor.
- **What happened:** the methodology ladder runs national SAM, national supply-use or input-output
  table, a multi-regional database, a donor structure, uniform (one `gamma`, `Z` = 1, the direct-use
  `io_matrix`, "what OG-ETH and OG-IDN ship"). In the cost-structure test on four SAMs, the best
  donor's purchase patterns with the country's own totals missed by 15–29 points in the worst
  cell (PHL .18, IDN .15, ETH .29, ZAF .17); direct producers alone missed by 32–45. The country's
  own first-round purchases by each good's producers got within 2–13 points.
- **Evidence:** `docs/METHODOLOGY.md`, section 2; `docs/FINDINGS.md`, entry "what `io_matrix`
  needs to know about industry purchases" (2026-11-02, `experiments/cost_structure.py`).
- **When:** 2026-11.

### Benchmark or publisher's update: a rolled-forward table carries the benchmark's structure

- **Lesson:** (data.md, Choosing the table, Benchmark or publisher's update) prefer an agency's own
  update to yours, but read it as the benchmark year's structure with newer totals.
- **What happened:** IBGE fully compiles input structures only in its reference year (2010) and
  carries them forward in later years; mini-SAM's update agrees with IBGE's annual tables (.011 at
  1–2 years), which shows the two methods agree, not that either matches reality. Most annual
  series (South Africa, Cameroon and Senegal in ASUT, most EU countries outside years ending in 0
  or 5, OECD estimates between official years) are updates themselves.
- **Evidence:** `docs/FINDINGS.md`, entry "the update with real published totals" (2026-11-03),
  points 4 and 5.
- **When:** 2026-11.

### Bringing an old table to current totals: what the update recovers, and what it needs

- **Lesson:** (data.md, Bringing an old table to current totals) keep the old structure, replace
  the totals; it cannot recover a compilation change; the electricity cells do not update.
- **What happened:** on pairs of survey benchmarks (tier A), the proportional update plus RAS cut
  the worst-cell `io_matrix` error from .074 to .034 at 3–5 years and from .109 to .047 at 6–10
  years: half to two thirds of the staleness error. With real published totals (644 pairs) the
  error was .070 against .087 stale with the production account and household spending, .078 with
  the production account only and .113 with value added only (.121 stale). With totals known only
  at OG's 7 industries and 5 goods, most of the gain went. Failures were compilation breaks: Ghana
  2005–2013, Tanzania 2007–2015, ZAF 2015–2019. Rwanda's 2021 IFPRI SAM has forestry buying 105%
  of its output, which makes the supply chain explode; the library now checks the spectral radius.
  The electricity cells did not update: the cost-push weights stayed about 23% off in every case.
- **Evidence:** `docs/FINDINGS.md`, entries of 2026-11-03 and 2026-11-04;
  `docs/methods/roll-forward.md`; `docs/methods/og-clews.md` ("How well the electricity cells can
  be known").
- **When:** 2026-11.

### Reading the table: totals, labels and tax accounts

- **Lesson:** (data.md, Reading the table's own accounts) drop totals and stray labels; treat as
  activities only accounts that sell commodities; judge balance relative to the table's total.
- **What happened:** UNU-WIDER's sheet carries a `col tot` column and a stray numeric label, which
  doubled every row sum; a prefix rule took IFPRI's `atax` and UNU-WIDER's `atx` tax accounts for
  activities; IFPRI SAMs are rounded to whole units, so tiny accounts look unbalanced by one unit
  (relative balance: PHL 3e-5, IDN 5e-8, ETH 2e-11, ZAF 4e-17).
- **Evidence:** `docs/FINDINGS.md`, entry "first pass: reproducing four country repos"
  (2026-11-02), findings 3 and 5.
- **When:** 2026-11.

## og-multi-industry-calibration/references/structure.md

### One worked set: the OG-CLEWS industries and goods

- **Lesson:** (structure.md, One worked set) one set of 8 industries and 6 goods has been used for
  CLEWs work and as a common basis for comparing tables; it is an example, not a requirement.
- **What happened:** every table in the library is put on Agriculture, Mining, Electricity, Water,
  Construction, Trade and transport, Services, Manufacturing (last), and Food, Electricity, Fuels,
  Other non-durables, Durables, Services. These are OG-PHL's industries.
- **Evidence:** `docs/methods/og-clews.md` ("The standard set").
- **When:** 2026-11.

## og-multi-industry-calibration/references/inputs.md

### Imports: the proportional assumption at every round

- **Lesson:** (inputs.md, Imports) remove imports from household demand and from every round of
  intermediate use; the domestic/import split in most developing-country tables is itself modelled.
- **What happened:** one make/use engine reproduces OG-PHL's and OG-ZAF's `io_matrix` to machine
  precision. Switching ZAF to PHL's treatment (imports out of intermediates too) moves shares by up
  to 7.3 points; applying ZAF's treatment to PHL moves PHL's by up to 15.8. The engine defaults to
  domestic intermediates.
- **Evidence:** `docs/FINDINGS.md`, entry of 2026-11-02, findings 1 and 2; caveats of the
  2026-11-03 entry.
- **When:** 2026-11.

### io_matrix: how deep the supply chain must go

- **Lesson:** (inputs.md, The consumption-to-industry map) trace all the way at full detail; the
  first round must come from the country's own producers of each good.
- **What happened:** largest error in any `io_matrix` share, on four SAMs at the repos' 4–8
  industries: direct producers only .36 (PHL), .45 (ZAF), .39 (IDN), .32 (ETH); one round .08–.16;
  two .03–.06; three .01–.03. Direct producers carry 38–76% of each good's domestic value added. A
  perfect 7×7 industry table missed by up to .47 on ETH, because average manufacturing purchases
  are dominated by food processing, so durables picked up farm content (48% instead of 1%).
- **Evidence:** `docs/FINDINGS.md`, entries "how much supply-chain detail `io_matrix` really
  needs" and "what `io_matrix` needs to know about industry purchases" (2026-11-02).
- **When:** 2026-11.

## og-multi-industry-calibration/references/electricity.md

### Electricity as its own industry: which tables isolate it

- **Lesson:** (electricity.md, Electricity as its own industry and its own good) check whether the
  table isolates electricity as an industry and a product.
- **What happened:** OECD tables, Eurostat, IFPRI and UNU-WIDER SAMs, IBGE and BEA detail isolate
  electricity; ASUT (Africa) fuses it with water and BEA summary with gas and water. 92 of 96
  library countries are couplable.
- **Evidence:** `docs/methods/og-clews.md` ("The standard set").
- **When:** 2026-11.

### Checking the electricity inputs: surveys, same-year tables, carrying forward

- **Lesson:** (electricity.md, Checking the electricity inputs by industry) anchor the level on a
  direct measure; carry a trusted weight forward with energy use and price; the implied price and
  vintage differences are flags.
- **What happened:**
  - Business surveys against tables, manufacturing's electricity share of output: Philippines
    1.84% (ASPBI 2022) against 1.18% and 2.10% (IFPRI 2018, 2023) and 1.84–1.87% (OECD); Indonesia
    0.91% against 1.18% (OECD) and 0.88%, 0.78% (IFPRI); India 2.06% (ASI) against 1.98% and 2.31%.
    Each source is right somewhere and 30–40% wrong somewhere else; coverage differences limit
    agreement to about 15%.
  - World Bank Enterprise Surveys (electricity cost over sales) are the direct measure for most
    low-income countries; the test was pending an account when written.
  - Two tables of the same year differ by a median of 0.14 (industry), 0.16 (services), 0.20
    (agriculture) and 0.14 (households) in log terms, across 26 countries.
  - Carrying forward (weight × GWh ratio × average-price ratio / output ratio; 60 countries, 80
    table series): industry 0.09/0.13/0.17 against 0.12/0.18/0.23 for the old table at 2–3, 4–6
    and 7–10 years; services similar; no gain for agriculture or households. By income (4–10
    years): above USD 30k 0.135 against 0.194, USD 12–30k 0.206 against 0.240, below USD 12k 0.250
    against 0.241, where consecutive IFPRI SAMs disagree wildly (Kenya households 1.36, Nepal
    industry 1.14). GWh without the price did worse than the old table.
  - Resetting a table's split across industries from the energy balance beat leaving it unchanged
    in only 42% of 1,786 table-years.
- **Evidence:** `docs/FINDINGS.md`, entries of 2026-11-05 and 2026-11-04;
  `docs/methods/electricity-weights.md`; `docs/methods/og-clews.md` ("Energy statistics").
- **When:** 2026-11.

### Households' electricity: the energy balance helps where tables come from surveys

- **Lesson:** (electricity.md, Households' electricity) where the household cell should come from
  is unsettled; the evidence points both ways.
- **What happened:** moving households' electricity with their GWh and the price cut the error from
  0.91 to 0.38 (log ratio) on IFPRI SAMs and from 0.155 to 0.109 on Eurostat tables, but not on
  OECD tables (0.119 to 0.139), which estimate these cells; the library takes households'
  electricity from the balance. The later 60-country carry-forward test found no gain for
  households over the old table (0.09/0.14/0.20 against 0.09/0.13/0.18).
- **Evidence:** `docs/methods/og-clews.md` ("Energy statistics", "What this means for OG-CLEWS
  work"); `docs/methods/electricity-weights.md` (results table).
- **When:** 2026-11.

### Reporting a range for the electricity inputs

- **Lesson:** (electricity.md, Correcting the cells and reporting a range) report a range and show
  the coupled result at both ends.
- **What happened:** the cost-push weights differ by about 20% between tables a few years apart,
  and more between SAM vintages; the two Philippine SAMs gave GDP effects 1.8 times apart.
- **Evidence:** `docs/methods/og-clews.md` ("What this means for OG-CLEWS work").
- **When:** 2026-11.
