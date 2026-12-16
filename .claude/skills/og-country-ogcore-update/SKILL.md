---
name: og-country-ogcore-update
description: >-
  Make an OG-Core country model (OG-USA, OG-UK, OG-PHL, OG-ZAF, OG-IDN, OG-ETH or a new country)
  work with and use the most recent OG-Core release. Use before any calibration, run or PR in a
  country repo (to confirm it targets the newest ogcore), when a country repo pins an older ogcore,
  when an ogcore release breaks or changes a country model, when asked to "update to the latest
  OG-Core" or "bump ogcore", and when an OG-Core change might break the country repos downstream.
  Covers finding the newest release, the migration notes for every release, a parameter-file
  compatibility check, the pin, tests and the PR.
---

# Keeping a country model on the newest OG-Core

**Rule: country work targets the newest OG-Core release.** Before calibrating, running or opening
a PR in a country repo, check which ogcore it pins and which one it was last tested against. If a
newer release exists, bring the repo up to it first (or tell the user why not), so calibration
effort is not spent on an old model and results are comparable across countries. "Uses" matters as
much as "works": a release can add a feature the country needs (a pension system, income-group
rates, a solver safeguard); point those out.

## Steps

1. **Find the newest ogcore.** The released version is on PyPI
   (`pip index versions ogcore`, or `https://pypi.org/pypi/ogcore/json`) and at the top of
   OG-Core's `CHANGELOG.md` (`## [x.y.z] - date`) and `pyproject.toml` on `master`. If master is
   ahead of PyPI, say so: country repos pin released versions; an unreleased ogcore goes in only
   through a country branch that pins the OG-Core branch, and only when the user asks.
2. **Read the country's pin and environment:** `pyproject.toml` (`dependencies`), `environment.yml`
   or `setup.py`, `uv.lock`, the Python version, and the CI workflow. Note the ogcore version
   actually installed in the lock, not only the floor. Current state of the six repos:
   [references/country-status.md](references/country-status.md) (check it against the repo; it
   records one date).
3. **List what changed between the two versions:**
   [references/ogcore-api-changes.md](references/ogcore-api-changes.md), newest first, each item
   marked BREAKING (code errors), RESULTS (runs, numbers move) or NEW (optional capability). For a
   range it does not cover, diff the releases yourself:
   ```bash
   git -C OG-Core diff v<old>..v<new> -- ogcore/default_parameters.json CHANGELOG.md
   git -C OG-Core log --oneline v<old>..v<new> -- ogcore/<module>.py
   ```
   (tags are `v0.25.4` style; if a tag is missing, use the release commit from the CHANGELOG
   date.)
4. **Check the packaged parameters against the new ogcore:**
   ```bash
   python .claude/skills/og-country-ogcore-update/scripts/compare_params.py \
       <country>/og<xxx>/og<xxx>_default_parameters.json            # installed ogcore
   python .../compare_params.py <json> --ogcore-json OG-Core/ogcore/default_parameters.json
   ```
   It reports keys ogcore no longer knows, values whose shape no longer fits, and ogcore
   parameters the country never sets (these fall back to OG-Core's mostly-US defaults: each needs a
   reason or a country value; see og-country-calibration).
5. **Find every use of a changed API in the country code:** grep the package, examples, tests and
   docs for each BREAKING name (`from ogcore`, `ogcore.`, direct indexing such as `p.tau_payroll[`).
6. **Update the pin** to the new floor (`ogcore>=x.y.z`) everywhere it appears, refresh the lock
   (`uv lock --upgrade-package ogcore` or the repo's tool), and raise the country's Python floor
   if ogcore's `requires-python` moved. Keep unrelated lock churn out of the diff.
7. **Fix what breaks, then decide what RESULTS changes mean.** For each RESULTS item, say whether
   it touches this country (e.g. a pension change matters only if the country's `pension_system`
   uses it) and the expected direction. Changed defaults the country should keep at the old value
   go into its JSON explicitly, with a comment in the PR; ask the user when the choice is a
   modeling one.
8. **Use what is new where it helps:** list NEW items relevant to this country (one line each, with
   why) and ask the user before adopting any that change the calibration.
9. **Test** (og-pr-tests): import smoke, packaged data, value pins, `compare_params.py` clean, the
   fast suite as CI runs it. Then, with the user's go (hours of compute; og-run), the example run,
   compared with the previous baseline's saved output: every moved number should trace to a
   RESULTS item. A move nothing explains is a bug to diagnose (og-solver-diagnosis) before release.
10. **Release locally, ask before pushing:** bump the country package version, add a CHANGELOG
    entry ("Updates to ogcore x.y.z": BREAKING fixes, RESULTS changes and their size, NEW features
    adopted), commit. Push and open the PR only on the user's go; never merge.

## When the change is in OG-Core itself

An OG-Core PR can break every country repo. Before opening one that renames, removes or reshapes a
parameter or changes a function signature that country code calls:

- keep the old form working where it is cheap (OG-Core 0.25.3 kept reading the old shapes of
  `tau_payroll`, `fdc_tau` and `tau_p` through `tax.payroll_tax_rate`,
  `pensions.fdc_tau_array` and `pensions.tau_p_array`), and test that it does;
- say in the CHANGELOG what code that indexes the parameter must change, and mark result changes
  in bold;
- grep the six country repos for the name (their clones, or GitHub code search) and list the ones
  affected in the PR description.

## Fragile steps

- Do not overwrite curated calibration values while fixing compatibility: if a parameter is
  renamed, carry the country's value across and add a pin test for it.
- A country's tests and example must pass against the released ogcore, not a local editable
  checkout of OG-Core; install the way users do (og-run).
- Keep `uv.lock` and `.python-version` changes to what the update needs.
