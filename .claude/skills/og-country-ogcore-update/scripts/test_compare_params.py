"""Tests for compare_params.py. No ogcore install needed.

Run with:  python -m pytest test_compare_params.py
"""

import importlib
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import compare_params as cp  # noqa: E402


def meta(
    value,
    ptype="float",
    number_dims=None,
    validators=None,
    s1="Fiscal Policy Parameters",
    s2="Taxes",
):
    """One OG-Core default_parameters.json entry."""
    entry = {
        "title": "t",
        "description": "d",
        "section_1": s1,
        "section_2": s2,
        "type": ptype,
        "value": [{"value": value}],
        "validators": validators or {"range": {"min": 0.0, "max": 1.0}},
    }
    if number_dims is not None:
        entry["number_dims"] = number_dims
    return entry


@pytest.fixture
def ogcore_json():
    """A tiny OG-Core default_parameters.json."""
    return {
        "schema": {"labels": {}, "additional_members": {}},
        "S": meta(
            4,
            "int",
            None,
            {"range": {"min": 3, "max": 80}},
            "Household Parameters",
            "Model Dimensions",
        ),
        "J": meta(
            2,
            "int",
            None,
            {"range": {"min": 1, "max": 100}},
            "Household Parameters",
            "Model Dimensions",
        ),
        "lambdas": meta(
            [0.5, 0.5],
            "float",
            1,
            s1="Household Parameters",
            s2="Model Dimensions",
        ),
        "beta_annual": meta([0.96, 0.96], "float", 1),
        "tau_payroll": meta([[0.0]], "float", 2),
        "alpha_db": meta([[0.0]], "float", 2),
        "frisch": meta(0.4, "float", None),
        "start_year": meta(
            2025, "int", None, {"range": {"min": 2013, "max": 2101}}
        ),
        "use_zeta": meta(
            False, "bool", None, {"choice": {"choices": [True, False]}}
        ),
        "pension_system": meta(
            "US-Style Social Security",
            "str",
            None,
            {
                "choice": {
                    "choices": ["US-Style Social Security", "Defined Benefits"]
                }
            },
        ),
        "initial_wealth_ratio": meta(
            None, "float", None, {"range": {"min": 0.8, "max": 7.0}}
        ),
        "omega_SS": meta(
            [[0.1, 0.1]] * 4,
            "float",
            2,
            s1="Demographic Parameters",
            s2="Population",
        ),
        "db_earn_cap_factor": meta(
            [1.0], "float", 1, {"range": {"min": 0.0, "max": 100.0}}
        ),
        "tG1": meta(
            20, "int", None, {"range": {"min": 0, "max": "tG2"}}, s2="Closure"
        ),
    }


def write(path, obj):
    path.write_text(json.dumps(obj))
    return path


def test_clean_country_has_no_findings(ogcore_json):
    country = {
        "S": 4,
        "J": 2,
        "lambdas": [0.6, 0.4],
        "tau_payroll": [[0.1]],
        "frisch": 0.3,
    }
    res = cp.compare(country, ogcore_json)
    assert res["unknown"] == {}
    assert res["incompatible"] == {}


def test_unknown_and_removed_keys(ogcore_json):
    res = cp.compare({"phi_FT": [[0.0]], "surv_rate": [0.9]}, ogcore_json)
    assert set(res["unknown"]) == {"phi_FT", "surv_rate"}
    assert "0.10.10" in res["unknown"]["surv_rate"]


def test_deprecated_name_is_mapped_and_checked(ogcore_json):
    res = cp.compare({"factor1_db_ndc_hybrid": [1.5]}, ogcore_json)
    assert res["deprecated"] == {"factor1_db_ndc_hybrid": "db_earn_cap_factor"}
    assert res["unknown"] == {}
    assert res["incompatible"] == {}
    # the renamed parameter counts as set
    unset = [n for s in res["unset"].values() for v in s.values() for n in v]
    assert "db_earn_cap_factor" not in unset


def test_pension_regimes_is_special(ogcore_json):
    res = cp.compare({"pension_regimes": [{"year": 2030}]}, ogcore_json)
    assert "pension_regimes" in res["special"]
    assert res["unknown"] == {}


def test_flat_tau_payroll_and_scalar_alpha_db_flagged(ogcore_json):
    res = cp.compare({"tau_payroll": [0.15], "alpha_db": 0.02}, ogcore_json)
    assert "depth 1" in res["incompatible"]["tau_payroll"][0]
    assert "depth 0" in res["incompatible"]["alpha_db"][0]


def test_list_for_scalar_parameter_flagged(ogcore_json):
    res = cp.compare({"frisch": [0.4]}, ogcore_json)
    assert "frisch" in res["incompatible"]


def test_type_checks(ogcore_json):
    res = cp.compare(
        {
            "start_year": 2025.5,
            "use_zeta": 1,
            "pension_system": 3,
            "frisch": True,
        },
        ogcore_json,
    )
    inc = res["incompatible"]
    assert any("int expected" in p for p in inc["start_year"])
    assert any("bool expected" in p for p in inc["use_zeta"])
    assert any("str expected" in p for p in inc["pension_system"])
    assert any("float expected" in p for p in inc["frisch"])


def test_integral_float_accepted_for_int(ogcore_json):
    res = cp.compare({"start_year": 2026.0}, ogcore_json)
    assert "start_year" not in res["incompatible"]


def test_null_allowed_only_when_default_is_null(ogcore_json):
    res = cp.compare(
        {"initial_wealth_ratio": None, "frisch": None}, ogcore_json
    )
    assert "initial_wealth_ratio" not in res["incompatible"]
    assert "null" in res["incompatible"]["frisch"][0]


def test_range_and_choice(ogcore_json):
    res = cp.compare(
        {"frisch": 1.5, "pension_system": "Points", "tG1": 500},
        ogcore_json,
    )
    assert "above max" in res["incompatible"]["frisch"][0]
    assert "not in" in res["incompatible"]["pension_system"][0]
    # a range that names another parameter is not checked
    assert "tG1" not in res["incompatible"]


def test_j_and_s_consistency(ogcore_json):
    country = {
        "S": 4,
        "J": 3,
        "lambdas": [0.5, 0.5],
        "beta_annual": [0.9, 0.95],
        "omega_SS": [[0.25]] * 4,
    }
    inc = cp.compare(country, ogcore_json)["incompatible"]
    assert "J = 3" in inc["lambdas"][0]
    assert "non-uniform" in inc["beta_annual"][0]
    assert any("trailing dims" in p for p in inc["omega_SS"])


def test_uniform_beta_of_other_length_is_fine(ogcore_json):
    res = cp.compare({"J": 3, "beta_annual": [0.96] * 7}, ogcore_json)
    assert "beta_annual" not in res["incompatible"]


def test_paramtools_style_values(ogcore_json):
    country = {"tau_payroll": [{"value": [0.1]}], "frisch": [{"value": 0.3}]}
    inc = cp.compare(country, ogcore_json)["incompatible"]
    assert "tau_payroll" in inc
    assert "frisch" not in inc


def test_unset_grouped_by_section(ogcore_json):
    res = cp.compare({"frisch": 0.3}, ogcore_json)
    assert "omega_SS" in res["unset"]["Demographic Parameters"]["Population"]
    assert "frisch" not in res["unset"]["Fiscal Policy Parameters"]["Taxes"]
    assert "schema" not in str(res["unset"])


def test_ragged_shape_description():
    assert "ragged" in cp.shape_of([[1, 2], [3]])
    assert cp.shape_of([[1, 2], [3, 4]]) == "2x2"
    assert cp.regular_shape([[1, 2], [3]]) is None
    assert cp.regular_shape([[1, 2], [3, 4], [5, 6]]) == (3, 2)
    assert cp.nesting_depths([[1], 2]) == (1, 2)


def test_non_dict_country_raises(ogcore_json):
    with pytest.raises(TypeError):
        cp.compare([1, 2], ogcore_json)


def test_read_renamed_params(tmp_path):
    (tmp_path / "parameters.py").write_text(
        'RENAMED_PARAMS = {"old_a": "new_a"}\n'
    )
    js = write(tmp_path / "default_parameters.json", {})
    assert cp.read_renamed_params(js) == {"old_a": "new_a"}
    other = tmp_path / "sub"
    other.mkdir()
    js2 = write(other / "default_parameters.json", {})
    assert cp.read_renamed_params(js2) == cp.DEFAULT_RENAMED


def test_main_exit_codes(tmp_path, ogcore_json, capsys):
    oj = write(tmp_path / "default_parameters.json", ogcore_json)
    good = write(tmp_path / "good.json", {"frisch": 0.3})
    bad = write(tmp_path / "bad.json", {"tau_payroll": [0.1], "zzz": 1})
    assert cp.main([str(good), "--ogcore-json", str(oj)]) == 0
    out = capsys.readouterr().out
    assert "1. Keys unknown to OG-Core (0)" in out
    assert "Demographic Parameters" in out
    assert cp.main([str(bad), "--ogcore-json", str(oj), "--no-unset"]) == 1
    out = capsys.readouterr().out
    assert "- zzz" in out and "tau_payroll" in out
    assert "hidden" in out
    assert (
        cp.main([str(tmp_path / "missing.json"), "--ogcore-json", str(oj)])
        == 2
    )
    notjson = tmp_path / "x.json"
    notjson.write_text("{not json")
    assert cp.main([str(notjson), "--ogcore-json", str(oj)]) == 2


def test_max_items(tmp_path, ogcore_json, capsys):
    oj = write(tmp_path / "default_parameters.json", ogcore_json)
    c = write(tmp_path / "c.json", {f"k{i}": 1 for i in range(5)})
    cp.main(
        [str(c), "--ogcore-json", str(oj), "--max-items", "2", "--no-unset"]
    )
    assert "... 3 more" in capsys.readouterr().out


def test_find_installed_ogcore_json(tmp_path, monkeypatch, ogcore_json):
    pkg = tmp_path / "site" / "ogcore"
    pkg.mkdir(parents=True)
    (pkg / "__init__.py").write_text("raise RuntimeError('not imported')\n")
    write(pkg / "default_parameters.json", ogcore_json)
    monkeypatch.delitem(sys.modules, "ogcore", raising=False)
    monkeypatch.syspath_prepend(str(tmp_path / "site"))
    importlib.invalidate_caches()
    found = cp.find_installed_ogcore_json()
    assert found == pkg / "default_parameters.json"
    assert "ogcore" not in sys.modules  # located without importing


def test_find_installed_ogcore_json_missing(monkeypatch):
    monkeypatch.setattr(cp.importlib.util, "find_spec", lambda name: None)
    with pytest.raises(FileNotFoundError):
        cp.find_installed_ogcore_json()
