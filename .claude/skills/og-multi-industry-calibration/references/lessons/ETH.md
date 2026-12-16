<!-- Copied from EAPD-DRB/Model-tools docs/og-lessons/ETH.md (b9c3ead) with additions made in OG-Core on 2026-12-15.
     Edit here, then copy the lessons folder to og-multi-industry-calibration
     (see .claude/skills/README.md). -->

# Ethiopia (ETH): lessons behind the OG skills

What happened behind lessons in the OG skills (og-country-calibration,
og-multi-industry-calibration, og-solver-diagnosis, og-run). The skills teach the method; these
are one country's numbers, kept here so the skills stay general. They record what was true when
written; check the country repo before relying on any of them. Do not copy them into another
country's calibration.

Contents (by the skill file each entry backs; search a file for its `###` headings)
- og-country-calibration/SKILL.md
- og-country-calibration/references/macro-open-economy.md
- og-country-calibration/references/taxes-informality.md
- og-country-calibration/references/households-demographics.md
- og-country-calibration/references/validation-dashboard.md
- og-multi-industry-calibration/SKILL.md
- og-multi-industry-calibration/references/data.md
- og-multi-industry-calibration/references/structure.md
- og-multi-industry-calibration/references/inputs.md
- og-multi-industry-calibration/references/electricity.md
- og-multi-industry-calibration/references/alignment.md
- og-solver-diagnosis/references/solve-procedures.md
- og-solver-diagnosis/references/failure-taxonomy.md
- og-run/SKILL.md
- og-scenario-report/SKILL.md
- shared/og-run-rules.md
- og-country-calibration/references/bootstrap.md
- og-country-calibration/references/provenance.md
- og-country-calibration/references/solving-tuning.md

## og-country-calibration/SKILL.md

### The mental model: judge the joint steady state, fiscal rows first

- **Lesson:** most parameters are weakly identified alone, so the test is whether the joint steady
  state resembles the economy, and the dashboard should lead with fiscal data.
- **What happened:** OG-ETH's macro chapter says the parameters are "only weakly identified from
  the data on their own" and compares the solved steady state and program-year paths with
  Ethiopian data. The table leads with fiscal rows: `D/Y` 0.505 against 50.5% (FY2024/25), external
  debt, `r_gov`, `T/Y` 0.093 against 7.8%, PIT/Y 1.36% against 1.4%, then `G/Y`, `TR/Y`, pensions
  and `I_g/Y`, all sourced to IMF Country Report 26/174. Production and price rows (`K/Y`, `C/Y`,
  `r`) come after.
- **Evidence:** table added in
  https://github.com/EAPD-DRB/OG-ETH/commit/15f424f3fd2eca22e144c1b36c5f8b82e5c0defc, merged in
  https://github.com/EAPD-DRB/OG-ETH/pull/70; current text at
  https://github.com/EAPD-DRB/OG-ETH/blob/49ec411ab7e6fe36938d402b5280aa2e84084516/docs/book/content/calibration/macro.md
- **When:** 2026-07 (written), 2026-09 (merged, OG-ETH 0.3.0); checked at upstream/main 49ec411.

### Gaps ranked by importance before tuning (2026-12-04)

- **Lesson:** (SKILL.md, How the work has gone well) rank the gaps by what they drive before
  tuning; small deviations are tidied once, at the end.
- **What happened:** during the multi-industry recalibration the working notes set this as a rule of
  work, with the gaps that drove others (investment and saving, the foreign-capital path) ahead of
  the small deviations then open (a tax ratio 0.07 points off, prices within 1%).
- **Evidence:** og-analysis/eth-full-stack/LESSONS.md (A3).
- **When:** 2026-12-04.

### The country's own record read before a diagnosis (2026-12-04)

- **Lesson:** (SKILL.md, opening) read the country's own record (open pull requests, review notes,
  decision logs, earlier sessions' notes) before a new diagnosis; say what was decided and where
  the work stands.
- **What happened:** during the multi-industry recalibration most of what looked new (the saving
  gap, foreign-capital outflows, OG-Core #801, capital controls, the investment mix by year) had
  already been found by earlier sessions, with decisions attached in og-analysis.
- **Evidence:** og-analysis/eth-full-stack/LESSONS.md (A2).
- **When:** 2026-12-04.

## og-country-calibration/references/macro-open-economy.md

### Initial household wealth: the balance-sheet ratio and the capital-side number

- **Lesson:** prefer the capital-side measure of initial wealth, cross-check it against household
  balance sheets, and write down which you used.
- **What happened:** the earlier entry said OG-Core's own documentation tabulates balance-sheet
  ratios, with ETH at 1.70 (PHL 2.50, ZAF 2.56). That table was not found. What OG-ETH ships is the
  capital-side number: PWT `K/Y` about 2.2, less the inward FDI stock of about 0.24 of GDP
  (UNCTAD), plus domestically held public debt of 18.7% of GDP, giving 2.15 against a steady-state
  wealth ratio near 3.1. It lives in `ogeth.macro_params.INITIAL_WEALTH_RATIO` and needs
  PSLmodels/OG-Core#1189 (`initial_wealth_ratio`, still open).
- **Evidence:** 2.15 anchor in
  https://github.com/EAPD-DRB/OG-ETH/commit/55c2d1331a7e1cebf4e3a30d686328468c68ac58 (merged in
  https://github.com/EAPD-DRB/OG-ETH/pull/70); macro chapter at
  https://github.com/EAPD-DRB/OG-ETH/blob/49ec411ab7e6fe36938d402b5280aa2e84084516/docs/book/content/calibration/macro.md;
  https://github.com/PSLmodels/OG-Core/pull/1189. For the 1.70 figure: not found (searched: OG-Core
  docs on upstream/master 81f4549 and all local branches, the PR #1189 diff, GitHub code search on
  PSLmodels/OG-Core, OG-ETH docs).
- **When:** 2026-09 (OG-ETH anchor).

### Capital share (gamma): triangulate the labour share for an informal economy

- **Lesson:** in an agrarian or informal economy, adjust the labour share up using non-circular
  evidence and state `gamma` as a range with a centre.
- **What happened:** ILOSTAT's labour share for Ethiopia is 0.385 (2025), which implies a total
  capital share of 0.615. OG-ETH rejects it on three lines: `gamma = (r+δ)(K/Y)` with PWT `K/Y`
  about 2.2 would need an 18% real return; Gollin (2002) puts fuller adjustments at 0.65 to 0.80;
  and all land is state-owned, so imputed land rent inflates measured capital income. It adopts a
  labour share of 0.60, so `gamma` 0.30 after `gamma_g` 0.10, with a range of 0.25 to 0.35.
- **Evidence:** firms chapter, section "Calibrating the capital share", at
  https://github.com/EAPD-DRB/OG-ETH/blob/49ec411ab7e6fe36938d402b5280aa2e84084516/docs/book/content/calibration/firms.md;
  added in https://github.com/EAPD-DRB/OG-ETH/commit/15f424f3fd2eca22e144c1b36c5f8b82e5c0defc
  (https://github.com/EAPD-DRB/OG-ETH/pull/70).
- **When:** 2026-07 (written), 2026-09 (merged).
- **Superseded:** the rebased recalibration (OG-ETH `pr111-final`, 1170c12, 2026-11) sets
  `gamma_g` 0.08 (Bom and Ligthart's low end) and `gamma` 0.176 from the firms' first-order
  condition at the measured capital stock and a 5% return (`ogeth/macro_params.py`, `GAMMA`).

### Capital share (gamma): the live path clobbers the triangulated value

- **Lesson:** the `update_from_api=True` path recomputes the naive `1 − ILOSTAT` and silently
  overwrites a hand-triangulated `gamma`; take curated parameters off the live path entirely.
- **What happened:** `get_macro_params` still sets `gamma = 1 − labour share − GAMMA_G_LIC` from
  ILOSTAT when online, so it overwrites the shipped 0.30 with 0.515 (the firms chapter names 0.515
  as the ILOSTAT-implied value). PR #63 restricted the live pull but kept `gamma` on it, and
  refreshed the shipped value from it (0.51791 → 0.5169). Days later the triangulation set 0.30,
  and the live pull stayed. The macro chapter still lists `gamma` as a live parameter.
  The shipped `run_og_eth.py` passes `update_from_api=False`, but `run_og_eth_multi_industry.py`
  and `eth_imm_change.py` pass `True`. OG-IDN took `gamma` off the live path in its PR #55.
- **Evidence:** `ogeth/macro_params.py` at
  https://github.com/EAPD-DRB/OG-ETH/blob/49ec411ab7e6fe36938d402b5280aa2e84084516/ogeth/macro_params.py;
  https://github.com/EAPD-DRB/OG-ETH/pull/63; https://github.com/EAPD-DRB/OG-IDN/pull/55.
- **When:** 2026-07 (PR #63 merged 2026-07-03); still true at upstream/main 49ec411 (2026-10-19).
- **Superseded:** on OG-ETH `pr111-final` (1170c12, 2026-11-26) `update_from_api=True` rebuilds
  only the demographics, `e` and what derives from them (and `alpha_c`, `io_matrix` for a
  multi-industry model), not `gamma`; no example script passes it
  (`examples/run_og_eth_multi_industry.py` included).

### Capital stock on one GDP basis after a rebasing

- **Lesson:** keep capital stocks and investment in one GDP basis; after a rebasing, measure the
  investment the old accounts missed against old-base GDP and convert the stock at the end.
- **What happened:** the first rebased build subtracted two investment shares with different
  denominators (35.3% of rebased GDP less 20.1% of old-base GDP) and left the stock over old-base
  GDP, giving total K/Y 2.51. A reviewer's audit found it; in one basis the gap is 36.1 points of
  old-base GDP and total K/Y 2.00. Initial wealth, depreciation and the foreign capital share all
  moved with it, and the whole retune was redone.
- **Evidence:** the review on https://github.com/EAPD-DRB/OG-ETH/pull/111; fix in OG-ETH commit 6119f1d.
- **When:** 2026-11.

### Patience: one discount factor to the long-run return when the state finances investment

- **Superseded (2026-11-25)** by "Patience: as much saving as the return evidence allows, judged on the first years" below. The premise did not hold for ETH today: state investment is about 3–4 percent of GDP, and the remaining gap was household saving.

- **Lesson:** where the state, state enterprises or foreign lenders finance much of investment, do
  not tune patience to first-year investment; set one discount factor to the long-run return at
  the world rate and score investment as a check. Use wealth shares by income group as a check if
  matching them forces patience above one or to its lower bound.
- **What happened:** tuning patience to first-year investment (35.3% of rebased GDP) made
  households finance all of it, including state-enterprise investment financed through state banks,
  and needed a long-run return near 2% with foreign capital leaving. The measurable state channels
  (state-enterprise retained earnings about 0.7% of GDP, financial repression beyond the
  below-market government rate about 0.2%) closed less than a point. Matching the WID wealth shares
  by group pushed the top group's patience above one and the bottom's to 0.5. One discount factor
  set to the 4% world rate gave 0.903 (after the preference change below), with first-year
  investment 27.5% against 35.3% reported as a measured miss.
- **Evidence:** https://github.com/EAPD-DRB/OG-ETH/pull/111; OG-ETH commits c257c41, 814a1d7, 93ce1f3; validation chapter of OG-ETH.
- **When:** 2026-11.

### External debt at its own interest rate

- **Lesson:** where external debt is large and mostly concessional, check whether your ogcore models
  debt contracted abroad (`alpha_D_ext`, `r_D_ext_annual`); without it that debt earns the
  household return and interest paid abroad is overstated. Held at a share of GDP with a rate below
  growth, it gives the long-run budget a net inflow from abroad; phase it out where that is wrong.
- **What happened:** with Ethiopia's external debt (15.5% of rebased GDP) held as market debt
  abroad, interest on it was 1.6% of GDP against about 0 in the data. Modelled at the DSA's average
  rate (about −1% real), it was −0.2%. OG-ETH follows the IMF DSA path to 2045 and then phases the
  stock to zero. A reform now starts from the baseline's stock.
- **Evidence:** https://github.com/PSLmodels/OG-Core/pull/1279 (Issue #1125) and its review; https://github.com/EAPD-DRB/OG-ETH/pull/111.
- **When:** 2026-11.

### Initial wealth distribution by a damped burn-in

- **Lesson:** with no wealth-by-age data, impute `initial_hhwealth_dist` from the model: feed the
  savings households choose in the first period back as the starting shape, part of the way each
  round and only at life-cycle ages, until start and first period agree; report the gap.
- **What happened:** the steady-state shape handed first-year households a windfall. A full
  feedback step stalled the transition (74 iterations) because the oldest cohorts' first-period
  savings are mostly bequests; 30% per round at ages below 80 converged. The gap that remained
  (4.6% weighted by wealth) sat at ages 21–24, which hold about 2% of wealth.
- **Evidence:** OG-ETH `ogeth/initial_wealth.py`; commits 814a1d7, 4e90baa, 2480d1e.
- **When:** 2026-11.

### Patience: as much saving as the return evidence allows, judged on the first years

- **Lesson:** patience sets household saving; today's returns do not depend on it (technology and the measured capital stock fix them). Judge it on the first transition years (private consumption and investment against the data), not the steady state, and set it as high as the long-run bounds allow: the owners' long-run return on capital (firms' return plus public-capital rent, government debt excluded) at or above the bottom of the return evidence, and foreign-owned capital non-negative in the steady state. Do not jump between the two extremes (first-year investment fully matched; the steady-state firms' return at the world rate).
- **What happened:** patience had been tuned to first-year investment (needing a long-run return near 2 percent), then from 16 November to the steady-state firms' return at the 4 percent world rate (0.887 to 0.903). The steady-state sweep looked weak (0.887 to 0.95 moved long-run consumption only 81.9 to 78.7 percent of GDP), but one transition probe at 0.94 moved first-year consumption from 77.6 to 70.0 and investment from 24.9 to 30.8 (data 64.4 and 35.3): the measured starting stock sits below what more patient households hold, so they build capital, from 1.66 to 1.84 times GDP by 2035, and the firms' return falls to the world rate by about 2035. At 0.94 the owners' long-run return on capital is 6.1 percent (evidence range 6–10); from 0.96 the steady state exports capital. Adopted 0.94 as a documented constant; about 60 percent of the consumption and investment gap closed.
- **Evidence:** https://github.com/EAPD-DRB/OG-ETH/pull/111; OG-ETH commit fdd3b2b; validation and households chapters.
- **When:** 2026-11.

### Compare return evidence with the return on capital to owners, not the portfolio return

- **Lesson:** OG-Core's `r_p` averages the return on capital with government debt at `r_gov`; where debt is repressed it reads far below the return on capital. Evidence on returns (FDI returns, Caselli-Feyrer) is about capital: compare it with `r + (1 − tau_b)·MPK_g·K_g/K` (`aggregates.get_r_p`), not `r_p`.
- **What happened:** a first patience target used `r_p` (8.1 percent in 2025, with `r_gov` at −10.4) while the capital return was 9.4; an adversarial review caught it before the push.
- **Evidence:** https://github.com/EAPD-DRB/OG-ETH/pull/111; OG-ETH `targets.ss_moments` (`r_K`).
- **When:** 2026-11.

### zeta_K raises investment only through foreign ownership

- **Lesson:** raising `zeta_K` to close an investment gap buys capital owned by foreigners, as a jump in the first year rather than a build-up, and pays them the owners' return; keep it on the measured foreign share.
- **What happened:** a probe at 0.95 (from 0.185) put first-year investment at 33.9 percent of GDP but the foreign share of private capital at 32 percent (59 by 2050, FDI data 10), net exports at −9.1 (data −4.4) and payments abroad at 3.4 percent of GDP (data 0.4).
- **Evidence:** OG-ETH exploration notes, 2026-11-25 (local).
- **When:** 2026-11.

### State enterprises' foreign loans sit in household wealth unless counted

- **Lesson:** loans that state enterprises owe abroad are neither government external debt nor FDI; if left out of both, the initial-wealth construction counts the capital they financed as household wealth. Either treat guaranteed infrastructure enterprises as part of the state (external debt at its own rate, public investment, public capital) or add the loans to the foreign capital target; with OG-Core paying foreign capital the owners' return, the second raises payments abroad, so weigh it before adopting.
- **What happened:** 6.3 percent of rebased GDP (Ministry of Finance Bulletin 56) sat in household wealth. A probe moving it to foreign capital raised investment 0.8 points and payments abroad from 1.16 to 1.77 percent of GDP (data 0.37); documented as a known inconsistency instead.
- **Evidence:** https://github.com/EAPD-DRB/OG-ETH/pull/111; macro chapter of OG-ETH.
- **When:** 2026-11.

### An investment gap: decompose it with the financing identity before choosing a lever

- **Lesson:** before attributing an investment gap to the state or to the capital share, write investment = domestic saving + net foreign financing for the data and the model, measure state investment today (budget capital spending, state-enterprise flows), and read the country's financing history; the gap's half that is missing names the lever.
- **What happened:** the 2005–2019 boom was financed by saving drawn through state banks, state enterprises' foreign borrowing, and remittances and grants (IMF CR 13/308, 20/29); today state investment is 3–4 percent of GDP and the current account about −0.7. With the dashboard corrected, the model's net foreign financing was close to the data and the whole gap was household saving; a week spent on the capital share, the state-investment story, `zeta_K` and state-enterprise loans would have been saved.
- **Evidence:** https://github.com/EAPD-DRB/OG-ETH/pull/111; OG-ETH exploration and financing-history notes, 2026-11-25 (local).
- **When:** 2026-11.

### Capital stock at current national prices; public capital in nominal terms

- **Lesson:** keep the capital stock, investment and depreciation on one price basis, current national prices, nominal over nominal; take public capital from a nominal series.
- **What happened:** the capital-output ratio was first taken from PWT at current PPPs (2.167 in 2023). The PWT stock at current national prices over GDP at current prices was 2.366, 9 percent higher; the two differ by up to a third in other years (2010: 2.52 at PPP, 1.85 at national prices). The public stock first used IMF ICSD's real ratio (0.667) where the nominal one is 0.840. An estimate of the relative price of investment (3.8) was dropped for the direct stock.
- **Evidence:** https://github.com/EAPD-DRB/OG-ETH/pull/111; OG-ETH `ogeth/macro_params.py` (PWT_CAPITAL_OUTPUT_RATIO, PUBLIC_CAPITAL_OUTPUT_RATIO), `scripts/derive_sourced_values.py`, `ogeth/data/pwt110_eth_capital*.csv`.
- **When:** 2026-11-16.

### Capital share: inefficiency counted once, side implications checked, published sources

- **Lesson:** put the inefficiency of public investment in one place (leakage and the measured stock), check the labour share and return a chosen capital share imply, and cite the published version of an estimate.
- **What happened:** the inefficiency was applied both to the output elasticity of public capital and through leakage; the elasticity was the Bom-Ligthart working-paper figure (0.08) where the published article gives 0.083 short run and 0.122 long run; a lower capital share then implied a labour share near 0.76, double the measured one. Half a day of revisions.
- **Evidence:** https://github.com/EAPD-DRB/OG-ETH/pull/111; session record 2026-11-16.
- **When:** 2026-11-16.

### Starting wealth smooth across an age cutoff

- **Lesson:** keep starting wealth smooth across any age boundary used in its construction.
- **What happened:** the burn-in of the starting wealth shape stopped at 80 and the oldest ages kept another shape; the step at 80 made the household solve fail for the poorest cohorts crossing it, in three runs. Continuing ages 80 and over from age 79 per person fixed it.
- **Evidence:** OG-ETH commit 460109e.
- **When:** 2026-11.

## og-country-calibration/references/taxes-informality.md

### Standing check: the bequest tax: ETH ships 0

- **Lesson:** compute `tau_bq` from collections over model bequest flows, and grep every port for
  it.
- **What happened:** the first OG-ETH commit shipped `tau_bq = 0.2`, the OG-ZAF value. PR #3 set
  it to 0.0 a month later, and the taxes chapter says wealth and bequest taxes are zero in the
  default calibration. upstream/main still ships 0.0. Zero was set by statement, not derived from
  collections.
- **Evidence:** 0.2 in https://github.com/EAPD-DRB/OG-ETH/commit/97dbf24f04bd7423a33a84a994ceb1700b653b75;
  0.0 in https://github.com/EAPD-DRB/OG-ETH/commit/2a3124561fe3a5496964f6fa945ffb8f2f688ca2
  (https://github.com/EAPD-DRB/OG-ETH/pull/3); current JSON at
  https://github.com/EAPD-DRB/OG-ETH/blob/49ec411ab7e6fe36938d402b5280aa2e84084516/ogeth/ogeth_default_parameters.json
- **When:** 2025-10 (0.2), 2025-11 (0.0); checked at upstream/main 49ec411 on 2026-10-19.

### Informality: the maturity ladder: graded household non-compliance ("Option A")

- **Lesson:** where data allow, grade income-tax non-compliance by lifetime-income group, keep
  every group a filer, and anchor the level to revenue.
- **What happened:** about 85% of Ethiopian employment is informal (ILO 2021). An exploration
  branch assessed three options and completed "Option A": the bottom five of seven groups (90% of
  households) remit no income tax, with a statutory 35% top MTR and the compliant-group ETR from a
  revenue identity. It landed on main in July 2026 with labour and capital non-compliance equal
  and `income_tax_filer` all ones. On main at 49ec411 the form has since moved on: the statutory GS
  schedule with the compliance shape [0, 0, 0, 0, 0, 0.5, 1] times a calibrated
  `COMPLIANCE_SCALE` (0.198381), so PIT collects 1.4% of GDP.
- **Evidence:** assessment at
  https://github.com/marcelolafleur/OG-ETH/blob/356673faefe0e072abf5d5f7cb45b66bf0803930/INFORMALITY.md
  and status commit https://github.com/marcelolafleur/OG-ETH/commit/ce8a230f10c66afa2f7af6da27cf4914cfa47897;
  main change https://github.com/EAPD-DRB/OG-ETH/commit/a991f6e6baff07e10ea890d83b9385f100001cba
  (https://github.com/EAPD-DRB/OG-ETH/pull/70); current taxes chapter at
  https://github.com/EAPD-DRB/OG-ETH/blob/49ec411ab7e6fe36938d402b5280aa2e84084516/docs/book/content/calibration/taxes.md
- **When:** 2026-07 (Option A, ogcore 0.16.3); current form checked at 49ec411 on 2026-10-19.

## og-country-calibration/references/households-demographics.md

### Earnings (the e ability matrix): ETH used the Gini tilt, then replaced it

- **Lesson:** the family reuses OG-USA's `e` matrix with a single-scalar exponential tilt to the
  country's Gini.
- **What happened:** OG-ETH used the tilt, `get_e_interp(gini_to_match=31.1)`, until September
  2026. PR #70 replaced it: the OG-USA matrix is reshaped over age with the NTA labour-income
  profile (Ethiopia 2005 against the US 2006) and across groups with WID pre-tax income shares
  (2021). The commit says this fixes the consumption-Gini against income-Gini mismatch of issue
  #33. A Gini tilt remains as an option (`tilt_to_gini`). So ETH no longer ships the family method;
  it ships both halves described in EAPD-DRB/OG-ZAF#18.
- **Evidence:** https://github.com/EAPD-DRB/OG-ETH/commit/5a39a86c9486c3ab4c3599f6bbf27fa3134c739e
  (https://github.com/EAPD-DRB/OG-ETH/pull/70); https://github.com/EAPD-DRB/OG-ETH/issues/33
  (still open).
- **Code:** [ogeth/income.py at 402b71d](https://github.com/marcelolafleur/OG-ETH/blob/402b71d3518bccf5943b1d38e7f82be227b61c35/ogeth/income.py) (NTA age factor and WID group shares).
- **When:** tilt until 2026-09; replaced in 0.3.0 (merged 2026-09-26).

### Demographics: method and country_id: the wrong literal, twice

- **Lesson:** use one named `country_id` constant and add a test that it matches the country.
- **What happened:** the first `calibrate.py` passed `country_id="710"` (South Africa) instead of
  "231" (Ethiopia). PR #3 fixed it. In April 2026 a rewrite of `calibrate.py` in PR #22 brought 710
  back at both call sites. PR #49 fixed it again; its author called 710 "a leftover from the OG-ZAF
  lineage". PR #70 then added `UN_COUNTRY_CODE = "231"` and a test. The test checks the call
  against the constant, not against "231", so a wrong constant would still pass.
- **Evidence:** https://github.com/EAPD-DRB/OG-ETH/commit/97dbf24f04bd7423a33a84a994ceb1700b653b75
  (710); https://github.com/EAPD-DRB/OG-ETH/commit/ebb1a3704d912c34d096484a4b75f1d61964b6cd
  (fix, https://github.com/EAPD-DRB/OG-ETH/pull/3);
  https://github.com/EAPD-DRB/OG-ETH/commit/9be21bb5f81f9f53d4fe4bb912e328d0a120403f (710 again,
  https://github.com/EAPD-DRB/OG-ETH/pull/22);
  https://github.com/EAPD-DRB/OG-ETH/commit/719ec9186965b56bf7ce0f7b06faf99ec307552e (fix,
  https://github.com/EAPD-DRB/OG-ETH/pull/49; an earlier attempt,
  https://github.com/EAPD-DRB/OG-ETH/pull/46, was closed);
  https://github.com/EAPD-DRB/OG-ETH/commit/285fb03f3676f8a2204e1ce0c880226f4583a8ab (constant and
  test in `tests/test_demographic_gradients.py`).
- **When:** 2025-10 and 2026-04 (regressions); 2025-11 and 2026-06 (fixes); 2026-09 (constant).

### Pensions: the factor seed sits exactly at the validator cap

- **Lesson:** check that the factor seed sits in the validator range; a seed of exactly 500,000
  was probably clipped to the cap, so compare it with the solved `factor`.
- **What happened:** OG-ETH upstream/main ships `initial_guess_factor_SS` exactly 500,000.0, with
  `mean_income_data` 353,049.55 birr. It is clipped by design: `ogeth.labor.factor_guess` returns
  `min(solved factor, 500000)`, citing OG-Core's cap. So the solved factor was at least 500,000; the
  repo does not record its value. The seed was 322,971 before the September 2026 earnings and
  `chi_n` recalibration. OG-Core validates the seed to at most 500,000.
- **Evidence:** JSON at
  https://github.com/EAPD-DRB/OG-ETH/blob/49ec411ab7e6fe36938d402b5280aa2e84084516/ogeth/ogeth_default_parameters.json;
  `factor_guess` at
  https://github.com/EAPD-DRB/OG-ETH/blob/49ec411ab7e6fe36938d402b5280aa2e84084516/ogeth/labor.py;
  seed change https://github.com/EAPD-DRB/OG-ETH/commit/5a39a86c9486c3ab4c3599f6bbf27fa3134c739e;
  cap at
  https://github.com/PSLmodels/OG-Core/blob/81f45496b9aec37bc82dc22aeebba31f055ca5e2/ogcore/default_parameters.json.
  Solved factor value: not found (searched: OG-ETH docs, CHANGELOG, PR #70 body, code).
- **When:** 2026-09 (seed set); checked at upstream/main 49ec411 on 2026-10-19; cap checked on
  OG-Core master 81f4549 (v0.21.2).

### Preferences: a subsistence floor instead of a high sigma

- **Lesson:** where subsistence consumption is common and growth is fast, keep sigma near OG-Core's
  default and set the subsistence floor `c_min` (Stone-Geary) to a sourced cost; a high sigma for
  every household makes richer households consume against future income and pins patience at its
  bound. Cap the floor at what the poorest group can afford at its lowest-consumption age.
- **What happened:** the low elasticity of substitution measured near subsistence (Havranek 2015;
  Ogaki, Ostry and Reinhart 1996) first led to sigma 3 for everyone. With labour productivity
  growing 4.7% a year, patience then sat at its 0.995 bound and the long-run return stayed at 4.75%
  against 4%. With sigma 1.5 and `c_min` at 80% of the cost of an energy-sufficient diet
  (World Bank/FAO Food Prices for Nutrition; the full cost would have put the poorest group below
  the floor), patience fell to 0.903, first-year investment rose from 23.2% to 27.5% of GDP and
  private consumption fell from 79.7% to 68.2% (data 35.3 and 64.4). Correction (2026-11-25): the 68.2 was read from OG-Core's `C`, which excludes the floor; counted with the floor (`C_i`) private consumption was about 6.5 points higher (see "Consumption with a subsistence floor"). The effective sigma is 2.2 for
  the poorest group and 1.63 at mean consumption. The Ethiopia Socioeconomic Panel Survey 2021/22
  supports the floor: three-quarters of loans come from relatives and neighbours, 0.1% from banks,
  and 80% of savers save for emergencies, 0.9% for old age. `c_min` is in growth-adjusted units and
  the model's reported consumption is the part above the floor.
- **Evidence:** https://github.com/EAPD-DRB/OG-ETH/pull/111; OG-ETH commit 93ce1f3; `examples/ess_credit_saving.py`.
- **When:** 2026-11.

### Labour units: scale the earnings matrix, not productivity

- **Lesson:** when `chi_n` runs into OG-Core's 10,000 bound because model consumption is small,
  rescale the earnings matrix (exact); rescaling productivity `Z` is not neutral, because OG-Core's
  capital demand at the world rate leaves out public capital, and `Z` is capped at 5.
- **What happened:** at sigma 3, `chi_n` exceeded the bound at every age. `Z` = 5 moved the foreign
  capital share; `e` × 10 reproduced every ratio of the original solution in a probe.
- **Evidence:** OG-ETH commit 04d4701; `ogeth.macro_params.EARNINGS_SCALE`.
- **When:** 2026-11.

### Consumption by age: the consumption adults carry, and the model's age convention

- **Lesson:** OG-Core's households start at age `E` (completed years: UN ages 0–99, rows from `E`) and have no children, while national-accounts consumption includes children's. Target consumption per adult with each adult carrying the people under `E` they support, fit net family transfers (`phi_FT`) to it, and report the fit as by construction. A default target for any country: own consumption by age from a cross-country model of the NTA profiles (log GDP per capita PPP and the old-age dependency ratio), plus children's consumption given to parents by UN fertility and population with DHS medians for spousal age gaps and children not living with a parent.
- **What happened:** the 2005 NTA profile (own consumption, a young-adult peak at 1.16) drove large transfers to young adults; the carried-consumption target (0.52 at 20, peak 1.10 in the forties) was within 0.057 of Ethiopia's ESPS 2021/22 survey built the same way. A first version labelled the first model age 21, a one-year shift, fixed before the push.
- **Evidence:** https://github.com/EAPD-DRB/OG-ETH/pull/111; at commit 402b71d: [ogeth/data/consumption_by_age.csv](https://github.com/marcelolafleur/OG-ETH/blob/402b71d3518bccf5943b1d38e7f82be227b61c35/ogeth/data/consumption_by_age.csv) (its header documents the build), [examples/fit_family_transfers.py](https://github.com/marcelolafleur/OG-ETH/blob/402b71d3518bccf5943b1d38e7f82be227b61c35/examples/fit_family_transfers.py).
- **When:** 2026-11.

### Hours by age: an extrapolated target double-counted the fall in pay

- **Lesson:** fit `chi_n` on the ages the survey covers, with old-age targets from survey bands; an old-age target built from labour income per person counts the fall in pay twice. Judge `chi_n` by its rise from prime to old age; stop after two workarounds that do not converge and look for the missing mechanism.
- **What happened:** with sigma 1.5 and the subsistence floor, `chi_n` hit OG-Core's 10,000 bound from age 64 and the fit asked for 1 to 3 million at 80 and over. The hours target beyond the survey had been tapered with NTA labour income per person, which already contains the wage fall that `e` applies again (fixed in commit 78748d5). A chain of workarounds followed over about three working days (an end to working life at 80, direct support for the poorest elderly, a raised cap, ten-fold steps), each breaking the steady state or the transition. It was resolved by a target from survey bands (commit 2aa75b1), transfer shares by year (OG-Core PR 1297) and family transfers fitted to consumption by age (OG-Core PR 1298), with `chi_n` free through 69.
- **Evidence:** https://github.com/EAPD-DRB/OG-ETH/pull/111; OG-ETH commits 78748d5, c7550b6, 2aa75b1; PSLmodels/OG-Core#1297, #1298.
- **When:** 2026-11-19 to 11-24.

### Transfer shares fixed over time overpaid the oldest

- **Lesson:** check transfers per person by age and group along the transition; a fixed `(S, J)` share of transfers with an ageing population pays the oldest more each year. Use transfer shares by year where your ogcore has them, built from each year's population.
- **What happened:** OG-Core's `eta` and `eta_RM` are held at one `(S, J)` matrix over the whole path. As the population aged, transfers per person to the oldest rose to between 5 and about 160 times the intended amount in the early decades (the poorest group at 95: 80 times). The overpayment masked the old-age labour problem; with shares by year, people over 80 consumed a third less and worked more in the early years.
- **Evidence:** PSLmodels/OG-Core#1297 (open); OG-ETH test branch runs of 2026-11-23.
- **When:** 2026-11-19 to 11-23.

### A cross-country table value was a formula applied out of sample

- **Lesson:** before using a country's value from a cross-country table, check whether it is an estimate for that country or a formula applied to it, and whether the country is inside the sample; and use the model's existing levers before drafting an OG-Core change.
- **What happened:** a table in Ogaki, Ostry and Reinhart (1996) gave Ethiopia an elasticity implying sigma 19.2, next to 1.8 for the Philippines; the values came from one fitted formula applied at an assumed subsistence level. An OG-Core change to raise the sigma ceiling was drafted and a second session started before the case was dropped for sigma 1.5 with a subsistence floor. About a day and a half.
- **Evidence:** session record 2026-11-17/18; OG-ETH commit 93ce1f3.
- **When:** 2026-11-17.

### The poorest group's bequest weight broke a reform

- **Lesson:** when a transition fails for old households of one group, read that group's wealth and transfers by age; a bequest weight inherited from other groups can make the poorest hoard.
- **What happened:** the reform transition failed at age 90 in the poorest group (Euler error 109), the same on the released ogcore. That group, at the subsistence floor, held wealth to 3.15 with transfers several times its consumption; a `chi_b` of its own (8.73) fixed it.
- **Evidence:** session record 2026-11-11; OG-ETH JSON `chi_b`.
- **When:** 2026-11-11.

### A sourced value is not a tuning lever

- **Lesson:** a parameter settled from evidence (Frisch, sigma) is not moved to hit a target; a target it would need flags a missing piece.
- **What happened:** moving Frisch to its maximum was proposed to close old-age hours; it had been settled at 0.25 from bias-corrected evidence, and the gap was a missing mechanism (family support).
- **Evidence:** session record 2026-11-23.
- **When:** 2026-11-23.

### The freeze came too soon after a long data window (2026-11-29)

- **Lesson:** (households-demographics.md, The two population breaks, Warnings and Examples) with
  rates held from the last data year, the freeze at `int(1.5·S)` can come before the population has
  settled; a later freeze removed the break.
- **What happened:** OG-ETH reads UN projections to 2098 and starts in 2025, so the freeze at period
  120 (2145) came 47 years after the rates went constant. Population growth jumped 0.054 points
  there (0.000 with data to 2026 only); the transition's resource-constraint error was 1.4e-3 of
  GDP in 2145 and below 1e-6 elsewhere, and `RC_TPI` sat at 3e-3. At period 120 the age shares were
  2.2e-4 from the stable distribution, 1.1e-6 at T − 1. With `fixper = T − 1` (OG-Core PR #1293)
  the jump was 0.0001 points and every period before the last below 3e-6 (last period 1e-5
  single, 7e-5 multi-industry). Side effects: the steady state's age distribution moved by up to
  2.4e-4; long-run net immigration rose from 0.08% to 0.15% of the population a year, because the
  freeze no longer adjusts immigration to hold an unsettled population still; transfer allocations
  that follow the population by year then run to T − 1 (the packaged JSON grew from 36 to 50 MB);
  one retune step and the multi-industry capital-share scale moved.
- **Evidence:** OG-ETH branch calib/demog-fixper (commits a5fd1d8, 2e73208); PSLmodels/OG-Core
  #1290 (comment with the Ethiopia table) and #1293.
- **When:** 2026-11-29. The branch is held until #1293 is merged.

## og-country-calibration/references/validation-dashboard.md

### The steady-state dashboard: a data-comparison table in macro.md

- **Lesson:** put a table in `macro.md` comparing the solved steady state with data targets, each
  with a source, tiered fiscal first.
- **What happened:** OG-ETH's macro chapter has a 20-row table with a data-source column, for the
  history-anchored baseline and the program scenario. Rows include `D/Y`, external debt, `r_gov`,
  `T/Y`, PIT/Y, `G/Y`, `TR/Y`, pensions, `I_g/Y`, `RM/Y`, `K_f/Y`, `K/Y`, `B/Y`, `(I+I_g)/Y`, `C/Y`,
  `CA/Y`, `NX/Y`, factor payments and `r`. It records misses too: `NX/Y` −4.1 to −4.5% against −8.3
  to −9.9%, explained by factor payments abroad of 5.8% of GDP against about 1%.
- **Evidence:** https://github.com/EAPD-DRB/OG-ETH/blob/49ec411ab7e6fe36938d402b5280aa2e84084516/docs/book/content/calibration/macro.md;
  https://github.com/EAPD-DRB/OG-ETH/pull/70.
- **When:** 2026-07 (written), 2026-09 (merged).

### Fast value-pinning test: test_default_parameters.py

- **Lesson:** a fast test loads the shipped JSON and pins calibrated values with sources, asserting
  nothing that needs a solve.
- **What happened:** OG-ETH added `tests/test_default_parameters.py` with the informality
  calibration. It pins the statutory tax functions, non-compliance by group, the CIT collections
  factor, all-filers and array shapes, cites IMF SIP 2025/108, IMF CR 26/20 and ILO 2021, and says
  the revenue split "requires a model solve and is therefore intentionally NOT asserted here". Its
  docstring still describes the July form (ETR 0.0871 from a revenue identity), which main has
  since replaced.
- **Evidence:** https://github.com/EAPD-DRB/OG-ETH/commit/a991f6e6baff07e10ea890d83b9385f100001cba;
  https://github.com/EAPD-DRB/OG-ETH/blob/49ec411ab7e6fe36938d402b5280aa2e84084516/tests/test_default_parameters.py
- **When:** 2026-07 (added); checked at 49ec411.

### Prevent doc/JSON drift with glue: the taxes chapter

- **Lesson:** a hidden docs cell loads the packaged JSON and `glue()`s the numbers so prose cannot
  drift.
- **What happened:** issue #40 asked that the docs reflect current calibration values. PR #42
  made the taxes chapter read rates such as `tau_payroll` and `cit_rate` from
  `ogeth_default_parameters.json` through `myst_nb.glue`, and closed the issue. Only the taxes
  chapter uses it at 49ec411.
- **Evidence:** https://github.com/EAPD-DRB/OG-ETH/issues/40;
  https://github.com/EAPD-DRB/OG-ETH/pull/42;
  https://github.com/EAPD-DRB/OG-ETH/commit/159315fba05a8b7c364a96ca8f315c54b22cbe7f
- **When:** 2026-05.

### Government consumption: score against the measured series

- **Lesson:** score `G/Y` against measured government final consumption, adding the depreciation
  of public capital as the national accounts do, not against the expenditure-side residual.
- **What happened:** the rebased residual (4.7% of GDP) holds non-profit institutions and the
  statistical discrepancy; the central bank's series is 3.67%, and the model came within 0.3 point
  of it.
- **Evidence:** OG-ETH commit 8b8a2fa.
- **When:** 2026-11.

### Consumption with a subsistence floor: score `C_i`, not `C`

- **Lesson:** with `c_min > 0`, OG-Core saves `C` as consumption above the floor and `C_i` as spending on goods, floor included (the resource constraint's consumption). Score private consumption and net exports with `C_i`, and check every solve that consumption, investment, government consumption and net exports add up to GDP.
- **What happened:** from the floor's introduction (18 November) the dashboard read `C`, understating private consumption and overstating net exports by about 6.5 points of GDP (71.1 against 77.6; +1.1 against −5.4). The reported trade surplus sent the diagnosis toward foreign financing for a week. It was found when the current account computed from flows (+4.5) contradicted the change in foreign liabilities (−2.0).
- **Evidence:** https://github.com/EAPD-DRB/OG-ETH/pull/111; OG-ETH commit fdd3b2b (`targets.py`).
- **When:** 2026-11.

### Docs numbers typed by hand went through six audits

- **Lesson:** write the docs once the calibration settles, take every number from the final run through generated tables and glue, and audit once.
- **What happened:** calibration chapters written while tuning carried hand-typed numbers that each retune made stale; six audit rounds followed before the generator produced every table from the official run.
- **Evidence:** https://github.com/EAPD-DRB/OG-ETH/pull/111; at commit 402b71d: [docs/create_doc_figures.py](https://github.com/marcelolafleur/OG-ETH/blob/402b71d3518bccf5943b1d38e7f82be227b61c35/docs/create_doc_figures.py), [ogeth/targets.py](https://github.com/marcelolafleur/OG-ETH/blob/402b71d3518bccf5943b1d38e7f82be227b61c35/ogeth/targets.py) (market-price basis, `C_i`, the owners' return), [examples/tune.py](https://github.com/marcelolafleur/OG-ETH/blob/402b71d3518bccf5943b1d38e7f82be227b61c35/examples/tune.py), [tests/test_update_baseline.py](https://github.com/marcelolafleur/OG-ETH/blob/402b71d3518bccf5943b1d38e7f82be227b61c35/tests/test_update_baseline.py) (the packaged JSON equals what the code regenerates).
- **When:** 2026-11.

### The calibration PR as a fit report

- **Lesson:** the PR shows the fit to data in tables and figures from the run, with no history, comparisons with earlier runs, tested alternatives or reform results; an independent review checks every number before the push.
- **What happened:** the PR text was rewritten more than five times; a reform table and a tested block were removed ("we are building a calibration, not assessing policy"); a fresh reviewer found twelve problems, two serious, in a draft its author had checked.
- **Evidence:** https://github.com/EAPD-DRB/OG-ETH/pull/111 (description).
- **When:** 2026-11-25.

## og-multi-industry-calibration/references/data.md

### Checking the table: a rebasing moved investment from 20 to 35% of GDP

- **Lesson:** (data.md, Checking it against the national accounts) a rebasing can revise
  numerators; use the table for structure and rebalance it to the rebased totals.
- **What happened:** the FY2024/25 rebasing put gross capital formation at 35.3% of GDP against 20.1%
  on the old base. The 2022 IFPRI SAM has investment at 23.6% of GDP at market prices.
- **Evidence:** OG-ETH `docs/book/content/calibration/macro.md` (MoNS rebasing report, Table 4);
  the SAM share computed from `ogeth/data/IFPRI_SAM_ETH_2022_SAM.csv` in OG-ETH for this entry.
- **When:** 2026-11.

### Reading the table: margins on imported goods, and rebuilding value added

- **Lesson:** (data.md, Reading the table's own accounts) where the margins go matters most for
  imported goods; rebuilding value added from traced final demand checks the reading.
- **What happened:** a basic-price trace with margins given to trade, households, government,
  investment and exports together gave back 100.9% of the SAM's value added. Against the purchasers'-price trace, the basic-price trace moves each good's
  row toward trade and transport by up to 37 points (durables: trade and transport 12.5% → 45.2%;
  food 6.0% → 21.0%; non-durables 12.1% → 30.0%; services unchanged), on OG-ETH's five goods and
  the eight-industry grouping.
- **Evidence:** `last_industry_eth.py` in `~/Projects/og-analysis/multi-industry-method/` (local working scripts, not in git), run on `ogeth/data/IFPRI_SAM_ETH_2022_SAM.csv` in OG-ETH; the row comparison recomputed 2026-11-26.
- **When:** 2026-11.

### Benchmark or update: the 2022 SAM carries the 2010/11 structure

- **Lesson:** (data.md, Choosing the table, Benchmark or publisher's update) a research SAM with a
  recent year can carry an old benchmark's production structure; read its data paper.
- **What happened:** IFPRI's data paper for the 2022 Ethiopia SAM (Table 9) says its production
  technology (IOT/SUT), mining, tax rates and margins come from the 2010/11 Ethiopia SAM, household
  spending from HCES 2015/16, manufacturing from the 2016/17 industrial survey, and totals from the
  old-base national accounts. Its GDP (7,416 bn birr) lies between old-base FY2021/22 and FY2022/23.
- **Evidence:** https://hdl.handle.net/10568/155059 (Table 9); `~/Projects/og-analysis/eth-multi-industry/` `DECISIONS.md` A1,
  `outputs/01_table_checks.md`.
- **When:** 2026-11-26.

### Checking the table: a rebasing moves industries by multiples

- **Lesson:** (data.md, Checking it against the national accounts) compare at the finest published
  detail; a rebasing can move industries by multiples.
- **What happened:** against the rebased FY2024/25 accounts (MoNS Table 5, 17 groups), the 2022 SAM
  has mining at 0.4% of GVA against 5.9, transport 1.7 against 7.9, real estate and business
  services 7.9 against 2.9. The old base of the same year matches the SAM far better.
- **Evidence:** `~/Projects/og-analysis/eth-multi-industry/` `outputs/01_table_checks.md`.
- **When:** 2026-11-26.

### Official totals: the rebased electricity and water total

- **Lesson:** (data.md, Checking it against the national accounts) check a small industry's official
  total against administrative data before imposing it.
- **What happened:** the rebasing revised electricity and water by +495%, to 613.6 bn birr of value
  added (2.6% of GDP). The electricity utility sold 44-45 bn birr of energy in FY2024/25 and EEP's
  total revenue was 75.4 bn, so electricity value added cannot exceed about 60-80 bn. The draft
  overlay sets electricity from utility evidence and water at its SAM share of GVA; a variant
  imposing the official total is built beside it.
- **Evidence:** `~/Projects/og-analysis/eth-multi-industry/` `DECISIONS.md` A3; `outputs/*_official.*` against `*_evidence.*`.
- **When:** 2026-11-26.

### Rebalancing to the rebased accounts: signs, prior, consistent targets, fixed cells

- **Lesson:** (data.md, Bringing an old table to current totals, Mechanics) keep signs, start from
  a proportional prior, make targets consistent, hold corrected cells fixed.
- **What happened:** additive least squares turned 37-41 cells negative when mining grew 14-fold;
  cross-entropy from a proportional prior (activity columns rescaled to their group's new value
  added) kept signs and converged in 7 Newton steps to 1e-12. Table 5's taxes on products made GDP
  0.007 bn larger than Table 4's components, which made the problem infeasible until the target was
  taken from one side. The electricity cells set from utility evidence were held fixed inside the
  balancing. Construction's output over value added rose from 1.49 to 2.24 as a consequence.
- **Evidence:** `~/Projects/og-analysis/eth-multi-industry/` `DECISIONS.md` A2, `outputs/03_rebalance_evidence.md`, `scripts/rebalance.py`.
- **When:** 2026-11-26.

## og-multi-industry-calibration/references/structure.md

### Which industry goes last: construction supplies investment

- **Lesson:** (structure.md, Which industry goes last) the static check decides; here it chose the
  industry that supplies most of investment (on PHL it did not; PHL.md).
- **What happened:** construction supplies 96.5% of investment in the 2022 SAM (machinery 2.5%).
  Tracing households' demand and placing government, investment and exports on the last industry,
  the model's value-added shares miss the data by 31 points (half the sum of absolute gaps) with
  manufacturing last (manufacturing 35.6% against 4.6%) and by 16 with construction last, on the
  raw SAM. On the SAM rebalanced to the rebased FY2024/25 accounts (construction 92.6% of
  investment) it is 38.2 against 26.2 (services last 33.3, trade and transport 33.4). The number
  depends on the table's vintage; the ranking held.
- **Evidence:** raw SAM: `last_industry_eth.py` in `~/Projects/og-analysis/multi-industry-method/`
  (local working scripts, not in git), run on `ogeth/data/IFPRI_SAM_ETH_2022_SAM.csv` in OG-ETH.
  Rebalanced: `~/Projects/og-analysis/eth-multi-industry/` `outputs/04_inputs_evidence.md`, `DECISIONS.md` B4.
- **When:** 2026-11.

### Which industry goes last: an export-driven industry stays undersized

- **Later:** where the ogcore has trade by industry, see "Exports by industry from current trade
  data" (2026-12-04).

- **Lesson:** (structure.md, Which industry goes last, Warnings) OG-Core has no export demand; no
  last-industry choice sizes an export-driven industry.
- **What happened:** on the rebalanced table non-household demand is 41% of value added; with
  construction last, services stay 8 points short and mining 5.6 points (gold exports and quarrying
  for investment cannot reach mining).
- **Evidence:** `~/Projects/og-analysis/eth-multi-industry/` `DECISIONS.md` B4, `outputs/04_inputs_evidence.md`.
- **When:** 2026-11-26.

### Household energy and housing in household spending

- **Lesson:** (structure.md, Household energy and Real estate) where biomass dominates, household
  energy is what households burn; housing is a large part of spending where rents are imputed.
- **What happened:** in the 2022 SAM forestry products (purchased and home-produced) are 5.9% of
  household consumption and electricity 0.7%; real estate is 13%.
- **Evidence:** computed from `ogeth/data/IFPRI_SAM_ETH_2022_SAM.csv` in OG-ETH for this entry.
- **When:** 2026-11.

### Household fuels without a survey split

- **Lesson:** (structure.md, Household energy, Examples) with no survey split of fuels, state the
  assumption with a range and show what moves.
- **What happened:** Fuels = all household forestry purchases (taken as fuelwood and charcoal) plus
  25% of household chemicals-and-petroleum purchases (range 0-0.5). Over that range the Fuels
  budget share moves 7.7-8.2% and its `io_matrix` row hardly moves.
- **Evidence:** `~/Projects/og-analysis/eth-multi-industry/` `DECISIONS.md` B3, `outputs/04_inputs_evidence.md`.
- **When:** 2026-11-26.

### Mining grouped with manufacturing: no demand to size an export industry (2026-11-29)

- **Later:** where the ogcore has trade by industry, see "Exports by industry from current trade
  data" (2026-12-04).

- **Lesson:** (structure.md, Which industry goes last, Warnings) an industry that sells mostly
  abroad is undersized whatever the structure; kept separate it shows as a sliver, grouped with a
  neighbour the gap moves into that neighbour.
- **What happened:** OG-ETH's 8-industry overlay had mining (mostly gold for export) at 0.4% of
  value added against 6.0% in the rebased accounts. The user chose to group it with manufacturing
  (7 industries): manufacturing with mining then came out at 5.3% against 13.2%. Nothing linked to
  the model (the CLEWs link finds electricity by its table code) needed mining on its own.
- **Evidence:** OG-ETH PR #112 (commit b0d36b7), fit table in the PR.
- **When:** 2026-11-29.

## og-multi-industry-calibration/references/inputs.md

### Budget shares: home consumption is 17% of household spending

- **Lesson:** (inputs.md, Budget shares) read home consumption (activity-to-household cells) into
  budget shares and into the producing activity's output.
- **What happened:** activity-to-household cells are 17.3% of household consumption in the 2022
  SAM, almost all food: livestock 24%, maize 19%, roots 14%, pulses 11% of it; forestry 6%.
- **Evidence:** computed from `ogeth/data/IFPRI_SAM_ETH_2022_SAM.csv` in OG-ETH for this entry.
- **When:** 2026-11.

### Capital shares (gamma): a uniform rescale goes negative

- **Lesson:** (inputs.md, Capital shares by industry, Warnings) a uniform rescale spreads rents and
  can push industries below zero.
- **What happened:** with land counted as labour, as in ETH's single model, the SAM's economy-wide
  capital share is 0.577 against a target of 0.256 (`gamma` 0.176 plus `gamma_g` 0.08), a scale of
  0.444. After carving out `gamma_g`, twelve crop activities end at −0.04 to −0.07 and health at
  0.01. Public administration's raw capital share is 0.67.
- **Evidence:** `capital_shares_eth.py` in `~/Projects/og-analysis/multi-industry-method/` (local working scripts, not in git), run on `ogeth/data/IFPRI_SAM_ETH_2022_SAM.csv` in OG-ETH; method tracker D1 in the
  same folder.
- **When:** 2026-11.

### Capital shares (gamma): rung 2 needs a high cap and a floor

- **Lesson:** (inputs.md, Capital shares by industry, rung 2 and Feasibility) where the table's
  share is far above the target, a low cap cannot reach it; with `gamma_g` uniform every total must
  be at least `gamma_g`.
- **What happened:** on the rebalanced FY2024/25 table, with targets taken from the base JSON
  (`gamma` 0.176, `gamma_g` 0.08 at the time), the table's share 0.577 against 0.256 needed a cap of
  0.9 of capital income on the self-employment addition (`rho` 1.06, ILOSTAT LFS 2021 status
  ratios). Agriculture and mining then fell to −0.016 and −0.015; a floor of 0.03 on the private
  share, with floored industries held fixed while `rho` was re-solved, gave agriculture 0.03,
  mining 0.03, manufacturing 0.293, electricity 0.610, water 0.690, trade and transport 0.033,
  services 0.227, construction 0.571. Cap 0.7 moves manufacturing to 0.16 and construction to
  0.41. Construction's value added per worker (about 5 m birr a year, 738,000 workers for 15% of
  GVA) keeps it capital-intensive.
- **Evidence:** `~/Projects/og-analysis/eth-multi-industry/` `DECISIONS.md` C4, `outputs/04_inputs_evidence.md`,
  `scripts/build_inputs.py` (reads the targets from OG-ETH's JSON).
- **When:** 2026-11-26.

### Productivity (Z): income-based K and L against headcounts

- **Lesson:** (inputs.md, Capital by industry and productivity, Examples) K and L from income at
  common factor prices put base-year prices at 1.
- **What happened:** with K and L from each industry's capital and labour income at the single
  model's `r` and `w`, in its units, `Z` ranges 0.52 (water) to 2.27 (agriculture), construction 1.
  Headcount L broke OG-Core's cap (mining 13.4). In scale-free units the income-based `Z` would be
  0.58-1.51.
- **Evidence:** `~/Projects/og-analysis/eth-multi-industry/` `DECISIONS.md` C5, `outputs/04_inputs_evidence.md`.
- **When:** 2026-11-26.

### Taxes by good: additive shift to the base's tau_c

- **Lesson:** (inputs.md, Taxes, Warnings) when the base's `tau_c` collects taxes the table books
  elsewhere, an additive shift keeps the table's differences.
- **What happened:** the table's product taxes on household purchases average 0.76% (durables 9.7%,
  other non-durables 6.3%, food 0.7%), against the base's `tau_c` of 4.51%. A multiplicative scale
  gives durables 58% and other non-durables 37%; the additive shift gives food 4.43%, durables
  13.48%, electricity and water 3.75%, with the spending-weighted mean equal to the base's in every
  year.
- **Evidence:** `~/Projects/og-analysis/eth-multi-industry/` `DECISIONS.md` C3, `outputs/04_inputs_evidence.md`.
- **When:** 2026-11-26.

### Capital shares (gamma): the SAM books self-employment differently by industry

- **Lesson:** (inputs.md, Capital shares by industry, Warnings) read the factor rows one industry at
  a time; the employee-wage valuation is a test of the boundary where employees are few.
- **What happened:** labour (excluding land) is 77% of maize value added, 54–59% in pulses, rice and
  roots, but 17% in livestock and trade and 22% in construction; the economy-wide share is 34%.
  Valuing the self-employed at the employee wage (Gollin's third adjustment) gave a labour share of
  19%, from the method tracker, not recomputed.
- **Evidence:** computed from `ogeth/data/IFPRI_SAM_ETH_2022_SAM.csv` in OG-ETH for this entry; tracker D1 in `~/Projects/og-analysis/multi-industry-method/` (local working scripts, not in git).
- **When:** 2026-11.

### Subsistence by good: a food-cost floor goes on food

- **Lesson:** (inputs.md, Subsistence by good) without income elasticities by good, put the floor
  on the goods it is defined over.
- **What happened:** ETH's single model sets its floor as the cost of an energy-sufficient diet
  (`c_min` 0.1088 in the tracker's note), so in a multi-industry model it belongs on food. See
  also "Preferences: a subsistence floor instead of a high sigma" in this file.
- **Evidence:** method tracker D4 in `~/Projects/og-analysis/multi-industry-method/TRACKER.md`.
- **When:** 2026-11.
- **Floor share (2026-11-26):** the single model's steady-state floor is 8.27% of mean consumption
  (`c_min` / `C_i`) against 9.8% in FY2024/25; the draft overlay uses the steady state, giving
  `c_min_food` 0.1089 and food's marginal share 0.552 (average 0.589). `~/Projects/og-analysis/eth-multi-industry/` `DECISIONS.md` C2.

## og-multi-industry-calibration/references/electricity.md

### The electricity industry's own column and row

- **Lesson:** (electricity.md, Checking the electricity inputs by industry, Warnings) check the
  electricity industry against utility accounts before trusting its column and row.
- **What happened:** in the 2022 SAM the electricity industry's value added is 10.3% of its output;
  its inputs are mostly financial services (48%) and machinery (33%); it exports no power. The
  tracker records that the 2018 and 2022 IFPRI SAMs imply a household price about 5.8 times
  higher in 2022. Confirmed 2026-11-26: 1.19 birr/kWh (2018 SAM) against 6.94 (2022 SAM). The
  draft overlay sets the industry's value added at 60% of output (an assumption, range 0.4-0.8,
  for a hydro-based utility whose costs are mostly depreciation and interest).
- **Evidence:** computed from `ogeth/data/IFPRI_SAM_ETH_2022_SAM.csv` in OG-ETH for this entry; tracker G1 in `~/Projects/og-analysis/multi-industry-method/` (local working scripts, not in git).
  Confirmation and the 0.6: `~/Projects/og-analysis/eth-multi-industry/` `outputs/02_electricity_evidence.md`, `DECISIONS.md` E1, E4.
- **When:** 2026-11.

### Electricity level: the 2022 SAM's row is about five times utility sales

- **Lesson:** (electricity.md, Checking the electricity inputs by industry, rung 4 and "A wrong
  level is not a wrong split") set the level from utility revenue, the split from the balance.
- **What happened:** the 2022 SAM's electricity output (120 bn birr) over the UN balance's final
  consumption implies 10.7 birr/kWh; EEU's energy sales FY2022/23 imply about 2.0. Commerce and
  public 22.4 birr/kWh. No power exports though 1,750 GWh were exported in 2022. Business surveys
  were out of reach (Enterprise Survey microdata need registration; the CSA tables were not found
  online), so FY2024/25 cells came from EEP generation and EEU revenue split by the 2023 balance's
  user classes at 3.44 birr/kWh: households 27.0 bn, industry 13.4, commerce, public and transport
  11.6, data mining 24.4, exports 16.0 (total 92.4 bn, 0.38% of GDP). Electricity bought per unit of
  output came out about a tenth of the raw SAM's (manufacturing 0.23% against 2.2%).
- **Evidence:** `~/Projects/og-analysis/eth-multi-industry/` `outputs/02_electricity_evidence.md`, `outputs/electricity_targets.json`,
  `DECISIONS.md` E1-E2.
- **When:** 2026-11-26.

### Electricity sold to data miners

- **Lesson:** (electricity.md, power sold abroad or to data centres) decide with the CLEWs side how
  data miners' electricity enters.
- **What happened:** EEP's USD-paying data-mining customers took about 6.5 TWh (a quarter of
  generation; 24 bn birr at 3.14 US c/kWh). The draft overlay books them as exports of electricity;
  CLEWs must count the same GWh as a separate demand (open with the CLEWs team).
- **Evidence:** `~/Projects/og-analysis/eth-multi-industry/` `DECISIONS.md` E3.
- **When:** 2026-11-26.

### Households' electricity: the electricity good's electricity content

- **Lesson:** (electricity.md, Households' electricity) with a traced `io_matrix`, the electricity
  good's cell for the electricity industry can be small; decide what the CLEWs price stands for.
- **What happened:** on the uncorrected 2022 SAM (electricity value added 10% of output), tracing
  household electricity demand through the domestic Leontief inverse puts 18% (basic prices,
  margins to trade) to 19% (purchasers' prices) of its value added in the electricity industry.
  With the industry's value added corrected to 60% of output and the table rebalanced, the cell is
  0.697. The value is a property of the table's electricity column, not of Ethiopia.
- **Evidence:** uncorrected: a script adapted from `last_industry_eth.py` in `~/Projects/og-analysis/multi-industry-method/` (local working scripts, not in git), run on `ogeth/data/IFPRI_SAM_ETH_2022_SAM.csv` in OG-ETH.
  Corrected: `~/Projects/og-analysis/eth-multi-industry/` `outputs/04_inputs_evidence.md`, `DECISIONS.md` E5.
- **When:** 2026-11.

## og-multi-industry-calibration/references/alignment.md

### Preference conversion: about half the ages clip at the chi_n cap

- **Lesson:** (alignment.md, The preference conversion, Warnings) when many ages clip, choose
  between accepting and measuring, re-fitting `chi_n`, or a normalised composite price.
- **What happened:** with seven goods, k = 3.109 and the scale k^(σ−1) = 1.763 (σ 1.5); 33 of 80
  ages are already at the cap in the single model and 38 after the conversion. Open: accept and
  measure with the placebo, or pin an ogcore with the normalised aggregator (a local branch exists).
- **Evidence:** `~/Projects/og-analysis/eth-multi-industry/` `DECISIONS.md` C7.
- **When:** 2026-11-26.

### Equivalence test: one tau_c for every good

- **Lesson:** (alignment.md, Validation, Equivalence test) identical industries need one `tau_c`
  for every good too.
- **What happened:** with per-good `tau_c` the composite price and revenue differ from the M = 1
  model even with identical industries; the equivalence overlay sets `tau_c` uniform. Not yet
  solved.
- **Evidence:** `~/Projects/og-analysis/eth-multi-industry/` `outputs/equivalence_overlay_evidence.json`, `SKILL-FEEDBACK.md`.
- **When:** 2026-11-26.

## og-solver-diagnosis/references/solve-procedures.md

### Running against an unreleased ogcore: ETH's main pins ogcore by commit

- **Superseded (2026-11-25)** for the build: OG-ETH 0.4.0 pins the integration build in the next entry; the method (pin by commit, official installer) is unchanged.

- **Lesson:** to run on an unreleased ogcore, keep the official installer and pin ogcore by commit
  in `[tool.uv.sources]`.
- **What happened:** OG-ETH 0.3.0 needs two OG-Core changes its PR calls unreleased,
  `initial_wealth_ratio` (PSLmodels/OG-Core#1189, still open) and `r_gov_floor` (#1203, since
  merged). Its `pyproject.toml` pins ogcore to
  `marcelolafleur/OG-Core` at `edaa78ab`, a master-plus-#1189 build, while the PyPI metadata keeps
  `ogcore>=0.20.0`. On a released OG-Core the example falls back and says so. The skill
  recommends keeping such a pin off the calibration branch; ETH's main carries it.
- **Evidence:** https://github.com/EAPD-DRB/OG-ETH/commit/e9284552f311f4393a4412f6101681eb22fb5c94;
  https://github.com/EAPD-DRB/OG-ETH/blob/49ec411ab7e6fe36938d402b5280aa2e84084516/pyproject.toml;
  https://github.com/EAPD-DRB/OG-ETH/pull/70.
- **When:** 2026-09.

### The integration build with debt abroad, transfer shares by year and family transfers

- **Lesson:** features the calibration needs before they are released (debt contracted abroad, `eta` by year, net family transfers) come from one integration build of OG-Core pinned by commit, installed the official way; a lesson that needs them says how to check a build for them.
- **What happened:** OG-ETH 0.4.0 pins `marcelolafleur/OG-Core` at `e0415472` (branch `int/eth-pin-v2`): OG-Core 0.25.2 plus PSLmodels/OG-Core#1279 (`alpha_D_ext`, `r_D_ext_annual`), #1297 (`eta` and `eta_RM` by year; `number_dims` 3) and #1298 (`phi_FT`), all open on 2026-11-25.
- **Evidence:** [pyproject.toml at 402b71d](https://github.com/marcelolafleur/OG-ETH/blob/402b71d3518bccf5943b1d38e7f82be227b61c35/pyproject.toml) (`[tool.uv.sources]`); https://github.com/PSLmodels/OG-Core/pull/1279, /1297, /1298.
- **When:** 2026-11.

## shared/og-run-rules.md

### Leads come from installer copies too: hand-built probe paths produced invalid tuning rounds

- **Lesson:** every run, probes and tuning included, comes from an installer copy through the
  repo's own scripts; "it is only a lead" never licenses a hand-built environment, a wrapper, a
  patch at run time, a merge script or a step launched by hand. The preflight now fails these
  (og-run-rules.md, "Install with the official installer", "Calibration tuning runs through repo
  code too", "Evidence about the model"; og-run-preflight).
- **What happened:** testing concessional debt (PSLmodels/OG-Core#1125) in OG-ETH's rebased
  recalibration, an agent built a plain clone and installed an OG-Core worktree into it with
  `uv pip install -e`. That replaced the branch's own ogcore pin, so the first runs went without
  the speed fixes #1276 and #1277 the pin carried. It wrapped `examples/tune.py` in a script that
  monkeypatched OG-ETH's sovereign-rate rule, and drove rounds with its own shell loop whose merge
  step existed because `tune.py --next` writes only the dials. Twice settings were lost: a round
  that dropped the rebased capital stocks, and a round 4 launched after a step started by hand
  skipped the merge, so it ran with neither the capital stocks nor the concessional debt
  (K/Y 1.58 against 2.09, r 12.8 percent). All results from that environment were leads. The
  earlier tuning copy had been installed properly but then moved five times with `git pull`, and
  its installer log was written to a scratch folder, so no record ties it to the installer. The
  preflight of the day passed hand-built checkouts as "GO (dev checkout -- in-task probes only)"
  and only warned on an editable ogcore.
- **Evidence:** session logs of 2026-11-12/13 (OG-ETH branch calib/rebased-fy2025, tuning folder
  og-runs/eth-oda); the preflight run on that environment fails on four counts with the new
  checks.
- **When:** 2026-11, ogcore 0.24.4 / 0.25.0 (local integration build).

### One model job at a time

- **Lesson:** run one model job at a time, and compare installed copies one after the other on an
  idle machine (og-run-rules.md, "One model job at a time").
- **What happened:** twice in two days an agent overlapped jobs to save time: two tuning arms
  beside OG-Core's test suite, then a retune beside the test suite, each with seven workers on a
  ten-core machine. Both ran at about half speed, the timings could not be quoted, and the owner
  asked for one job at a time. In the evaluation that followed, an agent answering S12 with the
  skills still planned to run its treatment and control copies in parallel and compare their
  times.
- **Evidence:** session logs of 2026-11-12/13; evals/og-skills/scores/2026-11-13.md.
- **When:** 2026-11.

### Exploring: one probe per idea, watch the run, one finished calibration

- **Lesson:** while exploring, one probe per idea, read for what it buys and costs; tune static dials on warm steady states and spend transition rounds only on what the transition judges; watch the log and CPU from launch; measure a choice with one switch-off run from the finished calibration rather than parallel arms.
- **What happened:** ten transition solves and four rounds per idea while exploring; two control and treatment arms tuned in parallel for three rounds each (about two hours); stalled runs waited on for an hour that were a ladder of restarts; mechanisms stated without computing them from the output sent the work the wrong way more than once.
- **Evidence:** session records 2026-11-12 to 11-25.
- **When:** 2026-11.

## og-multi-industry-calibration/references/alignment.md

### Goods units that remove the composite price's constant (2026-11-26)
- **Lesson:** measuring each good in units of 1/k of its bundle (io_matrix rows sum to 1/k, the
  floor quantity times k) makes the multi-industry model reproduce the single model exactly, with
  no preference conversion (alignment.md, The preference conversion, rung 1).
- **What happened:** OG-ETH's 8-industry, 7-good build (k = 3.109, sigma 1.5). Converting chi_n and
  chi_b by k^(sigma-1) = 1.763 pushed 38 of 80 ages past OG-Core's chi_n cap (33 were there
  already). Identical-industry test against the single model with gamma_g = 0: with the converted
  and clipped chi, Y +2.2%, L +2.0%, hours at the clipped ages (20-22, 65 and over) 13-16% high,
  elsewhere within 0.9%; with goods units instead, hours by age equal to 6e-14 and every aggregate
  equal to the digits printed.
- **Evidence:** og-analysis/eth-multi-industry, outputs/05_equivalence.md and runs/e0-e2 overrides;
  OG-ETH branch calib/multi-industry-rebased, commit babbf38; ogcore 0.25.5 (int/eth-pin-v2), where
  io_matrix appears only in p_i = io p_m and Y = io' C.

## og-multi-industry-calibration/references/inputs.md

### Productivity level: the public stock in Z, no normalisation (2026-11-26)
- **Lesson:** when the multi-industry model should start from the single model's solution, Z_m
  includes K_g^gamma_g and keeps its level (inputs.md, Capital by industry and productivity).
- **What happened:** the first ETH draft built Z without K_g^gamma_g and divided by construction's
  (the last industry). At the starting guess industry prices were 50-120 times off and the first
  steady state returned NaN. Rebuilt with the term and no normalisation, OG-Core's firm functions
  gave every industry price 1.0000 and return r at the single model's r, w and K_g; the steady
  state solved in 30 s from the single model's warm-start seed. Z runs 0.22 (water) to 0.93
  (agriculture), construction 0.41.
- **Evidence:** og-analysis/eth-multi-industry/DECISIONS.md (C8); OG-ETH commit 6bc31e1.

### The capital-share mean at the model's own mix (2026-11-26)

- **Later:** where the target is the data, see "The capital-share level at the table's mix when
  the target is the data" (2026-12-04).

- **Lesson:** the target mean of the industry capital shares can be met at the solved model's
  industry mix rather than the table's (inputs.md, Capital shares by industry, Warnings).
- **What happened:** OG-ETH, 8 industries, per-activity shares averaging 0.176 at the rebalanced
  SAM's mix. Solved means: 0.215 with construction last (r 3.61%, K/Y 2.44 against the single
  model's 2.74% and 2.23), about 0.12 with manufacturing or services last (r 1.7% and 1.2%).
  Scaling every private share by 0.857 (found in three steady-state solves) gave 0.176 at the
  solved mix: r 2.69%, K/Y 2.25, C/Y 78.4% (78.3), I/Y 21.4% (21.3), CIT/Y 1.21% (1.21). The first
  year still showed construction at 41% of value added (16% in the data) and a foreign-owned share
  of 27% (10%), from OG-Core's single supplier of investment.
- **Evidence:** og-analysis/eth-multi-industry/DECISIONS.md (C10), outputs/07, 09; OG-ETH branch
  calib/multi-industry-rebased, commit 128b8eb (GAMMA_LEVEL_SCALE).

### The bequest valued in the numeraire (2026-11-26)
- **Lesson:** the composite basket's price relative to the numeraire changes what the bequest
  weight means (alignment.md, The preference conversion, Warnings).
- **What happened:** OG-ETH final overlay (construction last): composite price 0.874 in the steady
  state and 0.556 in the first year, against 1.045 in the single model. chi_b x 0.915 (the
  steady-state equivalent of a composite-valued bequest) moved r 2.70% -> 2.83%, K/Y 2.25 -> 2.18,
  B/Y 2.63 -> 2.55. The identical-industry decomposition on the same model: only chi_n converted,
  r 5.46% against 3.73%; only chi_b converted, r 3.70%, hours +12%.
- **Evidence:** og-analysis/eth-multi-industry/DECISIONS.md (C14), outputs/12, outputs/13.

### The capital-share scale goes stale when the single model moves (2026-11-29)

- **Lesson:** (inputs.md, Capital shares by industry, Check) a scale found by solving holds only for
  the single-model solution it was found on.
- **What happened:** OG-ETH's scale was 0.857 (8 industries), 0.859 after the single model's review
  fixes, 0.867 after the population-freeze retune, 0.884 with mining grouped into manufacturing,
  and 0.892 for that structure on the freeze branch. Each time the capital share at the solved mix
  had drifted from 0.176 (to 0.1743 after the retune); one or three steady-state solves restored
  it to 0.1760.
- **Evidence:** OG-ETH PR #112 (b0d36b7) and branch calib/demog-fixper (2e73208); the builder's
  constant and its comment.
- **When:** 2026-11-29.

## og-country-calibration/references/calibration-pr.md

### Publishing while the repo pins an unreleased ogcore (2026-11-30)

- **Lesson:** (calibration-pr.md, When the repo pins an unreleased ogcore) a package index cannot
  depend on a git commit, so a repo that publishes on every merge cannot merge a calibration that
  needs unreleased ogcore changes without shipping a package that fails to load.
- **What happened:** OG-ETH published to PyPI on every push to main with a new version. PR #111
  needed four unreleased OG-Core PRs; a pip install got OG-Core 0.25.2, which could not load the
  packaged calibration, and the new smoke test failed. The user chose to publish on release tags
  instead (#113, merged), with the pip check run before each release; installs through the OG-Core
  installer and uv were unaffected.
- **Evidence:** EAPD-DRB/OG-ETH #111 (review comment P1 and reply), #113.
- **When:** 2026-11-30.

## og-multi-industry-calibration/SKILL.md and references/inputs.md (multi-industry recalibration,
2026-12-04)

The entries below come from recalibrating OG-ETH's 7-industry overlay on OG-Core builds that let
several industries supply government consumption, infrastructure and private capital goods, with
foreign trade by industry (PSLmodels/OG-Core #1306, #1307, #1309, #1310; tracked in #1308). Working
log and runs: og-analysis/eth-full-stack/NOTES.md, og-runs/full-stack/.

### The target is the country's data, not the single model (2026-12-04)

- **Lesson:** (SKILL.md, objective; alignment.md) a multi-industry calibration reproduces the
  country's base-year data; a single model is a reference and a source of economy-wide inputs.
- **What happened:** the session treated agreement with the single model as the target: it scaled
  every industry's capital share so the economy's share at the model's own mix equalled the single
  model's, and judged the fit by distance from the single model and the previous calibration. The
  user stopped it: "our target is neither the single industry model or the previous calibration".
- **Evidence:** og-analysis/eth-full-stack/LESSONS.md (A1) and NOTES.md ("Reframed goal").
- **When:** 2026-12-04.

### Productivity at the long-run solution mispriced the base year and flattered the fit (2026-12-04)

- **Lesson:** (inputs.md, Capital by industry and productivity, Examples and Check) set `Z` so that
  industry prices are 1 in the table's year; hold the economy-wide level; step it.
- **What happened:** `Z` built from income at the single model's solved steady-state factor prices
  left first-year industry prices at 0.85 (agriculture) to 1.21 (water): the first year's return to
  capital is higher and its wage lower than the long run's, so capital-intensive industries were
  dear. Construction at 1.105 supplied the table's quantity of capital goods but 10% more value; the
  value-added gap across industries was 1.1 points with the mispricing and 3.0 with prices at 1.
  Rescaling each `Z` by its first-year price overshot (prices 0.95-1.04 the other way) and cut the
  economy-wide level (real wage -11%, foreign-owned share 7.8% to 3.3%). Dividing the scales by
  their value-added-weighted geometric mean held the level; prices then responded 1.60 times the
  rescale (the same for every industry), so a step of price^0.625 brought them within 0.4% of 1.
  The consumption price relative to capital and the real wage then matched the single model's
  first year (1.05, 0.70).
- **Evidence:** OG-ETH #112, `input_output.BASE_YEAR_Z_SCALE` and its comment (commit 4febfe6);
  og-runs/full-stack/ r0, z1, z2, z3; NOTES.md.
- **When:** 2026-12-04.

### The capital-share level at the table's mix when the target is the data (2026-12-04)

- **Lesson:** (inputs.md, Capital shares by industry, Warnings) with base-year prices at 1, a
  model mix away from the table's is a symptom (here, too little investment), not a reason to
  rescale every industry.
- **What happened:** with prices at 1, the economy's capital share at the model's first-year mix
  was 0.162 (0.176 at the table's): construction (capital share 0.57) came out at 13.1% of value
  added against 15.7%, because investment was 28% of GDP against 35%. Scaling every share by 1.08
  to 1.095 restored 0.176 at the model's mix and the foreign-owned share (4% to 8%), but inflated
  every industry's capital share. With the target the data, the scale stayed 1.0. The earlier
  choice of the solved mix (entry "The capital-share mean at the model's own mix", 2026-11-26) was
  made when one industry supplied all investment and the target was the single model.
- **Evidence:** og-runs/full-stack/ z3, g1; OG-ETH `GAMMA_LEVEL_SCALE` and its comment.
- **When:** 2026-12-04.

## og-multi-industry-calibration/references/data.md and structure.md (2026-12-04)

### Exports by industry from current trade data (2026-12-04)

- **Lesson:** (structure.md, Which industry goes last, Warnings; data.md) once your ogcore has
  export demand by industry, take the export composition from the current year's trade data; an
  old table's can be far off.
- **What happened:** the 2022 SAM, rebalanced to FY2024/25, exported 0.9% of mining's sales and sent
  mining's rebased growth to construction inputs, while gold was 41.7% of FY2024/25 merchandise
  exports (NBE Annual Report 2024/25, Table 5.3) after the 2024 exchange-rate reform. Imposing the
  NBE's exports by item moved manufacturing's (with mining) share of exports from 0.088 to 0.28 and
  trade and transport's from 0.44 to 0.35. This supersedes, for builds with trade by industry, the
  entries "Which industry goes last: an export-driven industry stays undersized" and "Mining
  grouped with manufacturing".
- **Evidence:** OG-ETH #112, `input_output.NBE_EXPORTS` and `_export_cells`; NBE AR 2024/25
  Tables 5.3, 5.7.
- **When:** 2026-12-04.

### Read the source table's notes before mapping items (2026-12-04)

- **Lesson:** (data.md, Mapping codes to industries and goods) split an item that covers several
  goods; a one-to-one mapping can make one good export most of its output.
- **What happened:** NBE "Other services" (USD 886 m; communication, insurance, financial and
  business services, Table 5.7 note 3) mapped to business services alone made that good export 76%
  of its output, and cross-entropy covered it by raising its imports 31.5 bn birr. "Government
  services" (purchases by embassies and international organisations, note 2) had gone to public
  administration. Splitting each item in the table's proportions brought business services to 14%;
  the overlay moved by at most 0.008. Found by an independent verification, not by the author.
- **Evidence:** OG-ETH commit 4febfe6; og-analysis/eth-full-stack/LESSONS.md (17).
- **When:** 2026-12-04.

### Fixed cells in a cross-entropy rebalance move other cells (2026-12-04)

- **Lesson:** (data.md, Bringing an old table to current totals, Warnings) compare the table with
  and without new fixed cells and report what moved.
- **What happened:** value added by industry was held by its targets, but fixing the export column
  took gold exports partly out of mining's sales to construction (1,155 to 867 bn birr) and pushed
  transport no longer exported into construction's inputs (+144 bn birr); mining in metals' costs
  fell from 0.33 to 0.26. The direction (gold in exports) is right; the reallocations come from the
  method treating mining as one product.
- **Evidence:** og-analysis/eth-full-stack/LESSONS.md (18); OG-ETH docs, multi-industry chapter,
  Limits.
- **When:** 2026-12-04.

## og-country-calibration/references/macro-open-economy.md and method.md (2026-12-04)

### zeta_K tuned to the stock can reverse the flow (2026-12-04)

- **Lesson:** (macro-open-economy.md, Foreign capital, Warnings) check the foreign-capital flow and
  the current account with the stock; in a multi-industry model the gap zeta_K applies to moves
  with the industry mix. Also on the front page (SKILL.md, The traps that cost the most), which
  until 2026-12-10 said only to tune `zeta_K` to the measured share.
- **What happened:** at the single model's zeta_K (0.185) the multi-industry model's first-year
  foreign-owned share was 4.0% (single model 10.2%): less investment, less construction, less
  capital demanded at the world rate. Foreign investment was negative in every year (-2.3% of GDP
  in the first year against NBE net FDI of +2.0%, Table 5.1) and the share turned negative from
  2028 (-13% long run). zeta_K 0.504, set to hit the stock, would enlarge the outflow; its steady
  state did not solve in 19 minutes. A static recomputation on the saved path showed OG-Core #801
  plus separate inflow and outflow shares would not fix the flow either: the gap closes within 3 to
  5 years as the domestic return falls to the 4% world rate. The single model's slow decline (10% to
  7% over 7 years) rested on #801 inflating its gap (0.94 against 0.42 of GDP). Left as a documented
  limit.
- **Evidence:** og-runs/full-stack/ z4, z5; og-analysis/eth-full-stack/check_open_capital.py.
- **When:** 2026-12-04.

### A matching path rested on OG-Core #801 (2026-12-04)

- **Lesson:** (method.md, A path that matches can rest on a bug) name what each tuned dial absorbs;
  after a model fix, retune the dials that touched the affected moments.
- **What happened:** the single-industry model's slow decline in the foreign-owned share (10% to 7%
  over 7 years) rested on OG-Core #801, which leaves public capital out of the capital demanded at
  the world rate and inflated the gap foreign capital follows (0.94 against 0.42 of GDP in the
  first year); its `zeta_K` (0.185), tuned in the first year, absorbed the defect. See the entry
  "zeta_K tuned to the stock can reverse the flow".
- **Evidence:** og-analysis/eth-full-stack/check_open_capital.py;
  https://github.com/PSLmodels/OG-Core/issues/801 (open).
- **When:** 2026-12-04.

### Investment gap: the data side of the financing identity (2026-12-04)

- **Lesson:** (method.md, Diagnosing a gap that will not close) put the balance of payments beside
  the national accounts, and compare government saving on one interest basis.
- **What happened:** FY2024/25 gross national saving 35.2% of GDP against investment 35.3%; current
  account -0.14% (NBE Table 5.1): investment was financed by national saving. The model's first
  year: private saving 26.3 (33.1), government saving 4.1 (2.1), current account +2.1. About 1.4 of
  the government-saving gap is the model counting real interest (domestic rate -10.5%) where the
  data count nominal. The household-saving part had been settled on 2026-11-25 ("Patience: as much
  saving as the return evidence allows").
- **Evidence:** og-analysis/eth-full-stack/accounts.py, accounts_z4.txt.
- **When:** 2026-12-04.

## og-country-calibration/references/validation-dashboard.md (2026-12-04)

### Score a multi-industry run at prices (2026-12-04)

- **Lesson:** (validation-dashboard.md, Reading the model side) with several goods, value goods,
  government consumption and infrastructure at their prices; summed quantities are meaningless.
- **What happened:** OG-ETH's `targets.py` summed `C_i` across goods: a review on #112 found the
  steady state reporting consumption at 284% of GDP; on the recalibrated model it was 208%, and
  83% at prices. The session had worked around it in a private script instead of fixing or
  flagging it. Fixed with a two-good test; single-industry results unchanged.
- **Evidence:** EAPD-DRB/OG-ETH #112 (review by @autibet, 2026-11-30; commit 90cf960).
- **When:** 2026-12-04.

### Model numbers the repo's tooling cannot produce stay out of the docs (2026-12-04)

- **Lesson:** (validation-dashboard.md, Keeping numbers in docs true to the run) use the repo's
  existing tooling; where it cannot produce a number, the number goes in the PR, and a new repo
  script needs the user's agreement.
- **What happened:** to keep model numbers in the docs from code, the session added a fit-table
  function to the repo's docs script without asking. The user reverted it: a script adds a step for
  anyone updating the calibration. No skill or repo tool scores a multi-industry run (value added,
  prices, accounts at prices); the session's fit scripts stay in og-analysis.
- **Evidence:** OG-ETH #112 history (commit amended to 69544a4).
- **When:** 2026-12-04. The skill's front page (SKILL.md, Reporting) said only that every number
  comes from code, and won over this reference in that session; both now say new code waits for
  the user (2026-12-10).

## shared/og-run-rules.md and og-solver-diagnosis (2026-12-04)

### Waiting on a run by a name pattern matched the waiting shell (2026-12-04)

- **Lesson:** (shared/og-run-rules.md; og-run, monitoring) wait on the run's process id, not on a
  pattern the waiting command
  itself contains.
- **What happened:** waits written as `until ! pgrep -f "<script or folder name>"` never ended,
  because the waiting shell's own command line matched; several waits hung and had to be killed.
- **Evidence:** og-analysis/eth-full-stack/LESSONS.md (A6).
- **When:** 2026-12-04.

### A planned fix checked statically, and a rerun stated before it is spent (2026-12-04)

- **Lesson:** (og-solver-diagnosis, Phase 4; shared/og-run-rules.md) check a proposed
  model change on saved output before building it; before a rerun after a small change, state the
  expected effect.
- **What happened:** the plan of 2026-12-02 (OG-Core #801 plus capital controls) was checked by a
  twenty-minute static recomputation and dropped (entry "zeta_K tuned to the stock can reverse the
  flow"). Later a 25-minute run was launched after a change that moved the overlay by less than
  0.01; the user stopped it, and the expected effect, stated, showed it was not needed.
- **Evidence:** og-analysis/eth-full-stack/LESSONS.md (15) and NOTES.md (step-1 paper check).
- **When:** 2026-12-04.

## og-solver-diagnosis, og-run and og-scenario-report (2026-12-07 to 2026-12-09)

All runs on Marcelo's laptop (Apple silicon, 4 performance + 6 efficiency cores, 24 GiB),
official-installer copies under ~/Projects/og-runs, OG-Core 0.25.5 at OG-ETH's pin 9d8814fb unless
noted, Dask/distributed 2026.8.0, 7 workers.

### A stall and a slowdown from Dask's memory manager (2026-12-07)

- **Lesson:** (og-solver-diagnosis, failure-taxonomy.md class O; og-run, things that bite) a hang
  with zero tasks processing at `client.scatter(p, broadcast=True)`, or a uniformly slow run, comes
  from Dask's Active Memory Manager deleting the broadcast copies; pause or turn it off.
- **What happened:** @autibet's OG-ETH run (4febfe6, Python 3.13.18) stalled over 5 minutes at the
  start of the reform's steady state, traceback at `client.scatter(p, broadcast=True)` (OG-Core
  `SS.py:285`): one parameter replica, replication pending, zero tasks processing; the parameter
  pickle was 43.14 MB and workers logged 320 purges of the same key, many on the 2-second
  ReduceReplicas cycle. In Dask (2026.8.0 and 2026.11.0) `ReduceReplicas` keeps one copy
  (hard-coded) while `scheduler.replicate` loops until it has n copies; Dask's docs for
  ReduceReplicas and `Client.scatter` state the conflict. A Dask-only probe on 2026-12-08 (7 workers,
  an 8 MB object, 25 tries) lost copies down to one in 18 of 25 tries with the manager on and in
  none with it off; Dask's `sizeof` of the parameter object was 48 bytes against 43.1 MB pickled.
  On the 7-industry example (baseline / reform seconds, same iterations 32/25): manager on 597/570
  and 600/479; off 350/262; OG-Core pausing it 367/262, results bit-identical to the run with it
  off. OG-ZAF on OG-Core master aa6c0195 with and without the pause: all 85 steady-state and 83
  transition variables identical. OG-Core's test suite with the pause: 875 passed, 1 skipped.
- **Evidence:** https://github.com/EAPD-DRB/OG-ETH/pull/112#issuecomment-7497567726;
  https://github.com/PSLmodels/OG-Core/issues/1314 and https://github.com/PSLmodels/OG-Core/pull/1316
  (both open, 2026-12-08); OG-ETH workaround in its examples, commit 7409cd3, merged with #112 on
  2026-12-08; runs in ~/Projects/og-runs/full-stack/{f1,py312-stall,t112,tnb,tnc,tamm} and
  ~/Projects/og-runs/zaf-amm/{ctl,fix}; probes re-created on 2026-12-10 in
  ~/Projects/og-runs/full-stack/testC-trace/ (amm_copies_probe.py, sizeof_check.py; results as
  recorded on 2026-12-08, not re-run).
- **When:** 2026-12-07 to 2026-12-08.

### A timing gap was mostly run-to-run noise (2026-12-08)

- **Lesson:** (og-run, Testing a code change) on a laptop the same solve varies by up to about 10%;
  repeat each side, reverse the order and read Dask's per-task metrics before putting a gap down to
  the code.
- **What happened:** a single pair of runs showed about 100 s between no broadcast and broadcast
  (453 against 350 s), first put down to task placement. Paired runs with the manager off: with
  broadcast 377, 386 and 401 s; without 422, 426 and 374 s. Household work for identical work was
  1722.9 s against 1875.9 s of thread CPU (`inner_loop`), other apps using about 25% of the CPU.
  The traced systematic cost of no broadcast was about 20–25 s per baseline (18 worker-to-worker
  parameter transfers of 5–6 s each; household types moved worker once in the first transition
  batch, adding 632 Jacobian-pattern rebuilds); the rest was noise.
- **Evidence:** ~/Projects/og-runs/full-stack/testC-trace (trace_baseline.py, analyse.py,
  route_check.py, traces and logs, cpu_rev.log).
- **When:** 2026-12-08.

### War damage to infrastructure as a path of public-capital depreciation (2026-12-09)

- **Lesson:** (og-scenario-report, Mode 1) damage to infrastructure is a `delta_g_annual` path where
  the ogcore takes one; output falls by about 1 − (1 − loss)^`gamma_g`.
- **What happened:** single-industry OG-ETH (main 66d3113) on its OG-Core pin plus the change
  (646a38eb), Dask 2026.11.0. Damage reform `delta_g_annual` = [0.02, 0.02, 0.32, 0.02] (30%
  destroyed during 2027): `K_g` 28.5% below baseline in 2028, GDP −2.7% in 2028 (+0.3% in 2027,
  anticipation), −1.7% in 2035 and −0.5% in 2050. With `gamma_g` 0.08, 0.08 × 28.5% = 2.3% but
  1 − 0.715^0.08 = 2.7%, the run's figure. Rebuild reform: `alpha_I` +0.02 for 2028–2035, public
  investment +51%, `K_g` back above baseline from 2034, GDP 0.0% in 2035; debt 20.8% of GDP against
  13.8% in 2032, the closure cutting `G` from 4.06% to 1.65% of GDP (2032) and 1.15% (2035); private
  capital −4.1% in 2032. Both reforms' steady states equal the baseline's. OG-ETH: `initial_Kg_ratio`
  0.256, infrastructure leakage 0.53, `tG1` 7. Solves: baseline 361 s, damage 241 s, rebuild 195 s.
- **Evidence:** https://github.com/PSLmodels/OG-Core/pull/1317 (open, 2026-12-09; tests 892 passed,
  1 skipped); run ~/Projects/og-runs/eth-war/v1; script ~/Projects/og-analysis/eth-war-scenario/
  (run_war.py, figure.py) with outputs in out/.
- **When:** 2026-12-09.

## og-country-calibration/references/bootstrap.md (2026-12-15)

### Bootstrap from OG-ZAF: inherited spending shares and a rand income scale

- **Lesson:** (bootstrap.md) a copy of a sibling's parameter file carries its spending shares, debt targets and income scale in the sibling's currency; replace them before the first solve, and treat an explosive debt path or a resource-constraint failure in the first runs as a sign of inherited values, not of a tolerance set too tight.
- **What happened:** OG-ETH's first parameter file was OG-ZAF's: `alpha_G` 0.241, `debt_ratio_ss` 1.2, `zeta_K` 0.9, `tau_c` 0.15 and `mean_income_data` 123,809.11, which is South African GDP per capita in rand. A November 2025 update set `alpha_T` to 0.3 and `debt_ratio_ss` to 2.0 while `alpha_G` stayed at 0.241. Issue #5 reported that `alpha_T` and `alpha_G` were too high and pushed `D/Y` very high in the time path, and issue #13 that the steady-state resource constraint failed. The same day the tolerance `RC_TPI` was loosened from 0.0001 to 0.01 (#15), and `mean_income_data` moved to 157,845 birr (#16). The spending fix came a day later in #18: `alpha_T` 0.3 → 0.05, `alpha_G` 0.241 → 0.095, `tau_c` 0.18 → 0.07, flat income-tax rates 0.25 → 0.03 (ETR) and 0.20 (MTRs). `RC_TPI` stayed at 0.01 until 0.4.0 set 0.003, when only OG-Core's period-120 population switch exceeded 1e-6. The 0.03 and 0.20 tax rates later had no documented source (issue #71).
- **Evidence:** [97dbf24](https://github.com/EAPD-DRB/OG-ETH/commit/97dbf24f04bd7423a33a84a994ceb1700b653b75) (initial file); [2a31245](https://github.com/EAPD-DRB/OG-ETH/commit/2a3124561fe3a5496964f6fa945ffb8f2f688ca2); [https://github.com/EAPD-DRB/OG-ETH/issues/5](https://github.com/EAPD-DRB/OG-ETH/issues/5); [https://github.com/EAPD-DRB/OG-ETH/issues/13](https://github.com/EAPD-DRB/OG-ETH/issues/13); [https://github.com/EAPD-DRB/OG-ETH/pull/15](https://github.com/EAPD-DRB/OG-ETH/pull/15) ([3c7d279](https://github.com/EAPD-DRB/OG-ETH/commit/3c7d27948f13269bf5f0595fb6923268eaceab0b)); [https://github.com/EAPD-DRB/OG-ETH/pull/16](https://github.com/EAPD-DRB/OG-ETH/pull/16); [https://github.com/EAPD-DRB/OG-ETH/pull/18](https://github.com/EAPD-DRB/OG-ETH/pull/18) ([c58c972](https://github.com/EAPD-DRB/OG-ETH/commit/c58c9722c6cb8afb525ff145578464f4c02c3a9b)); [https://github.com/EAPD-DRB/OG-ETH/issues/71](https://github.com/EAPD-DRB/OG-ETH/issues/71); CHANGELOG.md at 30266a8 (0.4.0, `RC_TPI` 0.01 -> 0.003).
- **When:** 2025-10 to 2025-11; 2026-11 (tolerance restored).

## og-country-calibration/references/provenance.md (2026-12-15)

### Global data sources that do not cover the country, or return an old year

- **Lesson:** (provenance.md, live-recomputed values) a cross-country API inherited from a sibling may have no data for the country or silently return the latest year it has; check coverage and the year returned for every live series before trusting the pull.
- **What happened:** OG-ETH inherited OG-ZAF's macro pulls. The World Bank Quarterly Public Sector Debt database has no Ethiopia data, so `initial_debt_ratio`, `initial_foreign_debt_ratio` and `zeta_D` needed other sources (issue #7). The IMF GFS series returned only 2002 values, so #36 made the baseline example pass `update_from_api=False`, and #63 switched the QPSD and IMF pulls off and kept only `g_y_annual` (World Bank WDI) and `gamma` (ILOSTAT) live. In November 2026 the remaining refresh was removed too, and a script looks up the latest World Bank value for whoever updates the calibration; it gives 4.70% for 2016–2025, the packaged value, where the removed refresh had returned 4.44%.
- **Evidence:** [https://github.com/EAPD-DRB/OG-ETH/issues/7](https://github.com/EAPD-DRB/OG-ETH/issues/7); [https://github.com/EAPD-DRB/OG-ETH/pull/36](https://github.com/EAPD-DRB/OG-ETH/pull/36); [https://github.com/EAPD-DRB/OG-ETH/pull/63](https://github.com/EAPD-DRB/OG-ETH/pull/63); [76b4afb](https://github.com/EAPD-DRB/OG-ETH/commit/76b4afb7545d0e43481e210071237335ea07dc03) ("No online refresh of calibration values").
- **When:** 2025-11 (issue #7); 2026-05 and 2026-07 (#36, #63); 2026-11-24 (refresh removed).

## og-country-calibration/references/households-demographics.md (2026-12-15)

### A new OG-Core demographic convention: regenerate, and check the new seeds are the country's

- **Lesson:** (households-demographics.md; solving-tuning.md, derived parameters regenerate together) when OG-Core changes the shape or timing of the demographic arrays, regenerate the packaged JSON under the new version and check that every new parameter came from the country's data rather than OG-Core's defaults.
- **What happened:** ogcore 0.16.3 shifted `omega`, `g_n`, `imm_rates` and `rho` by one period and added the seeds `g_n_preTP`, `imm_rates_preTP` and `rho_preTP`. #63 reported that a baseline built under the older ogcore lacks the seeds, which then fall back to OG-Core's defaults (another country's), and no longer satisfies the resource constraint; it regenerated the JSON and checked the seeds against OG-Core's defaults. For demographics by income group, #75 reshaped `omega`, `rho` and `imm_rates` to (400, 80, 7), added `income_percentiles` to both `get_pop_objs` calls and summed `omega_SS` over `J` before `get_e_interp`; the PR's test plan was left unchecked because it depended on an unmerged OG-Core branch. OG-ETH later dropped the one-dimensional age weights, and `get_e_interp` now asserts (S, J) weights; OG-ZAF normalises `e` by the joint weights and tests it (ZAF.md, "Earnings normalised by joint age-income weights once demographics vary by group").
- **Evidence:** [https://github.com/EAPD-DRB/OG-ETH/pull/63](https://github.com/EAPD-DRB/OG-ETH/pull/63); [https://github.com/EAPD-DRB/OG-ETH/pull/75](https://github.com/EAPD-DRB/OG-ETH/pull/75); [a84fa76](https://github.com/EAPD-DRB/OG-ETH/commit/a84fa764db9a3f69fb84215ca5470714a3c6ce0c) (1-D age weights removed); `ogeth/income.py` at 30266a8 (`get_e_interp`).
- **When:** 2026-07 (ogcore 0.16.3); 2026-08 (demographics by `J`); 2026-11.

## og-country-calibration/references/solving-tuning.md (2026-12-15)

### A Python floor below ogcore's kept the lock off the current ogcore

- **Lesson:** (solving-tuning.md, the environment) keep `requires-python` at or above ogcore's floor; a lower floor splits the lock, and the bot that should keep ogcore current stops proposing it.
- **What happened:** after the move to uv (#43) the committed `uv.lock` pinned ogcore 0.15.13 while 0.16.1 was out (#51 proposed removing the lock; #52 kept it with Dependabot instead). OG-ETH then still declared Python 3.11 or newer while ogcore 0.16.3 needs 3.12, so the lock split into an old ogcore for 3.11 and 0.16.3 for 3.12, and Dependabot offered no 0.16.3 bump although OG-IDN, already at 3.12, got one. #62 raised the floor to 3.12 and relocked one ogcore. #81 found that `pip install ogeth` on Python 3.11 silently installed ogeth 0.1.0 with ogcore 0.16.1, and removed the pip path from the README.
- **Evidence:** [https://github.com/EAPD-DRB/OG-ETH/pull/43](https://github.com/EAPD-DRB/OG-ETH/pull/43); [https://github.com/EAPD-DRB/OG-ETH/pull/51](https://github.com/EAPD-DRB/OG-ETH/pull/51); [https://github.com/EAPD-DRB/OG-ETH/pull/52](https://github.com/EAPD-DRB/OG-ETH/pull/52); [https://github.com/EAPD-DRB/OG-ETH/pull/62](https://github.com/EAPD-DRB/OG-ETH/pull/62); [https://github.com/EAPD-DRB/OG-ETH/pull/81](https://github.com/EAPD-DRB/OG-ETH/pull/81).
- **When:** 2026-05 to 2026-07.

## og-multi-industry-calibration/references/inputs.md (2026-12-15)

### Budget shares from the household columns, not from total minus a row

- **Lesson:** (inputs.md, budget shares) compute `alpha_c` from the household consumption columns of the SAM only, and read the SAM so that only value cells become numbers.
- **What happened:** OG-ETH computed `alpha_c` as each commodity's total minus a row, which counted government, investment and intermediate use as household consumption. #34 changed it to sum only the ten household columns, matching OG-IDN and OG-PHL, and to read the packaged SAM from `ogeth/data/` so offline runs work. #38 fixed the reader: a `fillna(0)` over the whole table tried to put zeros into the label columns and raised dtype errors on the IFPRI SAM, so only value columns are now converted and filled.
- **Evidence:** [https://github.com/EAPD-DRB/OG-ETH/pull/34](https://github.com/EAPD-DRB/OG-ETH/pull/34); [https://github.com/EAPD-DRB/OG-ETH/pull/38](https://github.com/EAPD-DRB/OG-ETH/pull/38).
- **When:** 2026-05.

## og-country-calibration/references/validation-dashboard.md (2026-12-15)

### Tests removed to turn CI green, and the untested function broke

- **Lesson:** (validation-dashboard.md; calibration-pr.md) fix or mark a failing test rather than delete it; the code it covered is the code that breaks next.
- **What happened:** when GitHub Actions were added, the format check failed and stopped the other jobs. #12 fixed the formatting and removed `tests/test_income.py` and `tests/test_input_output.py` (174 lines). Six months later the calibration broke because `income.get_e_interp` was called with the wrong arguments (#30), and issue #39 asked for a test of `get_e_interp` "so that errors don't slip through". Issue #71 found `ogeth/labor.py` reading South African QLFS files that are not in the repo and a test importing a module, `ogeth.estimate_chi_n`, that does not exist. Income tests came back with the September 2026 earnings calibration; at 30266a8 the repo has tests for income, the demographic gradients, family transfers, initial wealth, input-output, the baseline update, the example run and an import smoke test, and `labor.py` no longer reads QLFS files.
- **Evidence:** [https://github.com/EAPD-DRB/OG-ETH/pull/12](https://github.com/EAPD-DRB/OG-ETH/pull/12) ([00bb420](https://github.com/EAPD-DRB/OG-ETH/commit/00bb42079e14ded7cbeb0f15a4ede9d2d2706cc7)); [https://github.com/EAPD-DRB/OG-ETH/pull/30](https://github.com/EAPD-DRB/OG-ETH/pull/30); [https://github.com/EAPD-DRB/OG-ETH/issues/39](https://github.com/EAPD-DRB/OG-ETH/issues/39); [https://github.com/EAPD-DRB/OG-ETH/issues/71](https://github.com/EAPD-DRB/OG-ETH/issues/71); `tests/` at 30266a8.
- **When:** 2025-11 (removed); 2026-05 (break); 2026-07 (issue #71); 2026-09 (tests back).
