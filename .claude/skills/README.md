# Claude skills for OG-Core and its country models

Claude Code loads these skills automatically when it works in this repository. Each skill is one
folder with a `SKILL.md` (when to use it and how) and category subfolders:

- `references/`: the detail, read when the task needs it (methods, lessons, conventions);
- `templates/`: starting points to copy (test files);
- `scripts/`: helpers the skill runs, each with its own tests.

To use a skill in another repository (a country repo), copy its folder into that repository's
`.claude/skills/` or into `~/.claude/skills/`. Each folder is self-contained.

## The skills

| Skill | Use it to |
|---|---|
| [og-country-calibration](og-country-calibration/SKILL.md) | Calibrate a new country model or update, review or research one (single industry) |
| [og-multi-industry-calibration](og-multi-industry-calibration/SKILL.md) | Build or review a multi-industry overlay from a SAM or IO tables |
| [og-run](og-run/SKILL.md) | Install and run a model the way its users do, and collect the output |
| [og-solver-diagnosis](og-solver-diagnosis/SKILL.md) | Find the root cause of a solve that fails, stalls or looks wrong |
| [og-scenario-report](og-scenario-report/SKILL.md) | Design reforms and present baseline-vs-reform results |
| [og-country-ogcore-update](og-country-ogcore-update/SKILL.md) | Make a country model work with, and use, the newest OG-Core release |
| [og-pr-tests](og-pr-tests/SKILL.md) | Write the tests for a PR that changes Python code, in OG-Core or a country repo |

## Where the content comes from

- The first five skills come from [EAPD-DRB/Model-tools](https://github.com/EAPD-DRB/Model-tools) created and maintained by Marcelo LaFleur (@marcelolafleur)
  (`skills/og-*`, commit b9c3ead, 2026-12-14). Their text is unchanged except for a section at the
  end of each `SKILL.md` headed "Additions in OG-Core", so they can be re-synced.
- Lessons by country (`og-country-calibration/references/lessons/`) cover the Model-tools set
  (BRA, ETH, GBR, IDN, JPN, KOR, MSL, OGC, PHL, THA, ZAF), with entries added here from the
  issue, PR and commit histories of OG-USA (new `USA.md`), OG-UK, OG-PHL, OG-ZAF, OG-IDN and
  OG-ETH, read 2026-12-15.
- [og-core-history.md](og-country-calibration/references/og-core-history.md) distils OG-Core's
  issues, pull requests and CHANGELOG into calibration and modeling insights.
- `og-country-ogcore-update` and `og-pr-tests` were written here.

## Keeping them up to date

- **Vendored copies.** `og-run-rules.md` is the same file in four skills and `lessons/` is the
  same folder in og-country-calibration and og-multi-industry-calibration (a skill must work when
  copied alone). Edit the copy in og-country-calibration, then copy it to the others:
  ```bash
  cd .claude/skills
  rsync -a --delete og-country-calibration/references/lessons/ og-multi-industry-calibration/references/lessons/
  for s in og-multi-industry-calibration og-run og-solver-diagnosis; do
    cp og-country-calibration/references/og-run-rules.md $s/references/; done
  ```
- **From Model-tools.** Copy the newer `skills/og-*` folders over these, then re-apply the
  "Additions in OG-Core" sections and the added lessons (`git diff` shows them).
- **New lessons** go into the country's lessons file in the format the file uses, with a line in
  `lessons/INDEX.md`. Send general ones back to Model-tools too.
- **Checks:** `python -m pytest .claude/skills -q` runs the skills' own script tests (CI does not collect them; `testpaths` is `tests/`). `ruff` lints them through the instructions in `pyproject.toml`.
