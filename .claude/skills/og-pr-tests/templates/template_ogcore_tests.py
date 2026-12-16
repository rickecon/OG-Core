"""Template: tests for a change to an ogcore module.

Copy the tests you need into tests/test_<module>.py (extend the existing file;
do not create a second one). Replace <module>, new_function and the numbers.
Each test must fail without the change: check by reverting the source.
"""

from types import SimpleNamespace

import numpy as np
import pytest

from ogcore import tax as module  # <module> under test
from ogcore.parameters import Specifications


# A hand-computed case on a tiny model. Keep S, J, T small and give every
# parameter whose shape depends on them.
def tiny_specs(**updates):
    p = Specifications()
    S, J, T = 3, 1, 3
    rho = np.zeros((1, S, 1))
    rho[0, -1, :] = 1.0
    params = {
        "S": S,
        "J": J,
        "T": T,
        "lambdas": [1.0],
        "rho": rho.tolist(),
        "rho_preTP": rho[0].tolist(),
        "e": np.ones((S, J)),
        "chi_n": np.ones(S),
        "eta": np.ones((S, J)) / (S * J),
        "omega": (np.ones((1, S, 1)) / S).tolist(),
        "omega_SS": (np.ones((S, 1)) / S).tolist(),
        "omega_S_preTP": (np.ones((S, 1)) / S).tolist(),
        "imm_rates": np.zeros((1, S, 1)).tolist(),
        "imm_rates_preTP": np.zeros((S, 1)).tolist(),
        "labor_income_tax_noncompliance_rate": [[0.0]],
        "capital_income_tax_noncompliance_rate": [[0.0]],
        "income_tax_filer": np.ones((S, J)),
        "wealth_tax_filer": np.ones((S, J)),
        "replacement_rate_adjust": [[1.0]],
    }
    params.update(updates)
    p.update_specifications(params)
    return p


@pytest.mark.parametrize(
    "x,expected",
    [(0.0, 0.0), (1.0, 0.5)],
    ids=["zero", "one"],
)
def test_new_function_hand_computed(x, expected):
    """State the economics: what the value is and why."""
    p = SimpleNamespace(some_param=0.5)  # or tiny_specs(...)
    result = module.new_function(x, p)  # noqa: F821  (replace)
    assert np.allclose(result, expected)


def test_feature_off_reproduces_old_result():
    """With the new parameter at its default, results do not change."""
    p_old = tiny_specs()
    p_new = tiny_specs(new_param=0.0)  # the 'off' value
    assert np.allclose(
        module.new_function(1.0, p_old),  # noqa: F821
        module.new_function(1.0, p_new),  # noqa: F821
    )


def test_new_param_default_and_shape():
    p = Specifications()
    assert np.asarray(p.new_param).shape == (p.T + p.S, p.S, p.J)


def test_old_shape_still_accepted():
    """Backward compatibility: the pre-change shape is expanded."""
    p = tiny_specs(new_param=[0.1])  # old: one value
    assert np.allclose(p.new_param, 0.1)
