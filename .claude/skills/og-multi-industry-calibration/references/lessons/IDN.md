<!-- Copied from EAPD-DRB/Model-tools docs/og-lessons/IDN.md (b9c3ead) with additions made in OG-Core on 2026-12-15.
     Edit here, then copy the lessons folder to og-multi-industry-calibration
     (see .claude/skills/README.md). -->

# Indonesia (IDN): lessons behind the OG skills

What happened behind lessons in the OG skills (og-country-calibration,
og-multi-industry-calibration, og-solver-diagnosis, og-run). The skills teach the method; these
are one country's numbers, kept here so the skills stay general. They record what was true when
written; check the country repo before relying on any of them. Do not copy them into another
country's calibration.

Contents (by the skill file each entry backs; search a file for its `###` headings)
- og-country-calibration/SKILL.md
- og-country-calibration/references/macro-open-economy.md
- og-country-calibration/references/fiscal-consistency.md
- og-country-calibration/references/provenance.md
- og-country-calibration/references/taxes-informality.md
- og-country-calibration/references/households-demographics.md
- og-country-calibration/references/validation-dashboard.md
- og-country-calibration/references/solving-tuning.md
- og-multi-industry-calibration/references/structure.md
- og-multi-industry-calibration/references/electricity.md
- og-multi-industry-calibration/references/alignment.md
- og-solver-diagnosis/references/solve-procedures.md

## og-country-calibration/SKILL.md

### The mental model: judge the joint steady state against data

- **Lesson:** most parameters are weakly identified alone, so the test is whether the joint steady
  state resembles the economy.
- **What happened:** OG-IDN's macro chapter says the parameters are "only weakly identified from
  the data on their own" and compares the packaged steady state with Indonesian data, next to the
  prior baseline. The recalibration moved `K_f/K` from 0.44 to 0.17 (data about 0.20), `r` from
  0.043 to 0.063, `K/Y` from 4.44 to 3.64, and `D/Y` to 0.40. IDN backs the joint-test half of the
  lesson. Its table leads with `K_f/K` and `r`, not fiscal rows, and has one revenue row
  (`REV/Y` 0.15); the fiscal-first framing is tagged to ZAF, not IDN.
- **Evidence:** https://github.com/EAPD-DRB/OG-IDN/commit/185c470053e75fda9abf12f108fe366aa2578eb1
  (https://github.com/EAPD-DRB/OG-IDN/pull/55); current text at
  https://github.com/EAPD-DRB/OG-IDN/blob/a52f2b9c557ee4a351458b9c4246080d9ea83ca2/docs/book/content/calibration/macro.md
- **When:** 2026-07 (OG-IDN 0.2.0); checked at upstream/main a52f2b9.

## og-country-calibration/references/macro-open-economy.md

### Growth of productivity (g_y): the averaging window moved three times

- **Lesson:** pick the averaging window once, write down why, and pin it with a test. In IDN each
  change of window moved `g_y_annual` by up to 0.4 points.
- **What happened:** OG-IDN shipped `g_y_annual` 0.038 from August 2024. During the March 2025
  workshop it went to 0.042 and was reverted to 0.038 two days later; PR #25, which proposed 4.2%,
  was closed unmerged. PR #39 set 0.03707, the 2000–2024 mean of World Bank GDP-per-capita growth,
  leaving out the 1997–98 Asian Financial Crisis and Reformasi as a structural break
  (`GDP_GROWTH_START_YEAR = 2000`). PR #55 changed the window to 2000–2019 (0.0400) to keep the
  COVID fall and rebound out. `test_g_y_uses_pre_pandemic_window` now pins the window. The series is
  GDP per capita (constant 2015 US$), not output per worker or per hour.
- **Evidence:** https://github.com/EAPD-DRB/OG-IDN/commit/3522b4f35eb4bf49f0ec4c9763c36a3107a3da1e (0.042) and
  https://github.com/EAPD-DRB/OG-IDN/commit/1aa5b4227d23704cc6b04c9f404a784297e7bd11 (reverted), both merged in https://github.com/EAPD-DRB/OG-IDN/pull/29;
  https://github.com/EAPD-DRB/OG-IDN/pull/25 (closed); https://github.com/EAPD-DRB/OG-IDN/commit/3e6541fe093b4125755b26b7041a44270138f85d (https://github.com/EAPD-DRB/OG-IDN/pull/39);
  https://github.com/EAPD-DRB/OG-IDN/commit/99160b80d10c60c21cf26e9d8a80dcac744f81f8 (https://github.com/EAPD-DRB/OG-IDN/pull/55); test in
  https://github.com/EAPD-DRB/OG-IDN/blob/a52f2b9c557ee4a351458b9c4246080d9ea83ca2/tests/test_macro_params.py
- **When:** 2025-03 to 2026-07.

### zeta_K and the world rate: a 0.9 placeholder, Chinn-Ito as the prior, the IIP as the target

- **Lesson:** a placeholder `zeta_K` of 0.9 with a 4% world rate gives an economy that is mostly
  foreign-owned. Anchor `zeta_K` to an openness index and then check it against the
  foreign-owned share of capital.
- **What happened:** OG-IDN shipped `zeta_K` 0.9 from its first commit until PR #55. The
  single-industry steady state then had about 44% foreign-owned capital, against about 20% in Bank
  Indonesia's IIP (UNCTAD FDI stock about US$286bn against GDP of about US$1.37tn, 2023). The
  domestic return sat near the 4% world rate (4.3%), and the `K_d < 0` condition was binding. PR #55
  set `zeta_K` 0.42, the normalized Chinn-Ito index for Indonesia (0.418 in 2023, unchanged since
  2011), and `world_int_rate_annual` 0.05 (about 4% risk-free plus about 100 bp for a BBB/Baa2
  sovereign). The foreign share fell to 0.17. The chapter calls `zeta_K` a marginal-flow parameter
  rather than a legal-openness index: Chinn-Ito is the anchor and the IIP share is the check.
- **Evidence:** https://github.com/EAPD-DRB/OG-IDN/pull/55; https://github.com/EAPD-DRB/OG-IDN/commit/99160b80d10c60c21cf26e9d8a80dcac744f81f8; chapter at
  https://github.com/EAPD-DRB/OG-IDN/blob/a52f2b9c557ee4a351458b9c4246080d9ea83ca2/docs/book/content/calibration/macro.md; 0.9 in the initial files,
  https://github.com/EAPD-DRB/OG-IDN/commit/621769f755e48e2acc470857782872d7ac108383
- **When:** 2024-06 to 2026-07 (ogcore 0.16.3).

### Government debt: an inherited 1.2, then 0.4, 0.5 and 0.4; the legal ceiling is not the anchor

- **Lesson:** take `debt_ratio_ss` from the authorities' stated medium-term path, not from a
  statutory ceiling or a sibling. Note which debt series `initial_debt_ratio` uses.
- **What happened:** the initial files shipped `debt_ratio_ss` 1.2. On 2024-08-07, while the tax
  rates were being tuned (see the taxes entry below), PR #19 changed it to 0.4 and then to 0.5 a
  few hours later. PR #55 set 0.40 from the IMF 2025 Article IV ("just above 40 percent of GDP over
  the medium term") and the realized stance. It explicitly did not use the 60% ceiling in Law
  17/2003, which the chapter calls a limit, not a target. `initial_debt_ratio` went from 0.387 to
  0.390 (World Bank QPSD, 2024Q4, PR #39) and then to 0.402 (IMF WEO general-government gross debt,
  2024, PR #55); the chapter notes that the central-government series runs about 1 point lower.
- **Evidence:** https://github.com/EAPD-DRB/OG-IDN/commit/086920c7ab86f064cc986d7b52dbcbf2c74d3fef and
  https://github.com/EAPD-DRB/OG-IDN/commit/2c5d9d82864d6d64206d2ec2b137f29778da0f51 (https://github.com/EAPD-DRB/OG-IDN/pull/19); https://github.com/EAPD-DRB/OG-IDN/pull/39; https://github.com/EAPD-DRB/OG-IDN/pull/55; chapter at
  https://github.com/EAPD-DRB/OG-IDN/blob/a52f2b9c557ee4a351458b9c4246080d9ea83ca2/docs/book/content/calibration/macro.md
- **When:** 2024-08 to 2026-07.

### Debt held abroad: 0.76 and 0.9 shipped for two years

- **Lesson:** check `initial_foreign_debt_ratio` and `zeta_D` against the creditor breakdown of
  public debt; they move the foreign-held debt path from the first period.
- **What happened:** the initial files had both at 0.26. PR #12's macro refresh shipped
  `initial_foreign_debt_ratio` 0.76 and `zeta_D` 0.9, and these stayed until PR #39 (2026) set
  both to 0.262, the external-creditor share of public debt in the World Bank QPSD for 2024Q4. The
  code sets the two equal.
- **Evidence:** https://github.com/EAPD-DRB/OG-IDN/commit/621769f755e48e2acc470857782872d7ac108383 (0.26);
  https://github.com/EAPD-DRB/OG-IDN/commit/3c6901666dd93c9f43aceb6ea1f75edf47c00146 (https://github.com/EAPD-DRB/OG-IDN/pull/12, 0.76 and 0.9);
  https://github.com/EAPD-DRB/OG-IDN/commit/3e6541fe093b4125755b26b7041a44270138f85d (https://github.com/EAPD-DRB/OG-IDN/pull/39, 0.262).
- **When:** 2024-08 to 2026-06.

### r_gov: the wedge has no Indonesian input; a centered debt-elastic premium

- **Lesson:** the family's `r_gov_scale` and `r_gov_shift` come from a cross-country regression,
  not from the country's data. A debt-elastic premium has to be centered on the debt anchor, or it
  moves the steady state.
- **What happened:** PR #38 removed the live OLS that produced `r_gov_shift` −0.03377 and
  `r_gov_scale` 0.24485. It fit a fixed quadratic from Li, Magud and Werner (emerging markets) with
  no Indonesian input, so the JSON values were already exactly its output, and `statsmodels` was
  dropped. PR #55 added `r_gov_DY2 (D/Y − 0.40)^2` with `r_gov_DY2` 0.04 and `r_gov_DY` −0.032, and
  recentred `r_gov_shift` to −0.04017. The premium is zero at the 0.40 target, so the steady state
  does not move. It adds about 36 bp at D/Y 0.70 and 144 bp at 1.0. The chapter says that a premium
  with its vertex at zero debt would compound any debt overshoot into runaway debt service, and it
  names 0.02 as a more conservative choice.
- **Evidence:** https://github.com/EAPD-DRB/OG-IDN/pull/38; https://github.com/EAPD-DRB/OG-IDN/pull/55; chapter at https://github.com/EAPD-DRB/OG-IDN/blob/a52f2b9c557ee4a351458b9c4246080d9ea83ca2/docs/book/content/calibration/macro.md
- **When:** 2026-04 (PR #38), 2026-07 (PR #55).

## og-country-calibration/references/fiscal-consistency.md

### alpha_G on a narrower basis than revenue and debt: baseline debt went negative before tG1

- **Lesson:** put `alpha_G` on the same statistical basis as revenue and the debt anchors. The
  steady state cannot show the error, because steady-state `G` comes from the closure; the
  transition shows it.
- **What happened:** PR #39 set `alpha_G` 0.1113 from the IMF GFS Statement of Operations (2023,
  total expense about 14.0% of GDP). With revenue near 15% and spending near 12%, the baseline ran a
  primary surplus of 2–4% of GDP every period. Because the closure starts at `tG1` = 20, the
  debt ratio fell from 0.40 through zero to about −0.23 before the rule pulled it back. A commit
  in PR #55 set 0.14 on the IMF WEO general-government basis: expenditure of about 16.7% of GDP,
  less about 2% interest and the 0.78% in `alpha_T`. The baseline debt path then eases to about
  0.31 by `tG1` and returns to 0.40. The steady state did not change. Before PR #39 the JSON had
  0.132 (from August 2024; 0.03 in the initial files).
- **Evidence:** https://github.com/EAPD-DRB/OG-IDN/commit/6703cff185510f3ced0ccbba8eecd05237dd574e;
  https://github.com/EAPD-DRB/OG-IDN/commit/a135df1b61ccb278a9fdf2e0dda98f0689387a20 (CHANGELOG and chapter text); https://github.com/EAPD-DRB/OG-IDN/pull/55;
  https://github.com/EAPD-DRB/OG-IDN/pull/39; chapter at https://github.com/EAPD-DRB/OG-IDN/blob/a52f2b9c557ee4a351458b9c4246080d9ea83ca2/docs/book/content/calibration/macro.md
- **When:** 2026-06 to 2026-07.

## og-country-calibration/references/provenance.md

### The connected run overwrote documented values on every call

- **Lesson:** under `update_from_api=True`, refresh only what has a single documented live source.
  Freeze the rest in the JSON with its source, and make the offline default reproduce the connected
  run.
- **What happened:** until PR #55, the connected calibration re-pulled the debt ratios (World Bank
  QPSD), `gamma` (ILOSTAT) and `alpha_T`/`alpha_G` (IMF GFS) on every call, over the values the
  chapter documents, so the offline default and the connected run drifted apart. PR #55 refreshes
  only `g_y_annual` and adds `ogidn/update_baseline.py`, which bakes the live pieces (UN
  demographics, the `e` matrix, `g_y_annual`) into the JSON. Before that, PR #38 (ported from OG-ZAF
  #103, #106 and #111) wrapped the network calls in `_fetch_wb_data` and `_get_imf_macro_params`,
  gave the World Bank annual and quarterly pulls separate `try/except` blocks so that one failure
  no longer suppressed the other, and replaced `pandas-datareader` with `requests`. Tests stub the
  network: `test_get_macro_params_update_from_api_true_returns_only_g_y`,
  `test_get_macro_params_wb_failure_keeps_packaged_value` and
  `test_main_bakes_live_overlay_into_json`. PR #55 says it mirrors OG-PHL #68.
- **Evidence:** https://github.com/EAPD-DRB/OG-IDN/pull/55; https://github.com/EAPD-DRB/OG-IDN/pull/38; https://github.com/EAPD-DRB/OG-IDN/commit/99160b80d10c60c21cf26e9d8a80dcac744f81f8; tests in
  https://github.com/EAPD-DRB/OG-IDN/blob/a52f2b9c557ee4a351458b9c4246080d9ea83ca2/tests/test_macro_params.py and https://github.com/EAPD-DRB/OG-IDN/blob/a52f2b9c557ee4a351458b9c4246080d9ea83ca2/tests/test_update_baseline.py
- **When:** 2026-04 to 2026-07.

## og-country-calibration/references/taxes-informality.md

### Standing check: the bequest tax: IDN ships 0

- **Lesson:** compute `tau_bq` from collections over model bequest flows, and grep every port for
  it.
- **What happened:** the first OG-IDN commit shipped `tau_bq = 0.2`. PR #12 set it to 0.0 in
  August 2024, and the taxes chapter says wealth and bequest taxes are zero in the default
  calibration. upstream/main ships 0.0 in both the single-industry and the multisector JSON. Zero
  was set by statement, not derived from collections.
- **Evidence:** 0.2 in https://github.com/EAPD-DRB/OG-IDN/commit/621769f755e48e2acc470857782872d7ac108383;
  0.0 in https://github.com/EAPD-DRB/OG-IDN/commit/3c6901666dd93c9f43aceb6ea1f75edf47c00146
  (https://github.com/EAPD-DRB/OG-IDN/pull/12); current JSON at
  https://github.com/EAPD-DRB/OG-IDN/blob/a52f2b9c557ee4a351458b9c4246080d9ea83ca2/ogidn/ogidn_default_parameters.json
- **When:** 2024-06 (0.2), 2024-08 (0.0); checked at upstream/main a52f2b9 on 2026-10-19.

### Informality: the maturity ladder: a structural two-sector demo ("Option B")

- **Lesson:** OG-Core's multi-industry machinery with an informal industry (no CIT, no VAT, lower
  capital intensity, its own consumption share) is illustrative, not revenue-anchored.
- **What happened:** a UN-tutorial script, `run_og_idn_informal.py`, sets `M = I = 2` with the
  first industry informal: `gamma` 0.1 against 0.41, `cit_rate` 0 against 0.22, `tau_c` 0 against
  0.11, `alpha_c` 0.36 and 0.64 (36% of GDP, from a World Bank document), and an identity
  `io_matrix`. The reform formalizes it (informal `gamma` to 0.3, full CIT and VAT, `alpha_c` 0.25).
  Nothing is anchored to revenue. The "Option B" label comes from OG-ETH's informality assessment,
  which calls this OG-IDN script the richest explicit treatment in the family.
- **Evidence:** https://github.com/EAPD-DRB/OG-IDN/commit/71383e69a6df2df99a4ad2c2b74ec94c2f08c797
  (https://github.com/EAPD-DRB/OG-IDN/pull/29); script at
  https://github.com/EAPD-DRB/OG-IDN/blob/a52f2b9c557ee4a351458b9c4246080d9ea83ca2/docs/book/content/UNtutorial/materials/PrevReformsNotebooks/run_scripts/run_og_idn_informal.py;
  assessment at
  https://github.com/marcelolafleur/OG-ETH/blob/356673faefe0e072abf5d5f7cb45b66bf0803930/INFORMALITY.md
- **When:** 2025-03 (script); 2026-07 (ETH assessment).

### Linear income taxes without microdata: rates tuned to the debt path, docs left at statutory

- **Lesson:** with no microdata, a linear ETR is a single number to source from collections. If
  it is tuned to a fiscal path instead, record that, and update the chapter.
- **What happened:** OG-IDN uses `tax_func_type` "linear". Issue #5's checklist said "assume
  linear tax functions if we can't find taxes by income group". PR #12 set the ETR to 0.18, both
  MTRs to 0.20 and `tau_c` to 0.11 (the initial files had `cit_rate` 0.27 and `tau_c` 0.05; PR #12
  set `cit_rate` 0.22). On 2024-08-07, in PR #19, these moved within a few hours: ETR 0.06, MTRs
  0.15 and `tau_c` 0.04; then ETR 0.117 and `tau_c` 0.10; then ETR 0.119. The last commit added
  debt-to-GDP plots named for (`tau_c`, ETR) pairs (`tauc7_etr10`, `tauc10_etr11`, `tauc10_etr115`,
  `tauc10_etr117`, `tauc11_etr12`). ETR 0.119, MTRs 0.15 and `tau_c` 0.10 still ship. The taxes
  chapter at a52f2b9 still says an 18% ETR, 22% MTRs and 11% VAT. The dashboard has a total `REV/Y`
  row but none by instrument.
- **Evidence:** https://github.com/EAPD-DRB/OG-IDN/issues/5; https://github.com/EAPD-DRB/OG-IDN/commit/3c6901666dd93c9f43aceb6ea1f75edf47c00146 (https://github.com/EAPD-DRB/OG-IDN/pull/12);
  https://github.com/EAPD-DRB/OG-IDN/commit/086920c7ab86f064cc986d7b52dbcbf2c74d3fef, https://github.com/EAPD-DRB/OG-IDN/commit/2c5d9d82864d6d64206d2ec2b137f29778da0f51
  and https://github.com/EAPD-DRB/OG-IDN/commit/d9a8498e544908796f40ab0e97e61bbd49714633 (https://github.com/EAPD-DRB/OG-IDN/pull/19); chapter at
  https://github.com/EAPD-DRB/OG-IDN/blob/a52f2b9c557ee4a351458b9c4246080d9ea83ca2/docs/book/content/calibration/taxes.md; JSON at
  https://github.com/EAPD-DRB/OG-IDN/blob/a52f2b9c557ee4a351458b9c4246080d9ea83ca2/ogidn/ogidn_default_parameters.json
- **When:** 2024-08; still true at a52f2b9 (2026-08-31).

## og-country-calibration/references/households-demographics.md

### Earnings (the e ability matrix): the Gini tilt to 38.3

- **Lesson:** the family reuses OG-USA's `e` matrix with a single-scalar exponential tilt to the
  country's Gini.
- **What happened:** OG-IDN's `get_e_interp` tilts the OG-USA matrix to `gini_to_match=38.3`,
  which its docstring gives as Indonesia's 2023 World Bank Gini (`SI.POV.GINI`). `calibrate.py`
  calls it with the default. Only the tilt ships; there is no age-shape step. The earnings
  chapter describes the same method.
- **Evidence:** https://github.com/EAPD-DRB/OG-IDN/commit/014b3ea2b3baed29813c617e0cce0af01f6c83f7
  (https://github.com/EAPD-DRB/OG-IDN/pull/10); current code at
  https://github.com/EAPD-DRB/OG-IDN/blob/a52f2b9c557ee4a351458b9c4246080d9ea83ca2/ogidn/income.py
- **When:** 2024-08; still true at upstream/main a52f2b9.

### Demographics: method and country_id: one named constant

- **Lesson:** use a single named constant (`UN_COUNTRY_CODE`) at both call sites, not an inline
  literal.
- **What happened:** OG-IDN added `country_id="360"` in June 2024. Inside PR #12 a commit changed
  both call sites to "710" (South Africa); the next day, in the same PR, `UN_COUNTRY_CODE = "360"`
  replaced the literals, so main never shipped 710. The constant is now also used by
  `update_baseline_demographics.py`. There is no test that pins it to 360.
- **Evidence:** https://github.com/EAPD-DRB/OG-IDN/commit/d1c42082742b8b8b59bc6091de40b6b81e4dbae6
  (360); https://github.com/EAPD-DRB/OG-IDN/commit/af8abdc35a0765098ecd7dd05a35e84b20ab67f1 (710);
  https://github.com/EAPD-DRB/OG-IDN/commit/96cdac53fbcf1cc43982ddab2fe8065799632cb3 (constant);
  https://github.com/EAPD-DRB/OG-IDN/pull/12.
- **When:** 2024-06 to 2024-08.

### Pensions: the factor seed is pinned at the validator cap

- **Lesson:** for a high-denomination currency, express `mean_income_data` in millions, and check
  that the factor seed sits in the validator range; a seed of exactly 500,000 was probably clipped.
- **What happened:** OG-IDN upstream/main ships `initial_guess_factor_SS` exactly 500,000.0,
  OG-Core's validator maximum, with `mean_income_data` 77,205,806 rupiah (about 7.72e7). PR #55
  raised the seed from 71,707 and says the true model-to-rupiah factor is about 1e8, so the seed is
  pinned at the cap and the `r` and `TR` guesses carry the speed-up. The multisector JSON still
  ships 71,707. OG-Core's `SS_fsolve` divides the factor residual by 1,000,000.
- **Evidence:** https://github.com/EAPD-DRB/OG-IDN/pull/55;
  https://github.com/EAPD-DRB/OG-IDN/commit/99160b80d10c60c21cf26e9d8a80dcac744f81f8; CHANGELOG
  0.2.0 at
  https://github.com/EAPD-DRB/OG-IDN/blob/a52f2b9c557ee4a351458b9c4246080d9ea83ca2/CHANGELOG.md;
  JSON at
  https://github.com/EAPD-DRB/OG-IDN/blob/a52f2b9c557ee4a351458b9c4246080d9ea83ca2/ogidn/ogidn_default_parameters.json;
  `mean_income_data` from https://github.com/EAPD-DRB/OG-IDN/commit/e0c5fc52820672ae2de4f5167c0486704c3b0440
  (https://github.com/EAPD-DRB/OG-IDN/pull/16); cap at
  https://github.com/PSLmodels/OG-Core/blob/81f45496b9aec37bc82dc22aeebba31f055ca5e2/ogcore/default_parameters.json
  and residual scaling in
  https://github.com/PSLmodels/OG-Core/blob/81f45496b9aec37bc82dc22aeebba31f055ca5e2/ogcore/SS.py
- **When:** 2026-07 (seed, OG-IDN 0.2.0); checked at upstream/main a52f2b9 on 2026-10-19; cap
  checked on OG-Core master 81f4549 (v0.21.2).

### Pensions: OG-Core's US-style system, with no payroll tax

- **Lesson:** check the pension block was set for the country, not left at the template's system.
- **What happened:** OG-IDN at a52f2b9 ships `pension_system` "US-Style Social Security" with
  `replacement_rate_adjust` [[1.0]], `retirement_age` 65, `avg_earn_num_years` 35 and
  `tau_payroll` 0.0. No chapter calibrates Indonesian pensions. The macro chapter leaves social
  security out of `alpha_T` "since it is modeled specifically". The only changes to
  `replacement_rate_adjust` were shape fixes for OG-Core's schema (see the solving-tuning entry
  below).
- **Evidence:** https://github.com/EAPD-DRB/OG-IDN/blob/a52f2b9c557ee4a351458b9c4246080d9ea83ca2/ogidn/ogidn_default_parameters.json;
  https://github.com/EAPD-DRB/OG-IDN/blob/a52f2b9c557ee4a351458b9c4246080d9ea83ca2/docs/book/content/calibration/exogenous_parameters.md;
  https://github.com/EAPD-DRB/OG-IDN/blob/a52f2b9c557ee4a351458b9c4246080d9ea83ca2/docs/book/content/calibration/macro.md
- **When:** checked at a52f2b9 (2026-08-31).

### The income scale: GDP per capita through an inverted exchange rate

- **Lesson:** state the concept (GDP per capita or household income), the year and the exchange
  rate in the right direction, and recompute the product.
- **What happened:** PR #16 set `mean_income_data` to IDR 77,205,806, "based on per capita GDP in
  2022 of $4,788 and a current exchange rate of 0.000062 IDR to 1 USD". The rate is actually US
  dollars per rupiah. 4,788 / 0.000062 = 77,225,806, which is 20,000 more than the value shipped.
  The initial files had 58,644.92 from the template. The value is GDP per capita, not household
  income (compare PHL's "The income scale: mean_income_data was family income"). It still ships.
- **Evidence:** https://github.com/EAPD-DRB/OG-IDN/pull/16; https://github.com/EAPD-DRB/OG-IDN/commit/e0c5fc52820672ae2de4f5167c0486704c3b0440;
  https://github.com/EAPD-DRB/OG-IDN/commit/621769f755e48e2acc470857782872d7ac108383 (58,644.92)
- **When:** 2024-08; still shipped at a52f2b9.

### Hours by age: the BPS table's units were never settled

- **Lesson:** before calibrating `chi_n`, confirm the units of the hours table with the agency.
- **What happened:** issue #26 (open since 2025-03) found BPS's table "Population 15 Years of Age
  and Over Who Worked During the Previous Week by Age Group and Total Working Hours, 2008–2024",
  but its author could not tell the units ("should 668.47 have another zero on the end?"). Issue
  #18 (open since 2024-08) records a workshop participant pointing to a biennial BPS survey that
  covers income, consumption and informal business. Neither source is used. At a52f2b9 the repo
  has no hours-by-age calibration, and the Frisch elasticity is 0.4 from Altonji (1986).
- **Evidence:** https://github.com/EAPD-DRB/OG-IDN/issues/26; https://github.com/EAPD-DRB/OG-IDN/issues/18; https://github.com/EAPD-DRB/OG-IDN/blob/a52f2b9c557ee4a351458b9c4246080d9ea83ca2/docs/book/content/calibration/households.md
- **When:** 2024-08 to 2026-08.

### ogcore 0.16.3: a JSON on the old demographic convention ran on another country's period-0 values

- **Lesson:** when ogcore changes the demographic convention, regenerate the packaged demographics
  and raise the ogcore floor in the same PR. A missing new parameter falls back to ogcore's default
  without any warning.
- **What happened:** ogcore 0.16.3 (OG-Core PR #1073) shifted `omega`, `g_n`, `imm_rates` and `rho`
  by one period and added `g_n_preTP`, `imm_rates_preTP` and `rho_preTP`. PR #52 says a baseline
  built on the old convention no longer satisfied the resource constraint and, without the new
  seeds, silently used ogcore's default country's period-0 values. PR #52 ported `update_baseline.py`
  from OG-ZAF/OG-ETH, added the seeds and refreshed the population arrays and `e`; the macro values
  were unchanged. The resource-constraint error was 0.00056 against `RC_TPI` 0.001.
  `create_doc_figures.py` still passed the removed `pre_pop_dist` keyword, and the multisector JSON
  was left for a later PR.
- **Evidence:** https://github.com/EAPD-DRB/OG-IDN/pull/52; https://github.com/EAPD-DRB/OG-IDN/commit/e092d0dcd592e398b418293cda42d7089a448e21
- **When:** 2026-07 (ogcore 0.16.3).

### ogcore 0.18: a stale rebuild would have undone the recalibration, and OG-USA's file stopped loading

- **Lesson:** regenerate only the demographic keys, from current main, with a guard that
  everything else is unchanged. Read another repo's parameter file as raw JSON, not through
  `Specifications`.
- **What happened:** PR #62, written against OG-Core's `demog_J` branch, rebuilt the whole JSON
  from an older main and would have undone PR #55. PR #69 replaced it and kept its call-site fixes
  (`income_percentiles=p.lambdas.flatten()` in both `get_pop_objs` calls, and `omega_SS` summed over
  J before `get_e_interp`). It ported OG-PHL's demographics-only tool, whose guard keeps every other
  key byte-for-byte; the tool loads the base JSON without the demographic keys so that it works
  across the schema change. The multisector arrays, an older data vintage, were expanded to the new
  shape mechanically. `get_e_interp` had loaded OG-USA's master JSON through `Specifications`,
  which ogcore 0.18 rejected; it now reads the raw values, though it still downloads that file at
  calibration time. The steady state was the same as before (r 0.0626, D/Y 0.40). The same PR set
  `TPI_outer_method` "anderson" and `nu` 0.2 in the base JSON only, and tests for the tool followed
  (stubbed, no network).
- **Evidence:** https://github.com/EAPD-DRB/OG-IDN/pull/62 (closed); https://github.com/EAPD-DRB/OG-IDN/pull/69; https://github.com/EAPD-DRB/OG-IDN/commit/533efebdbf2bea3c374c5e8628f173901c03368d;
  https://github.com/EAPD-DRB/OG-IDN/commit/8d12fcdd462a9b4abcf38159c20669d4c051aba8; https://github.com/EAPD-DRB/OG-IDN/commit/a26d9ac3cfe2d50f71f046bd7d5cbecc39b24df3;
  https://github.com/EAPD-DRB/OG-IDN/commit/3c9460bd946e1fb0673d92d5ae8e90a24a57952d
- **When:** 2026-07 to 2026-08 (ogcore 0.18).

### Discontinuities: RC_TPI loosened to 0.001 at launch

- **Lesson:** a loosened `RC_TPI` in the packaged JSON needs a per-period error table, or it should
  be tightened.
- **What happened:** during the August 2024 launch, `RC_TPI` was switched between 1e-05 and 0.001
  in several commits and ended at 0.001, ten times OG-Core's default of 1e-4. The issue list names
  PR #15 "Change RC tolerance"; its body says only that it changes the TPI tolerance. It still
  ships 0.001. PR #52 reported an error of 0.00056 against it.
- **Evidence:** https://github.com/EAPD-DRB/OG-IDN/commit/6226d425c83b54d5898519df2baddacb51e32654;
  https://github.com/EAPD-DRB/OG-IDN/commit/528527f1346696915738a31a4066c1489624feb0; https://github.com/EAPD-DRB/OG-IDN/pull/15; https://github.com/EAPD-DRB/OG-IDN/pull/52
- **When:** 2024-08; still 0.001 at a52f2b9.

## og-country-calibration/references/validation-dashboard.md

### The steady-state dashboard: a data-comparison table in macro.md

- **Lesson:** put a table in `macro.md` comparing the solved steady state with data targets, each
  with a source.
- **What happened:** OG-IDN's macro chapter has a seven-row table: `K_f/K`, `r`, `K/Y`, `C/Y`,
  `I/Y`, `D/Y` and `REV/Y`, each with prior baseline, recalibrated value, Indonesian data and
  source (BI IIP, World Bank, IMF WEO). It has no PIT, CIT, `TR/Y` or `NX/Y` rows and is not tiered
  fiscal first.
- **Evidence:** https://github.com/EAPD-DRB/OG-IDN/commit/185c470053e75fda9abf12f108fe366aa2578eb1;
  https://github.com/EAPD-DRB/OG-IDN/pull/55.
- **When:** 2026-07.

### The standard reform after recalibration: the same CIT cut, different answers

- **Lesson:** rerun the repo's example reform after a recalibration and report both sets of
  results. The open-economy block decides how much capital a tax cut attracts.
- **What happened:** for the same reform (`cit_rate` 22% to 20%), PR #52 (before the
  recalibration) reported steady-state changes of Y +0.10%, K +0.25% and r +0.02%, with Y +0.12% in
  2025. After PR #55 (`zeta_K` 0.42, world rate 0.05, debt target 0.40) they were Y +0.07%,
  K +0.21% and r +0.09%, with Y +0.07% in 2025.
- **Evidence:** tables in https://github.com/EAPD-DRB/OG-IDN/pull/52 and https://github.com/EAPD-DRB/OG-IDN/pull/55.
- **When:** 2026-07 (ogcore 0.16.3).

## og-country-calibration/references/solving-tuning.md

### OG-Core schema changes broke the packaged JSON three times

- **Lesson:** keep a test that loads every packaged JSON into the installed ogcore's
  `Specifications`, and update the JSON before the OG-Core change ships.
- **What happened:** PR #33 pinned `marshmallow<4.0.0` after a breaking change in ParamTools. PR #35
  removed `initial_guess_w_SS` ahead of OG-Core PR #1042 ("OG-IDN will break without this
  change"). Issue #37 reported `ValidationError: replacement_rate_adjust: Not a valid list` from
  the example script. One commit removed the key from the multisector JSON, and PR #38 fixed the
  shape in the base JSON. `test_packaged_defaults_load_into_specifications` now loads both JSONs.
- **Evidence:** https://github.com/EAPD-DRB/OG-IDN/pull/33; https://github.com/EAPD-DRB/OG-IDN/pull/35; https://github.com/EAPD-DRB/OG-IDN/issues/37; https://github.com/EAPD-DRB/OG-IDN/commit/964d4d9d8810a84924ed7c3ec128c1a9f488b0d3;
  https://github.com/EAPD-DRB/OG-IDN/pull/38; https://github.com/EAPD-DRB/OG-IDN/blob/a52f2b9c557ee4a351458b9c4246080d9ea83ca2/tests/test_macro_params.py
- **When:** 2025-04 to 2026-04.

### The environment: a lock pinning an old ogcore, a manifest missing a JSON, pip's silent fallback

- **Lesson:** check which ogcore the documented setup actually installs, and test the built
  package from a clean environment.
- **What happened:** PR #40 (conda to uv) found that `MANIFEST.in` listed only one of the two
  packaged JSONs, and that `__init__.py` said 0.0.7 while `setup.py` said 0.0.8. It added a CI step
  that installs the built package and loads both JSONs and the SAM. The `uv.lock` committed in that
  migration pinned ogcore 0.15.13 after 0.16.1 was out. PR #41 proposed dropping the lock and was
  closed in favour of PR #42, which keeps the lock with weekly Dependabot updates. PR #51 put a floor
  under `jupyter-book` (`>=1.0,<2.0`), as OG-PHL did after its docs build broke. PR #68 found that
  `pip install ogidn` on a stock Mac's Python 3.9 silently installed ogidn 0.0.7 with ogcore 0.14.5.
  The README now gives only the OG installer and a manual uv path. Dependabot's ogcore bumps to
  0.18.1, 0.19.0 and 0.20.0 (PRs #72, #76, #80) were closed unmerged; the 0.18 move was done by hand
  in PR #69, and PR #83 refreshed the lock (ogcore 0.20.0 at a52f2b9).
- **Evidence:** https://github.com/EAPD-DRB/OG-IDN/pull/40; https://github.com/EAPD-DRB/OG-IDN/pull/41; https://github.com/EAPD-DRB/OG-IDN/pull/42; https://github.com/EAPD-DRB/OG-IDN/pull/51; https://github.com/EAPD-DRB/OG-IDN/pull/68; https://github.com/EAPD-DRB/OG-IDN/pull/72; https://github.com/EAPD-DRB/OG-IDN/pull/76; https://github.com/EAPD-DRB/OG-IDN/pull/80;
  https://github.com/EAPD-DRB/OG-IDN/pull/83
- **When:** 2026-06 to 2026-08.

## og-multi-industry-calibration/references/structure.md

### An informal industry as an illustration

- **Lesson:** (structure.md, One worked set) an informal industry with no corporate or consumption
  tax and low capital intensity can be built, but stays illustrative until anchored to revenue.
- **What happened:** see "Informality: the maturity ladder: a structural two-sector demo
  ("Option B")" in this file (M = I = 2, informal `gamma` 0.1, no CIT or VAT, nothing anchored to
  revenue).
- **Evidence:** as in that entry.
- **When:** 2025-03.

### The industry list was not documented

- **Lesson:** put the list of industries and goods, and their mapping from the SAM, in the docs.
- **What happened:** PR #22 added the multisector JSON (M = 7 industries, I = 5 goods), built from
  the IFPRI 2018 SAM shipped as `ogidn/data/002_IFPRI_SAM_IDN_2018_SAM.csv`, with a `read_SAM`
  function and tests. Issue #36 (open since 2025-08) asks for the list of sectors and where it is
  documented.
- **Evidence:** https://github.com/EAPD-DRB/OG-IDN/pull/22; https://github.com/EAPD-DRB/OG-IDN/issues/36; JSON at https://github.com/EAPD-DRB/OG-IDN/blob/a52f2b9c557ee4a351458b9c4246080d9ea83ca2/ogidn/ogidn_multisector_default_parameters.json
- **When:** 2025-03 to 2026-08.

## og-multi-industry-calibration/references/electricity.md

### Checking the electricity inputs: the survey, the tables, and own generation

- **Lesson:** (electricity.md, Checking the electricity inputs by industry) no table source is
  reliable alone; a business survey is the referee; own generation is not a purchase.
- **What happened:** BPS's survey of large and medium manufacturers gives electricity at 0.91% of
  output (2019), against 1.18% in the OECD table (2019, about 30% high) and 0.88% and 0.78% in the
  2018 and 2023 IFPRI SAMs. Indonesian manufacturers generated 10.2 TWh themselves against 30.2 TWh
  bought, about a quarter of what they used.
- **Evidence:** mini-SAM `docs/FINDINGS.md` at 6621c7a (repository marcelolafleur/mini-SAM; unpublished when written), entry "national business surveys against the tables" (2026-11-05);
  extraction in mini-SAM `data/external/annual/bps_manufacturing/MANIFEST.yaml`.
- **When:** 2026-11.

## og-multi-industry-calibration/references/alignment.md

### Packaging: a self-contained multi file drifted from the base

- **Lesson:** (alignment.md, Packaging: the overlay) a full copy of the base with the industry keys
  merged in drifts as soon as the base moves.
- **What happened:** OG-IDN's multisector JSON is a full parameter set (116 keys). 28 of its values
  differ from the base JSON, 21 of them economy-wide: `g_y_annual`, `e`, `delta_annual`,
  `delta_g_annual`, `world_int_rate_annual`, `zeta_K`, `alpha_G`, `debt_ratio_ss`,
  `initial_debt_ratio`, `r_gov_shift`, `delta_tau_annual`, `nu`, the three `initial_guess_*_SS`,
  `omega`, `omega_SS`, `omega_S_preTP`, `g_n`, `g_n_ss` and `imm_rates`.
- **Evidence:** `ogidn/ogidn_multisector_default_parameters.json` and
  `ogidn/ogidn_default_parameters.json` at
  [a52f2b9](https://github.com/EAPD-DRB/OG-IDN/commit/a52f2b9c557ee4a351458b9c4246080d9ea83ca2),
  compared for this entry.
- **When:** checked 2026-11-26 at a52f2b9 (2026-08-31).

## og-solver-diagnosis/references/solve-procedures.md

### Warm-starting the steady state: the right factor seed cannot be entered as a parameter

- **Lesson:** `initial_guess_factor_SS` is capped at 500,000, while a high-denomination currency
  needs far more, so pass `factor` directly.
- **What happened:** OG-IDN's true factor is about 1e8, roughly 200 times the cap, so its shipped
  seed sits at 500,000. Details and evidence are in the Pensions entry above.
- **Evidence:** https://github.com/EAPD-DRB/OG-IDN/pull/55.
- **When:** 2026-07.
