"""Tests for pr_test_check.py, on throwaway git repos in tmp_path.

Run with: python -m pytest .claude/skills/og-pr-tests/scripts
"""

import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pr_test_check as ptc  # noqa: E402


def run(cwd, *args):
    subprocess.run(args, cwd=cwd, check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path):
    """A tiny package repo on master with one module and its test."""
    run(tmp_path, "git", "init", "-q", "-b", "master")
    run(tmp_path, "git", "config", "user.email", "t@example.com")
    run(tmp_path, "git", "config", "user.name", "t")
    (tmp_path / "ogx").mkdir()
    (tmp_path / "ogx" / "__init__.py").write_text("")
    (tmp_path / "ogx" / "tax.py").write_text(
        "def etr(x):\n    return x\n\n\ndef mtr(x):\n    return x\n"
    )
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_tax.py").write_text(
        "from ogx import tax\n\n\ndef test_etr():\n"
        "    assert tax.etr(1) == 1\n"
    )
    (tmp_path / "pyproject.toml").write_text('version = "0.1.0"\n')
    (tmp_path / "CHANGELOG.md").write_text("# Changelog\n")
    run(tmp_path, "git", "add", "-A")
    run(tmp_path, "git", "commit", "-qm", "init")
    run(tmp_path, "git", "checkout", "-qb", "feature")
    return tmp_path


def test_no_source_change_passes(repo):
    (repo / "README.md").write_text("docs\n")
    rep = ptc.build_report(repo, "master")
    assert rep.sources == {}
    assert not rep.needs_tests


def test_source_change_without_tests_fails(repo):
    (repo / "ogx" / "tax.py").write_text(
        "def etr(x):\n    return 2 * x\n\n\ndef mtr(x):\n    return x\n"
    )
    rep = ptc.build_report(repo, "master")
    assert rep.sources == {"ogx/tax.py": {"etr"}}
    assert rep.needs_tests
    assert ptc.main(["--repo", str(repo), "--base", "master"]) == 1


def test_source_change_with_tests_passes(repo):
    (repo / "ogx" / "tax.py").write_text(
        "def etr(x):\n    return 2 * x\n\n\ndef mtr(x):\n    return x\n"
    )
    (repo / "tests" / "test_tax.py").write_text(
        "from ogx import tax\n\n\ndef test_etr():\n"
        "    assert tax.etr(1) == 2\n"
    )
    rep = ptc.build_report(repo, "master")
    assert rep.tests_changed == ["tests/test_tax.py"]
    assert not rep.needs_tests


def test_new_untracked_module_and_untested_names(repo):
    (repo / "ogx" / "pensions.py").write_text(
        "def ndc(x):\n    return x\n\n\nclass Fund:\n    pass\n"
    )
    rep = ptc.build_report(repo, "master")
    assert rep.sources["ogx/pensions.py"] == {"ndc", "Fund"}
    assert ptc.untested_names(repo, {"ndc", "etr"}) == {"ndc"}
    assert ptc.candidate_tests("ogx/pensions.py", repo) == [
        "tests/test_pensions.py"
    ]


def test_version_and_changelog_detected(repo):
    (repo / "ogx" / "__init__.py").write_text('__version__ = "0.1.1"\n')
    (repo / "pyproject.toml").write_text('version = "0.1.1"\n')
    (repo / "CHANGELOG.md").write_text("# Changelog\n\n## [0.1.1]\n")
    rep = ptc.build_report(repo, "master")
    assert rep.changelog_changed
    assert (rep.version_before, rep.version_after) == ("0.1.0", "0.1.1")
    assert rep.sources == {}  # a version bump in __init__.py needs no test


def test_changed_names_from_hunk_header():
    diff = (
        "@@ -2 +2 @@ def etr(x):\n"
        "-    return x\n"
        "+    return 2 * x\n"
        "@@ -9,0 +10,2 @@ class Fund:\n"
        "+    def balance(self):\n"
        "+        return 0\n"
    )
    assert ptc.changed_names_from_diff(diff) == {"etr", "Fund", "balance"}
