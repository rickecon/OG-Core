"""Template: value-pinning and smoke tests for a country repo.

Copy to tests/test_default_parameters.py (and test_import_smoke.py) in the
country repo and replace og<xxx>. Each pin carries its source in a comment, so
a regeneration of the JSON or a live-API refresh cannot silently change a
curated value. No model solve: these run in CI.
"""

import json
from importlib.resources import files

import pytest

PKG = "ogxxx"  # e.g. "ogphl"


def load_defaults():
    text = (
        files(PKG)
        .joinpath(f"{PKG}_default_parameters.json")
        .read_text(encoding="utf-8")
    )
    return json.loads(text)


def test_import_smoke():
    mod = pytest.importorskip(PKG)
    from importlib import import_module

    assert import_module(f"{PKG}.calibrate").Calibration is not None
    assert mod is not None


def test_start_year():
    # Latest year with national accounts data: <source, table, access date>
    assert load_defaults()["start_year"] == 2025


def test_initial_debt_is_start_of_year_stock():
    # Gross government debt at the end of the year before start_year,
    # <x>% of GDP (<source, table>)
    assert load_defaults()["initial_debt_ratio"] == pytest.approx(
        0.6, abs=1e-6
    )


def test_bequest_tax_is_effective_rate():
    # Collections over the model's bequests, never the statutory rate
    assert 0.0 < load_defaults()["tau_bq"][0] < 0.01


def test_no_inherited_us_defaults():
    # Parameters that OG-Core defaults to US values must be set here
    d = load_defaults()
    inherited = ["beta_annual", "delta_annual", "mean_income_data", "cit_rate"]
    for key in inherited:
        assert key in d, f"{key} falls back to OG-Core's US default"


def test_calibration_offline(monkeypatch):
    # The packaged JSON works without the network
    from importlib import import_module

    from ogcore.parameters import Specifications

    calibrate = import_module(f"{PKG}.calibrate")
    p = Specifications()
    p.update_specifications(load_defaults())
    c = calibrate.Calibration(p, update_from_api=False)
    assert c is not None
