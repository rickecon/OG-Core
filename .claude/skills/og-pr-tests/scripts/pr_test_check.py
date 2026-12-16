#!/usr/bin/env python3
"""Check that a branch's Python changes come with tests.

Run from the root of OG-Core or of a country repo (OG-USA, OG-PHL, ...):

    python .claude/skills/og-pr-tests/scripts/pr_test_check.py
    python .claude/skills/og-pr-tests/scripts/pr_test_check.py \
        --base upstream/master

It compares the working tree (committed, staged, unstaged and untracked
files) with the merge base of ``--base`` and reports:

- the package ``.py`` files that changed, and the functions or classes
  added or edited in each;
- for each one, the test file that usually covers it
  (``tests/test_<module>.py`` or ``<pkg>/tests/test_<module>.py``),
  whether that file changed, and which changed names no test file
  mentions;
- whether ``CHANGELOG.md`` and the package version changed.

It exits 1 when package Python code changed and no test file changed, so it
can gate a PR locally. It only reads the repository and uses the standard
library.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

DEF_RE = re.compile(r"^\s*(?:async\s+)?(?:def|class)\s+([A-Za-z_]\w*)")
HUNK_RE = re.compile(r"^@@ .* @@\s?(.*)$")
VERSION_RE = re.compile(r'^version\s*=\s*"([^"]+)"', re.MULTILINE)
SKIP_DIRS = {"tests", "docs", "examples", "scripts", "cs-config", "build"}


def git(*args: str, cwd: Path) -> str:
    out = subprocess.run(
        ["git", *args], cwd=cwd, capture_output=True, text=True
    )
    if out.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {out.stderr}")
    return out.stdout


def default_base(cwd: Path) -> str:
    """Pick upstream/master, origin/master, master, then the main variants."""
    for ref in (
        "upstream/master",
        "origin/master",
        "master",
        "upstream/main",
        "origin/main",
        "main",
    ):
        ok = subprocess.run(
            ["git", "rev-parse", "--verify", "--quiet", ref],
            cwd=cwd,
            capture_output=True,
        )
        if ok.returncode == 0:
            return ref
    raise RuntimeError("No master or main branch found; pass --base.")


def package_dirs(root: Path) -> set[str]:
    """Top-level directories that are Python packages."""
    return {
        p.parent.name
        for p in root.glob("*/__init__.py")
        if p.parent.name not in SKIP_DIRS
    }


def is_test_file(path: str) -> bool:
    name = Path(path).name
    return path.endswith(".py") and (
        name.startswith("test_")
        or name.endswith("_test.py")
        or name == "conftest.py"
        or "/tests/" in f"/{path}"
    )


def is_package_source(path: str, packages: set[str]) -> bool:
    parts = Path(path).parts
    return (
        path.endswith(".py")
        and len(parts) > 1
        and parts[0] in packages
        and not is_test_file(path)
    )


def changed_names_from_diff(diff: str) -> set[str]:
    """Functions/classes whose definition or body changed in a -U0 diff."""
    names: set[str] = set()
    for line in diff.splitlines():
        hunk = HUNK_RE.match(line)
        if hunk:
            m = DEF_RE.match(hunk.group(1))
            if m:
                names.add(m.group(1))
            continue
        if line.startswith("+") and not line.startswith("+++"):
            m = DEF_RE.match(line[1:])
            if m:
                names.add(m.group(1))
    return names


def defined_names(text: str) -> set[str]:
    return {m.group(1) for m in map(DEF_RE.match, text.splitlines()) if m}


def candidate_tests(src: str, root: Path) -> list[str]:
    """Test files that conventionally cover a source module."""
    p = Path(src)
    stem = p.stem
    pkg = p.parts[0]
    cands = [
        f"tests/test_{stem}.py",
        f"{pkg}/tests/test_{stem}.py",
    ]
    return [c for c in cands if (root / c).exists()] or [cands[0]]


@dataclass
class Report:
    base: str
    sources: dict[str, set[str]] = field(default_factory=dict)
    tests_changed: list[str] = field(default_factory=list)
    changelog_changed: bool = False
    version_before: str | None = None
    version_after: str | None = None

    @property
    def needs_tests(self) -> bool:
        return bool(self.sources) and not self.tests_changed


def build_report(root: Path, base: str) -> Report:
    merge_base = git("merge-base", base, "HEAD", cwd=root).strip()
    rep = Report(base=f"{base} ({merge_base[:8]})")
    packages = package_dirs(root)

    changed = [
        line.split("\t")[-1]
        for line in git(
            "diff", "--name-status", merge_base, cwd=root
        ).splitlines()
        if line and not line.startswith("D")
    ]
    untracked = git(
        "ls-files", "--others", "--exclude-standard", cwd=root
    ).splitlines()

    for path in changed:
        if is_test_file(path):
            rep.tests_changed.append(path)
        elif is_package_source(path, packages):
            diff = git("diff", "-U0", merge_base, "--", path, cwd=root)
            names = changed_names_from_diff(diff)
            if Path(path).name == "__init__.py" and not names:
                continue  # a version bump or import, not new behavior
            rep.sources[path] = names
        elif path == "CHANGELOG.md":
            rep.changelog_changed = True
    for path in untracked:
        if is_test_file(path):
            rep.tests_changed.append(path)
        elif is_package_source(path, packages):
            text = (root / path).read_text(encoding="utf-8", errors="ignore")
            rep.sources[path] = defined_names(text)
        elif path == "CHANGELOG.md":
            rep.changelog_changed = True

    if (root / "pyproject.toml").exists():
        now = (root / "pyproject.toml").read_text(encoding="utf-8")
        try:
            before = git("show", f"{merge_base}:pyproject.toml", cwd=root)
        except RuntimeError:
            before = ""
        m_now, m_before = VERSION_RE.search(now), VERSION_RE.search(before)
        rep.version_after = m_now.group(1) if m_now else None
        rep.version_before = m_before.group(1) if m_before else None
    return rep


def untested_names(root: Path, names: set[str]) -> set[str]:
    """Names no test file in the repo mentions."""
    test_text = "\n".join(
        p.read_text(encoding="utf-8", errors="ignore")
        for p in root.rglob("test_*.py")
        if ".venv" not in p.parts and ".git" not in p.parts
    )
    return {
        n for n in names if not re.search(rf"\b{re.escape(n)}\b", test_text)
    }


def print_report(root: Path, rep: Report) -> None:
    print(f"Base: {rep.base}")
    if not rep.sources:
        print("No package Python source changed; no tests required.")
        return
    print("\nChanged package source:")
    for src, names in sorted(rep.sources.items()):
        tests = candidate_tests(src, root)
        touched = [t for t in tests if t in rep.tests_changed]
        mark = "changed" if touched else "NOT changed"
        print(f"  {src}  ->  {', '.join(tests)} ({mark})")
        public = {n for n in names if not n.startswith("__")}
        if public:
            print(f"      edited: {', '.join(sorted(public))}")
            missing = untested_names(root, public)
            if missing:
                print(
                    "      not named in any test: "
                    + ", ".join(sorted(missing))
                )
    print("\nTest files changed:")
    for t in rep.tests_changed or ["(none)"]:
        print(f"  {t}")
    print(
        "\nCHANGELOG.md changed: " + ("yes" if rep.changelog_changed else "NO")
    )
    if rep.version_after:
        bumped = rep.version_before != rep.version_after
        print(
            f"Version: {rep.version_before} -> {rep.version_after}"
            + ("" if bumped else "  (NOT bumped)")
        )
    if rep.needs_tests:
        print("\nFAIL: package Python code changed but no test file changed.")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument(
        "--base", help="base ref (default: upstream or origin master)"
    )
    ap.add_argument("--repo", default=".", help="repository root")
    args = ap.parse_args(argv)
    root = Path(args.repo).resolve()
    base = args.base or default_base(root)
    rep = build_report(root, base)
    print_report(root, rep)
    return 1 if rep.needs_tests else 0


if __name__ == "__main__":
    sys.exit(main())
