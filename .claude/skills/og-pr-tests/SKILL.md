---
name: og-pr-tests
description: >-
  Write the tests for a pull request that changes Python code in OG-Core or an OG-Core country
  repo (OG-USA, OG-UK, OG-PHL, OG-ZAF, OG-IDN, OG-ETH or a new country). Use whenever a branch
  adds or edits a function, class, parameter, default value or calibration in a .py file or a
  packaged parameter JSON, before the PR is opened or when a PR's tests are reviewed; also when
  asked to "add tests", "test this change" or "get CI passing" for such a change. Covers which
  tests to write, OG-Core's and the country repos' test conventions, fast vs. `local` tests,
  regenerating expected outputs, and the version and CHANGELOG entry that go with them.
---

# Tests for an OG pull request

**Rule: a PR that changes package Python code adds or updates tests that would fail without the
change.** This holds in OG-Core and in every country repo. Docs-only, CHANGELOG-only and
version-bump-only changes need no new test. A packaged calibration value that changed (the
country's `og<xxx>_default_parameters.json`) gets a value-pinning test.

## Steps

1. **See what changed.** From the repo root:
   ```bash
   python .claude/skills/og-pr-tests/scripts/pr_test_check.py            # vs upstream/origin master
   python .claude/skills/og-pr-tests/scripts/pr_test_check.py --base main # country repos on main
   ```
   It lists each changed package module, the functions and classes edited in it, the test file
   that covers it and whether that file changed, the edited names no test mentions, and whether
   `CHANGELOG.md` and the version changed. It exits 1 if source changed and no test did. In a
   country repo, copy the script in or call it with `--repo <path>`.
2. **Read the change and the existing tests for that module** (`tests/test_<module>.py`). Extend
   the file that is there; match its style (parametrize tables, tiny `Specifications`, expected
   pickles). New module → new `tests/test_<module>.py`.
3. **Write the tests** (what to test: below; patterns:
   [references/ogcore-test-patterns.md](references/ogcore-test-patterns.md) and
   [references/country-test-patterns.md](references/country-test-patterns.md); starting points in
   [templates/](templates/)).
4. **Prove each test bites:** run it, then revert or break the change (`git stash` the source
   file, or flip a sign) and confirm it fails, then restore. A test that passes either way tests
   nothing.
5. **Run the fast suite the way CI does**, plus the affected `local` tests when the change can move
   a solution:
   ```bash
   uv run python -m pytest tests/test_<module>.py -q          # the new tests
   uv run python -m pytest -m "not local and not benchmark"   # OG-Core CI set (make pytest_ci)
   uv run python -m pytest -m "not local"                     # country repos' CI set
   uv run ruff format . && uv run ruff check .                # line length 79
   ```
   Solves (`test_run_SS`, `test_run_TPI`, `test_run_example`) are `local`: hours, so ask before
   running them unless the user already agreed; say which ones the change can affect.
6. **Version and CHANGELOG** (OG-Core and most country repos): bump `version` in
   `pyproject.toml` and `__version__` in `<pkg>/__init__.py` together (patch for fixes, minor for
   new features or changed results), and add a dated `## [x.y.z] - YYYY-MM-DD` entry at the top of
   `CHANGELOG.md` under Added / Changed / Fixed. OG-Core's entries name the new tests ("Adds
   `test_x` and `test_y` to `tests/test_TPI.py`") and say in bold when model results change.
7. **Report** in the PR description: what each new test checks, that it fails without the change,
   the commands run and their results, and which `local` tests were and were not run.

## What to test

| Change | Tests that have worked |
|---|---|
| New or edited function | Hand-computed value on a tiny case (S = 3, J = 1 or 2, T = 3); each branch (`if` on `baseline`, `budget_balance`, `pension_system`, `M > 1`, `zeta_K`); the old behavior where it must not change |
| New parameter | Default value and shape after `Specifications()`; extrapolation to `(T+S)×...`; validator rejects bad values; old-shape input still read (OG-Core keeps backward compatibility, e.g. `tau_payroll` in 0.25.3); a result unchanged when the parameter is off |
| Parameter shape change | Old shape is accepted and expanded; every indexer of the parameter (grep `p.<name>[`) still works; a saved `Specifications` pickle from an earlier version still loads |
| Bug fix | A regression test built from the failing case, smallest that reproduces it (the fresh-start root-finder fix in 0.25.4 used a cubic whose Newton path cycles) |
| Economic identity or invariant | Placebo/invariance checks: e.g. NDC fair at the credited rate (0.25.1), a hybrid system equals its limiting simple system, unit invariance of a TFP residual, resource constraint holds |
| Solver change | Unit test of the new branch on a synthetic residual function; `local` regression of `run_SS`/`run_TPI` against `tests/test_io_data/*.pkl` |
| Results change on purpose | Regenerate the expected pickles (below), say so in bold in CHANGELOG, and explain the size of the change |
| Country calibration value | Value-pinning test on the packaged JSON with the source in a comment (OG-ZAF `tests/test_default_parameters.py`) |
| Country data fetch / API code | `monkeypatch` the fetch; test success, empty payload, failure keeping the packaged value; never hit the network in CI |
| Country repo moved to new ogcore | Import smoke test, packaged-data test, value pins unchanged, `compare_params.py` clean (see og-country-ogcore-update) |

## Fragile steps

- **Expected-output pickles** (`tests/test_io_data/*.pkl`, `tests/OUTPUT*`) are the regression
  baseline. Regenerate them only when the results change on purpose, from a run of the PR's code
  with the test's own inputs, and say in the PR which files changed and why. Never regenerate to
  make a failing test pass without explaining the difference.
- **Don't loosen a tolerance** (`atol`, `rtol`) to get a test passing; find out why it moved.
- **Don't mark a fast test `local`** to hide it from CI. `local` is only for run time.
- **No network, no absolute paths, no dependence on the repo's `OUTPUT_*` folders** in CI tests:
  use `tmp_path`, packaged data via `importlib.resources`, and `monkeypatch`.
- **Keep the change and its tests in one PR**, and keep `uv.lock` out of the diff unless the
  dependency change is the point.

## Related skills

og-run (installing and running for the `local` tests), og-solver-diagnosis (when a regression
moved and you need to know why), og-country-ogcore-update (moving a country repo to a new ogcore).
