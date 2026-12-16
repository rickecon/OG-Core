<!-- Copied from EAPD-DRB/Model-tools docs/og-lessons/ZAF.md (b9c3ead) with additions made in OG-Core on 2026-12-15.
     Edit here, then copy the lessons folder to og-multi-industry-calibration
     (see .claude/skills/README.md). -->

# South Africa (ZAF): lessons behind the OG skills

What happened behind lessons in the OG skills (og-country-calibration,
og-multi-industry-calibration, og-solver-diagnosis, og-run). The skills teach the method; these
are one country's numbers, kept here so the skills stay general. They record what was true when
written; check the country repo before relying on any of them. Do not copy them into another
country's calibration.

Most ZAF work sits on two open PRs that had not merged when this file was written (2026-10-19):
[EAPD-DRB/OG-ZAF#135](https://github.com/EAPD-DRB/OG-ZAF/pull/135) (single-industry refresh,
branch `feature/single-industry-refresh`, head 8292bbe) and
[EAPD-DRB/OG-ZAF#142](https://github.com/EAPD-DRB/OG-ZAF/pull/142) (multi-industry M=8, branch
`feature/multi-industry-calibration`, head 571376e, stacked on #135). Upstream `main` (cc357bb)
still ships the old calibration. (2026-11-25: upstream main at 9259d22, 2026-10-29, ships the
refreshed single-industry calibration; entries citing it say so.)

Contents (by the skill file each entry backs; search a file for its `###` headings)
- og-country-calibration/SKILL.md
- og-country-calibration/references/macro-open-economy.md
- og-country-calibration/references/fiscal-consistency.md
- og-country-calibration/references/taxes-informality.md
- og-country-calibration/references/calibration-pr.md
- og-country-calibration/references/households-demographics.md
- og-country-calibration/references/provenance.md
- og-country-calibration/references/validation-dashboard.md
- og-multi-industry-calibration/references/data.md
- og-multi-industry-calibration/references/structure.md
- og-multi-industry-calibration/references/inputs.md
- og-multi-industry-calibration/references/alignment.md
- og-solver-diagnosis/references/failure-taxonomy.md
- og-country-calibration/references/solving-tuning.md

## og-country-calibration/SKILL.md

### Calibrating an OG-Core country model: country tags are provenance

- **Lesson:** a country tag records where a lesson was learned, not which country it applies to.
- **What happened:** this tag is the reading rule itself; `[ZAF]` appears only as an example of a
  tag. There is no ZAF case behind it.
- **Evidence:** not applicable (no lesson to back).
- **When:** 2026-10.

## og-country-calibration/references/macro-open-economy.md

### world_int_rate_annual: say which rule you applied to a sub-investment-grade sovereign

- **Lesson:** a sub-investment-grade but not distressed sovereign sits between the "risk-free plus
  spread" and "leave it at the benchmark" rules; check the sign of `K_f` after setting the rate,
  and say which rule you used.
- **What happened:** South Africa is rated BB/Ba2. ZAF used the open-economy rule: 4% risk-free
  plus the Treasury's 2.26pp sovereign premium, so `world_int_rate_annual` went 0.04 → 0.063, with
  USD bond spreads (2.2–2.6pp) and Damodaran's Ba2 spread as cross-checks. At that rate the solved
  steady state had a mildly negative foreign capital share, `K_f/K` = −4.4%, which the commit read
  as consistent with South Africa's positive net IIP. The later docs keep the rate and the reason
  but no longer report `K_f/K`.
- **Evidence:** [af9dd75](https://github.com/EAPD-DRB/OG-ZAF/commit/af9dd757d0aa26fb9b0b219d0a6ab72de7d927cb)
  (CHANGELOG at that commit gives the −4.4%);
  [macro.md at 8292bbe](https://github.com/EAPD-DRB/OG-ZAF/blob/8292bbe4b32e7630d1ddbc5a63606b5fc1962f42/docs/book/content/calibration/macro.md)
  ("World interest rate"); [OG-ZAF#135](https://github.com/EAPD-DRB/OG-ZAF/pull/135).
- **When:** 2026-07 (ogcore 0.16.3).

### g_y_annual: g_y consistent with the debt anchor

- **Lesson:** `g_y` must match the growth the `debt_ratio_ss` anchor assumes; for a stabilization
  plan built on a recovery, use that recovery's growth less `g_n`, not the stagnant realized window.
- **What happened:** the realized-window `g_y` was 0.0059 (about 0.6%). The 0.765 debt target comes
  from the 2026 Budget Review plan, which, like the IMF Article IV, assumes about 1.8% medium-term
  growth. ZAF set `g_y_annual` = 0.014 (1.8% − `g_n` ≈ 0.42%), a rise of about 0.8pp. The docs call
  the 0.6% pairing the IMF's pessimistic scenario, in which debt drifts toward 84% of GDP.
- **Evidence:** [ebbfdf7](https://github.com/EAPD-DRB/OG-ZAF/commit/ebbfdf798a5041bbc590785abafe33065ac3f3af)
  (JSON 0.005947 → 0.014);
  [macro.md at 8292bbe](https://github.com/EAPD-DRB/OG-ZAF/blob/8292bbe4b32e7630d1ddbc5a63606b5fc1962f42/docs/book/content/calibration/macro.md)
  ("Economic Assumptions"); [OG-ZAF#135](https://github.com/EAPD-DRB/OG-ZAF/pull/135).
- **When:** 2026-07 (ogcore 0.16.3).

### r_gov base wedge: effective r_gov levels (also PHL)

- **Lesson:** keep the LMWW slope but re-anchor `r_gov_shift` so the steady-state `r_gov` equals the
  country's effective real rate on its debt stock.
- **What happened:** the raw LMWW intercept (`mu_d` = 0.0338) implied a steady-state `r_gov` of about
  4.3% real. The Treasury's effective rate is 7.1% nominal (debt service ÷ gross loan debt),
  deflated by about 3.4% to about 3.7% real, so the LMWW level over-predicted by about 0.6pp. ZAF
  kept `r_gov_scale` = 0.24485, re-anchored `mu_d` to 0.0254, and folded it with the premium
  centring into `r_gov_shift` = −0.0488. The docs reject the ~5% real 10-year new-issue yield as the
  wrong (marginal) rate. Exemplar values: ZAF ~3.7%, PHL ~2.0% (see PHL.md).
- **Evidence:** [ebbfdf7](https://github.com/EAPD-DRB/OG-ZAF/commit/ebbfdf798a5041bbc590785abafe33065ac3f3af);
  [macro.md at 8292bbe](https://github.com/EAPD-DRB/OG-ZAF/blob/8292bbe4b32e7630d1ddbc5a63606b5fc1962f42/docs/book/content/calibration/macro.md)
  ("Re-anchoring the level to South Africa's data"); [OG-ZAF#135](https://github.com/EAPD-DRB/OG-ZAF/pull/135).
- **When:** 2026-07 (ogcore 0.16.3).

### Initial household wealth: household balance-sheet wealth ratios (also PHL, ETH)

- **Lesson:** cross-check the capital-side initial wealth ratio against a household balance-sheet
  ratio, which usually runs lower for emerging markets.
- **What happened:** an OG-Core documentation table of household wealth ÷ GDP lists South Africa at
  256.2% (US$1.03T ÷ US$0.401T, 2024), with Philippines 250.2% and Ethiopia 169.5%. ZAF itself has
  not calibrated initial wealth: no ZAF branch sets `initial_wealth_ratio`. Note that the table is
  not on OG-Core `master` (81f4549, checked 2026-10-19). It was added in PR #1220 (closed) and is
  carried by open PR #1250, so the skill's "OG-Core's own documentation tabulates these" is true
  only of an unmerged PR.
- **Evidence:** [PSLmodels/OG-Core#1250](https://github.com/PSLmodels/OG-Core/pull/1250)
  ([calibration.md at its head 5118f34](https://github.com/PSLmodels/OG-Core/blob/5118f343cdd1a8a02feadc16d229437f345e72e6/docs/book/content/theory/calibration.md));
  [PSLmodels/OG-Core#1220](https://github.com/PSLmodels/OG-Core/pull/1220)
  ([70eeb8f](https://github.com/PSLmodels/OG-Core/commit/70eeb8f06d9fbd6a36411d9f5fde1a667923aa1c)).
- **When:** 2026-09 (table first written); 2026-10 (PR #1250 open).

### Capital stock: a PPP stock with national-price depreciation

- **Lesson:** keep the capital stock, depreciation and investment on one price basis (current national prices); judge an implausible return by checking the capital share (resource rents, product taxes), depreciation's basis and pre- versus after-tax returns before changing the basis.
- **What happened:** OG-ZAF main targets private K/Y 2.80 from PWT 11.0 at current PPPs (3.82 total, less the government's 26.7 percent) and sets `delta_annual` to private CFC at domestic prices over that stock (0.0405). On one consistent basis the national-price ratio is 2.42 (1.77 private) and depreciation 0.064. The docs reject the national-price ratio because it implies a 15–20 percent return while the PPP ratio's 11 percent matches PWT's `irr` (12 percent); but `irr` is pre-tax, excludes resource rents and is computed on stocks at national prices, and with PWT's labour share and the SARB's CFC the national-price stock gives about 13 percent. The PPP match rested on offsetting errors.
- **Evidence:** OG-ZAF upstream/main 9259d22, `docs/book/content/calibration/firms.md` (capital stock section), `ogzaf/targets.py`; PWT 11.0; review notes 2026-11-25 (og-analysis/skill-review/zaf_exemplar.md, local).
- **When:** 2026-11-25 (review of the October 2026 calibration).

### r_gov: where the slope came from, and why a live recompute undoes the level

- **Lesson:** (macro-open-economy.md, the interest rate on government debt) when no corporate-yield data exist for the country, an emerging-market estimate of the corporate-sovereign link can replace US data; keep the packaged values off the live path once the level has been re-anchored.
- **What happened:** the first `macro_params.py` estimated `r_gov_shift` and `r_gov_scale` from US corporate and sovereign yields on FRED, because corporate yields for South Africa are only sold by paid sources. Issue #22 called the US system a poor proxy and proposed an IMF working paper on 46 emerging economies, whose quadratic fit (corporate = 8.199 − 2.975 sov + 0.478 sov²) is inverted by a linear regression of sovereign on corporate yields; PR #24 implemented it. That inversion gives the slope 0.24485 and an intercept of 0.03377. The intercept was later re-anchored to the Treasury's effective rate, first to 0.0254 on #135 and then to 0.0100 in 0.3.0, where the return on capital is 11.0% and the raw intercept would put `r_gov` near 6.1% real. The docs now say `get_macro_params` does not recompute these values, because a recompute would restore the raw intercept and undo the premium centring.
- **Evidence:** [OG-ZAF#21](https://github.com/EAPD-DRB/OG-ZAF/issues/21), [OG-ZAF#22](https://github.com/EAPD-DRB/OG-ZAF/issues/22), [OG-ZAF#24](https://github.com/EAPD-DRB/OG-ZAF/pull/24), [OG-ZAF#114](https://github.com/EAPD-DRB/OG-ZAF/pull/114); [macro.md at 9259d22](https://github.com/EAPD-DRB/OG-ZAF/blob/9259d221cf9554f518e96ad2c400bf3954ca986a/docs/book/content/calibration/macro.md) ("Re-anchoring the level to South Africa's data").
- **When:** 2022-12 to 2023-01 (slope); 2026-10 (level 0.0100, ogcore 0.22.0).

### Debt-elastic premium: a centred square has no slope at the target

- **Lesson:** (macro-open-economy.md, the debt-elastic premium) a premium of the form `DY2 × (D/Y − target)²` is flat at the target and rises when debt falls below it; compare its slope, not its level, with spread-to-debt estimates.
- **What happened:** OG-ZAF 0.3.0 sets `r_gov_DY2` = 0.04 and `r_gov_DY` = −0.0612 around a 0.765 target, copied from OG-PHL. The docs give the premium's level (about 7 basis points at `D/Y` = 0.9, 22 at 1.0) beside a cited range of 4–8 basis points per percentage point of debt. The audit in issue #196 computed the slope at `D/Y` = 0.9 as 1.08 basis points per point, and noted the same penalty charges a premium when debt is below the target, so it is not a monotone spread-to-debt relationship.
- **Evidence:** [macro.md at 9259d22](https://github.com/EAPD-DRB/OG-ZAF/blob/9259d221cf9554f518e96ad2c400bf3954ca986a/docs/book/content/calibration/macro.md) ("Debt-elastic sovereign premium"); [OG-ZAF#196](https://github.com/EAPD-DRB/OG-ZAF/issues/196) ("Sovereign risk").
- **When:** 2026-10 (set); 2026-11-13 (audit).

### Foreign-owned capital: the gross IIP share as an upper bound

- **Lesson:** (macro-open-economy.md, `zeta_K`) when `zeta_K` comes from an openness index, check the solved foreign-owned share against the IIP, say whether the IIP figure is gross or net and what it includes, and name what the single foreign-capital stock cannot hold.
- **What happened:** with `zeta_K` = 0.16 (Chinn-Ito) the 0.3.0 steady state holds 21.1% of private capital in foreign hands. The docs compare it with inward direct-investment equity (22.7% of GDP) plus portfolio equity (34.8%) over private capital of 2.80 times GDP, 20.5%, and call that an upper bound because portfolio equity includes dual-listed companies whose capital is abroad; direct investment alone gives 8%. (In July, at a 4% world rate, the share had been −4.4%; see "world_int_rate_annual".) The model's trade surplus is 5.7% of GDP against 1.9% measured, because it pays the return on foreign-owned capital while South Africa also earns on foreign assets of 135% of GDP. The audit in issue #196 added that gross equity at market value is not directly comparable with OG-Core's residual foreign physical capital, and that Chinn-Ito is not a measured financing share.
- **Evidence:** [macro.md at 9259d22](https://github.com/EAPD-DRB/OG-ZAF/blob/9259d221cf9554f518e96ad2c400bf3954ca986a/docs/book/content/calibration/macro.md) (`zeta_K` paragraph and steady-state table); [OG-ZAF#185](https://github.com/EAPD-DRB/OG-ZAF/pull/185); [OG-ZAF#196](https://github.com/EAPD-DRB/OG-ZAF/issues/196) ("External accounts").
- **When:** 2026-10 (ogcore 0.22.0); 2026-11-13 (audit).

### Productivity: a fitted Z path is a scenario, not a test

- **Lesson:** (macro-open-economy.md, growth) when the first decades should grow more slowly than `g_y`, a time path of `Z` can carry the gap; document the target path as an assumption, because a model fitted to it cannot then be scored against it.
- **What happened:** OG-ZAF 0.3.0 keeps `g_y_annual` = 0.014 (PWT output per worker, 1994–2019) and adds `Z` falling from 1.083 in 2025 to 1 in the steady state. The 25 annual "drags" in `ogzaf/productivity.py` are fitted so output per hour follows the average of two paths: a rule starting from 1.1% recent growth with the shortfall shrinking 11.35% a year (cross-country persistence, Pritchett and Summers 2014) and the OECD long-term baseline capped at 1.44%. IMF, SARB and Treasury forecasts were not used: the IMF's five-year-ahead forecasts for South Africa overshot every outturn from 2008 to 2019, by 2.1 points a year on average. The PR reports the fit ("on the baseline path every year"); the audit in issue #196 pointed out that this fit is in-sample and that output per worker, output per hour and TFP are different objects.
- **Evidence:** [ogzaf/productivity.py at 9259d22](https://github.com/EAPD-DRB/OG-ZAF/blob/9259d221cf9554f518e96ad2c400bf3954ca986a/ogzaf/productivity.py); [OG-ZAF#185](https://github.com/EAPD-DRB/OG-ZAF/pull/185); [OG-ZAF#196](https://github.com/EAPD-DRB/OG-ZAF/issues/196) (finding 4).
- **When:** 2026-10; 2026-11-13 (audit).

### Initial household wealth: set to the capital stock, not the balance sheet (0.3.0)

- **Lesson:** (macro-open-economy.md, initial household wealth) when households can hold only domestic capital and bonds, a balance-sheet wealth ratio that includes foreign assets overstates what they start with.
- **What happened:** OG-ZAF 0.3.0 sets `initial_wealth_ratio` = 2.7907 so private capital is 2.80 times GDP in 2025. The SARB household balance sheet gives 2.97, but that counts foreign assets held through pension funds and unit trusts, which the model's households cannot hold. (The earlier entry "Initial household wealth: household balance-sheet wealth ratios" records that ZAF had not set the parameter before this release.)
- **Evidence:** [macro.md at 9259d22](https://github.com/EAPD-DRB/OG-ZAF/blob/9259d221cf9554f518e96ad2c400bf3954ca986a/docs/book/content/calibration/macro.md) (initial wealth paragraph); [CHANGELOG.md at 9259d22](https://github.com/EAPD-DRB/OG-ZAF/blob/9259d221cf9554f518e96ad2c400bf3954ca986a/CHANGELOG.md) (0.3.0); [OG-ZAF#185](https://github.com/EAPD-DRB/OG-ZAF/pull/185).
- **When:** 2026-10.

## og-country-calibration/references/fiscal-consistency.md

### Fiscal consistency: the budget must balance at the debt target (proven by TPI simulations)

- **Lesson:** `alpha_G`, `alpha_T`, actual revenue and `debt_ratio_ss` must satisfy one budget
  identity, or the transition blows up while the steady state looks fine.
- **What happened:** switching ZAF's flat PIT to a progressive form (HSV and GS both) made the
  baseline transition diverge: debt ran away with the debt-elastic premium on, while flat PIT was
  stable. Anderson (ogcore 0.16.4) and heavy damping both failed, so it was a real runaway. The
  cause: `alpha_G + alpha_T` ≈ 27% of GDP against correct revenue of ≈ 24%. Two over-collecting
  taxes had masked it: a flat PIT raising ~16% of GDP against an actual ~10%, and a spurious
  `tau_bq` = 0.2 raising 3.9% of GDP (estate duty is ~0.1%; the docs already said zero). With
  `tau_bq` = 0, `tau_c` 0.15 → 0.18, CIT adjusted to 4.5% of GDP and `alpha_G` 0.233 → 0.19, the
  full example converged and debt settled on 0.765.
- **Evidence:** [ebbfdf7](https://github.com/EAPD-DRB/OG-ZAF/commit/ebbfdf798a5041bbc590785abafe33065ac3f3af);
  [OG-ZAF#135](https://github.com/EAPD-DRB/OG-ZAF/pull/135) ("Why the fiscal reconciliation");
  [macro.md at 8292bbe](https://github.com/EAPD-DRB/OG-ZAF/blob/8292bbe4b32e7630d1ddbc5a63606b5fc1962f42/docs/book/content/calibration/macro.md)
  ("Fiscal consistency"); session notes, local file
  the author's working notes (zaf-tax-informality, unpublished).
- **When:** 2026-07 (ogcore 0.16.3 and 0.16.4).

### The budget identity: alpha_I is a placeholder on OG-ZAF main

- **Lesson:** check that `alpha_I` itself is sourced before using it in the identity.
- **What happened:** OG-ZAF ships `alpha_I` = 0.0003 (0.03% of GDP of public investment). It has
  been in the JSON since the file was first added in 2022, no doc or code gives a source, and
  neither open PR changes it. OG-Core's own default is 0.0.
- **Evidence:** [ogzaf_default_parameters.json at cc357bb](https://github.com/EAPD-DRB/OG-ZAF/blob/cc357bbb63a6d8e44aa8b2940330b55cd33bcf45/ogzaf/ogzaf_default_parameters.json)
  (`alpha_I`); first added in [a65b74f](https://github.com/EAPD-DRB/OG-ZAF/commit/a65b74f19e7df9925374c43cf29ee1d862d974ab);
  unchanged at [8292bbe](https://github.com/EAPD-DRB/OG-ZAF/commit/8292bbe4b32e7630d1ddbc5a63606b5fc1962f42)
  and [571376e](https://github.com/EAPD-DRB/OG-ZAF/commit/571376efe3149050d354a1bd6af0147aff4e1fc5).
- **When:** checked 2026-10-19 (upstream main cc357bb).

### The budget identity: frame the residual honestly

- **Lesson:** name the gap between model `G/Y` and observed spending as the consolidation the
  stable-debt steady state embeds.
- **What happened:** with `r_gov` ≈ 3.7% and `g` ≈ 1.8%, `pb*` ≈ 1.4% of GDP, so consistent primary
  spending is ~22.5% of GDP and `alpha_G` = 0.19, below actual general-government consumption of
  ~0.21. The docs describe the steady state as the sustainable, post-consolidation state the Budget
  Review is steering toward, not current policy. The steady state runs a 1.5% primary surplus,
  against 1.4% needed to stabilize and 2.3% targeted by 2028/29. The docs also note the debt is ~90%
  rand-denominated and rollable, so the stable-debt state is a modelling device, not a solvency
  claim. (The `alpha_I` identity and the consolidation-gap framing come from PHL.)
- **Evidence:** [macro.md at 8292bbe](https://github.com/EAPD-DRB/OG-ZAF/blob/8292bbe4b32e7630d1ddbc5a63606b5fc1962f42/docs/book/content/calibration/macro.md)
  ("Government expenditures", "Fiscal consistency", "Steady-state validation");
  [OG-ZAF#135](https://github.com/EAPD-DRB/OG-ZAF/pull/135).
- **When:** 2026-07.

### A hot interest-growth differential forces spending too low

- **Lesson:** if the model's `r_gov − g` exceeds the country's, `pb*` is inflated and consistent
  spending is too low; check both legs.
- **What happened:** both legs were off on ZAF. The LMWW level put `r_gov` near 4.3% against the
  actual ~3.7%, and the realized `g_y` of ~0.6% understated the ~1.8% growth the debt plan assumes.
  Re-anchoring `r_gov` and moving `g_y` to 0.014 brought `r_gov − g` to about 1.9pp. During the work,
  before that refinement, the notes record that holding debt at 0.765 needed a ~2.6% primary
  surplus; after it, `pb*` was ~1.4% and `alpha_G` could sit at 0.19.
- **Evidence:** [ebbfdf7](https://github.com/EAPD-DRB/OG-ZAF/commit/ebbfdf798a5041bbc590785abafe33065ac3f3af);
  [OG-ZAF#135](https://github.com/EAPD-DRB/OG-ZAF/pull/135) (`r_gov−g ≈ 1.9pp`); local file
  the author's working notes (zaf-tax-informality, unpublished)
  (the 2.6% figure).
- **When:** 2026-07.

### Opening debt: a previous-year stock needs the current year's GDP

- **Lesson:** (fiscal-consistency.md) when the model's first year is a fiscal year and the debt figure is the stock at the end of the year before, convert the ratio to the first year's GDP before setting `initial_debt_ratio` or scoring the path.
- **What happened:** OG-ZAF reads model 2025 as FY2025/26 and sets `initial_debt_ratio` = 0.770, the Treasury's end-FY2024/25 ratio. The audit in issue #196 noted OG-Core sets `D_0` = 0.770 × `Y_0`, so the stock needs the current-year denominator: with fiscal-year GDP of R7,396.0bn and R7,787.3bn (MTBPS 2026), 0.770 × 7396.0/7787.3 = 0.73131, about 3.87 points of GDP lower. Later path comparisons repeat the shift. The audit kept the opening stock exogenous and did not propose forcing later debt to a forecast.
- **Evidence:** [OG-ZAF#196](https://github.com/EAPD-DRB/OG-ZAF/issues/196) (finding 2); [examples/validate_fiscal_path.py at 9259d22](https://github.com/EAPD-DRB/OG-ZAF/blob/9259d221cf9554f518e96ad2c400bf3954ca986a/examples/validate_fiscal_path.py).
- **When:** 2026-11-13 (audit of 9259d22).

### The fiscal path: the plan's first years, then the budget rule, without planned consolidation

- **Lesson:** (fiscal-consistency.md, the baseline and the plan) a short `alpha_G` path can put the first years on the government's adopted primary balance, with the budget rule taking over after the plan's window; leave planned but unlegislated surpluses out of the baseline and say so.
- **What happened:** OG-ZAF 0.3.0 sets `alpha_G` = [0.1896, 0.1866, 0.1900]: the first two values give primary balances of 1.34% and 1.69% of GDP against the Treasury's 1.3% and 1.6%, and the third holds about 1.4%. From 2030 the rule (`tG1` = 5, `rho_G` = 0.1) closes a tenth of the gap to the 76.5% target each year, and spending steps up 0.6% of GDP that year. Debt stays near 77% rather than falling, because the baseline does not assume the planned rise in the surplus to 2.0–3.0%. The same release replaced the 120% debt target inherited from the template (issue #70) and set `alpha_I` = 0.0242 from general government investment (the 0.0003 placeholder is recorded in "The budget identity: alpha_I is a placeholder on OG-ZAF main"); public corporations' investment stays in private capital.
- **Evidence:** [macro.md at 9259d22](https://github.com/EAPD-DRB/OG-ZAF/blob/9259d221cf9554f518e96ad2c400bf3954ca986a/docs/book/content/calibration/macro.md) ("Public investment", "Government expenditures"); [OG-ZAF#185](https://github.com/EAPD-DRB/OG-ZAF/pull/185) (fit table); [OG-ZAF#70](https://github.com/EAPD-DRB/OG-ZAF/issues/70).
- **When:** 2026-10 (ogcore 0.22.0).

## og-country-calibration/references/taxes-informality.md

### Progressive-fit recipe (GS): a documented lift of φ0 above the statutory top rate

- **Lesson:** anchor `φ0` at the statutory top marginal rate; if tuning `φ2` cannot reach
  collections, a small, documented lift of `φ0` is the fallback.
- **What happened:** ZAF's statutory top rate is 45%. The session notes record that with `φ0` =
  0.45 PIT reached about 9.7% of GDP against a 10.1% target, so `φ0` went to 0.464. The tax chapter
  says the rate was "lifted slightly so PIT hits its revenue target". The 2026-10-19 generalisation
  pass first flagged 0.464 as a possible error; the check that day found the lift is deliberate and
  documented, and the skill now names it as a fallback. Upstream `main` still ships linear taxes.
- **Evidence:** [taxes.md at 571376e](https://github.com/EAPD-DRB/OG-ZAF/blob/571376efe3149050d354a1bd6af0147aff4e1fc5/docs/book/content/calibration/taxes.md);
  [tests/test_default_parameters.py at 571376e](https://github.com/EAPD-DRB/OG-ZAF/blob/571376efe3149050d354a1bd6af0147aff4e1fc5/tests/test_default_parameters.py)
  (pins `[0.464, 1.39288, 1.5314e-08]`); local file
  the author's working notes (zaf-tax-informality, unpublished) (the 9.7%).
- **When:** 2026-07 (set); 2026-10-19 (checked).

### Progressive-fit recipe (GS): tune φ2 to collections (also PHL)

- **Lesson:** fit `φ1` to the schedule's shape and tune `φ2` in-model to the PIT/GDP collections
  target; the effective-rate and informality wedge enters through `φ2`.
- **What happened:** ZAF's GS parameters are `φ0` = 0.464, `φ1` = 1.39288 (fit to the SARS 2025/26
  schedule net of the primary rebate) and `φ2` tuned so PIT collects 10.1% of GDP, with top MTR 45%
  statutory. `φ2` was 1.434e-8 at first. After review on #135 set `income_tax_filer` = 0 for the
  bottom two income groups (8.3m above the threshold against 16.8m employed), `φ2` was re-tuned to
  1.5314e-8 so the five paying groups still raise 10.1%. The resulting ETR is ~21% at R500,000 and
  38% at R2,000,000, against 20% and 36% on the SARS schedule.
- **Evidence:** [ebbfdf7](https://github.com/EAPD-DRB/OG-ZAF/commit/ebbfdf798a5041bbc590785abafe33065ac3f3af)
  (`φ2` 1.434077e-08); [bdf0687](https://github.com/EAPD-DRB/OG-ZAF/commit/bdf0687133b6d127a73995f588c02ff011441381)
  (re-tune to 1.5314e-08); review comment on [OG-ZAF#135](https://github.com/EAPD-DRB/OG-ZAF/pull/135)
  (jdebacker, 2026-07-20); [taxes.md at 571376e](https://github.com/EAPD-DRB/OG-ZAF/blob/571376efe3149050d354a1bd6af0147aff4e1fc5/docs/book/content/calibration/taxes.md).
- **When:** 2026-07 (ogcore 0.16.3).

### Progressive-fit recipe (HSV): HSV fit, before the GS switch

- **Lesson:** for HSV, fit τ to the schedule's shape and tune λ to collections; use HSV only where
  a bottom-end subsidy is harmless.
- **What happened:** ZAF first fit HSV. The original skill text, written during that session,
  records τ ≈ 0.14 tracking the SARS 2025/26 schedule (ETR 6 → 21 → 35% across the range, MTR 18 →
  45%). HSV's mildly negative ETR below the threshold drained early-transition revenue and, with the
  debt-elastic premium, helped push the transition into a debt runaway; GS with the same targets
  converged. HSV never reached a committed OG-ZAF parameter file, so the τ value has no repo trace.
- **Evidence:** original skill text in Model-tools
  [29cbdb9](https://github.com/EAPD-DRB/Model-tools/commit/29cbdb91e40c0e8ed23a889417aed6801a0127b4)
  (og-country-calibration, "HSV recipe"); [taxes.md at 571376e](https://github.com/EAPD-DRB/OG-ZAF/blob/571376efe3149050d354a1bd6af0147aff4e1fc5/docs/book/content/calibration/taxes.md)
  (why GS over HSV); local file
  the author's working notes (zaf-tax-informality, unpublished).
- **When:** 2026-07.

### Every instrument to collections: six taxes and the bases they land on

- **Lesson:** (taxes-informality.md, every rate is an effective rate) tune each tax to its own collections and write down which real taxes each model instrument carries; matching receipts does not make the model's base the real base.
- **What happened:** OG-ZAF 0.3.0 tunes six instruments to 2025 collections, each within 0.01 points of GDP: GS income tax 10.15%; `tau_c` 0.1586 for all consumption taxes (VAT, fuel levy, excise, customs and other indirect taxes, 9.87%) less the 0.95% paid to other SACU members, 8.92%; `adjustment_factor_for_cit_receipts` 0.7385 for CIT plus dividends tax, 5.02%; `tau_payroll` 0.0127 for the skills levy and UIF, 0.67%; the wealth tax (`h_wealth` = `m_wealth` = 1, `p_wealth` 0.0073) for municipal rates, transfer duty and securities transfer tax, 1.61%; and `tau_bq` 0.00995 for estate duty and donations tax, 0.08% (the 20% statutory rate would collect about 2% of GDP on the model's bequests). The audit in issue #196 noted that property taxes become a tax on all household net wealth, that dividends tax moves with a CIT reform, and that one `tau_c` bundles very different taxes, so policy experiments on those instruments need a bridge to the statutory reform.
- **Evidence:** [taxes.md at 9259d22](https://github.com/EAPD-DRB/OG-ZAF/blob/9259d221cf9554f518e96ad2c400bf3954ca986a/docs/book/content/calibration/taxes.md); [CHANGELOG.md at 9259d22](https://github.com/EAPD-DRB/OG-ZAF/blob/9259d221cf9554f518e96ad2c400bf3954ca986a/CHANGELOG.md) (0.3.0); [OG-ZAF#185](https://github.com/EAPD-DRB/OG-ZAF/pull/185); [OG-ZAF#196](https://github.com/EAPD-DRB/OG-ZAF/issues/196) (finding 6).
- **When:** 2026-10; 2026-11-13 (audit).

### Brackets indexed to model income: a phi2 path

- **Lesson:** (taxes-informality.md, the income-tax form) OG-Core's income-tax schedule moves with the long-run trend; if incomes run below trend for decades, either index the scale parameter to model income or accept a falling PIT share, and record which as a policy assumption.
- **What happened:** with the productivity path and an ageing population, model income per person falls to 0.80 of its 2025 level against trend, and a fixed schedule would let PIT fall from 10.15% to 8.8% of GDP. OG-ZAF 0.3.0 gives `phi2` a path, `phi2_t = phi2_2025 × lambda_t^(−phi1)` with `lambda_t` model average income relative to 2025, rising from 1.2558e-8 to 1.716e-8 by 2145, which holds PIT at 10.2–10.3%. The audit in issue #196 noted this is neutral indexation, not the statutory practice, and that a reform run copies the baseline's path instead of recomputing it from reform incomes. A user had earlier asked in issue #97 how to model fiscal drag (no bracket relief with about 5% inflation) and proposed a 3% `tau_payroll` shock; that issue is open.
- **Evidence:** [taxes.md at 9259d22](https://github.com/EAPD-DRB/OG-ZAF/blob/9259d221cf9554f518e96ad2c400bf3954ca986a/docs/book/content/calibration/taxes.md) ("Brackets move with average income"); [OG-ZAF#196](https://github.com/EAPD-DRB/OG-ZAF/issues/196) (finding 5); [OG-ZAF#97](https://github.com/EAPD-DRB/OG-ZAF/issues/97).
- **When:** 2026-10; 2026-11-13 (audit).

### GS has no tax-free band, and filer status is by lifetime group

- **Lesson:** (taxes-informality.md, fitting a progressive form) a positive GS schedule taxes every positive income; `income_tax_filer` exempts whole lifetime-income groups at every age, so it does not reproduce a threshold on current income. Measure how many filers sit below the threshold.
- **What happened:** the tax chapter says earners below the threshold pay nothing. The audit in issue #196 found the 2025 schedule gives an ETR/MTR of 1.414%/3.313% at R50,000 and 3.319%/7.550% at R95,750, and that in the solved steady state 17.96% of adults are in filing groups while earning below R95,750 and so face a positive income tax.
- **Evidence:** [OG-ZAF#196](https://github.com/EAPD-DRB/OG-ZAF/issues/196) (finding 3); [taxes.md at 9259d22](https://github.com/EAPD-DRB/OG-ZAF/blob/9259d221cf9554f518e96ad2c400bf3954ca986a/docs/book/content/calibration/taxes.md).
- **When:** 2026-11-13 (audit).

## og-country-calibration/references/calibration-pr.md

### Pre-empt the gamma_g question: gamma_g is zero

- **Lesson:** if `gamma_g = 0`, say so in the PR (private = total, no carve-out) so the reviewer need
  not ask.
- **What happened:** OG-ZAF sets `gamma_g` = 0. PR #142 says so in its body, and `constants.py` keeps
  `PUBLIC_CAPITAL_SHARE = 0.0` explicit so a future nonzero value comes out of capital, not labour.
- **Evidence:** [OG-ZAF#142](https://github.com/EAPD-DRB/OG-ZAF/pull/142);
  [ogzaf/constants.py at a143ee7](https://github.com/EAPD-DRB/OG-ZAF/blob/a143ee713cf501512f7fd0c255154fee39d7cea3/ogzaf/constants.py).
- **When:** 2026-07.

## og-country-calibration/references/households-demographics.md

### Unemployment: carried in the earnings matrix, not in chi_n

- **Lesson:** (households-demographics.md, earnings and hours) where unemployment is high, check whether the earnings profile already counts the jobless before scaling `e` by employment rates or raising `chi_n`; doing either on top counts unemployment twice.
- **What happened:** OG-Core has no unemployment, and South Africa's rate is 32% (60% at ages 15–24). OG-ZAF's earnings chapter notes that the NTA age profile is labour income per person including the jobless and the WID shares count people with no income, so `e` already holds expected earnings with employment rates built in; the 2005 NTA employment rates by age are close to 2024's (for example 55% against 57% at 35–44). Issue #95 (open) had found from the QLFS that South African adults work less than half the hours of US adults at similar participation, and labour supply has not been recalibrated to hours. The audit in issue #196 noted that `chi_n` and `eta` are still OG-Core defaults and that this treatment does not hold employment rates fixed under a reform.
- **Evidence:** [earnings.md at 9259d22](https://github.com/EAPD-DRB/OG-ZAF/blob/9259d221cf9554f518e96ad2c400bf3954ca986a/docs/book/content/calibration/earnings.md) ("Unemployment"); [OG-ZAF#95](https://github.com/EAPD-DRB/OG-ZAF/issues/95); [OG-ZAF#185](https://github.com/EAPD-DRB/OG-ZAF/pull/185); [OG-ZAF#196](https://github.com/EAPD-DRB/OG-ZAF/issues/196) ("Households and income levels").
- **When:** 2025-03 (issue #95); 2026-10 (0.3.0).

### Demographics in 0.3.0: the data window set population growth, and measured income gradients

- **Lesson:** (households-demographics.md, the data window sets long-run population growth; income gradients in fertility and mortality) ogcore freezes the rates of the last data year, so a short window carries today's growth into the steady state; take each income gradient from the best measure for its age band and say what is assumed where nothing is measured.
- **What happened:** OG-ZAF's window had two years, which froze 2026 rates and gave `g_n_ss` of about +0.42% a year. The UN WPP 2024 projection levels South Africa's population off this century, so 0.3.0 reads data to 2098 (`DEMOG_FINAL_DATA_YEAR`, one year before the UN's last year because ogcore reads one year further, and within ogcore's `start_year` + 74 limit), and `g_n_ss` became −0.03%. A new `python -m ogzaf.update_demographics` rewrites only the demographic arrays and `e`. The same release tilts fertility (DHS 2016 total fertility by wealth quintile, slope −0.5054), infant mortality (DHS 2016, −0.5443), child mortality at ages 1–14 (the DHS under-five tilt, −0.7036) and adult mortality by age band (the mean of the 2001 and 2007 census household-death tilts; the 2011 census links only 9% of deaths). Above 74 there is no measure, so the tilt declines linearly to zero at 99, as it fades with age in every census measured. The slopes are on wealth rank and divided by 100 for ogcore, which keeps the national rate at each age.
- **Evidence:** [ogzaf/calibrate.py at 9259d22](https://github.com/EAPD-DRB/OG-ZAF/blob/9259d221cf9554f518e96ad2c400bf3954ca986a/ogzaf/calibrate.py) (`DEMOG_FINAL_DATA_YEAR`, `FERT_TILT`, `ADULT_MORT_TILTS`, `mortality_gradient`); [cac8ec1](https://github.com/EAPD-DRB/OG-ZAF/commit/cac8ec1a837cd5a4b2c8f26865d51c8931f98613) (window); [a64d856](https://github.com/EAPD-DRB/OG-ZAF/commit/a64d85654b0b51aca127a252877814029eb1c991) (gradients); [CHANGELOG.md at 9259d22](https://github.com/EAPD-DRB/OG-ZAF/blob/9259d221cf9554f518e96ad2c400bf3954ca986a/CHANGELOG.md).
- **When:** 2026-10 (ogcore 0.22.0).
### Earnings normalised by joint age-income weights once demographics vary by group

- **Lesson:** (households-demographics.md, the e matrix) when population weights differ by lifetime-income group, normalise `e` with the joint S × J weights, and test it.
- **What happened:** when OG-Core let demographics vary by `J` (0.18.0), OG-ZAF (#165) changed `get_e_interp` to normalise with the joint population weights and added a test that `(e × weights).sum()` is 1 for several `S` and `lambdas`. OG-ETH's version of the same change (#75 there) summed `omega_SS` over `J` to one-dimensional age weights first; OG-ETH later removed the 1-D weights.
- **Evidence:** [643a5bd](https://github.com/EAPD-DRB/OG-ZAF/commit/643a5bdf6ce10bb6d908b2f33554d997b8f3e15a) (`tests/test_income.py`, `test_get_e_interp_uses_joint_population_weights`); [OG-ZAF#165](https://github.com/EAPD-DRB/OG-ZAF/pull/165); [EAPD-DRB/OG-ETH#75](https://github.com/EAPD-DRB/OG-ETH/pull/75).
- **When:** 2026-09.

### The income scale: GDP per capita of another year

- **Lesson:** (households-demographics.md, the income scale) record the year and population concept of `mean_income_data`, and check it against the first year's model income.
- **What happened:** PR #62 set `mean_income_data` = 123,809.11 rand, GDP per capita in 2022. It was unchanged in 0.3.0. The audit in issue #196 found that the first-year mean income under the same conversion is R154,538.47, so if the input is meant as a 2025 mean, the first year is not anchored to it. OG-ETH's first parameter file carried the same rand figure (see ETH.md, "Bootstrap from OG-ZAF: inherited spending shares and a rand income scale").
- **Evidence:** [OG-ZAF#62](https://github.com/EAPD-DRB/OG-ZAF/pull/62); [OG-ZAF#196](https://github.com/EAPD-DRB/OG-ZAF/issues/196) ("Households and income levels").
- **When:** 2024-07 (set); 2026-11-13 (audit).

### Reading UN population data: forecast variants, SSL and the 80-age rebinning

- **Lesson:** (households-demographics.md, demographics: the data source) UN Data Portal requests that reach projection years return every projection variant unless filtered; ogcore now handles this, but a calibrator reading the portal directly meets the same traps.
- **What happened:** in OG-ZAF's own `demographics.py` (before it moved to `ogcore.demographics` in #51), any year after 2021 returned all ten UN variants (median, high-fertility, zero-migration and others), so the data had more rows than expected; issue #37 proposed filtering on `VariantId` 4 (median), and PR #38 implemented it but was closed without merging. The portal does not support RFC 5746 secure renegotiation, so OpenSSL 3 refused it; the first workaround pinned openssl 1.1.1, which broke installs (#26, #27), and #42 replaced it with a legacy SSL session. Issue #12 asked why fertility and mortality were rebinned from 100 ages to 80 with a 101/80 adjustment, which the docs did not explain. PR #14 used data through 2021 only, because the projections "looked very different from the past data".
- **Evidence:** [OG-ZAF#12](https://github.com/EAPD-DRB/OG-ZAF/issues/12), [OG-ZAF#14](https://github.com/EAPD-DRB/OG-ZAF/pull/14), [OG-ZAF#26](https://github.com/EAPD-DRB/OG-ZAF/issues/26), [OG-ZAF#27](https://github.com/EAPD-DRB/OG-ZAF/pull/27), [OG-ZAF#37](https://github.com/EAPD-DRB/OG-ZAF/issues/37), [OG-ZAF#38](https://github.com/EAPD-DRB/OG-ZAF/pull/38), [OG-ZAF#41](https://github.com/EAPD-DRB/OG-ZAF/issues/41), [OG-ZAF#42](https://github.com/EAPD-DRB/OG-ZAF/pull/42), [OG-ZAF#51](https://github.com/EAPD-DRB/OG-ZAF/pull/51).
- **When:** 2022-11 to 2024-03.

## og-country-calibration/references/provenance.md

### Live data paths that broke, and the switch to packaged values

- **Lesson:** (provenance.md, live-recomputed values) every external source in the calibration code broke at least once; ship the calibrated values in the JSON, make the offline path truly offline, and let each live source fail on its own with a warning.
- **What happened:** OG-ZAF's live sources failed in turn: the UN SDG labour-share API returned 404 and 500 errors (#46); the World Bank API failed intermittently and was commented out, then wrapped in try/except (#67, #71); the UNU-WIDER SAM download returned HTTP 403, so a copy went into a GitHub repository (#72, #73); ILOSTAT returned an empty series because the end date was the current year, which broke `gamma` validation for workshop participants even though the JSON held a valid value (#77; #78 set the end date to the prior year); `pandas_datareader` stopped importing under pandas 3, breaking `import ogzaf` (#101; #103 replaced it with direct World Bank calls); and the IMF moved to a new SDMX API, so `alpha_T` = (G27 − G271)/100 and `alpha_G` = (G2 − G24 − G27)/100 were re-sourced from IMF GFS with a fallback to the last complete year (#110, #111). PR #79 added `update_from_api` (default False), but `Calibration(update_from_api=False)` still called the UN and the SAM until #106 made it return an empty update and let each source fail separately.
- **Evidence:** [OG-ZAF#46](https://github.com/EAPD-DRB/OG-ZAF/issues/46), [#67](https://github.com/EAPD-DRB/OG-ZAF/issues/67), [#71](https://github.com/EAPD-DRB/OG-ZAF/pull/71), [#72](https://github.com/EAPD-DRB/OG-ZAF/issues/72), [#73](https://github.com/EAPD-DRB/OG-ZAF/pull/73), [#77](https://github.com/EAPD-DRB/OG-ZAF/issues/77), [#78](https://github.com/EAPD-DRB/OG-ZAF/pull/78), [#79](https://github.com/EAPD-DRB/OG-ZAF/pull/79), [#101](https://github.com/EAPD-DRB/OG-ZAF/issues/101), [#102](https://github.com/EAPD-DRB/OG-ZAF/issues/102), [#103](https://github.com/EAPD-DRB/OG-ZAF/pull/103), [#106](https://github.com/EAPD-DRB/OG-ZAF/pull/106), [#110](https://github.com/EAPD-DRB/OG-ZAF/issues/110), [#111](https://github.com/EAPD-DRB/OG-ZAF/pull/111).
- **When:** 2023-10 to 2026-04.

## og-country-calibration/references/validation-dashboard.md

### Tests that run what users run: import smoke, offline mode, examples and docs cells

- **Lesson:** (validation-dashboard.md, keeping numbers in docs true to the run) unit tests of the calibration code miss what users hit first: importing the installed package, running offline, the example scripts and the docs code cells. Test those paths.
- **What happened:** the pandas-3 import failure (#101) was invisible from the source tree; #103 added mocked tests of the World Bank helper and a CI job that installs the package and imports it from outside the checkout. #106 added tests of offline mode and of one source failing. All four code cells on the demographics docs page failed on every build (undefined names and imports), while the page still showed the figures saved in the repo (#186; the cells are now tagged `skip-execution` and run by hand). The audit in issue #196 found that `run_og_zaf_multiple_industry.py` loads the single-industry JSON (M = I = 1) and then passes four CIT rates a year, raising an `AssertionError`. 0.3.0 has 55 tests, including the dashboard moments, the warm start and the demographics update.
- **Evidence:** [OG-ZAF#103](https://github.com/EAPD-DRB/OG-ZAF/pull/103); [OG-ZAF#106](https://github.com/EAPD-DRB/OG-ZAF/pull/106); [OG-ZAF#186](https://github.com/EAPD-DRB/OG-ZAF/pull/186); [OG-ZAF#185](https://github.com/EAPD-DRB/OG-ZAF/pull/185) ("`make test`: 55 passed"); [OG-ZAF#196](https://github.com/EAPD-DRB/OG-ZAF/issues/196) ("Examples").
- **When:** 2026-03 to 2026-11.

## og-multi-industry-calibration/references/data.md

### Finding the data: SAM vintage checked against the national accounts

- **Lesson:** check the SAM's value-added shares by broad sector against the statistics office's GDP
  by industry before trusting it.
- **What happened:** ZAF's 2019 SAM matched Stats SA GDP by sector (2019) to within 0.5pp: primary
  8.2% vs 8.2%, secondary 18.6% vs 18.3%, tertiary 73.1% vs 73.6%. Services were 52.6% of household
  consumption against 51.3% measured.
- **Evidence:** [OG-ZAF#142](https://github.com/EAPD-DRB/OG-ZAF/pull/142) ("Steady state lands on
  South African data").
- **When:** 2026-07.

### Concordances: misspelled codes drop out of every sum (also PHL)

- **Lesson:** the concordance dicts must partition the data exactly, because `isin` and `groupby`
  silently skip codes they cannot match.
- **What happened:** OG-ZAF's `CONS_DICT` had two misspelled commodity codes, `colig` (for `coilg`)
  and `ccmemb` (for `cmemb`), so both commodities dropped out of every consumption sum. The
  multi-industry commit fixed them. Its `PROD_DICT` comment states the eight lists cover all 61
  activities exactly once.
- **Evidence:** [a143ee7](https://github.com/EAPD-DRB/OG-ZAF/commit/a143ee713cf501512f7fd0c255154fee39d7cea3)
  (`ogzaf/constants.py` diff); local file
  the author's working notes (multi-industry-port-plan, unpublished).
- **When:** 2026-07.

### Two vintages compiled differently: household electricity 0.04% to 2.7%

- **Lesson:** (data.md, Choosing the table and Bringing an old table to current totals) two tables
  of one country can differ more by compilation than by economics, and rebalancing cannot recover
  a compilation change.
- **What happened:** in the UNU-WIDER SAMs, household electricity is 0.04% of household spending in
  2015 and 2.7% in 2019, and the 2019 SAM adds a trade-margins account and a new product list.
  Rolling 2015 forward to 2019 moved the worst-cell `io_matrix` error only from .40 to .35 (.21 to
  .17 in the later library test); most of the 40-point "change" on the energy row is compilation.
- **Evidence:** mini-SAM `docs/FINDINGS.md` at 6621c7a (repository marcelolafleur/mini-SAM; unpublished when written), entries of 2026-11-03 ("first roll-forward test" and "the update with
  real published totals").
- **When:** 2026-11.

## og-multi-industry-calibration/references/structure.md

### Defining industries and goods: utility industries (also PHL, BRA)

- **Lesson:** split electricity from water when the policy question needs it, and watch what rides
  along in each split.
- **What happened:** ZAF's eight industries keep Electricity (`aelcg`) on its own and group Water
  and Waste (`awatd`, `awast`). Waste had sat in Tertiary in the old four-industry dict.
- **Evidence:** [a143ee7](https://github.com/EAPD-DRB/OG-ZAF/commit/a143ee713cf501512f7fd0c255154fee39d7cea3)
  (`PROD_DICT`); [firms.md at 571376e](https://github.com/EAPD-DRB/OG-ZAF/blob/571376efe3149050d354a1bd6af0147aff4e1fc5/docs/book/content/calibration/firms.md).
- **When:** 2026-07.

### Defining industries and goods: goods (also PHL, BRA)

- **Lesson:** goods are household-relevant groups, typically food, energy, non-durables, durables
  and services.
- **What happened:** ZAF uses I = 5: Food, Energy and extraction, Non-durables, Durables, Services,
  with `alpha_c` 0.202, 0.028, 0.164, 0.080 and 0.526.
- **Evidence:** [firms.md at 571376e](https://github.com/EAPD-DRB/OG-ZAF/blob/571376efe3149050d354a1bd6af0147aff4e1fc5/docs/book/content/calibration/firms.md)
  ("Consumption goods").
- **When:** 2026-07.

### Water and waste: waste carries most of the workforce

- **Lesson:** (structure.md, Splitting out electricity, water and fuels) water usually carries
  sewerage and waste, which is labour-intensive; keep output and employment on one boundary.
- **What happened:** the 2019 SASAM employment satellite has 38,657 workers in water and 331,084 in
  sewerage and refuse (about 8.6 times as many).
- **Evidence:** [the audit of OG-ZAF#142](https://github.com/EAPD-DRB/OG-ZAF/pull/142) (comment by autibet, 2026-11-13, at 571376e, OG-Core 0.16.3), table in finding 1 (sheet `Employment 61Indx4Educ` of the 2019 SASAM
  workbook in EAPD-DRB/SAM-files).
- **When:** 2026-11.

### Fuels: the energy good left refined petroleum out

- **Lesson:** (structure.md, Splitting out electricity, water and fuels) a fuels or energy good
  holds whatever its codes hold; check what is not the named product, and what is missing.
- **What happened:** OG-ZAF's "Energy and extraction" good excludes refined petroleum (`cpetr`), so
  household fuel sits in another good.
- **Evidence:** mini-SAM `docs/FINDINGS.md` at 6621c7a (repository marcelolafleur/mini-SAM; unpublished when written), entry "first roll-forward test (ZAF 2015 -> 2019) is confounded".
- **When:** 2026-11.

### Which industry goes last: manufacturing last inflated manufacturing

- **Lesson:** (structure.md, Which industry goes last) the last industry carries all
  non-consumption demand; measure the misallocation against the table.
- **What happened:** in the solved M=8 steady state with manufacturing last, manufacturing's
  nominal output was 61.96% of GDP against a value-added share of 12.84% in the SAM; services
  18.83% against 53.93%; construction 0.33% against 2.49%. (OG-Core's industries have no
  intermediate inputs, so the auditor called it value added; it is the solved nominal output
  share, inflated by everything the last industry carries.)
- **Evidence:** [the audit of OG-ZAF#142](https://github.com/EAPD-DRB/OG-ZAF/pull/142) (comment by autibet, 2026-11-13, at 571376e, OG-Core 0.16.3), finding 4.
- **When:** 2026-11.

## og-multi-industry-calibration/references/inputs.md

### Finding the data: make-matrix structure (also PHL)

- **Lesson:** check whether the make matrix is diagonal or rectangular (off-diagonal share, producers
  per commodity), because it decides the `io_matrix` algebra.
- **What happened:** the 2019 SASAM has a rectangular make, 61 activities × 108 commodities, so ZAF
  uses the full industry-technology make/use algebra rather than PHL's diagonal shortcut (PHL's
  off-diagonal share is exactly 0). The original skill text records that the median commodity has
  more than one producer. That median was not recomputed for this file: only the 2015 SASAM is
  local, and the 2019 file is read from `EAPD-DRB/SAM-files` at run time.
- **Evidence:** [OG-ZAF#142](https://github.com/EAPD-DRB/OG-ZAF/pull/142) ("rectangular make
  matrix (61 activities × 108 commodities)");
  [ogzaf/input_output.py at 571376e](https://github.com/EAPD-DRB/OG-ZAF/blob/571376efe3149050d354a1bd6af0147aff4e1fc5/ogzaf/input_output.py);
  Model-tools [29cbdb9](https://github.com/EAPD-DRB/Model-tools/commit/29cbdb91e40c0e8ed23a889417aed6801a0127b4)
  ("median commodity produced by >1 activity").
- **When:** 2026-07.
- **Added 2026-11-26:** mini-SAM's make/use engine, which reproduces OG-ZAF's build to machine
  precision, computes the 2019 SASAM's off-diagonal share as 57%, with a median of 4 producers per
  commodity (mini-SAM `docs/FINDINGS.md` at 6621c7a (repository marcelolafleur/mini-SAM; unpublished when written), finding 1 of 2026-11-02).

### Finding the data: employment survey year

- **Lesson:** take employment from a labour force survey in the same year as the SAM.
- **What happened:** ZAF uses the Stats SA QLFS, 2019 annual average (total ~16,340k employed), to
  match the 2019 SAM.
- **Evidence:** [ogzaf/input_output.py at 571376e](https://github.com/EAPD-DRB/OG-ZAF/blob/571376efe3149050d354a1bd6af0147aff4e1fc5/ogzaf/input_output.py);
  [firms.md at 571376e](https://github.com/EAPD-DRB/OG-ZAF/blob/571376efe3149050d354a1bd6af0147aff4e1fc5/docs/book/content/calibration/firms.md).
- **When:** 2026-07.
- **Moved 2026-11-26:** the skill now ranks the table's own employment satellite above the survey
  (inputs.md, Employment by industry); see "Employment: coverage that differs from the
  concordance".

### io_matrix: traced household energy goes to electricity (also PHL)

- **Lesson:** the naive direct-use matrix puts most goods on manufacturing; tracing value added
  through the Leontief inverse sends household energy mostly to electricity.
- **What happened:** on ZAF, the energy row's electricity share rose from 12% (naive direct use) to
  45% (traced), and its manufacturing share fell from 63% to 11%. Food and durables also moved off
  manufacturing.
- **Evidence:** [OG-ZAF#142](https://github.com/EAPD-DRB/OG-ZAF/pull/142) ("New vs old
  `io_matrix`").
- **When:** 2026-07.

### Z_m: capital-output ratio from PWT (also PHL, BRA)

- **Lesson:** take the capital-output ratio for the SAM year from PWT; its level matters little
  under the normalisation.
- **What happened:** ZAF uses 2.9 (PWT 10.01, net capital stock over GDP), held in
  `CAPITAL_OUTPUT_RATIO`.
- **Evidence:** [ogzaf/constants.py at a143ee7](https://github.com/EAPD-DRB/OG-ZAF/blob/a143ee713cf501512f7fd0c255154fee39d7cea3/ogzaf/constants.py);
  [firms.md at 571376e](https://github.com/EAPD-DRB/OG-ZAF/blob/571376efe3149050d354a1bd6af0147aff4e1fc5/docs/book/content/calibration/firms.md).
- **When:** 2026-07.

### Imports: imported intermediates traced as domestic

- **Lesson:** (inputs.md, Imports) remove imports from every round of the supply chain, not only
  from household demand.
- **What happened:** OG-ZAF's `get_io_matrix_value_added` applied the domestic share to household
  demand only, after building the inverse. Applying the same proportional assumption to
  intermediates identifies about 14.6% of intermediate purchases as imported and moves normalised
  `io_matrix` weights by up to 7.28 points (mini-SAM's engine: 7.3; applying ZAF's treatment to
  PHL moves PHL's by up to 15.8).
- **Evidence:** [the audit of OG-ZAF#142](https://github.com/EAPD-DRB/OG-ZAF/pull/142) (comment by autibet, 2026-11-13, at 571376e, OG-Core 0.16.3), finding 3; mini-SAM `docs/FINDINGS.md` at 6621c7a (repository marcelolafleur/mini-SAM; unpublished when written), finding 2 of 2026-11-02.
- **When:** 2026-11.

### Employment: coverage that differs from the concordance

- **Lesson:** (inputs.md, Employment by industry) employment must count the activities the
  industry's output counts; take the table's own satellite where it has one.
- **What happened:** the build split the 138,500 utilities workers between electricity and Water &
  Waste by compensation, while the concordance put sewerage and refuse (`awast`) in Water & Waste.
  The SAM's own satellite gives 369,741 workers for water plus sewerage and refuse against the
  build's 65,400 (about a sixth), with the rest left in services (7,465,500 against 7,141,004).
- **Evidence:** [the audit of OG-ZAF#142](https://github.com/EAPD-DRB/OG-ZAF/pull/142) (comment by autibet, 2026-11-13, at 571376e, OG-Core 0.16.3), finding 1;
  [`EMPLOYMENT` in input_output.py](https://github.com/EAPD-DRB/OG-ZAF/blob/571376efe3149050d354a1bd6af0147aff4e1fc5/ogzaf/input_output.py#L37-L55).
- **When:** 2026-11.

### Z units: the residual depended on the units of K and L

- **Lesson:** (inputs.md, Capital by industry and productivity, Units) with `gamma` differing by
  industry, relative `Z` depends on the units of K and L; put them in model units.
- **What happened:** `get_Z` used monetary value added and capital with employment in thousands,
  then divided by manufacturing's residual. Multiplying the monetary values by 1,000 changes
  normalised construction `Z` by 4.49×, electricity by 0.385× and Water & Waste by 1.90×, as
  `1000^(gamma_manufacturing − gamma_m)` predicts.
- **Evidence:** [the audit of OG-ZAF#142](https://github.com/EAPD-DRB/OG-ZAF/pull/142) (comment by autibet, 2026-11-13, at 571376e, OG-Core 0.16.3), finding 2; [`get_Z`](https://github.com/EAPD-DRB/OG-ZAF/blob/571376efe3149050d354a1bd6af0147aff4e1fc5/ogzaf/input_output.py#L324-L390).
- **When:** 2026-11.

## og-multi-industry-calibration/references/alignment.md

### The Z level: a common Z multiplier aligns factor

- **Lesson:** if the multi-industry `factor` misses the single-industry one, rescale the whole `Z`
  vector by a common constant found by a root-find on the solved `factor`.
- **What happened:** with Manufacturing = 1, ZAF's M=8 `factor` came out about 23% low. A common
  Hicks-neutral multiplier of 0.865, found by a log-log root-find on the solved `factor` (two or
  three solves, slope about 1.8), brought it to 124,695 against the single's 124,684. The model
  solved cold from the shared base seeds, with no continuation.
- **Evidence:** [OG-ZAF#142](https://github.com/EAPD-DRB/OG-ZAF/pull/142) (the 23% and 0.865);
  [firms.md at 571376e](https://github.com/EAPD-DRB/OG-ZAF/blob/571376efe3149050d354a1bd6af0147aff4e1fc5/docs/book/content/calibration/firms.md);
  the author's working notes (single-multi-compat-key-lessons, unpublished)
  (the slope ≈ 1.8).
- **When:** 2026-07 (ogcore 0.16.3).
- **Added 2026-11-26:** the 23% gap is stated in the PR body; it was not recomputed. The audit found
  the rescale is not price-neutral (next entry). The cold solve is the skill's "Cold solve" example.

### Packaging: overlay values that repeat or override the base

- **Lesson:** (alignment.md, Packaging: the overlay) an overlay that repeats a base value overrides
  the base silently when the base moves; loaded alone it falls back to OG-Core's defaults.
- **What happened:** the lean overlay at 571376e has 14 keys, among them `tau_c` 0.18 (the base's
  value then) and `nu` 0.2 (the base had 0.4). The single-industry refresh later merged upstream
  (main 9259d22, 2026-10-29) has `tau_c` 0.158646, so the branch's overlay would override it with
  0.18. The same commit fixed an archived UN tutorial script that loaded the multisector file on
  its own and would have fallen back to OG-Core's defaults.
- **Evidence:** [571376e](https://github.com/EAPD-DRB/OG-ZAF/commit/571376efe3149050d354a1bd6af0147aff4e1fc5)
  (commit message; `ogzaf/ogzaf_default_parameters_multisector.json`); base JSON on upstream main
  at 9259d22.
- **When:** 2026-07 (overlay); 2026-10 (base moved).

### The productivity level: a common rescale is not price-neutral

- **Lesson:** (alignment.md, The productivity level and `factor`, Warnings) a common rescale of
  every `Z_m` moves relative prices when `gamma` differs by industry.
- **What happened:** the PR described the 0.865 rescale as leaving relative prices and shares
  unchanged. Raising the whole `Z` vector by 1% moved relative industry prices by about −0.289% to
  +0.456%.
- **Evidence:** [the audit of OG-ZAF#142](https://github.com/EAPD-DRB/OG-ZAF/pull/142) (comment by autibet, 2026-11-13, at 571376e, OG-Core 0.16.3), finding 2;
  [`Z_LEVEL_SCALE`](https://github.com/EAPD-DRB/OG-ZAF/blob/571376efe3149050d354a1bd6af0147aff4e1fc5/ogzaf/create_multisector_calibration.py#L85-L97).
- **When:** 2026-11.

## og-solver-diagnosis/references/failure-taxonomy.md

### B. Binding constraint from a calibration placeholder: upstream main still ships zeta_K 0.9 and tau_bq 0.2

- **Lesson:** grep any inherited JSON for the `zeta_K` = 0.9 placeholder (failure class B), and for
  a bequest tax set at a statutory-style rate (taxes-informality, "Standing check: the bequest
  tax"). Moved out of the skills on 2026-10-19.
- **What happened:** upstream `main` (cc357bb) ships `zeta_K` = 0.9 and `tau_bq` = 0.2, along with a
  4% world rate, a 1.2 debt target and linear taxes. The single-industry refresh changes both:
  `zeta_K` 0.9 → 0.16 (Chinn-Ito `ka_open` for South Africa, 0.1626) in af9dd75, and `tau_bq`
  0.2 → 0.0 in ebbfdf7. The branch head 8292bbe and the multi-industry branch 571376e both carry
  0.16 and 0.0. Until #135 merges, anyone running from `main` gets both placeholders. (The CHANGELOG
  at af9dd75 says "`zeta_K` 0.2 -> 0.16", a leftover from an exploration branch; the JSON diff and
  the final CHANGELOG say 0.9 → 0.16.)
- **Evidence:** [ogzaf_default_parameters.json at cc357bb](https://github.com/EAPD-DRB/OG-ZAF/blob/cc357bbb63a6d8e44aa8b2940330b55cd33bcf45/ogzaf/ogzaf_default_parameters.json);
  [af9dd75](https://github.com/EAPD-DRB/OG-ZAF/commit/af9dd757d0aa26fb9b0b219d0a6ab72de7d927cb)
  (`zeta_K`); [ebbfdf7](https://github.com/EAPD-DRB/OG-ZAF/commit/ebbfdf798a5041bbc590785abafe33065ac3f3af)
  (`tau_bq`); [OG-ZAF#135](https://github.com/EAPD-DRB/OG-ZAF/pull/135) (changed-variables table).
- **When:** checked 2026-10-19 (upstream main cc357bb; refresh branch 8292bbe).

### A resource-constraint spike in 2145 blamed on the tax schedule

- **Lesson:** (failure-taxonomy.md; households-demographics.md, the two population breaks) a single late-year spike in the resource constraint is a lead to the demographic junction before it is a tax-schedule problem; test the guess before writing it as the fix.
- **What happened:** the 0.3.0 PR reported a resource-constraint error of 1e-4 in 2145 and attributed it to the last year of the listed income-tax schedule, proposing to list the schedule to the end of the horizon. The audit in issue #196 reproduced 1.27802e-4 in 2145 (5.17118e-7 at most through 2100), then extended every tax schedule from 121 to 400 years and got identical coefficient arrays, because OG-Core already pads them. 2145 is the year population weights stop changing and `g_n` switches to the steady state; the audit called that the stronger lead, not a proven cause. OG-ETH's period-120 case is in ETH.md ("The freeze came too soon after a long data window").
- **Evidence:** [OG-ZAF#185](https://github.com/EAPD-DRB/OG-ZAF/pull/185) ("Not checked"); [OG-ZAF#196](https://github.com/EAPD-DRB/OG-ZAF/issues/196) ("2145 accounting spike").
- **When:** 2026-10; 2026-11-13 (audit, ogcore 0.22.0).

## og-country-calibration/references/solving-tuning.md

### The calibration's working files: plan, targets, tuning script, scorecard

- **Lesson:** keep the calibration's working tools in the repo in a small, fixed form: a written moment × lever table with each lever's status (sourced, tuned, defaulted, unexamined) and the tuning order; one module listing every target with its source; a tuning script that solves the packaged parameters plus overrides and prints model against target; a fiscal-path check on the baseline transition; and a script that regenerates the docs' fit tables from the run.
- **What happened:** OG-ZAF's October 2026 calibration shipped all five, and its docs tables were the only ones in the fleet regenerated from the run (between markers), so they could not drift from it. A review on 2026-11-25 found its economics weaker than its tooling (see "Capital stock: a PPP stock with national-price depreciation"), and its generated parameter table stale because it was not rerun.
- **Evidence:** at commit 9259d22: [docs/CALIBRATION_PLAN.md](https://github.com/EAPD-DRB/OG-ZAF/blob/9259d221cf9554f518e96ad2c400bf3954ca986a/docs/CALIBRATION_PLAN.md), [ogzaf/targets.py](https://github.com/EAPD-DRB/OG-ZAF/blob/9259d221cf9554f518e96ad2c400bf3954ca986a/ogzaf/targets.py), [examples/tune_ss.py](https://github.com/EAPD-DRB/OG-ZAF/blob/9259d221cf9554f518e96ad2c400bf3954ca986a/examples/tune_ss.py), [examples/validate_fiscal_path.py](https://github.com/EAPD-DRB/OG-ZAF/blob/9259d221cf9554f518e96ad2c400bf3954ca986a/examples/validate_fiscal_path.py), [examples/calibration_scorecard.py](https://github.com/EAPD-DRB/OG-ZAF/blob/9259d221cf9554f518e96ad2c400bf3954ca986a/examples/calibration_scorecard.py).
- **When:** 2026-10 (reviewed 2026-11-25).

### Keeping current with OG-Core: each release that broke the repo, and the fix

- **Lesson:** (solving-tuning.md, the environment; SKILL.md, parameters change between ogcore releases) a country repo breaks on renamed, reshaped or removed OG-Core parameters about once or twice a year; read the release notes, change the JSON and the calls together, and regenerate the baseline when the demographic convention changes.
- **What happened:** OG-ZAF needed: `r_gov_scale` and `r_gov_shift` as lists for time variation in ogcore 0.10.4 (#30); a patch to tax-parameter dimensions in the example for an omission in OG-Core's extrapolation (#43, #44); `surv_rate` removed and `rho` two-dimensional (#48); `AIME_num_years` renamed `avg_earn_num_years` in 0.11.13 (#59, #60); `initial_guess_w_SS` removed ahead of OG-Core PR #1042 (#99); the baseline regenerated for the 0.16.3 demographics, with new `*_preTP` seeds and arrays shifted by a period (#134); demographics by income group after 0.18 (#165); and `tau_payroll` and `alpha_db` as T × J arrays for 0.22.0 ([77df59a](https://github.com/EAPD-DRB/OG-ZAF/commit/77df59a799b491d4c6cba000cf56c275be5632d3)). Dependabot's ogcore bumps from 0.17.0 to 0.18.1, 0.19.x, 0.20.0 and 0.20.1 (#153, #156, #160, #164, #170, #176) were closed without merging; the lock moved to 0.20.0 with #165 and to 0.22.0 with the 0.3.0 calibration (#185). The bump to 0.23.0 (#194) was open when the repo was cloned. Installs hid the version too: after the move to uv (#115) the committed `uv.lock` pinned ogcore 0.15.13 while 0.16.1 was out (#116 proposed dropping the lock; the repos kept it and let Dependabot update it weekly, #122), and on a stock Mac with Python 3.9 `pip install ogzaf` silently installed ogzaf 0.0.8 with ogcore 0.14.5, because later releases need Python 3.12 (#143); the README now offers only the OG-Core universal installer and a uv clone.
- **Evidence:** OG-ZAF [#30](https://github.com/EAPD-DRB/OG-ZAF/pull/30), [#43](https://github.com/EAPD-DRB/OG-ZAF/issues/43), [#44](https://github.com/EAPD-DRB/OG-ZAF/pull/44), [#48](https://github.com/EAPD-DRB/OG-ZAF/pull/48), [#59](https://github.com/EAPD-DRB/OG-ZAF/issues/59), [#60](https://github.com/EAPD-DRB/OG-ZAF/pull/60), [#99](https://github.com/EAPD-DRB/OG-ZAF/pull/99), [#134](https://github.com/EAPD-DRB/OG-ZAF/pull/134), [#165](https://github.com/EAPD-DRB/OG-ZAF/pull/165), [#153](https://github.com/EAPD-DRB/OG-ZAF/pull/153), [#156](https://github.com/EAPD-DRB/OG-ZAF/pull/156), [#160](https://github.com/EAPD-DRB/OG-ZAF/pull/160), [#164](https://github.com/EAPD-DRB/OG-ZAF/pull/164), [#170](https://github.com/EAPD-DRB/OG-ZAF/pull/170), [#176](https://github.com/EAPD-DRB/OG-ZAF/pull/176), [#185](https://github.com/EAPD-DRB/OG-ZAF/pull/185), [#194](https://github.com/EAPD-DRB/OG-ZAF/pull/194), [#115](https://github.com/EAPD-DRB/OG-ZAF/pull/115), [#116](https://github.com/EAPD-DRB/OG-ZAF/pull/116), [#122](https://github.com/EAPD-DRB/OG-ZAF/pull/122), [#143](https://github.com/EAPD-DRB/OG-ZAF/pull/143); [77df59a](https://github.com/EAPD-DRB/OG-ZAF/commit/77df59a799b491d4c6cba000cf56c275be5632d3); [CHANGELOG.md at 9259d22](https://github.com/EAPD-DRB/OG-ZAF/blob/9259d221cf9554f518e96ad2c400bf3954ca986a/CHANGELOG.md) (0.3.0: "Requires ogcore >= 0.22.0"); [PSLmodels/OG-Core#1042](https://github.com/PSLmodels/OG-Core/pull/1042).
- **When:** 2023-02 to 2026-11.

### A full baseline refresh overwrote calibrated macro values

- **Lesson:** (solving-tuning.md, derived parameters regenerate together) regenerate what a change requires and nothing else; a script that reruns every live source silently replaces curated values.
- **What happened:** to adopt the 0.16.3 demographics, #134 ran `update_baseline.py`, which also re-estimated the macro parameters from the World Bank and IMF: `gamma` 0.401 → 0.472, `initial_debt_ratio` 0.740 → 0.842, `initial_foreign_debt_ratio` and `zeta_D` 0.237 → 0.162, `g_y_annual` 0.000 → 0.006. OG-ETH's matching PR restricted its pull to Ethiopian sources instead. OG-ZAF 0.3.0 limited a live update to `gamma` and `alpha_T`, so the script cannot overwrite the curated values, and added `update_demographics`, which rewrites only the demographic arrays and `e`.
- **Evidence:** [OG-ZAF#134](https://github.com/EAPD-DRB/OG-ZAF/pull/134); [OG-ZAF#185](https://github.com/EAPD-DRB/OG-ZAF/pull/185); [ogzaf/update_demographics.py at 9259d22](https://github.com/EAPD-DRB/OG-ZAF/blob/9259d221cf9554f518e96ad2c400bf3954ca986a/ogzaf/update_demographics.py); [EAPD-DRB/OG-ETH#63](https://github.com/EAPD-DRB/OG-ETH/pull/63).
- **When:** 2026-07; 2026-10.
