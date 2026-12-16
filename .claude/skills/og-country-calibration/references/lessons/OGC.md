<!-- Copied from EAPD-DRB/Model-tools docs/og-lessons/OGC.md (b9c3ead).
     Edit here, then copy the lessons folder to og-multi-industry-calibration
     (see .claude/skills/README.md). -->

# OG-Core (OGC): lessons behind the OG skills

What happened behind lessons in the OG skills that come from OG-Core itself:
placebo runs on OG-Core's own defaults, OG-Core issues, and reading its code. They record what was
true of the ogcore named in each entry; check the ogcore you run.

Contents (by the skill file each entry backs; search a file for its `###` headings)
- og-multi-industry-calibration/references/inputs.md
- og-multi-industry-calibration/references/alignment.md
- shared/og-run-rules.md

## og-multi-industry-calibration/references/inputs.md

### Public capital: gamma, gamma_g and epsilon are not broadcast across industries

- **Lesson:** (inputs.md, Public capital, Fragile step) with M > 1, `gamma`, `gamma_g` and
  `epsilon` need one value per industry in the overlay, even when equal to the base;
  `delta_tau_annual`, `inv_tax_credit`, `cit_rate` and `Z` take a value per industry and broadcast.
- **What happened:** `Specifications` extrapolates `Z`, `delta_tau_annual`, `cit_rate` and
  `inv_tax_credit` to (T+S) × M, and `tau_c` to (T+S) × I, but leaves `gamma`, `gamma_g` and
  `epsilon` as given; the firm functions read `p.gamma[m]`, `p.gamma_g[m]` and `p.epsilon[m]` for
  each industry m, so a one-element list raises an IndexError at m = 1 (the OG-ZAF audit hit
  this with `gamma`). OG-PHL's and OG-ZAF's overlays carry `gamma_g` and `epsilon` as M equal
  values.
- **Evidence:** `ogcore/parameters.py` (`tp_param_list2`, `tp_param_list3`) and `ogcore/firm.py`
  in the OG-Core master checkout `~/Projects/og-runs/ogcore-master-aa6c/OG-Core`, read on
  2026-11-26; overlays in the PHL and ZAF entries ("Packaging").
- **When:** 2026-11.

## og-multi-industry-calibration/references/alignment.md

### The preference conversion: the identical-industry placebo

- **Lesson:** (alignment.md, The preference conversion, Check) two identical industries with one
  good, then with the good split into equal shares, separate the units effect of the composite
  price from everything else; converting `chi` by `k^(σ−1)` or normalising the index restores the
  one-good result.
- **What happened:** on OG-Core's defaults (ogcore 0.19.1, J = 7, σ = 1.5): one good gives `r`
  0.06285 and labour 0.3330; two identical goods with `chi` as calibrated give `r` 0.07560 (up
  127bp) and labour 0.3647 (up 9.5%), with `p_tilde` 2; the normalised index gives back the
  one-good values to about 1e-13. The follow-up note shows `chi` × 2^(σ−1) and the normalised
  index give identical results to every printed digit, including the solved `factor` and the
  industry prices.
- **Evidence:** [OG-Core#1218](https://github.com/PSLmodels/OG-Core/issues/1218) ("Splitting one
  consumption good into two identical goods changes the steady state", opened 2026-09-08);
  `~/Projects/og-price-discussion/placebo/` (`placebo_identical_industries.py`,
  `placebo_identical_industries_results.json`, `run_log_2026-09-08.txt`) and
  `OG_price_functions/composite_price_followup.tex` (local).
- **When:** 2026-09 (ogcore 0.19.1).

## og-multi-industry-calibration/references/alignment.md

### The TPI starting path uses the aggregates with the last industry's factor shares (2026-11-26)
- **Lesson:** check the transition's first guess of w and r in a multi-industry model before
  diagnosing the calibration (alignment.md, Solving, Warnings).
- **What happened:** OG-Core `TPI.run_TPI` (master aa6c0195; the OG-ETH pin int/eth-pin-v2; the
  combined #1192/#975 branch) sets the starting `w` with `firm.get_w(Y, L, p_m)` and `r` with
  `firm.get_r(Y, K, p_m)`, aggregates with the default `m = -1`, so the last industry's `gamma`
  applies to the whole economy. For OG-ETH's 8-industry overlay (construction last, gamma 0.57,
  economy 0.18) the guessed r was 17.3% and w 0.29 in every period against 3.6% and 0.58 in the
  steady state; the first iteration took 8.5 minutes, prices reached 10-350 times their steady
  state and consumption went negative in 75 periods. A local fix (w and r from the last industry's
  own output, labour and capital, shared as in the steady state; the aggregates when M = 1, so
  single-industry paths are bit-identical) put the guess at r 3.8% falling to 3.6%.
- **Evidence:** og-analysis/eth-multi-industry/probes (tpi_one_iteration.py, tpi_initial_guess.py);
  OG-Core local branch int/eth-pin-v2-tpiguess, commit 41e7aac0 (not pushed).

## shared/og-run-rules.md

### A reform starts from its baseline

- **Lesson:** (shared/og-run-rules.md) a reform reads the baseline's saved output: its steady state
  starts from the baseline's solution and its transition from the baseline's first-year debt,
  public capital and household wealth.
- **What happened:** reading the code. `SS.run_SS` loads the baseline's `SS/SS_vars.pkl` and, with
  `reform_use_baseline_solution` (default true), uses it as the reform's starting values, falling
  back to fresh guesses only if the dimensions differ. `TPI.get_initial_SS_values` reads the
  baseline's `TPI/TPI_vars.pkl` for the first-year debt `D[0]`, public capital `K_g[0]` and, where
  the initial wealth was set from the baseline path, `B[0]` and `b_s[0]`. `fiscal.D_G_path` sets
  `D[0] = initial_debt_ratio · Y[0]` only in the baseline and `D0_baseline` in a reform; `TPI.run_TPI`
  does the same for `K_g0` with `initial_Kg_ratio`. Not stated in the skills until 2026-12-10; found
  in a review of the calibration skills against OG-Core.
- **Evidence:** `ogcore/SS.py` (run_SS), `ogcore/TPI.py` (get_initial_SS_values, run_TPI),
  `ogcore/fiscal.py` (D_G_path) at OG-Core master 1a2e183c.
- **When:** 2026-12-10.
