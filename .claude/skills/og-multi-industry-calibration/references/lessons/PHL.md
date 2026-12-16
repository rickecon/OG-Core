<!-- Copied from EAPD-DRB/Model-tools docs/og-lessons/PHL.md (b9c3ead) with additions made in OG-Core on 2026-12-15.
     Edit here, then copy the lessons folder to og-multi-industry-calibration
     (see .claude/skills/README.md). -->

# Philippines (PHL): lessons behind the OG skills

What happened behind lessons in the OG skills (og-country-calibration,
og-multi-industry-calibration, og-solver-diagnosis, og-run). The skills teach the method; these
are one country's numbers, kept here so the skills stay general. They record what was true when
written; check the country repo before relying on any of them. Do not copy them into another
country's calibration.

Where the links point. Most of the single-industry work is on the fork branch `calib/remittances`
(draft PR [EAPD-DRB/OG-PHL#85](https://github.com/EAPD-DRB/OG-PHL/pull/85), head `52b77ca`). The
multi-industry work is on `feature/multi-industry-calibration` (draft PR
[EAPD-DRB/OG-PHL#63](https://github.com/EAPD-DRB/OG-PHL/pull/63), head `ec2ee98`). The
open-economy fix is merged in [EAPD-DRB/OG-PHL#68](https://github.com/EAPD-DRB/OG-PHL/pull/68).
A few numbers survive only in the author's working notes (project_tax_recalibration,
unpublished); those entries say so. The multi-industry review of 2026-11-26 (local, read only, no
solves) is in `~/Projects/og-analysis/phl-multi-review/` (`REVIEW.md`, `SKILL-FEEDBACK.md`, scripts
`an1.py`–`an12.py`); it read `calib/multi-industry-remittances` at 5b6e7da and
`calib/phl-review-fixes` at 49a3966 with ogcore 0.25.0. The newer 2023 IFPRI SAM it compares
with is in mini-SAM, `data/external/sams/ifpri/manual/002_IFPRI_SAM_PHL_2023_SAM.csv`.

Contents (by the skill file each entry backs; search a file for its `###` headings)
- og-country-calibration/references/macro-open-economy.md
- og-country-calibration/references/fiscal-consistency.md
- og-country-calibration/references/provenance.md
- og-country-calibration/references/taxes-informality.md
- og-country-calibration/references/households-demographics.md
- og-country-calibration/references/validation-dashboard.md
- og-country-calibration/references/solving-tuning.md
- og-country-calibration/references/calibration-pr.md
- og-multi-industry-calibration/references/data.md
- og-multi-industry-calibration/references/structure.md
- og-multi-industry-calibration/references/inputs.md
- og-multi-industry-calibration/references/electricity.md
- og-multi-industry-calibration/references/alignment.md
- og-solver-diagnosis/references/failure-taxonomy.md
- og-solver-diagnosis/references/solve-procedures.md

## og-country-calibration/references/macro-open-economy.md

### start_year: a start one year past the latest data

- **Lesson:** the start year is the latest year the calibration observes; a later start turns the
  packaged initial debt ratio and the latest observed levels into stale values or extrapolations.
- **What happened:** OG-PHL shipped `start_year` 2026 while its latest data was 2025. The packaged
  `initial_debt_ratio` 0.60 was the beginning-of-2025 value (end-2024 debt 60.7%, BTr); a 2026
  start needed about 0.62. The 2025 remittance ratio was being treated as a 2026 value. The user
  caught it and the start moved back to 2025, with demographics, `g_RM` and `eta_RM` regenerated.
  The 2026 value came from a parameter update (PR #48), not from a sibling repo, so the skill's
  "inheriting from a sibling" framing does not describe the PHL case.
- **Evidence:** [commit 607a65d](https://github.com/marcelolafleur/OG-PHL/commit/607a65d451f01308339dc3a79623344e61f49f3d);
  [CHANGELOG at 52b77ca, "Moved the start year to 2025"](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/CHANGELOG.md);
  [PR #85](https://github.com/EAPD-DRB/OG-PHL/pull/85) ("Start year" section); 2025 → 2026 set in
  [commit 1ccaa34](https://github.com/EAPD-DRB/OG-PHL/commit/1ccaa34826e176708bdb7a3ac52c6a9204ee3db1) of
  [PR #48](https://github.com/EAPD-DRB/OG-PHL/pull/48).
- **When:** 2026-07 (ogcore 0.18 plus the PSLmodels/OG-Core#1189 branch).

### zeta_K: re-validate after a tax-side change

- **Lesson:** tax recalibration moves domestic saving, so re-tune `zeta_K` to the IIP foreign
  share after any tax change.
- **What happened:** after PR #68 set `zeta_K` 0.4, the solved `K_f/K` was 0.26. The honest
  revenue side (lower effective taxes, a wealth tax) raised domestic saving and pushed it to 0.14.
  Re-tuning `zeta_K` 0.4 → 0.47 put it back at 0.20, the BSP IIP anchor (solved 0.2027 in the PR
  #85 fit table). Chinn-Ito (about 0.4) stays the prior.
- **Evidence:** [commit fe18125](https://github.com/marcelolafleur/OG-PHL/commit/fe181253bc6ccc5a45f3618c00ae6b8e49b7f9bf);
  [CHANGELOG at 52b77ca, "Retuned `zeta_K` 0.4 -> 0.47"](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/CHANGELOG.md);
  [PR #85](https://github.com/EAPD-DRB/OG-PHL/pull/85) fit table; the 0.26 from
  [PR #68](https://github.com/EAPD-DRB/OG-PHL/pull/68).
- **When:** 2026-07.

### r_gov base wedge: news stories mislabel fiscal years

- **Lesson:** take interest payments and debt from the treasury's own report, not from news.
- **What happened:** the widely quoted "FY2024" interest figure (₱854.1bn) was FY2025. The BTr Cash
  Operations Report puts FY2024 at ₱763.3bn. On about ₱15.3tn of average debt that is 5.0% nominal,
  about 2.0% real, not 2.5%. `r_gov_shift` moved −0.02364 → −0.0190.
- **Evidence:** [CHANGELOG at 52b77ca, "Corrected the FY2024 interest-payment figure"](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/CHANGELOG.md);
  [macro.md at 52b77ca](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/docs/book/content/calibration/macro.md)
  ("Government interest rate wedge"); [commit fe18125](https://github.com/marcelolafleur/OG-PHL/commit/fe181253bc6ccc5a45f3618c00ae6b8e49b7f9bf).
- **When:** 2026-07.

### r_gov base wedge: the LMWW intercept over-predicts what the treasury pays (also ZAF)

- **Lesson:** keep the LMWW slope but re-anchor the shift to the real effective rate on the debt
  stock; with `r_gov < g`, `pb*` is a deficit.
- **What happened:** the raw LMWW intercept put steady-state `r_gov` at 5.1% real, about 3pp above
  the ~2.0% the Treasury pays. That overstated debt service by about 1.9% of GDP and pushed spending
  down. After the re-anchor `r_gov` is 2.03% (PR #85 fit table), growth is about 3.2%, and `pb*`
  is −0.7% of GDP. The slope 0.245 is kept. OG-ZAF made the same correction (ZAF ~3.7%).
- **Evidence:** [macro.md at 52b77ca](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/docs/book/content/calibration/macro.md);
  [commit a2a7376](https://github.com/marcelolafleur/OG-PHL/commit/a2a737605dfe379beec950898bd816dffa7d51d2)
  (first re-anchor, 2.5%) and [fe18125](https://github.com/marcelolafleur/OG-PHL/commit/fe181253bc6ccc5a45f3618c00ae6b8e49b7f9bf)
  (2.0%); [PR #85](https://github.com/EAPD-DRB/OG-PHL/pull/85). ZAF side: see ZAF.md.
- **When:** 2026-07.

### Remittances: a nominal growth rate in the g_RM slot

- **Lesson:** `g_RM` is in the model's detrended growth units; a nominal dollar growth rate there
  makes RM/Y drift.
- **What happened:** OG-PHL shipped `g_RM = 0.03`, the Dec-on-Dec USD growth of remittances.
  OG-Core advances remittances by `(1 + g_RM) / (exp(g_y)(1 + g_n))`, a denominator of about 5.7%
  early on. RM/Y fell from 7.2% to a trough of 4.68% near period 24 (35% below its calibrated
  share) and recovered only after about period 100. Nothing in the docs intended it. The fix is a
  `g_RM` path that tracks `g_n` and holds the share flat; it regenerates with the demographics.
- **Evidence:** [commit 6450e60](https://github.com/marcelolafleur/OG-PHL/commit/6450e60c61abe606cdcfa0839ffd96ccefdc9cd8);
  [CHANGELOG at 52b77ca](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/CHANGELOG.md)
  ("`g_RM` 0.03 -> a path tracking `g_n`"); [issue #40](https://github.com/EAPD-DRB/OG-PHL/issues/40)
  (open; PR #85 says "Fixes #40").
- **When:** 2026-07.

### Remittances: the cash-measure trap

- **Lesson:** the model's `RM` is household income from abroad, the personal (BPM6) measure, not
  the central bank's cash headline.
- **What happened:** OG-PHL's 0.072 came from the BSP headline ratio, which is cash remittances.
  BSP reports 2025 personal remittances of US$39.62bn and cash of US$35.63bn (7.3% of GDP). On the
  same denominator, personal is 0.073 × 39.62/35.63 = 8.12%. `alpha_RM_1` and `alpha_RM_T` moved
  0.072 → 0.0812, inside the 8.0–9.0% band BSP research reports since 2017.
- **Evidence:** [commit 6450e60](https://github.com/marcelolafleur/OG-PHL/commit/6450e60c61abe606cdcfa0839ffd96ccefdc9cd8);
  [macro.md at 52b77ca](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/docs/book/content/calibration/macro.md)
  ("Remittances as a share of GDP"); [PR #85](https://github.com/EAPD-DRB/OG-PHL/pull/85).
- **When:** 2026-07.

### Initial household wealth: balance-sheet ratios run low (also ZAF, ETH)

- **Lesson:** prefer the capital-side wealth number; household balance-sheet estimates are a
  cross-check and run low for emerging markets.
- **What happened:** the OG-Core initial-wealth table lists the Philippines at 250.2% of GDP
  (2022), ZAF 256.2% and ETH 169.5%. PHL's capital-side construction gives 3.35: (PWT 2023 `K/Y`
  3.97 − ICSD public capital 0.38) × 0.80 domestic share + 0.48 domestically held debt. The PHL docs
  put balance-sheet estimates at about 2.3–2.6× GDP. The table is not in released OG-Core docs: it
  is in rickecon's PR #1220 (closed, unmerged) and open PR #1250. The PWT ratio moved from 3.33
  (2019) to 3.97 (2023); the 3.33 is only in the session notes.
- **Evidence:** [PSLmodels/OG-Core#1250](https://github.com/PSLmodels/OG-Core/pull/1250) (open,
  `calibration.md` table); [PSLmodels/OG-Core#1220](https://github.com/PSLmodels/OG-Core/pull/1220)
  (closed); [macro.md at 52b77ca](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/docs/book/content/calibration/macro.md)
  ("Initial household wealth").
- **When:** 2026-07 (PHL construction); 2026-09 and 2026-10 (OG-Core PRs).

### Initial household wealth: measured wealth and the IIP foreign share cannot both hold

- **Lesson:** where model `K/Y` overshoots the PWT, keep the wealth anchor and document the
  initial foreign-share miss with its cause.
- **What happened:** with initial wealth at the measured 3.35, the model's initial foreign capital
  share is about 35% against the IIP's 20%. The model wants `K(0)/Y` near 4.5 against the PWT's
  3.97. Hitting the IIP share would have needed household wealth near 4.3, against the measured
  3.35 (about 28% more). The calibration kept the wealth anchor.
- **Evidence:** [macro.md at 52b77ca](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/docs/book/content/calibration/macro.md)
  ("A documented tension"); [commit 52b77ca](https://github.com/marcelolafleur/OG-PHL/commit/52b77ca7657f2a98cae7c994023e7e090772bf32);
  [PR #85](https://github.com/EAPD-DRB/OG-PHL/pull/85).
- **When:** 2026-07.

### Initial household wealth: the old default scale was a windfall

- **Lesson:** with the initial-wealth parameters unset, ogcore rescales initial wealth so aggregate
  `B(0) = B_ss` (still true in 0.25.2); for a young
  population that is a windfall that shows up only in level exercises.
- **What happened:** for PHL the rescale factor was 1.625, a 63% windfall for every household.
  Retirees consumed at 3–7× steady state for years. Aggregate consumption jumped 41% for one year,
  domestic investment fell to about 2% of its long-run level, and debt was paid down to about 50%
  of GDP against the 60% target. Reform-minus-baseline tables hid it. The fix is
  `initial_wealth_ratio` (PSLmodels/OG-Core#1189, open), set so the solved `B(0)/Y(0)` is 3.35
  (delivered 3.3487).
- **Evidence:** [PSLmodels/OG-Core#1188](https://github.com/PSLmodels/OG-Core/issues/1188) (open);
  [PSLmodels/OG-Core#1189](https://github.com/PSLmodels/OG-Core/pull/1189) (open);
  [commit 62ca82e](https://github.com/marcelolafleur/OG-PHL/commit/62ca82e86223905df77bb342d205f98ed628503d);
  [CHANGELOG at 52b77ca, "Anchored initial household wealth"](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/CHANGELOG.md).
  The "3–7×" figure is only in the session notes.
- **When:** 2026-07 (ogcore 0.18.0; fix on the #1189 branch).

### Initial wealth: the released parameters, a data shape, and beta tuned to the first year

- **Lesson:** set the start with `initial_wealth_ratio` and `initial_hhwealth_dist`; where the
  population is far from stationary, tune `beta` to first-year moments rather than the steady-state
  `K/Y` (macro-open-economy.md, "Initial household wealth" and "Patience (beta_annual)").
- **What happened:** with `beta` tuned so the steady state held today's capital (3.59 times GDP),
  households starting from measured wealth (3.35 times GDP) consumed 80.8% of GDP in 2025 against
  76.1% in the data, and invested 20.2% against 23.6%. An age shape from NTA private asset income
  (2015) did not remove it: every age still held about 1.6 times its steady-state wealth, because the
  population is young (14% of adults over 60 in 2025, 31% in the steady state). Tuning `beta` to 2025
  investment instead (0.9027) gave consumption 75.1% and investment 23.8% in 2025; the steady state
  then holds 3.69 times GDP in private capital, more than today, as an ageing population should.
- **Evidence:** [EAPD-DRB/OG-PHL#111](https://github.com/EAPD-DRB/OG-PHL/pull/111) (`ogphl/initial_wealth.py`, the households and macro chapters).
- **When:** 2026-11, ogcore 0.24.4.

### World interest rate: when foreign capital is paid it, the realised return on the same claims

- **Lesson:** where ogcore pays foreign-owned capital the world rate, set the rate from the realised
  real return on the claims the foreign-owned share counts (macro-open-economy.md, "The world
  interest rate").
- **What happened:** claims behind the 21.3% foreign-owned share: direct investment (equity and
  intercompany debt), portfolio equity, non-bank private loans and bonds, US$186-190bn in 2023-25.
  Their income (BOP: `D_F5_D4S`, `D_FL_D4Q`, `P_F5_D4S`; non-bank interest estimated as the stock
  times the BOP average rate on other debt, World Bank IDS about 0.2 points higher) less US CPI on
  the debt part, over end-of-previous-year IIP stocks: 3.07, 3.41 and 3.67% real in 2023-25. Direct
  investment alone 3.9-4.2%; ex-ante cost of capital about 6%. The world rate moved from 4.5% to
  3.5%; payments abroad on foreign-owned capital 1.46% of GDP against about 1.4% in the data, real.
  Without the option the model paid the pooled return, 11.6% (5.5% of GDP abroad).
- **Evidence:** [EAPD-DRB/OG-PHL#112](https://github.com/EAPD-DRB/OG-PHL/pull/112); [PSLmodels/OG-Core#1279](https://github.com/PSLmodels/OG-Core/pull/1279)
  (the option); `ogphl/market_basis.py` `WORLD_RATE` at [9714ae1](https://github.com/marcelolafleur/OG-PHL/commit/9714ae1).
- **When:** 2026-12-14, ogcore 0.25.5 (`int/phl-pin-v2`).

### Initial wealth: survey wealth by age, the attribution, and a smooth curve through the bands

- **Lesson:** take the age shape from a wealth survey where one exists, state the attribution, and
  build single ages as the smoothest curve matching the band means, with a plateau condition for an
  open top band; plot it against the bands before solving (macro-open-economy.md, "Initial household
  wealth").
- **What happened:** BSP Consumer Finance Survey 2021 has no wealth-by-age table; Appendix Tables
  VII.D-2 and VII.D-3 give mean net worth by the decision maker's age. Spread over everyone of that
  age: 0.13 (21-24), 0.75 (25-44), 1.4 (45-64), 1.7 (65+) of the adult mean; 65+ ranges 1.4-2.2
  with the owner convention (decision maker against registered head). NTA asset income put 65+ at
  2.4-3.6 (the shape used before). A first build (NTA gradient times a multiplier fitted to the
  bands) matched the bands but dipped from 1.5 at 47 to 1.3 at 54; seen only in the docs figure
  after an official run. The smoothest curve with 75+ equal to 65-74 on average rises from 0.04 at
  21 to 1.81 at 73. The 2025 targets stayed within 1.2% without retuning.
- **Evidence:** [EAPD-DRB/OG-PHL#112](https://github.com/EAPD-DRB/OG-PHL/pull/112); `ogphl/initial_wealth.py` at [3ed596e](https://github.com/marcelolafleur/OG-PHL/commit/3ed596e); CFS 2021 report.
- **When:** 2026-12-14.

### Patience: the target was total investment while the budget set public investment

- **Lesson:** the saving moment is private investment in the first transition years
  (macro-open-economy.md, "Patience"); already in the skill.
- **What happened:** patience had been tuned to total investment (23.6% of GDP, 2025-29) while
  public investment followed the budget, which forced private investment about 2 points above the
  data and household consumption 4 points below. PSA national accounts: GFCF less general-government
  construction 17.5-17.9% of GDP in 2022-25 (the 2025 fall in GFCF, 23.6 to 22.7%, was public
  construction). Retuned to private investment 17.65%: patience 0.965 to 0.938.
- **Evidence:** [EAPD-DRB/OG-PHL#112](https://github.com/EAPD-DRB/OG-PHL/pull/112); PSA OpenStat 0042B5BEXA4, 0572B5BCNA4.
- **When:** 2026-12-14.

### Government debt anchor: 1.2, 1.0, 0.8, 1.1, then 0.6 on main

- **Lesson:** a `debt_ratio_ss` that moves to get a solve or a calmer path is not yet calibrated.
  Anchor it to the country's debt position, and move the example reform's debt target with it.
- **What happened:** the initial files had 1.2, and an August 2024 update set 1.0. PR #39 set 0.8,
  PR #41 (which restored remittances) set 1.1, and PR #68 set 0.60, "the PH debt position, not the
  US-style placeholder". The example reform's debt target had been written as a small rise above
  the old 1.10 baseline (1.15). Against a 0.60 baseline it would have doubled debt, so it moved to
  0.65.
- **Evidence:** JSON diffs at the merges of https://github.com/EAPD-DRB/OG-PHL/pull/39 (https://github.com/EAPD-DRB/OG-PHL/commit/cfaf2471dbe023ec6a20f72cd930cbfa17c73ce6),
  https://github.com/EAPD-DRB/OG-PHL/pull/41 (https://github.com/EAPD-DRB/OG-PHL/commit/1dc08edc6c61e3afffe751181afb7c6bb5cf15c6) and https://github.com/EAPD-DRB/OG-PHL/pull/68
  (https://github.com/EAPD-DRB/OG-PHL/commit/c0c9f15b7b9d2780bae94e8e1395888bb1f105eb); reform target in
  https://github.com/EAPD-DRB/OG-PHL/commit/de9b1ca1b9a4a602d21d3a0f98cbabf0121a5b33.
- **When:** 2024-06 to 2026-07.

### A centered debt-elastic premium, recentred on the 0.60 anchor

- **Lesson:** OG-Core's `r_gov_DY` and `r_gov_DY2` terms can price debt above the anchor without
  moving the steady state, but only if the quadratic is centered on `debt_ratio_ss` and
  `r_gov_shift` absorbs the constant.
- **What happened:** PR #68 added `r_gov_DY2 (D/Y − 0.6)^2` with `r_gov_DY2` 0.04 and `r_gov_DY`
  −0.048 (= −2 × 0.04 × 0.6), and moved `r_gov_shift` from −0.03377 to −0.04817 (less
  0.04 × 0.36). The PR calls this the crowding-out-via-risk channel that the sibling calibrations
  leave off. OG-IDN copied the same form centered on 0.40.
- **Evidence:** https://github.com/EAPD-DRB/OG-PHL/pull/68; https://github.com/EAPD-DRB/OG-PHL/commit/443fce5a73c8b3af915dd4108f72834e8e34df1b; JSON diff at
  https://github.com/EAPD-DRB/OG-PHL/commit/c0c9f15b7b9d2780bae94e8e1395888bb1f105eb
- **When:** 2026-07 (ogcore 0.16.3).

### Remittances: zeroed for a release because the steady state failed the resource constraint

- **Lesson:** when a sourced value breaks the solve, ship it with the fix in ogcore, not as zero.
  If it has to ship as zero, record it as a known gap in the docs and the CHANGELOG.
- **What happened:** PR #39 set `alpha_RM_1` and `alpha_RM_T` to 0 although the households chapter
  calibrated them at 8.3% of GDP. With 0.083 the baseline steady state had a resource-constraint
  error of 0.64 (issue #40, OG-Core issue #1035). The docs went on citing 8.3% for the next six
  months. PR #41 restored 0.083 and raised the floor to `ogcore>=0.14.5`, "the version in which the
  remittances error was fixed".
- **Evidence:** https://github.com/EAPD-DRB/OG-PHL/pull/39; https://github.com/EAPD-DRB/OG-PHL/issues/40; https://github.com/EAPD-DRB/OG-PHL/commit/9f8e36707dd26637c16127a0146b9f7332884744;
  https://github.com/EAPD-DRB/OG-PHL/pull/41
- **When:** 2025-06 to 2026-01.

## og-country-calibration/references/fiscal-consistency.md

### The budget identity: alpha_I belongs in it

- **Lesson:** forgetting `alpha_I` mis-sets `alpha_G` by the whole public-investment share; check
  that `alpha_I` itself is sourced.
- **What happened:** PHL's public-investment share is about 5% of GDP, so leaving it out would
  have moved `alpha_G` by about 5pp. The PHL identity includes it (`alpha_G` = revenue − `pb*` −
  `alpha_T` − `alpha_I`), and a test pins it. `alpha_I` is sourced from the MTFF infrastructure
  program: [0.053, 0.051, 0.051, 0.052]. The audit pass caught that the 2025 value (5.3%) had been
  missed when the start year moved. There is no record that PHL ever shipped without `alpha_I`;
  the 5pp is the size of the share.
- **Evidence:** [commit a2a7376](https://github.com/marcelolafleur/OG-PHL/commit/a2a737605dfe379beec950898bd816dffa7d51d2)
  (`test_fiscal_identity_alpha_g`); [commit 52b77ca](https://github.com/marcelolafleur/OG-PHL/commit/52b77ca7657f2a98cae7c994023e7e090772bf32)
  (alpha_I re-mapped); [macro.md at 52b77ca](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/docs/book/content/calibration/macro.md).
- **When:** 2026-07.

### The budget identity: the residual is the consolidation gap

- **Lesson:** after capturing all recurring revenue, name the gap between model `G/Y` and observed
  spending as actual primary balance minus `pb*`.
- **What happened:** the actual FY2024 primary deficit was 2.8% of GDP (BTr). The model's `pb*` is
  −0.7%. So the steady state embeds about 2pp of consolidation. Model `alpha_G` is 0.1045 against
  roughly 13% observed on a primary basis.
- **Evidence:** [macro.md at 52b77ca](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/docs/book/content/calibration/macro.md)
  ("Government expenditures"); [CHANGELOG at 52b77ca](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/CHANGELOG.md);
  [PR #85](https://github.com/EAPD-DRB/OG-PHL/pull/85).
- **When:** 2026-07.

### Transition-path validation against the fiscal program: compare the baseline paths

- **Lesson:** compare the baseline TPI paths of the primary balance, debt, revenue and `I_g/Y`
  with the government's medium-term program over the first 10–15 years.
- **What happened:** PHL built a figure of model paths against BTr actuals (2022–2024) and the
  DBCC MTFF 2022–2030 midterm update. It first exposed the initial-wealth windfall (a revenue spike
  and a debt paydown to about 50%). After the fix the solved primary balance is −2.51 in 2025
  (program −2.51) and −2.20 in 2026 (program −2.22), and runs 0.3–1.1pp looser in 2027–28. Revenue
  uses a +3.78pp bridge from national-government cash to general government, from one OECD-vs-BTr
  overlap year (2023).
- **Evidence:** [commit 690c5d0](https://github.com/marcelolafleur/OG-PHL/commit/690c5d00a40d4191eacc81135398eb2c949ab0b5)
  (figure and section); [macro.md at 52b77ca](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/docs/book/content/calibration/macro.md)
  ("Fiscal paths against actuals and the program"); [PR #85](https://github.com/EAPD-DRB/OG-PHL/pull/85).
  The docs at 52b77ca still quote 0.6–1.3pp and an older glide; the PR #85 body has the final
  numbers.
- **When:** 2026-07.

### The alpha_G glide: a flat alpha_G pays debt far below target

- **Lesson:** put `alpha_G` on the government's consolidation schedule instead of a flat identity
  value.
- **What happened:** with the flat value the model consolidated four years ahead of the plan and
  paid debt down to about 48% of GDP before returning to target. On the MTFF glide the trough rose
  to about 50%; the rest was the initial-wealth windfall. The final glide is [0.1122, 0.1092,
  0.1045] for 2025, 2026 and 2027 on. The earlier note's "58–61% program band" is not in the repo
  text.
- **Evidence:** [commit 690c5d0](https://github.com/marcelolafleur/OG-PHL/commit/690c5d00a40d4191eacc81135398eb2c949ab0b5);
  [CHANGELOG at 52b77ca](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/CHANGELOG.md)
  ("`alpha_G` is now a declining path"); [PR #85](https://github.com/EAPD-DRB/OG-PHL/pull/85).
- **When:** 2026-07.

### Transfers: WDI's "subsidies and other transfers" is not household cash (2026-11-16)

- **Lesson:** (fiscal-consistency.md, The budget identity at the debt anchor, Warnings) build `TR`
  from programmes that pay households and keep the model general-government.
- **What happened:** `alpha_T` was 4.48% of GDP: WDI GC.XPN.TOTL.GD.ZS (central-government expense,
  16.88% of GDP, 2023) times its share classed as subsidies and other transfers (26.55%), equal to
  the IMF's grants 3.8 plus subsidies 0.7 (CR 25/333, Table 2). Most of it is the National Tax
  Allotment to local governments, PHP 820.27bn in 2023 = 3.37% of GDP (DBM Local Budget Memorandum
  85), an intergovernmental transfer that a general-government model nets out; the rest is
  subsidies to state corporations. Household cash built from programmes (2024: DSWD 4Ps less about
  16% administration, social pension, AICS, AKAP, SLP, food credits; DOLE TUPAD; DOTr fuel
  subsidies) is 0.89% of GDP, plus contributory benefits other than old-age pensions (SSS 0.41%,
  GSIS about 0.23%, veterans 0.04%): `TR` 1.57% of GDP. The fiscal targets moved to general
  government at the same time (revenue = taxes + social contributions; IMF CR 25/333 Table 3).
- **Evidence:** OG-PHL local branch calib/phl-review-fixes, commits 6d1cda2 (2026-11-13) and
  e84bd2b (2026-11-16), not on GitHub; DSWD 2024 Annual Report, SSS 2024 audited FS Note 28;
  ~/Projects/OG-PHL/calibration-tracker.md.
- **When:** 2026-11-16.

### The closure hand-over: the rule's first balance barely moves with the phase-in end point

- **Lesson:** a phase-in to the budget rule is set from the rule's first balance read off a solved
  baseline; check the step into `tG1` against the skill's largest-move test and stop
  (fiscal-consistency.md, "The closure").
- **What happened:** the phase-in 2031-2035 aimed at the rule's 2036 balance. End points of −1.38,
  −1.41 and −1.45 all gave a rule balance of about −1.44 in the official runs; chasing the
  0.05-point difference in the last step (0.33 against steps of 0.28) cost two extra official runs.
  The step passes the skill's check.
- **Evidence:** [EAPD-DRB/OG-PHL#112](https://github.com/EAPD-DRB/OG-PHL/pull/112); `ogphl/data/fiscal_program_PHL.csv` at [60442ff](https://github.com/marcelolafleur/OG-PHL/commit/60442ff).
- **When:** 2026-12-14, ogcore 0.25.5 (marcelolafleur/OG-Core `int/phl-pin-v2`).

### The debt path tamed by moving spending and tax levels off their sources

- **Lesson:** if the baseline debt path runs away, check the budget identity and the sources
  before changing `alpha_G` or the ETR. A level picked to slow debt growth hides the error.
- **What happened:** PR #32 (2024-10, from a budget-office contributor) set `alpha_G` to a
  0.215/0.209/0.207 path and `alpha_I` to 0.054/0.054/0.056. In June 2025 a commit "to slow debt
  growth" (merged in PR #38, an environment PR) cut `alpha_G` to 0.115/0.109/0.107 and `alpha_I`
  to 0.034, and raised the linear ETR from 0.12 to 0.25. PR #39 put `alpha_I` back to 0.054. PR #48
  (2026-05) set `alpha_G` 0.1702, the ETR 0.20, `mtry` 0.06, `alpha_T` 0.0448 and `tau_bq` 0.06
  (0.2 before then; the initial files had 0.2). The sources for PR #48 are in a linked Google
  document rather than the repo; PR #53 then rewrote the chapters to match.
- **Evidence:** https://github.com/EAPD-DRB/OG-PHL/pull/32; https://github.com/EAPD-DRB/OG-PHL/commit/e7d487e66312ab0658f8de6239d8f733a523df0e (in https://github.com/EAPD-DRB/OG-PHL/pull/38);
  https://github.com/EAPD-DRB/OG-PHL/pull/39; https://github.com/EAPD-DRB/OG-PHL/pull/48 (https://github.com/EAPD-DRB/OG-PHL/commit/1ccaa34826e176708bdb7a3ac52c6a9204ee3db1); https://github.com/EAPD-DRB/OG-PHL/pull/53
- **When:** 2024-10 to 2026-05.

## og-country-calibration/references/provenance.md

### The connected run: an IMF pull returned alpha_T = 0 and crashed the steady state

- **Lesson:** a live pull can return a value from the wrong series, including zero. Refresh only
  parameters whose documented source is the API, and test the connected path with stubbed
  responses.
- **What happened:** PR #47 made `update_from_api=False` the default and let each source fail on
  its own; it also added ILOSTAT request headers and an IMF fallback to the last complete year.
  The connected example still failed with "Steady state equilibrium not found" (noted in PR #67).
  PR #68 traced it: the IMF GFS pull returned `alpha_T = 0` for the Philippines, because the
  central-government social-benefit series it differences are zero, and ogcore divides by
  `alpha_T` in the steady-state initial guess. The same pulls replaced documented values from the
  wrong sources: IMF `alpha_T` and `alpha_G` where the documented sources are WDI and the DBM
  tables, World Bank external debt where the anchor is the Bureau of the Treasury, ILOSTAT `gamma`
  without the public-capital carve-out, and `r_gov_shift` without its recentring. PR #68 refreshes
  only `g_y_annual`. Its `update_baseline.py` bakes the live pieces into the JSON, and tests cover
  it and the fallback paths.
- **Evidence:** https://github.com/EAPD-DRB/OG-PHL/pull/47; https://github.com/EAPD-DRB/OG-PHL/pull/67; https://github.com/EAPD-DRB/OG-PHL/pull/68; https://github.com/EAPD-DRB/OG-PHL/commit/94d708f98cc8687d5630f90de6fce0bce542527f;
  https://github.com/EAPD-DRB/OG-PHL/commit/411cdcb1677ccb97daf92ed72738a80202b6ba62; tests in
  https://github.com/EAPD-DRB/OG-PHL/commit/d57e00b0e4ff281daa4241db3d9bcbf6dac63d1a
- **When:** 2026-05 to 2026-07.

## og-country-calibration/references/taxes-informality.md

### Payroll is additive on top of the ETR function

- **Lesson:** `tau_payroll` collects on the whole wage bill on top of the income-tax function;
  audit the combined take and set `frac_tax_payroll` to the data split.
- **What happened:** `tau_payroll = 0.14` was collecting a hidden 5.8% of GDP on top of a flat 20%
  ETR. With `frac_tax_payroll = 0` it all reported on the PIT line. The fix: `tau_payroll` 0.0675
  (SSC 2.78% of GDP ÷ labour share 0.412) and `frac_tax_payroll` 0.4712 (2.78/(2.78+3.12)).
- **Evidence:** [commit a2a7376](https://github.com/marcelolafleur/OG-PHL/commit/a2a737605dfe379beec950898bd816dffa7d51d2);
  [CHANGELOG at 52b77ca](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/CHANGELOG.md)
  ("Social security contributions"); [taxes.md at 52b77ca](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/docs/book/content/calibration/taxes.md).
- **When:** 2026-07.

### Progressive-fit recipe: φ2 carries the effective-rate wedge (also ZAF)

- **Lesson:** anchor φ0 to the statutory top rate, fit φ1 to the schedule's shape, and tune φ2
  in-model to PIT collections.
- **What happened:** PHL's GS triple is [0.35, 1.196, 1.9e-8]. φ0 is the TRAIN top rate. φ1 is a
  least-squares fit to the TRAIN schedule (RMSE 1.7pp). The statutory-fit φ2 (5.0e-8) collected
  5.9% of GDP; tuned to 1.9e-8 it gives PIT 3.12% of GDP. The flat 20% ETR it replaced collected
  more PIT than the whole actual tax take. GS smoothing leaves the sub-threshold rate near zero,
  not zero; a test bounds it below 1.5% at ₱200,000 (80% of the ₱250,000 exemption).
- **Evidence:** [taxes.md at 52b77ca](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/docs/book/content/calibration/taxes.md);
  [commit a2a7376](https://github.com/marcelolafleur/OG-PHL/commit/a2a737605dfe379beec950898bd816dffa7d51d2);
  [tests/test_taxes.py at 52b77ca](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/tests/test_taxes.py#L84).
- **When:** 2026-07.

### Progressive-fit recipe: revenue's response to φ2 is concave

- **Lesson:** cutting φ2 cuts revenue by less than proportionally; expect two or three in-model
  iterations.
- **What happened:** φ2 fell to 0.38 of its statutory-fit value (5.0e-8 → 1.9e-8) while PIT
  revenue fell only to 0.53 of its value (5.9% → 3.12% of GDP). Top incomes sit near φ0 whatever φ2
  is.
- **Evidence:** [taxes.md at 52b77ca](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/docs/book/content/calibration/taxes.md)
  ("Personal income taxes"). The iteration count is not recorded in the repo.
- **When:** 2026-07.

### Capturing non-tax and residual-tax revenue: leaving it out forces spending too low

- **Lesson:** map recurring non-tax revenue and residual taxes to the instrument that prices the
  same margin, and tune each to collections.
- **What happened:** about 4.1% of GDP had no instrument. It was mapped as: property-type taxes
  (OECD "other taxes" less estate, 1.32%) on the wealth tax; BTr income (about 1.00%) plus
  unallocable income taxes (0.30%) on the CIT adjustment factor (0.406 → 0.583); recurring fees
  (about 0.55%) on `tau_c` (0.1263 → 0.1451). One-off items were excluded. Modelled resources rose
  to 19.5% of GDP against about 19.4% actual, and `alpha_G` rose from 0.0694 to 0.1045.
- **Evidence:** [commit fe18125](https://github.com/marcelolafleur/OG-PHL/commit/fe181253bc6ccc5a45f3618c00ae6b8e49b7f9bf);
  [CHANGELOG at 52b77ca](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/CHANGELOG.md)
  ("Captured previously unmodeled government revenue"); [taxes.md at 52b77ca](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/docs/book/content/calibration/taxes.md).
- **When:** 2026-07.

### Capturing non-tax and residual-tax revenue: property-type taxes on the wealth tax

- **Lesson:** `h_wealth = 1` with a small positive `m_wealth` makes the wealth tax a flat rate
  `p_wealth`, which prices recurrent property taxes on the saving margin.
- **What happened:** PHL set `h_wealth = 1`, `m_wealth = 0.001` and `p_wealth = 0.00348` (a 0.35%
  annual rate on wealth). It collects 1.32% of GDP, the OECD "other taxes" residual net of estate
  and donor taxes.
- **Evidence:** [taxes.md at 52b77ca](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/docs/book/content/calibration/taxes.md)
  ("Property-type taxes: the wealth tax instrument"); [commit fe18125](https://github.com/marcelolafleur/OG-PHL/commit/fe181253bc6ccc5a45f3618c00ae6b8e49b7f9bf).
- **When:** 2026-07.

### Statutory-for-effective errors bias reforms: a CIT cut's effect doubled

- **Lesson:** a misstated effective rate mis-sizes every reform that runs through the instrument.
- **What happened:** OG-Core's effective CIT is `cit_rate` × 0.7 × the adjustment factor. Moving
  the factor from 0.406 to 0.583 turned the same 25% → 20% statutory cut into a larger effective
  cut (0.05 × 0.7 × 0.406 = 1.42pp before, 2.04pp after). The reform's steady-state GDP effect is
  +0.91% in PR #85. The earlier figure (+0.42%) is only in the session notes.
- **Evidence:** [CHANGELOG at 52b77ca](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/CHANGELOG.md)
  (0.3 → 0.406 → 0.583); [PR #85](https://github.com/EAPD-DRB/OG-PHL/pull/85) (reform table). The
  before figure: not found in any repo or PR (searched: OG-PHL CHANGELOG, PR #85 and #68 bodies
  and comments); session notes only.
- **When:** 2026-07.

### Standing check: the bequest tax at a statutory rate collected 17x actual estate revenue

- **Lesson:** compute `tau_bq` from collections ÷ model bequest flows; a value equal to a statutory
  rate, or copied from a sibling, is the error (taxes-informality.md, "Standing check: the bequest
  tax").
- **What happened:** OG-PHL shipped `tau_bq` 0.06, the statutory estate-tax rate, before the
  fiscal recalibration (its initial files, commit ecba2bb of 2024-06-20, had 0.2; PR #48 set 0.06 in
  2026-05; corrected here 2026-12-15, see "The debt path tamed by moving spending and tax levels off
  their sources"). In the model it collected 1.19% of GDP, against actual estate and donor collections of
  about 0.07% (17 times too much). The fiscal recalibration set it to 0.0035, tuned so the model's
  bequest revenue matches BIR estate and donor collections (0.0007 of GDP in the PR's fit table).
- **Evidence:** commit a2a7376 (`tau_bq` 0.06 → 0.0035):
  https://github.com/EAPD-DRB/OG-PHL/commit/a2a737605dfe379beec950898bd816dffa7d51d2 ;
  PR EAPD-DRB/OG-PHL#85 (open), "Revenue" section and fit table:
  https://github.com/EAPD-DRB/OG-PHL/pull/85 ; the 0.06 is on upstream `main`.
- **When:** 2026-07 (branch calib/remittances).

## og-country-calibration/references/households-demographics.md

### Earnings: the single-scalar Gini tilt

- **Lesson:** reuse OG-USA's `e` matrix and tilt it with one scalar so the model Gini matches the
  country's.
- **What happened:** OG-PHL's `get_e_interp` solves `e_PHL = e_USA · exp(a · e_USA)` for `a` by
  bisection on [−1, 1]. Strictly, it matches a ratio: model PHL Gini ÷ model USA Gini = 40.7 ÷ 41.5
  (World Bank data Ginis).
- **Evidence:** [ogphl/income.py at upstream main](https://github.com/EAPD-DRB/OG-PHL/blob/774267ac516761c519fd8a4fc86d130250e6a84a/ogphl/income.py#L131);
  [commit 2ef28b1](https://github.com/EAPD-DRB/OG-PHL/commit/2ef28b19e76c47464e40ca2ed5049d31bc26fb8e)
  ([PR #9](https://github.com/EAPD-DRB/OG-PHL/pull/9)).
- **When:** 2024-08.

### Demographics: one named UN country code

- **Lesson:** use a single named `UN_COUNTRY_CODE` constant at both call sites, and test it.
- **What happened:** OG-PHL defines `UN_COUNTRY_CODE = "608"` in `calibrate.py` and uses it at both
  `get_pop_objs` call sites and in `update_baseline_demographics.py`. The audit pass added a test
  that asserts it is 608.
- **Evidence:** [ogphl/calibrate.py at upstream main](https://github.com/EAPD-DRB/OG-PHL/blob/774267ac516761c519fd8a4fc86d130250e6a84a/ogphl/calibrate.py#L8)
  (since [commit f994abe](https://github.com/EAPD-DRB/OG-PHL/commit/f994abe5ddac11d5d99a31c15686e14c21c56a05));
  [tests/test_calibrate.py at 52b77ca](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/tests/test_calibrate.py#L133).
- **When:** 2024-08 (constant); 2026-07 (test).

### Discontinuities: a loosened RC_TPI in the packaged JSON (also KOR)

- **Lesson:** a sibling's JSON may carry a loosened `RC_TPI`; justify it with a per-period error
  table or tighten it.
- **What happened:** OG-PHL ships `RC_TPI = 0.01`, 100 times OG-Core's default 1e-4. It was raised
  from 0.001 in January 2026, described in the CHANGELOG as temporary. No per-period table
  justifies it.
- **Evidence:** [commit f3fc281](https://github.com/EAPD-DRB/OG-PHL/commit/f3fc28111e5698998c76bb074c1b09d4ecfec601)
  in [PR #41](https://github.com/EAPD-DRB/OG-PHL/pull/41);
  [JSON at upstream main, line 2455](https://github.com/EAPD-DRB/OG-PHL/blob/774267ac516761c519fd8a4fc86d130250e6a84a/ogphl/ogphl_default_parameters.json#L2455).
- **When:** 2026-01 (ogcore >= 0.14.5); still 0.01 on main in 2026-10.

### Labour supply calibrated to hours per person by age

- **Lesson:** compare the model's labour supply by age with hours per person by age, calibrate
  `chi_n` to it with a warm start between solves, and make the earnings profile per hour
  (households-demographics.md, "Hours of work by age (chi_n)").
- **What happened:** with OG-USA's `chi_n`, the model worked about 45% of the time endowment at every
  age up to 55 and a third at 75, against 29% and 5% in the 2024 Labor Force Survey (ILOSTAT), though
  total hours per working-age person were 7% above the US. The OG-ETH loop, run from a cold start,
  failed at its second solve; warm-starting each solve converged in about ten. Prime-age weights came
  out at 240–510 against 20–25 in OG-USA; ages 20–21 and from about 77 reached OG-Core's bound of
  10,000 and were left out of the fit. The NTA labour-income profile was divided by hours per person
  before reshaping `e`.
- **Evidence:** [EAPD-DRB/OG-PHL#111](https://github.com/EAPD-DRB/OG-PHL/pull/111) (`ogphl/labor.py`, `scripts/fetch_ilo_hours_by_age.py`, the households
  chapter's hours table).
- **When:** 2026-11, ogcore 0.24.4.

### The income scale: mean_income_data was family income (2026-11-16)

- **Lesson:** (households-demographics.md, The income scale) the data counterpart of
  `mean_income_data` is GDP per adult times the model's household factor income over GDP at market
  prices, recomputed each tuning round.
- **What happened:** OG-Core (0.25.0, `SS.py` lines 600–604) sets `factor` to `mean_income_data`
  over `((r_p·b_s + w·e·n)·omega_SS).sum()`, in the baseline only: labour plus capital income per
  model person, without transfers, pensions or remittances. OG-PHL had 353,230, the PSA FIES 2023
  average annual family income (about 4.2 persons and 2.6 adults per family); the factor implied GDP
  per adult of PHP 485k against 343k, 41% high, so the peso incomes fed to the income-tax schedule
  and the pension ceiling were off. Fix: GDP 2023 PHP 24,313,563m (PSA OpenStat) over 70.87m people
  aged 20+ (World Bank) = PHP 343,070, times the model's income-to-GDP ratio from each solved steady
  state (0.702, 0.726, 0.750, 0.749 across rounds); converged model GDP per adult PHP 343,024. ETH's
  ratio is 0.83, so its GDP-per-adult value ran about 20% high; OG-USA uses mean market income per
  tax unit, also per unit rather than per person.
- **Evidence:** OG-PHL commit f767ece (2026-11-16, ogphl/market_basis.py), local, not on GitHub;
  ~/Projects/og-calibration-exchange.md, "Q6. Income scale" (2026-11-19).
- **When:** 2026-11-16.

### Pensions: old-age benefits only, coverage by group, phase-in from life expectancy (2026-11-16)

- **Lesson:** (households-demographics.md, Pensions) score old-age pensions only, with benefits paid
  before the retirement age in transfers; contributions and benefits by coverage group
  (`tau_payroll`, `replacement_rate_adjust` T × J); the phase-in length from the covered groups'
  life expectancy at pension age.
- **What happened:** the old target, 2.28% of GDP, mixed benefit types: SSS PHP 257.4bn was all
  Social Security Fund benefits (retirement 156.7bn; SSS 2023 Annual Report Note 28). Old-age only,
  2024: SSS retirement 169.39bn (2024 audited FS Note 28; it includes lump sums to members with
  fewer than 120 contributions, about 12.5% of 2.2m payees, and the 13th month), uniformed-service
  pensions 129.82bn (GAA 2024), GSIS old-age about 119bn (range 96–139bn; GSIS 2024 audited FS gives
  no split): 1.58% of GDP. Survivor, disability and maternity benefits moved to transfers. Coverage
  by lifetime-income group [0, 0, 0.5, 1, 1, 1, 1]; before, one `tau_payroll` applied to all groups,
  so informal workers paid with no benefit. The SSS benefit ceiling (monthly salary credit PHP
  20,000, RA 11199) went in through `replacement_rate_adjust` by group, weighted by SSS's 43% share
  of old-age spending: 0.99, 0.95, 0.75 and 0.64 for the top four groups. Phase-in: 17 years, life
  expectancy at 60 of the covered groups from the model's own mortality, replacing 25 years
  borrowed from OG-THA; the share of people 60+ drawing an SSS or GSIS pension rose from 22.6%
  (2016) to 30.6% (2020) (PIDS RP 2022-05), model mature coverage about 40%.
- **Evidence:** OG-PHL commits f767ece (2026-11-16, ogphl/pensions.py) and e84bd2b, local, not on
  GitHub; ~/Projects/OG-PHL/calibration-tracker.md.
- **When:** 2026-11-16.

### Frisch elasticity: the JSON moved to 0.25, one paragraph still says 0.4

- **Lesson:** when a preference parameter changes, search the chapter for the old value as well as
  adding the new section.
- **What happened:** PR #30 changed `frisch` from 0.4 to 0.25 (McNelis et al. 2009, p. 19) and
  added a "Frisch elasticity of labor supply" section. The earlier paragraph in the same chapter
  still says "we take a default value of 0.4 from Altonji (1986)". At 2e46ef9 the JSON ships 0.25
  and the chapter gives both values.
- **Evidence:** https://github.com/EAPD-DRB/OG-PHL/pull/30; https://github.com/EAPD-DRB/OG-PHL/commit/130afaf7591efac64844473887e23d8fde2e2310; chapter at
  https://github.com/EAPD-DRB/OG-PHL/blob/2e46ef9f297e91b24918fc557a1e958369721978/docs/book/content/calibration/households.md
- **When:** 2024-10; still true at 2e46ef9 (2026-12-15).

### Demographics: the UN fallback mirror produced an omega_S_preTP below −1

- **Lesson:** when the UN API fails and the population data come from the mirror, check the fitted
  population before running. A validation error on `omega_S_preTP` points at the data, not the
  model.
- **What happened:** in issue #25 (October 2024 workshop) the UN API failed four times and the
  example read EAPD-DRB/Population-Data instead. The population fit reported "Success? True, Max
  diff = 14128.9", `g_n` was a constant −0.0053, and `update_specifications` stopped with
  `omega_S_preTP ... < min -1.0`. The issue title calls it "bad g_n data".
- **Evidence:** https://github.com/EAPD-DRB/OG-PHL/issues/25
- **When:** 2024-10.

## og-country-calibration/references/validation-dashboard.md

### Sourcing hierarchy: the OECD Revenue Statistics country note

- **Lesson:** for the revenue side, the OECD Revenue Statistics country note gives every
  instrument on one basis; pair it with the treasury report for non-tax revenue and interest.
- **What happened:** OG-PHL's whole revenue side is anchored to OECD Revenue Statistics in Asia and
  the Pacific 2025 (data for 2023): PIT 3.12, SSC 2.78, CIT 2.90, goods and services 7.39, other
  taxes 1.39, total 17.88% of GDP. Non-tax revenue, interest and the primary balance come from the
  BTr FY2024 Cash Operations Report.
- **Evidence:** [taxes.md at 52b77ca](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/docs/book/content/calibration/taxes.md)
  (target table and sources); [CHANGELOG at 52b77ca](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/CHANGELOG.md).
- **When:** 2026-07.

### Know the family traits: model K/Y runs high

- **Lesson:** model `K/Y` runs high against the PWT across the family; report it with a reason,
  but rule out an untuned lever first.
- **What happened:** PHL's single-industry steady state had `K/Y` 4.29 after PR #68, against a PWT
  ratio of 3.97 (2023). At the start of the transition the model wants `K(0)/Y` near 4.5. ZAF shows
  the same (4.5 against 3.7).
- **Evidence:** [PR #63 comment](https://github.com/EAPD-DRB/OG-PHL/pull/63#issuecomment-4877252964)
  (single-industry K/Y 4.29); [macro.md at 52b77ca](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/docs/book/content/calibration/macro.md)
  ("A documented tension").
- **When:** 2026-07.

### Verify both tails of every path: the min-only debt check

- **Lesson:** for every path claim report the min and max with their years, and look at the plot.
- **What happened:** while testing `initial_wealth_ratio`, a check of the debt path's minimum
  ("trough 60.0, stays on target") passed while the path climbed to about 74% of GDP around 2046.
  The check tested only the direction of the previous failure (the paydown). The user caught it.
  The final docs report both tails: about 59% at the low, about 70% around 2046, then back to 0.60.
- **Evidence:** [macro.md at 52b77ca](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/docs/book/content/calibration/macro.md)
  (fiscal-paths figure caption, both tails). The caught check and the 74%: not found in any repo or
  PR (searched: OG-PHL CHANGELOG and docs, PR #85, PSLmodels/OG-Core#1188 and #1189 bodies and
  comments); session notes only.
- **When:** 2026-07.

### GDP price basis: ratios to market-price GDP

- **Lesson:** compare model and data ratios on one price basis (validation-dashboard.md, "One GDP
  basis: market prices").
- **What happened:** OG-Core's `Y` is the sum of `p_m Y_m`, with the consumption tax paid on top, so
  it excludes product taxes, while every Philippine target is a share of market-price GDP. With a
  consumption tax near 7.9% of GDP, every model ratio over `Y` sat about 8% above the same quantity
  over market-price GDP (a factor of 1.086). A 2018 SAM cross-check gave 1.089. Converting the
  share parameters by that factor and re-tuning moved `beta` from 0.846 to 0.875 and the steady-state
  `r` from 11.4% to 10.2%. The ILO labour share (denominator: market-price GDP) was converted the
  same way, giving a total capital share of 0.515. The literature makes the same adjustment
  (Prescott 2004; Mendoza, Razin and Tesar 1994).
- **Evidence:** [EAPD-DRB/OG-PHL#111](https://github.com/EAPD-DRB/OG-PHL/pull/111) (`ogphl/targets.py`, the macro chapter's "GDP at market prices"
  section).
- **When:** 2026-11, ogcore 0.24.4.

### Payments abroad: the row follows the model option, and the data are nominal

- **Lesson:** match each row to the model's own concept, including after an option changes who is
  paid what; payments abroad net of the inflation part of interest, component by component
  (validation-dashboard.md, "The model's own concepts"; macro-open-economy.md, world rate Check).
- **What happened:** with `foreign_capital_paid_world_rate` on, OG-PHL's `targets.tpi_moments`
  still paid foreign-owned capital the households' return and overstated payments abroad; fixed
  to the world rate. The model then paid 2.2% of GDP in 2025 against 2.8% in the balance of
  payments, about 2.0% net of inflation compensation (0.5% on private foreign debt, 0.2% on
  external government debt); foreign-owned capital alone 1.46% against about 1.4%. Peso
  government debt held abroad is paid the domestic owners' 13.4% (0.23% of GDP against about 0.05%).
- **Evidence:** [EAPD-DRB/OG-PHL#112](https://github.com/EAPD-DRB/OG-PHL/pull/112); [2b01408](https://github.com/marcelolafleur/OG-PHL/commit/2b01408) (scoring); IMF BOP and IIP for PHL.
- **When:** 2026-12-14.

## og-country-calibration/references/solving-tuning.md

### Run engineering: steady state through the client, and the two-phase driver

- **Lesson:** older measurements found the SS slower through the worker client than serial; on a
  current ogcore treat that as a finding, not a reason to build a serial driver.
- **What happened:** during the initial-wealth work the SS through a 7-worker dask client took 12+
  minutes against 66 seconds serial. A hand driver (SS serial, pickle, TPI with the client) was
  used for speed. It is not the example pattern.
- **Evidence:** not found in any repo or PR (searched: OG-PHL CHANGELOG, docs and examples on
  `calib/remittances`, PR #85, PSLmodels/OG-Core#1188 and #1189 bodies and comments); session notes
  only.
- **When:** 2026-07 (ogcore 0.18.0 plus the #1189 branch).

### Run engineering: why Anderson

- **Lesson:** Anderson acceleration cuts transition iterations sharply; it is TPI-only.
- **What happened:** on the M=1 PHL baseline, `TPI_outer_method = "anderson"` solved the transition
  in 11–12 iterations (about 2 minutes) instead of about 30–70 (about 20 minutes), with distances
  falling monotonically. It was validated on the baseline, the reform and the initial-wealth runs
  and is now in the packaged parameters.
- **Evidence:** [commit 62ca82e](https://github.com/marcelolafleur/OG-PHL/commit/62ca82e86223905df77bb342d205f98ed628503d);
  [CHANGELOG at 52b77ca](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/CHANGELOG.md)
  ("`TPI_outer_method = \"anderson\"`"); [PR #85](https://github.com/EAPD-DRB/OG-PHL/pull/85)
  ("Tested").
- **When:** 2026-07.

### The in-model tuning loop: real solves are cheap

- **Lesson:** tune several dials together with real warm-start SS solves and a revenue dashboard;
  ship the tuning script.
- **What happened:** with warm guesses a PHL SS solve took seconds (PR #68: about 25 seconds cold),
  so the revenue dials (GS φ2, `tau_c`, CIT adjustment, `p_wealth`, `r_gov_shift`, `zeta_K`)
  converged in a few solve-and-adjust rounds. The tuning script stayed in a session scratchpad:
  OG-PHL does not ship `examples/tune_ss.py`.
- **Evidence:** [PR #68](https://github.com/EAPD-DRB/OG-PHL/pull/68) (cold-solve time); the
  iteration count and script: not found in any repo (searched: OG-PHL `examples/` and `tests/` on
  `calib/remittances`, PR #85); session notes only.
- **When:** 2026-07.

### Derived parameters regenerate together

- **Lesson:** anything computed from demographics belongs in the regeneration tool, with a test
  that the packaged value equals the constructor's output.
- **What happened:** `g_RM` (from `g_n`) and `eta_RM` (from `omega_SS`) are rebuilt by
  `update_baseline_demographics`. `test_packaged_g_rm_is_consistent_with_packaged_g_n` catches a
  stale `g_RM`. Both were regenerated when the start year moved to 2025.
- **Evidence:** [commit 6450e60](https://github.com/marcelolafleur/OG-PHL/commit/6450e60c61abe606cdcfa0839ffd96ccefdc9cd8)
  (`g_RM`); [commit fe18125](https://github.com/marcelolafleur/OG-PHL/commit/fe181253bc6ccc5a45f3618c00ae6b8e49b7f9bf)
  (`eta_RM`); [tests/test_remittances.py at 52b77ca](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/tests/test_remittances.py#L88).
- **When:** 2026-07.

### Settle the inputs: an input whose role changes is unsettled again

- **Lesson:** settle every input before tuning, including one whose use an OG-Core change has
  altered (solving-tuning.md, "Settle the inputs, then tune").
- **What happened:** turning on `foreign_capital_paid_world_rate` made the world rate the payment
  to foreign owners, not only the rate at which foreign capital is supplied. The model was built and
  solved at 4.5% before the rate was re-examined; the realised return on the foreign-owned claims
  was 3.4%, so the dials were retuned (five rounds).
- **Evidence:** [EAPD-DRB/OG-PHL#112](https://github.com/EAPD-DRB/OG-PHL/pull/112); [9714ae1](https://github.com/marcelolafleur/OG-PHL/commit/9714ae1).
- **When:** 2026-12-14.

### Workshop machines: threads against processes, and a transition that failed at iteration 24

- **Lesson:** run times and failures vary with the machine. Set up the dask client for the
  machines participants actually use, and check a slow tail before loosening tolerances.
- **What happened:** in the October 2024 workshop run times varied widely; issue #24 suggested
  `Client(n_workers=..., processes=False, threads_per_worker=1)` for machines where moving memory
  between processes is restricted. Issue #29 (Windows, Core i5, 8 GB) watched the dask dashboard
  through 23 iterations, and issue #33 (Windows) hit "Transition path equilibrium not found
  (RC_error)" after iteration 24 twice. PR #41's run took 57 minutes. With `nu` 0.4, the distance
  went from 2.64e-05 to 1.33e-05 over 11 iterations, then dropped to 1.57e-07; the maximum
  resource-constraint error was 0.00098 and consumption was negative in period 0. `RC_TPI` went to
  0.01 in the same PR (see "Discontinuities").
- **Evidence:** https://github.com/EAPD-DRB/OG-PHL/issues/24; https://github.com/EAPD-DRB/OG-PHL/issues/29; https://github.com/EAPD-DRB/OG-PHL/issues/33; https://github.com/EAPD-DRB/OG-PHL/pull/41
- **When:** 2024-10 to 2026-01.

### Keeping up with ogcore: 0.16.3 and 0.18

- **Lesson:** raise the ogcore floor in the PR that regenerates the arrays the new version needs.
  Build regeneration from current main, and change only the keys the new version needs.
- **What happened:** ogcore 0.16.3 shifted the demographic arrays by one period and added three
  period-0 seeds. PR #67 says a calibration built for older ogcore is "silently inconsistent":
  households solve against one set of demographics while the aggregates close with another. It
  raised the floor to `ogcore>=0.16.3` and Python 3.12 (0.16.3 dropped 3.11), and regenerated
  the demographics; the macro and industry values were not touched. For ogcore 0.18 (demographics
  by income group), PR #78, built from an older main, would have undone PR #68. PR #80 replaced it
  and kept PR #78's call-site fixes. The demographics-only tool had to load the JSON without the
  population arrays, the part being replaced, to get past a chicken-and-egg failure, and its guard
  keeps the rest byte-for-byte. The earnings tilt stopped loading OG-USA's file through ogcore,
  which rejected it, and now reads the raw values. The steady state was unchanged (r 0.0708, D/Y
  0.60, K/Y 4.29).
- **Evidence:** https://github.com/EAPD-DRB/OG-PHL/pull/67; https://github.com/EAPD-DRB/OG-PHL/commit/c887e858bfd2180d2590d9d951a8b78f35f81b0d;
  https://github.com/EAPD-DRB/OG-PHL/commit/271f0e8e6feac7625e30084be86587a6d6cd9e3c; https://github.com/EAPD-DRB/OG-PHL/pull/78 (closed); https://github.com/EAPD-DRB/OG-PHL/pull/80;
  https://github.com/EAPD-DRB/OG-PHL/commit/2b2364a345afddfe46fca7c1942bba1c17c1eea0; https://github.com/EAPD-DRB/OG-PHL/commit/c1c4ef6762869b6c27d62ca25e22e1a88f5ff413
- **When:** 2026-07 (ogcore 0.16.3, 0.18).

### The environment: a lock pinning an old ogcore, a docs build with no floor, pip's silent fallback

- **Lesson:** check which ogcore the documented setup actually installs, and give every
  dependency in an extra both a floor and a ceiling.
- **What happened:** the `uv.lock` committed in the conda-to-uv migration (PR #54) pinned ogcore
  0.15.13, and `uv sync` downgraded newer installs. PR #55 proposed dropping the lock and was closed
  in favour of PR #56, which keeps it with weekly Dependabot updates (0.15.13 to 0.16.2). The docs
  extra set only `jupyter-book<2.0.0`; on Python 3.13 that resolved 0.6.5, which has no `clean`
  command, so the CI docs build failed although it built on 3.12. PR #66 set `>=1.0,<2.0`.
  PR #79 found that `pip install ogphl` on a stock Mac (Python 3.9) silently installed ogphl
  0.0.11 with ogcore 0.14.5, and removed the PyPI route from the README.
- **Evidence:** https://github.com/EAPD-DRB/OG-PHL/pull/54; https://github.com/EAPD-DRB/OG-PHL/pull/55; https://github.com/EAPD-DRB/OG-PHL/pull/56; https://github.com/EAPD-DRB/OG-PHL/pull/66; https://github.com/EAPD-DRB/OG-PHL/commit/bf6e3a8a9e65da16b1b2bb754d7e8cce206ddf75;
  https://github.com/EAPD-DRB/OG-PHL/pull/79
- **When:** 2026-06 to 2026-07.

## og-country-calibration/references/calibration-pr.md

### Preparing the calibration PR: what the PHL #63 review asked for

- **Lesson:** show before/after tables of every changed object, pre-empt the `gamma_g` question,
  keep PR annotations out of docs figures, and explain derived fixes in plain language.
- **What happened:** on PR #63 jdebacker asked first for a new-vs-old `io_matrix` side-by-side.
  The reply showed household energy moving off manufacturing (54% → 4%) onto electricity
  (11% → 74%). He flagged that subtracting `gamma_g` implicitly took public capital out of labour;
  the builder now rescales total capital shares to 0.588 and then subtracts 0.05. He asked that a
  dashed "what changed" line be dropped from the docs figure, and that the multisector JSON hold
  only the changed parameters. The sentence "ask before push, never in the same step" is the
  user's own working rule, not part of jdebacker's review.
- **Evidence:** [io_matrix request](https://github.com/EAPD-DRB/OG-PHL/pull/63#issuecomment-4812233777)
  and [reply](https://github.com/EAPD-DRB/OG-PHL/pull/63#issuecomment-4835605904);
  [gamma_g comment](https://github.com/EAPD-DRB/OG-PHL/pull/63#discussion_r3483275465) and
  [reply](https://github.com/EAPD-DRB/OG-PHL/pull/63#discussion_r3493790674)
  ([commit dc0017d](https://github.com/marcelolafleur/OG-PHL/commit/dc0017d51df46aa966b1f1e4102ac61e21039100));
  [figure comment](https://github.com/EAPD-DRB/OG-PHL/pull/63#discussion_r3483239884);
  [overlay comment](https://github.com/EAPD-DRB/OG-PHL/pull/63#discussion_r3615976213).
- **When:** 2026-06 to 2026-07.

### Review passes before publishing: three found 5, 6 and 2 problems

- **Lesson:** independent reviews of the docs and the PR text find problems the author's own check
  missed; repeat until a pass finds only small items (calibration-pr.md, Check and Warnings).
- **What happened:** after a retune, three independent passes over the docs found five number errors
  (stale payroll and corporate rates, mature pensions, a 2075 figure, a burn-in clause), then a
  misattributed long-run gap and stale code comments, then two wording slips; a fourth check of the
  PR text found missing parameters in the changed-parameters table and figure links that would
  break before the push. A reviewer prompt listing what the retune changed found stale text fast.
- **Evidence:** [EAPD-DRB/OG-PHL#112](https://github.com/EAPD-DRB/OG-PHL/pull/112).
- **When:** 2026-12-14.

### Releasing: publish to PyPI only from tags while main may pin unreleased OG-Core

- **Lesson:** a package published from a branch that pins OG-Core commits installs released
  OG-Core and cannot load its own calibration. Publish from release tags, after the pip-install
  check.
- **What happened:** PR #114 moved PyPI publishing to `vX.Y.Z` tags and moved the pip check from
  PRs to the release workflow, so that PRs do not fail while the OG-Core changes are unreleased. It
  followed OG-ETH #113. Its body says main pins OG-Core to unreleased commits; at 2e46ef9 the lock
  still resolves ogcore 0.20.1 from PyPI, and the pins are in the open recalibration PRs (PR #111
  described installing four OG-Core PRs from one combined branch).
- **Evidence:** https://github.com/EAPD-DRB/OG-PHL/pull/114; https://github.com/EAPD-DRB/OG-PHL/commit/57814843e353c6f44373a894285b659caf32c0f5; https://github.com/EAPD-DRB/OG-PHL/pull/111
- **When:** 2026-12.

## og-multi-industry-calibration/references/data.md

### Concordances: unchecked mappings ship silently wrong

- **Lesson:** every code in `PROD_DICT` and `CONS_DICT` must be in the data; `isin` skips what it
  cannot match, so test the partition.
- **What happened:** `CONS_DICT["Food"]` lists `"ccott"`, which is not a code in the SAM. It has
  been there since August 2024 and is on upstream main too. Here nothing is lost, because the SAM
  has no cotton commodity and every SAM commodity is mapped. But `get_alpha_c` and the `io_matrix`
  builders sum with `sam.index.isin(...)`, so a misspelled real code would drop out the same way,
  and no test checks the partition.
- **Evidence:** [ogphl/constants.py at ec2ee98, line 323](https://github.com/marcelolafleur/OG-PHL/blob/ec2ee98dd11e877c3daea53231fbc9279e1256f7/ogphl/constants.py#L323);
  [the SAM at ec2ee98](https://github.com/marcelolafleur/OG-PHL/blob/ec2ee98dd11e877c3daea53231fbc9279e1256f7/ogphl/data/002_IFPRI_SAM_PHL_2018_SAM.csv)
  (no `ccott` row or column); added in [commit f994abe](https://github.com/EAPD-DRB/OG-PHL/commit/f994abe5ddac11d5d99a31c15686e14c21c56a05).
- **When:** 2024-08 (added); checked 2026-10-19 at ec2ee98.

### Checking the table: the 2018 SAM's household zeros and electricity column

- **Lesson:** (data.md, Checking it against the national accounts, the household basket) list the
  major products households buy nothing of; compare with another vintage before trusting a cell.
- **What happened:** in the packaged 2018 IFPRI SAM households buy nothing from chemicals and
  petroleum (no fuel, LPG, medicines or soap) and nothing from fisheries; finance and insurance is
  13.1% of their budget and construction 7.9%. The same publisher's 2023 SAM has chemicals and
  petroleum 14.6%, finance 0%, construction 1.1%, fish 2.9%, electricity 3.2% (2018: 1.2%), real
  estate 8.3% (2018: 4.5%). The 2018 electricity column has fuel inputs of 7% of output and value
  added of 68% (2023: 26% and 54%). The packaged file is byte-identical to the raw IFPRI file, so
  this is compilation, not transcription. Neither table had been checked against PSA household
  consumption by purpose; which is right is open.
- **Evidence:** the multi-industry review in `~/Projects/og-analysis/phl-multi-review/` (`REVIEW.md`, finding 2; `an2.py`, `an8.py`, `an9.py`), on OG-PHL `calib/multi-industry-remittances` at 5b6e7da.
- **When:** 2026-11-26.

### Reading the table: the purchasers'-price trace overshot value added by 8%

- **Lesson:** (data.md, Reading the table's own accounts, Check; Balance) rebuild total value added
  from the traced final demand; on an IFPRI SAM activity output includes home consumption.
- **What happened:** the shipped trace (purchasers' prices, margins and product taxes credited to
  the producers, home consumption left out) gives back 18,729 billion pesos of value added against
  the SAM's 17,336 (+8%). A basic-price trace (margins of 1,765 billion to trade and transport,
  taxes out, home consumption of 131 billion added) gives back 17,336 exactly. Rows moved by up to
  15.9 points (Food: trade and transport 13.1% to 29.0%, agriculture 35.4% to 28.5%). Without the
  activity-to-household cells in output the balance check fails by up to 47 billion (processed
  food).
- **Evidence:** the multi-industry review in `~/Projects/og-analysis/phl-multi-review/` (`REVIEW.md`, finding 6; `an7.py`; `SKILL-FEEDBACK.md`, "Where it misled", point 6), on
  OG-PHL `calib/multi-industry-remittances` at 5b6e7da.
- **When:** 2026-11-26.

## og-multi-industry-calibration/references/structure.md

### Defining industries and goods: what rides along in a utility split

- **Lesson:** split out what the policy questions need, and check what else rides along.
- **What happened:** PHL split the old Utilities into Electricity (`aelec`) and Water (`awatr`).
  The employment side maps PSA Labor Force Survey section D to Electricity and section E
  ("Water/waste") to Water, so Water carries waste. Section D is the PSIC electricity, gas, steam
  and air-conditioning section.
- **Evidence:** [ogphl/constants.py at ec2ee98](https://github.com/marcelolafleur/OG-PHL/blob/ec2ee98dd11e877c3daea53231fbc9279e1256f7/ogphl/constants.py)
  (`PROD_DICT`); [ogphl/input_output.py at ec2ee98, line 335](https://github.com/marcelolafleur/OG-PHL/blob/ec2ee98dd11e877c3daea53231fbc9279e1256f7/ogphl/input_output.py#L335);
  [commit bdb34e7](https://github.com/marcelolafleur/OG-PHL/commit/bdb34e78cf9711761500c5cc09fb604d28ab7577).
- **When:** 2026-06.

### Defining industries and goods: five household goods

- **Lesson:** goods are household-relevant groups, typically food, energy, non-durables, durables,
  services.
- **What happened:** PHL uses I = 5: Food, Energy and water, Non-durables, Durables, Services.
- **Evidence:** [PR #63 comment](https://github.com/EAPD-DRB/OG-PHL/pull/63#issuecomment-4835605904)
  (row labels); [firms.md at ec2ee98](https://github.com/marcelolafleur/OG-PHL/blob/ec2ee98dd11e877c3daea53231fbc9279e1256f7/docs/book/content/calibration/firms.md).
- **When:** 2026-06.

### Which industry goes last: the static check favoured services, not construction

- **Lesson:** (structure.md, Which industry goes last) the static check decides; the industry that
  supplies most investment is one candidate, not the answer.
- **What happened:** household demand traced to value added is 54% of value added in the 2018 SAM;
  government is 10%, investment 15%, exports 21% (exports put gross on the candidate). Investment
  goes 31.5% to construction and 22.3% to manufacturing; government 70% to services. Summed
  absolute gap in value-added shares: services last 57 points, trade and transport 62,
  manufacturing 79, construction 81. OG-PHL keeps manufacturing last (manufacturing 58.8% against
  19.1%; an earlier solve at ad9af7b had 55.9% nominal output); its docs call the inflation
  structural. Remittances (about 8.8% of output) are netted on the last industry. On ETH the same
  check favoured construction (ETH.md).
- **Evidence:** the multi-industry review in `~/Projects/og-analysis/phl-multi-review/` (`REVIEW.md`, finding 1; `an5.py`), on OG-PHL `calib/multi-industry-remittances` at 5b6e7da; OG-Core `aggregates.resource_constraint` and
  `SS.py` (RM and aid on industry M) at ogcore 0.25.0.
- **When:** 2026-11-26.

### An activity listed twice in PROD_DICT (2026-11-16)

- **Lesson:** (structure.md, Choosing industries and goods, Check) every table activity sits in
  exactly one industry, with a test.
- **What happened:** `PROD_DICT` in `ogphl/constants.py`, the map from each model industry to the
  SAM activity codes it aggregates, lists `acoff` (coffee) twice in "Agriculture and Fishing", from
  the 2024 multi-industry setup (f994abe, ff75f94). Every SAM-based sum over the map
  (`get_io_matrix`, `get_gamma`, value added by industry) counted coffee twice; small for coffee,
  but silent. Found when `ogphl/factor_shares.py` hit pandas' "cannot reindex on an axis with
  duplicate labels". Present on EAPD-DRB/OG-PHL main and on #111's head 7d16e2f.
- **Evidence:** OG-PHL commit bdb16c8 (2026-11-16), local, not on GitHub, with
  tests/test_factor_shares.py::test_every_sam_activity_is_in_one_industry.
- **When:** 2026-11-16.

## og-multi-industry-calibration/references/inputs.md

### Finding the data: check the make matrix

- **Lesson:** compute the make matrix's off-diagonal share; exactly 0 means a diagonal make.
- **What happened:** in the 2018 IFPRI PHL SAM the off-diagonal share is exactly 0: each commodity
  `cX` is made only by activity `aX`. The builder pairs them one to one.
- **Evidence:** [ogphl/input_output.py at ec2ee98, line 229](https://github.com/marcelolafleur/OG-PHL/blob/ec2ee98dd11e877c3daea53231fbc9279e1256f7/ogphl/input_output.py#L229);
  the share recomputed from `ogphl/data/002_IFPRI_SAM_PHL_2018_SAM.csv` at ec2ee98 on 2026-10-19.
- **When:** 2026-06.

### gamma_m: the rescale target lands exactly

- **Lesson:** rescale to the single model's total capital share, carve out `gamma_g` after, and
  check the private mean equals the base `gamma`.
- **What happened:** the target is 0.58785 (ILOSTAT labour share). After subtracting
  `gamma_g = 0.05` the value-added-weighted private mean is 0.53785, the base `gamma`. PHL moved
  the carve-out after the rescale following jdebacker's review; per-industry shares shifted by up
  to 2pp.
- **Evidence:** [firms.md at ec2ee98](https://github.com/marcelolafleur/OG-PHL/blob/ec2ee98dd11e877c3daea53231fbc9279e1256f7/docs/book/content/calibration/firms.md)
  ("Private capital's share by industry"); [commit dc0017d](https://github.com/marcelolafleur/OG-PHL/commit/dc0017d51df46aa966b1f1e4102ac61e21039100);
  [review reply](https://github.com/EAPD-DRB/OG-PHL/pull/63#discussion_r3493790674).
- **When:** 2026-06.

### gamma_m: a high share needed its column checked (formerly "below 0.9 solve fine")

- **Lesson:** (inputs.md, Capital shares by industry, Check) a solve is no evidence that a high
  capital share is right; check the industry's column first.
- **What happened:** in July the highest shares were Mining 0.785 and Electricity 0.782, and the M=8
  calibration solved by continuation, which the skill once read as "healthy". The review found
  Electricity's raw share of 0.88 (private 0.68 after the rescale) comes from a 2018 SAM column
  with fuel inputs of 7% of output, against 26% in the 2023 SAM; mining's 0.68 counts a resource
  rent of about 55% of value added as capital.
- **Evidence:** [firms.md at ec2ee98](https://github.com/marcelolafleur/OG-PHL/blob/ec2ee98dd11e877c3daea53231fbc9279e1256f7/docs/book/content/calibration/firms.md)
  (July table); the multi-industry review in `~/Projects/og-analysis/phl-multi-review/` (`REVIEW.md`, findings 2 and 4; `an8.py`, `an9.py`, `an11.py`), on OG-PHL `calib/multi-industry-remittances` at 5b6e7da.
- **When:** 2026-07; revised 2026-11-26.

### io_matrix: trace household energy through the Leontief inverse

- **Lesson:** the naive direct-use matrix puts most goods on manufacturing; the value-added trace
  puts household energy mostly on electricity.
- **What happened:** traced, PHL's energy row is 73.7% Electricity and 3.5% Manufacturing. The old
  direct-use row was 10.7% Electricity and 54.3% Manufacturing. Durables moved from 74%
  Manufacturing to 54% Construction.
- **Evidence:** [PR #63 side-by-side](https://github.com/EAPD-DRB/OG-PHL/pull/63#issuecomment-4835605904);
  [commit 0b08b7f](https://github.com/marcelolafleur/OG-PHL/commit/0b08b7ff54780878fc1f4f92d7c38b0608250389).
- **When:** 2026-06.

### Z_m: the capital-output ratio and survey capital stocks

- **Lesson:** take `K/Y` from PWT for the SAM year; its level barely matters. Reject
  establishment-survey capital stocks.
- **What happened:** PHL uses the PWT 10.01 2018 ratio, 2.91. The productivity ranking held across
  ratios from 2.9 to 5.3. The PIDS establishment-survey route (ASPBI/CPBI gross additions to fixed
  assets) was tried and rejected: it omits informal capital and would make Construction and
  Agriculture look most productive.
- **Evidence:** [ogphl/input_output.py at ec2ee98, `get_Z`](https://github.com/marcelolafleur/OG-PHL/blob/ec2ee98dd11e877c3daea53231fbc9279e1256f7/ogphl/input_output.py#L404);
  [commit 04f1dd1](https://github.com/marcelolafleur/OG-PHL/commit/04f1dd16122c24f3b7bfe54b3e0f0f59c493849c).
- **When:** 2026-06.

### Z_m: thousands to persons reversed the ranking

- **Lesson:** (inputs.md, Capital by industry and productivity, Units) a residual in arbitrary units
  is not a productivity ranking; build K and L from income in model units and test invariance.
- **What happened:** `get_Z` divides value added (billion pesos) by capital (billion pesos) and
  employment (thousands of persons). Counting persons instead: services 1.01 to 0.40, electricity
  1.06 to 2.75, mining 0.59 to 1.56, agriculture 0.48 to 0.18; capital in million pesos moves them
  the other way (services 2.52). The docs read the shipped ranking as economics. An earlier solve's
  prices ran from 0.43 (electricity) to 3.24 (agriculture), and at those prices agriculture's value
  share of Food is 61% instead of 35% and electricity's of Energy and water 58% instead of 74%.
- **Evidence:** the multi-industry review in `~/Projects/og-analysis/phl-multi-review/` (`REVIEW.md`, finding 3; `an10.py`, `an12.py`; prices from `~/Projects/og-runs/minisam-expD`,
  ad9af7b, indicative), on OG-PHL `calib/multi-industry-remittances` at 5b6e7da.
- **When:** 2026-11-26.

### Z_m: spot-check the ranking

- **Lesson:** check the Z ranking against what is known of the economy's sectors (superseded by
  the units entry above: this ranking depended on the units).
- **What happened:** Agriculture is lowest (Z 0.559), then Mining (0.579). Services (1.081) and
  the utilities (0.854 and 0.907) are high, against Manufacturing at 1. That fits low-productivity
  smallholder farming and a large services sector.
- **Evidence:** [firms.md at ec2ee98](https://github.com/marcelolafleur/OG-PHL/blob/ec2ee98dd11e877c3daea53231fbc9279e1256f7/docs/book/content/calibration/firms.md)
  ("Sector total factor productivity").
- **When:** 2026-06.

### Capital shares (gamma): a per-activity build from the single model's own pieces

- **Lesson:** (inputs.md, Capital shares by industry, rung 2) with a table plus employment by
  status and industry, build each activity's labour, rent, profit and capital shares from the same
  pieces as the single model's capital share, so the value-added-weighted mean equals it by
  construction; give the judgment parameters a sensitivity range.
- **What happened:** labour is the SAM's employee pay plus `L · rho · m`, with `m` the ratio of
  self-employed (own-account workers and employers) to employees by ISIC section (ILOSTAT, LFS
  2018), the addition capped at half the activity's capital income, and `rho` solved so the
  economy's labour share matches the single model's. Crops are left alone: the SAM's labour
  accounts already include family labour there (labour 49% of crop value added). Farm land,
  mining resource rent and urban land in real estate come out of capital income where they arise;
  pure profits go to the corporate activities. The result aggregates to the single model's
  `gamma` 0.3687, and a test pins the aggregate, each piece against its economy-wide source,
  positive shares, rents in mining and none in manufacturing. It was built for the single-industry
  model on a 7-industry mapping; the multi-industry overlay (OG-PHL `calib/multi-industry-remittances` at 5b6e7da) still uses a uniform rescale
  (rung 4).
- **Evidence:** OG-PHL commit bdb16c8 (2026-11-16, `ogphl/factor_shares.py`,
  `tests/test_factor_shares.py`, `ogphl/data/ilo_status_by_industry_PHL_2018.csv`) on the local
  branch `calib/phl-review-fixes`, not pushed when written; OG-PHL `calib/phl-review-fixes` at 49a3966 (5 tests pass).
- **When:** 2026-11.

### Capital shares (gamma): the uniform rescale against the per-activity build, by industry

- **Lesson:** (inputs.md, Capital shares by industry, Warnings) a uniform rescale keeps the table's
  booking pattern; compare it with a rung 2 build industry by industry.
- **What happened:** the overlay rescales every raw share by one factor to 0.51494 (private mean
  0.465 with `gamma_g` 0.05). The per-activity build run on the 8-industry mapping (`gamma_g` 0.10,
  cap 0.3–0.9 as a range) gives, rescale against build: agriculture 0.40 / 0.18, mining 0.68 /
  0.17, trade and transport 0.47 / 0.17, services 0.41 / 0.32, manufacturing 0.54 / 0.45,
  construction 0.51 / 0.47, electricity 0.68 / 0.66, water 0.59 / 0.57. The largest gaps are where
  owner income and resource rent are booked as capital (mining, trade, agriculture), not in
  manufacturing and services as the skill had said. The newer single model's level is 0.319
  (0.299 with an uncommitted `gamma_g` of 0.12), so the overlay's level is stale too.
- **Evidence:** the multi-industry review in `~/Projects/og-analysis/phl-multi-review/` (`REVIEW.md`, finding 4; `an11.py`), on OG-PHL `calib/multi-industry-remittances` at 5b6e7da and OG-PHL `calib/phl-review-fixes` at 49a3966.
- **When:** 2026-11-26.

### Budget shares: the builder reads commodity rows only

- **Lesson:** (inputs.md, Budget shares) check whether the builder includes home consumption.
- **What happened:** `get_alpha_c` reads commodity rows only, so home consumption (131 billion
  pesos, up to 30% of root-crop output) is left out of `alpha_c` and of output. Here it hardly
  matters for `alpha_c` (Food 0.357 to 0.363); it matters for the trace (data.md entry above). An
  earlier skill text tagged PHL as including it; it did not.
- **Evidence:** the multi-industry review in `~/Projects/og-analysis/phl-multi-review/` (`REVIEW.md`, finding 6; `an7.py`), on OG-PHL `calib/multi-industry-remittances` at 5b6e7da (`ogphl/input_output.py`).
- **When:** 2026-11-26.

### Capital shares (gamma): the SAM books self-employment differently by industry (also ETH)

- **Lesson:** (inputs.md, Capital shares by industry, Warnings) read the factor rows one industry
  at a time; valuing the self-employed at the employee wage is a test of the boundary, not the
  method, where employees are unrepresentative.
- **What happened:** PHL's 2018 IFPRI SAM imputes family labour in crops but leaves owner income
  in the capital account elsewhere (the `factor_shares.py` docstring above). An earlier skill text
  said the employee-wage valuation gave PHL a labour share of 48–52% against an official 45%; that
  figure could not be traced to a file or commit, and the skill no longer quotes it.
- **Evidence:** bdb16c8 (as above). Not confirmed: the 48–52% figure.
- **When:** 2026-11.

### Taxes: flat rates, low household product taxes, and an implausible activity-tax row

- **Lesson:** (inputs.md, Taxes by good and by industry, Warnings) check an activity-tax row before
  using it; the base's `tau_c` collects taxes the table books elsewhere.
- **What happened:** with the overlay loaded, `tau_c` is 0.11287 for all 5 goods and `cit_rate`
  0.25 with the base's two CIT factors for all 8 industries. Product taxes on household purchases
  in the SAM average about 2% (Food 2.9%, Services 1.3%). The activity-tax row (`atax`, 603
  billion) is implausible: maize 115 against value added of 55, cattle 122 against 82, poultry 106
  against 60. The build leaves it out.
- **Evidence:** the multi-industry review in `~/Projects/og-analysis/phl-multi-review/` (`REVIEW.md`, finding 5; `an4.py`, `an7.py`), on OG-PHL `calib/multi-industry-remittances` at 5b6e7da.
- **When:** 2026-11-26.

## og-multi-industry-calibration/references/electricity.md

### Why the electricity cells matter: the cost push carries the coupled effect, and the table's vintage nearly doubled it

- **Lesson:** (electricity.md, Why the electricity cells matter) the electricity inputs by industry
  largely decide coupled results; treat them as a calibrated input with a range.
- **What happened:** experiment E coupled OG-PHL (ec2ee98, ogcore 0.20.1) to the Philippines CLEWs
  model through ogclews-link c24eb7a, with each table variant rebuilding the overlay. GDP, %
  difference from baseline, 2026–2035: a +20% electricity price as a cost push −0.52 (2018 SAM)
  and −0.94 (2023 SAM); the same price through electricity's own productivity (the household
  side) +0.03 and +0.05, so the cost push is about 95% of the two together; the full coupled run
  −0.27 and −0.49. Keeping the 2018 model and swapping only the SAM file the link reads its
  cost-push weights from gave −0.94 and −0.48, reproducing the 2023 result. For the example's CIT
  cut (experiment D) the table hardly mattered (reform effects within 0.05 points).
- **Evidence:** mini-SAM `docs/FINDINGS.md` at 6621c7a (repository marcelolafleur/mini-SAM; unpublished when written), entries of 2026-11-04 (experiment E) and 2026-11-03 (experiment D);
  run records `~/Projects/og-runs/minisam-expE/PROVENANCE.md` and `minisam-expD2/PROVENANCE.md`
  (local).
- **When:** 2026-11.

### Checking the electricity inputs: the business survey as referee, and tariffs as the wrong price

- **Lesson:** (electricity.md, Checking the electricity inputs by industry, rung 1 and Warnings) a
  national business survey that records the electricity bill next to output settles which table
  is right; firms do not pay the published tariff.
- **What happened:** PSA's ASPBI 2022 (Table 5.2): manufacturers paid PHP 128.1 billion for
  electricity against PHP 6,966 billion of sales, 1.84% (1.74% of total revenue). Carried to 2018
  and 2023 it gives 1.80% and 2.13%, against 1.18% in the 2018 IFPRI SAM (about 35% low), 2.10% in
  the 2023 SAM and 1.84% in the OECD table. Over UNSD's 22,948 GWh the bill is PHP 5.6/kWh,
  about two thirds of Meralco's industrial tariff (PHP 8.31 in 2022).
- **Evidence:** mini-SAM `docs/FINDINGS.md` at 6621c7a (repository marcelolafleur/mini-SAM; unpublished when written), entries of 2026-11-05; extraction in mini-SAM
  `data/external/annual/psa_aspbi/MANIFEST.yaml`. The 2026-11-26 review recomputed 1.18% from the
  packaged 2018 SAM and 2.08% from the 2023 SAM; it did not re-derive the ASPBI figure
  (`~/Projects/og-analysis/phl-multi-review/`, `REVIEW.md` finding 2, `an9.py`).
- **When:** 2026-11.

### Households' electricity: implied prices in the two SAMs

- **Lesson:** (electricity.md, Households' electricity) households mostly pay the residential
  tariff, so a table's implied household price per kWh is a usable check.
- **What happened:** against the UN energy balance the 2018 and 2023 IFPRI SAMs imply PHP 5.8 and
  17.1 per kWh for households, against Meralco's residential rate of 11.86 (2023): about half and
  about 1.4 times it. Neither is usable for households as it stands.
- **Evidence:** mini-SAM `docs/FINDINGS.md` at 6621c7a (repository marcelolafleur/mini-SAM; unpublished when written), entry "which Philippine SAM is right about electricity?" (2026-11-05).
- **When:** 2026-11.

### Electricity as its own industry: the coupling reads the installed branch's mapping and SAM

- **Lesson:** (electricity.md, Electricity as its own industry and its own good) the coupling
  recomputes the cost-push weights from the installed package; check which branch it installs.
- **What happened:** ogclews-link computes the electricity inputs by industry at run time from
  the SAM the installed OG-PHL ships (`aggregation.input_intensity` through `from_package`, which
  reads `read_SAM` and `PROD_DICT`). On `main` and `calib/phl-review-fixes` `PROD_DICT` merges
  electricity and water into Utilities, so if one of those reaches MUIOGO the coupling's
  electricity industry becomes a utilities bundle. Households' electricity sits in "Energy and
  water", and there is no fuels good.
- **Evidence:** the multi-industry review in `~/Projects/og-analysis/phl-multi-review/` (`REVIEW.md`, finding 7), on OG-PHL `calib/multi-industry-remittances` at 5b6e7da and OG-PHL `calib/phl-review-fixes` at 49a3966; `~/Projects/ogclews-link/ogclews_link/aggregation.py`.
- **When:** 2026-11-26.

### What else coupling depends on: CLEWs household demand matches the energy balance

- **Lesson:** (electricity.md, What else coupling depends on) CLEWs electricity demand by sector
  is calibrated to the energy statistics; physical quantities on the OG side should come from the
  same balance.
- **What happened:** the Philippines CLEWs model's 2023 household electricity demand is within 2%
  of the UN energy balance.
- **Evidence:** mini-SAM `docs/methods/og-clews.md` at 6621c7a ("Energy statistics").
- **When:** 2026-11.

## og-multi-industry-calibration/references/alignment.md

### How OG-Core treats industries: the composite-price units constant

- **Lesson:** OG-Core's unnormalised composite price carries `k = prod_i alpha_c_i^(−alpha_c_i)`,
  which is 1 with one good and above 1 with several.
- **What happened:** PHL's five budget shares give k = 2.97 (2.9702). The same basket carries a
  price about 3× higher and a measured quantity about 3× smaller than in the single-good model.
- **Evidence:** [PR #63 comment](https://github.com/EAPD-DRB/OG-PHL/pull/63#issuecomment-4877252964);
  [firms.md at ec2ee98](https://github.com/marcelolafleur/OG-PHL/blob/ec2ee98dd11e877c3daea53231fbc9279e1256f7/docs/book/content/calibration/firms.md)
  ("Converting the utility weights").
- **When:** 2026-07.

### The chi units conversion: before and after

- **Lesson:** scale `chi_n` and `chi_b` by `k^(σ−1)` in the overlay; it is derived, not fitted.
- **What happened:** with k = 2.97, σ = 1.5 and a scale of 1.723, the M=8 steady state moved toward
  the single-industry one:

  | | single | M=8 before | M=8 after |
  |---|---|---|---|
  | r | 0.0708 | 0.0885 | 0.0808 |
  | K_f/K | 0.257 | 0.528 | 0.336 |
  | B/Y | 3.67 | 2.38 | 3.29 |
  | K/Y | 4.29 | 4.02 | 4.24 |
  | p_tilde·C/Y | 0.510 | 0.471 | 0.496 |

  It closed 44–80% of each gap. A Z-level rescale was tested first and moved r the wrong way.
- **Evidence:** [PR #63 comment](https://github.com/EAPD-DRB/OG-PHL/pull/63#issuecomment-4877252964);
  [commit 497c56b](https://github.com/marcelolafleur/OG-PHL/commit/497c56b510dabb1eb05209659b4afc1103d4f7cc);
  [commit 4988f99](https://github.com/marcelolafleur/OG-PHL/commit/4988f99ea9ac41d08a98461e3b72b26cedc8ac89) (docs).
- **When:** 2026-07 (ogcore 0.16.3).

### Reaching the steady state: wide relative prices defeat a cold solve

- **Lesson:** a cold solve fails when relative prices spread widely; solve by continuation from a
  flat anchor.
- **What happened:** PHL's solved prices span about 0.4 to 3.3 (the highest about 8 times the
  lowest). OG-Core seeds every price at 1 and its guess search moves only `r` and `TR`, so a direct
  solve diverged. `solve_ss_by_continuation` walks from a homogeneous anchor.
- **Evidence:** [firms.md at ec2ee98](https://github.com/marcelolafleur/OG-PHL/blob/ec2ee98dd11e877c3daea53231fbc9279e1256f7/docs/book/content/calibration/firms.md)
  ("Solving the Multi-Industry Steady State"); [PR #63](https://github.com/EAPD-DRB/OG-PHL/pull/63)
  ("Solving it").
- **When:** 2026-06 to 2026-07.

### Checking the solved model: run the same reform in both examples

- **Lesson:** run the same reform through the single and multi examples; different reforms make
  the comparison impossible.
- **What happened:** on the multi-industry branch, `examples/run_og_phl.py` runs a CIT cut to 0.20
  plus `debt_ratio_ss` 0.65. `examples/run_og_phl_multi_industry_calibrated.py` sets
  `REFORM_PARAMS = {"cit_rate": [[0.20]]}` only. So the two percent-change tables cannot be
  compared as they stand. The gap was noted as open in the local practitioner guide on 2026-07-03.
- **Evidence:** [examples/run_og_phl.py at ec2ee98, lines 79–80](https://github.com/marcelolafleur/OG-PHL/blob/ec2ee98dd11e877c3daea53231fbc9279e1256f7/examples/run_og_phl.py#L79);
  [examples/run_og_phl_multi_industry_calibrated.py at ec2ee98, line 318](https://github.com/marcelolafleur/OG-PHL/blob/ec2ee98dd11e877c3daea53231fbc9279e1256f7/examples/run_og_phl_multi_industry_calibrated.py#L318);
  local guide `OG-PHL/docs/single_multi_calibration_guide.md` (untracked).
- **When:** checked 2026-10-19 at ec2ee98; first noted 2026-07.

### Packaging: the overlay carried solver settings that differed from the base

- **Lesson:** (alignment.md, Packaging: the overlay) solver settings live in the base; the overlay
  repeats none of them.
- **What happened:** the multisector overlay set `nu` 0.2 and `TPI_outer_method` "anderson" while
  the base JSON kept `nu` 0.4 and no outer method, so the multi-industry model solved with
  settings the single model did not have. Its overlay also carries `gamma_g` and `epsilon` as eight
  equal values ([0.05] × 8, [1.0] × 8), written by the builder from `PUBLIC_CAPITAL_SHARE`.
- **Evidence:** [e9b9442](https://github.com/marcelolafleur/OG-PHL/commit/e9b94425331d2cece08ade5610574dd140fa840e) (overlay and base JSON at
  that commit; same at ec2ee98).
- **When:** 2026-07.

### The chi conversion: 31 of 80 ages at the chi_n cap

- **Lesson:** (alignment.md, The preference conversion) ages at the `chi_n` cap cannot be scaled;
  clip them, count them and report the count.
- **What happened:** the single model's `chi_n` had 31 of 80 ages at OG-Core's cap of 10,000; with
  the scale of 1.723, 32 would exceed it. The builder clips at `MAX_CHI_N`.
- **Evidence:** `ogphl/create_multisector_calibration.py` and `ogphl/ogphl_default_parameters.json`
  at [5b6e7da](https://github.com/marcelolafleur/OG-PHL/commit/5b6e7daacaedd2cb89c3057b688f6eb314d3158d) (branch `calib/multi-industry-remittances`).
- **When:** 2026-11 (counted for this entry); re-derived by the 2026-11-26 review (`~/Projects/og-analysis/phl-multi-review/`,
  `an10.py`): 32 of 80 ages clipped, about 40% of ages keeping their single-model weight.

### The productivity level: the convention already matched factor

- **Lesson:** (alignment.md, The productivity level and `factor`) leave the level at the
  convention when the two `factor`s agree; the level is a weak, sometimes wrong-signed lever.
- **What happened:** with the chi conversion, the solved `factor` matched the single model's to
  0.02%. A common `Z` rescale was tested and rejected because it moved `r` the wrong way. The
  skill's earlier figure (an 11.7% rise moving `r` up 17bp) could not be traced to a file.
- **Evidence:** OG-PHL `CHANGELOG.md` on `feature/multi-industry-calibration` (ec2ee98) and
  `calib/multi-industry-remittances`. Not confirmed: the 11.7% and 17bp.
- **When:** 2026-07 (ogcore 0.16.3, capital share 0.588). Not a property of the current overlay:
  the base has been recalibrated twice since and the current overlay has no solve on record (entry
  below).

### Solving: a typed anchor went stale; the anchor starts from the shipped seed

- **Lesson:** (alignment.md, Solving) derive the continuation anchor from the calibration's own
  constants, and warm-start it from a solved state.
- **What happened:** the example's anchor was typed as `ANCHOR_GAMMA = 0.53785`, which went stale
  when the single model's capital share was recalibrated; the commit derives it as
  `TOTAL_CAPITAL_SHARE − PUBLIC_CAPITAL_SHARE` and starts the anchor from the single model's
  shipped solved state, because OG-Core's flat starting guesses no longer solved it. The example's
  continuation walks only `gamma` and `Z` (its docstring: everything economy-wide comes from the
  base). The skill's statement that blending population arrays breaks OG-Core's
  resource-constraint check, and that blending `chi_n` in logs overshoots the cap, could not be
  traced to a file or commit for this entry.
- **Evidence:** [5b6e7da](https://github.com/marcelolafleur/OG-PHL/commit/5b6e7daacaedd2cb89c3057b688f6eb314d3158d) (`examples/run_og_phl_multi_industry_calibrated.py`).
  Not confirmed: the population-blending and log-`chi_n` failures.
- **When:** 2026-11.

### Solver settings: Anderson with nu 0.2 on a stiff transition

- **Lesson:** (alignment.md, Solving, Solver settings) Anderson acceleration with a small `nu`
  is where stiff multi-industry transitions converge.
- **What happened:** with Anderson, the baseline transition converged in 25 outer iterations at
  `nu` 0.2; at the default 0.4 the accelerator spent the run in trust-region resets (70
  iterations) and the reform transition stalled before the iteration cap. Verified on ogcore
  0.17.0: r 0.0808, K_f/K 0.336, K/Y 4.24.
- **Evidence:** [e9b9442](https://github.com/marcelolafleur/OG-PHL/commit/e9b94425331d2cece08ade5610574dd140fa840e) (commit message).
- **When:** 2026-07.

### Solving: a converged steady state tripped the resource-constraint check

- **Lesson:** (alignment.md, Solving, Warnings) a steady state can converge and still trip
  OG-Core's post-solve resource-constraint check; show the residual is intrinsic before loosening,
  and report it.
- **What happened:** in experiment D the variant built on the 2023 SAM stopped at its first
  continuation step with a resource-constraint error of 1.1e-8 against `RC_SS` 1e-9; the run used
  1e-7 for that variant only, as a check, and recorded the diagnosis.
- **Evidence:** mini-SAM `docs/FINDINGS.md` at 6621c7a (repository marcelolafleur/mini-SAM; unpublished when written), entry of 2026-11-03 ("does the io_matrix error matter in OG?");
  `~/Projects/og-runs/minisam-expD2/PROVENANCE.md` (local).
- **When:** 2026-11.

### Packaging: docs quoting an older build, and two branches holding parts of the calibration

- **Lesson:** (alignment.md, Relating to a single-industry model, Warnings and Check) check every
  number the docs quote against the JSON; know which branch each consumer installs.
- **What happened:** `firms.md` quotes a 0.515 capital share in its single-industry section and
  0.588 (labour 0.412, `initial_Kg_ratio` 0.2, `zeta_K` 0.4) in its multi-industry section; its
  `gamma` and `Z` table (agriculture 0.464 and 0.559, mining 0.785) is from an older build, while
  the JSON has 0.400, 0.481 and 0.682. The example docstring repeats stale values. The docs say a
  base recalibration flows into the multi-industry model automatically; it does not for `gamma`,
  `gamma_g`, `chi_n`, `chi_b`. `calib/phl-review-fixes` has no multi-industry builder, a 7-industry
  mapping and a different meaning for `TOTAL_CAPITAL_SHARE` (0.41875, reproducible capital,
  against 0.51494). `Calibration` with M > 1 builds a partial calibration (no `Z`, no chi
  conversion). The overlay also repeats `nu` and `TPI_outer_method`.
- **Evidence:** the multi-industry review in `~/Projects/og-analysis/phl-multi-review/` (`REVIEW.md`, findings 8 and 11), on OG-PHL `calib/multi-industry-remittances` at 5b6e7da and OG-PHL `calib/phl-review-fixes` at 49a3966.
- **When:** 2026-11-26.

### Validation: never solved on record, and a verdict per use

- **Lesson:** (alignment.md, Validation, and "Fit for this use") a review gives a verdict per
  intended use; the shipped calibration needs a solve on record.
- **What happened:** no run of 5b6e7da exists in `~/Projects/og-runs`; the only multi-industry run
  (`minisam-expD`, ad9af7b) used the older capital share and a hand-modified environment, so its
  numbers are indications. The tests (24) check plumbing, not industry sizes, the equivalence
  test, `Z` invariance, the code partition or the continuation solve. Verdict: not yet usable for
  industry-level tax results (aggregates about as good as the single model's); coupling runs but
  magnitudes are not reliable.
- **Evidence:** the multi-industry review in `~/Projects/og-analysis/phl-multi-review/` (`REVIEW.md`, Verdict and finding 9), on OG-PHL `calib/multi-industry-remittances` at 5b6e7da.
- **When:** 2026-11-26.

### Validation: the coupled baseline reproduces the calibration's

- **Lesson:** (alignment.md, Validation) when another tool builds the baseline, its steady state
  should match the calibration's own run to solver precision.
- **What happened:** the adopted Philippines coupled baseline has steady-state `Y` 7.0437813. The
  reference value the skill quoted (7.043783) could not be traced to a file for this entry.
- **Evidence:** ogclews-link-coupled `results/gold-battery.json` at efd4081 (repository
  marcelolafleur/ogclews-link, "Adopt the 2026-10-23 coupled run as the Philippines GOLD"). Not
  confirmed: the reference value.
- **When:** 2026-10.

### zeta_K: the multi-industry model needs its own value

- **Lesson:** re-tune `zeta_K` in the overlay against the measured foreign-owned share. The
  single-industry value does not carry over.
- **What happened:** PR #113 sets `zeta_K` 0.240 in the multi-industry overlay, against 0.117 in the
  single-industry calibration of PR #112, to reach the measured 21.3% of private capital. The PR
  says that with several industries OG-Core values capital demand at the world interest rate using
  the last industry's wage, so the single model's value gives 13%.
- **Evidence:** https://github.com/EAPD-DRB/OG-PHL/pull/113 (open); https://github.com/EAPD-DRB/OG-PHL/pull/112 (open).
- **When:** 2026-12.

## og-solver-diagnosis/references/failure-taxonomy.md

### B. Binding constraint from a calibration placeholder: zeta_K 0.9

- **Lesson:** a `zeta_K = 0.9` placeholder drives `K_d` negative and trips the floor in
  `get_K_splits`; recalibrate it to the IIP.
- **What happened:** OG-PHL shipped `zeta_K = 0.9`. It implied about 96% foreign-owned capital
  against about 20% in the BSP IIP, and left domestic capital at about 4% of the stock, so the
  transition failed the resource constraint. PR #68 set it to 0.4 (normalised Chinn-Ito), and
  upstream main ships 0.4. The calibration branch later moved it to 0.47 (see the macro entry
  above). The "older logs showing the guard firing three times" were not found.
- **Evidence:** [commit 443fce5](https://github.com/EAPD-DRB/OG-PHL/commit/443fce5a73c8b3af915dd4108f72834e8e34df1b)
  in [PR #68](https://github.com/EAPD-DRB/OG-PHL/pull/68) (merged 2026-07-03);
  [JSON at upstream main, line 785](https://github.com/EAPD-DRB/OG-PHL/blob/774267ac516761c519fd8a4fc86d130250e6a84a/ogphl/ogphl_default_parameters.json#L785).
  Logs: not found (searched: `~/Projects` for "K_d has negative" in log and text files, OG-PHL
  checkouts).
- **When:** 2026-07 (ogcore 0.16.3).

### N. Slow transition from a straggler worker

- **Lesson:** a transition whose iterations are slow while one worker does the work points to state
  kept on that worker (the cached Jacobian sparsity pattern, or parameter copies deleted by dask's
  memory manager), not to the calibration or the hardware.
- **What happened:** after the 2026-11 recalibration the baseline took 20.2 minutes (60
  iterations, about 20 s each) on a 4-performance-core laptop with 7 workers, against 12.1 for the
  previous calibration. Run alone, each income group's household solve took 3–4 s. In parallel,
  the worker whose first problem belonged to the top income group detected a sparsity pattern
  missing more than half its links (the threshold was relative to the largest entry of the whole
  Jacobian), and the two lowest groups, which get no pension, left the pension links out of the
  pattern the other groups reused. That worker needed hundreds of Levenberg-Marquardt fallbacks per
  iteration. Turning the pension off made the run slower (37.7 minutes, a 55 s straggler task), so
  a "switch it off" test pointed the wrong way. Separately, dask's memory manager deleted the
  workers' copies of the 34 MB parameters between iterations, so tasks started 2–10 s apart. With
  the pattern fixed, the duplicate tax work removed and the copies kept, the baseline took 11.3
  minutes and the previous calibration 8.6, with results unchanged to about 1e-10. The run-id that
  should reset the pattern cache between runs (PSLmodels/OG-Core#1249) had also stopped working in
  0.24.2.
- **Evidence:** [PSLmodels/OG-Core#1276](https://github.com/PSLmodels/OG-Core/pull/1276) (pattern
  fixes); [PSLmodels/OG-Core#1277](https://github.com/PSLmodels/OG-Core/pull/1277) (net taxes once,
  Defined Benefits cache). The memory-manager change was tested but not proposed. Runs were the
  shipped example from installer copies with the OG-Core commits pinned; the probe logs are
  unpublished.
- **When:** 2026-11-10, ogcore 0.24.4.

### A one-off hang in a parallel transition: rerun before diagnosing

- **Lesson:** an isolated hang with workers busy is infrastructure until a rerun repeats it
  (og-solver-diagnosis SKILL.md, Phase 1, "Infrastructure noise": re-run before diagnosing).
- **What happened:** the first official run with `foreign_capital_paid_world_rate` on showed no
  log progress for 30 minutes in the transition; two household tasks were still processing
  (Dask dashboard `/json/counts.json`). The log's last lines reached the file only when the run
  was stopped, so the stall looked earlier than it was. A serial diagnostic of the same transition
  converged at the usual pace (about 5 s a group per iteration), and an unchanged rerun finished the
  baseline in 7.5 minutes.
- **Evidence:** run logs in `~/Projects/og-installs/phl-fcworld-c3d6dd4/` and
  `phl-fcworld-c3d6dd4-run2/` (local).
- **When:** 2026-12-11 to 2026-12-14, ogcore 0.25.5 (`int/phl-pin-v2` code).

## og-solver-diagnosis/references/solve-procedures.md

### Initial-guess fragility: nearness is not solvability

- **Lesson:** choose packaged guesses by solve-path robustness, not by closeness to the solution.
- **What happened:** after the revenue recalibration, guesses retuned to the exact solved values
  (r 0.0642, factor 181,540) sent the solver through a `K_d < 0` region and failed the steady state.
  The older guesses (r 0.064, TR 0.1324, factor 172,241) solved cleanly and were kept; they are
  what the branch ships.
- **Evidence:** the shipped guesses are in
  [the JSON at 52b77ca](https://github.com/marcelolafleur/OG-PHL/blob/52b77ca7657f2a98cae7c994023e7e090772bf32/ogphl/ogphl_default_parameters.json)
  and set in [commit a2a7376](https://github.com/marcelolafleur/OG-PHL/commit/a2a737605dfe379beec950898bd816dffa7d51d2).
  The failed near-exact guesses: not found in any repo or PR (searched: OG-PHL `calib/remittances`
  for 181540, CHANGELOG, PR #85); session notes only.
- **When:** 2026-07.

### Running against an unreleased ogcore: uv run --with-editable

- **Lesson:** `uv run --with-editable <ogcore-checkout>` can resolve ogcore from the uv cache, and
  a `python -c` probe from the checkout root hides it; use a worktree with its own venv.
- **What happened:** while running OG-PHL against the #1189 branch, `uv run --with-editable`
  resolved ogcore from the uv cache instead of the checkout. A `python -c` import probe from the
  repo root looked right because of cwd shadowing. A `sys.path` pin with an assert in the entry
  script caught the contamination.
- **Evidence:** not found in any repo or PR (searched: OG-PHL and OG-Core PR #1189 bodies and
  comments, OG-PHL CHANGELOG); session notes only.
- **When:** 2026-07.

### Stale packaged guesses after a recalibration: a 30-minute sweep or no solve at all

- **Lesson:** retune `initial_guess_r_SS`, `initial_guess_TR_SS` and `initial_guess_factor_SS`
  in the same PR as any change that moves the steady state.
- **What happened:** PR #68 moved the domestic return from about 4.8% to 7.1% and cut transfers at
  the start by a third, but the packaged guesses still pointed at the old steady state. The root
  finder either crawled through ogcore's sweep of initial guesses for half an hour or tried all 25
  combinations without converging, which was what kept killing the example. After retuning (r
  0.048 to 0.0708, TR 0.35 to 0.1289, factor 153064 to 179355) the baseline steady state solved in
  about 25 seconds from a cold start. PRs #41 and #46 had retuned the guesses for the same reason.
- **Evidence:** https://github.com/EAPD-DRB/OG-PHL/pull/68; https://github.com/EAPD-DRB/OG-PHL/commit/147c9ca598dc8434b9dccb6048399597c4c832be; https://github.com/EAPD-DRB/OG-PHL/pull/41; https://github.com/EAPD-DRB/OG-PHL/pull/46
- **When:** 2026-01 to 2026-07.
