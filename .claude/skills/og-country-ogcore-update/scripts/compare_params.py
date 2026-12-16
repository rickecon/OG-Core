#!/usr/bin/env python3
"""Compare a country OG parameter JSON with OG-Core default_parameters.json.

Usage::

    python compare_params.py <country_default_parameters.json>
        [--ogcore-json PATH] [--no-unset] [--max-items N]

What it reports
---------------
1. Keys the country sets that OG-Core does not know. ``Specifications``
   rejects these (ParamTools raises on unknown names), except names that
   OG-Core renames itself (``RENAMED_PARAMS`` in ``ogcore/parameters.py``,
   reported as deprecated) and ``pension_regimes``, which
   ``update_specifications`` takes outside ParamTools.
2. Keys in both whose value OG-Core would reject or misread:
   - nesting depth differs from the parameter's ``number_dims``
     (for example ``tau_payroll: [0.15]`` once ``tau_payroll`` became
     2-D in OG-Core 0.20.4; it must be ``[[0.15]]``);
   - leaf type differs from the parameter's ``type`` (bool/int/float/str);
   - ``null`` where OG-Core's default is not ``null``;
   - a value outside a numeric ``range`` validator or not in a ``choice``
     validator (``when`` validators and ranges that name another
     parameter are not checked);
   - lifetime-income-group (J) and age (S) sizes that do not match the
     file's own ``J`` and ``S`` (``lambdas``, ``beta_annual``, ``chi_b``,
     the demographic arrays, ``e``, ``eta``).
3. OG-Core parameters the country never sets (informational; they take
   OG-Core's defaults), grouped by ``section_1`` / ``section_2``.

The default OG-Core JSON is the one shipped with the installed ``ogcore``
package, found without importing ``ogcore`` (which is slow). Pass
``--ogcore-json`` to compare with another copy, such as a checkout of a
given tag: ``git show v0.25.4:ogcore/default_parameters.json > d.json``.

The country JSON may be a flat ``{name: value}`` dict (the form country
repos ship and pass to ``Specifications.update_specifications``) or use
ParamTools entries (``{name: [{"value": v, ...}]}``).

Exit status: 0 if nothing in sections 1 and 2, 1 if anything is found,
2 on a usage or file error. Needs only the standard library and numpy
(numpy is used only to describe shapes).
"""

from __future__ import annotations

import argparse
import ast
import importlib.util
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

try:  # numpy is optional at run time; shapes are computed without it
    import numpy as np
except ImportError:  # pragma: no cover
    np = None

# Names OG-Core accepts outside ParamTools validation.
SPECIAL_KEYS = {
    "pension_regimes": "taken by update_specifications outside ParamTools "
    "(OG-Core >= 0.23.0); a list of regime dicts",
}

# Fallback if RENAMED_PARAMS cannot be read from ogcore/parameters.py.
DEFAULT_RENAMED = {
    "factor1_db_ndc_hybrid": "db_earn_cap_factor",
    "factor2_db_ndc_hybrid": "dc_earn_cap_factor",
}

# Parameters removed from OG-Core, with the version and what replaced them.
# Used only to give a more useful message for unknown keys.
REMOVED_HINTS = {
    "surv_rate": "removed in 0.10.10; use rho (mortality rates)",
    "AIME_num_years": "renamed avg_earn_num_years in 0.11.13",
    "initial_guess_w_SS": "removed in 0.14.6",
    "factor1_db_ndc_hybrid": "renamed db_earn_cap_factor in 0.24.6",
    "factor2_db_ndc_hybrid": "renamed dc_earn_cap_factor in 0.24.6",
}

# Trailing dimensions that must match the file's (S, J). Values are the
# required trailing sizes, using the symbols "S" and "J".
TRAILING_DIMS = {
    "omega": ("S", "J"),
    "rho": ("S", "J"),
    "imm_rates": ("S", "J"),
    "omega_SS": ("S", "J"),
    "omega_S_preTP": ("S", "J"),
    "rho_preTP": ("S", "J"),
    "imm_rates_preTP": ("S", "J"),
    "e": ("S", "J"),
    "eta": ("S", "J"),
}
# One value per lifetime income group; one value or a uniform vector is
# broadcast by Specifications (beta_annual, chi_b), lambdas must be exact.
J_VECTORS_EXACT = ("lambdas",)
J_VECTORS_BROADCAST = ("beta_annual", "chi_b")


# ----------------------------------------------------------------------
# Locating and loading files
# ----------------------------------------------------------------------
def find_installed_ogcore_json():
    """Return the path of the installed ogcore's default_parameters.json.

    Uses ``importlib.util.find_spec`` so the package is located without
    being imported. Falls back to ``importlib.resources``.
    """
    spec = importlib.util.find_spec("ogcore")
    if spec is None:
        raise FileNotFoundError(
            "ogcore is not installed in this Python; pass --ogcore-json"
        )
    candidates = []
    if spec.submodule_search_locations:
        candidates += [
            Path(loc) / "default_parameters.json"
            for loc in spec.submodule_search_locations
        ]
    if spec.origin:
        candidates.append(Path(spec.origin).parent / "default_parameters.json")
    for cand in candidates:
        if cand.is_file():
            return cand
    try:  # pragma: no cover - last resort, imports ogcore
        from importlib import resources

        path = resources.files("ogcore").joinpath("default_parameters.json")
        if path.is_file():
            return Path(str(path))
    except Exception:
        pass
    raise FileNotFoundError(
        "could not find default_parameters.json in the installed ogcore; "
        "pass --ogcore-json"
    )


def installed_ogcore_version():
    """Version string of the installed ogcore distribution, or None."""
    try:
        from importlib.metadata import version

        return version("ogcore")
    except Exception:
        return None


def read_renamed_params(ogcore_json_path):
    """Read RENAMED_PARAMS from the parameters.py next to the JSON.

    Returns DEFAULT_RENAMED if the file or the name is not found. The
    module is parsed, never imported.
    """
    params_py = Path(ogcore_json_path).parent / "parameters.py"
    if not params_py.is_file():
        return dict(DEFAULT_RENAMED)
    try:
        tree = ast.parse(params_py.read_text(encoding="utf-8"))
    except (OSError, SyntaxError, ValueError):
        return dict(DEFAULT_RENAMED)
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            names = [t.id for t in node.targets if isinstance(t, ast.Name)]
            if "RENAMED_PARAMS" in names:
                try:
                    value = ast.literal_eval(node.value)
                except ValueError:
                    break
                if isinstance(value, dict):
                    return {str(k): str(v) for k, v in value.items()}
    # parameters.py exists but has no RENAMED_PARAMS: older ogcore
    return {}


def load_json(path):
    """Load a JSON file, raising a clear error on failure."""
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"no such file: {path}")
    with path.open(encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError as err:
            raise ValueError(f"{path} is not valid JSON: {err}") from err


def ogcore_metadata(ogcore_json):
    """Return {name: metadata dict} without the ParamTools 'schema' entry."""
    return {
        k: v
        for k, v in ogcore_json.items()
        if k != "schema" and isinstance(v, dict) and "value" in v
    }


def default_value(meta):
    """The first default value in an OG-Core metadata entry."""
    vals = meta.get("value")
    if isinstance(vals, list) and vals and isinstance(vals[0], dict):
        return vals[0].get("value")
    return vals


def country_values(raw):
    """Normalize a country value to a list of values to check.

    A flat value gives [value]. ParamTools entries
    ([{"value": v, "label": ...}, ...]) give [v, ...].
    """
    if (
        isinstance(raw, list)
        and raw
        and all(isinstance(x, dict) and "value" in x for x in raw)
    ):
        return [x["value"] for x in raw]
    return [raw]


# ----------------------------------------------------------------------
# Shape and type helpers
# ----------------------------------------------------------------------
def nesting_depths(value):
    """Return (min_depth, max_depth) of nested lists; scalars are 0."""
    if not isinstance(value, (list, tuple)):
        return 0, 0
    if len(value) == 0:
        return 1, 1
    depths = [nesting_depths(v) for v in value]
    return 1 + min(d[0] for d in depths), 1 + max(d[1] for d in depths)


def shape_of(value):
    """A readable shape for a nested list (ragged lists say so)."""
    if not isinstance(value, (list, tuple)):
        return "scalar"
    if np is not None:
        try:
            arr = np.asarray(value)
            if arr.dtype != object:
                return "x".join(str(n) for n in arr.shape) or "scalar"
        except (ValueError, TypeError):
            pass
    lo, hi = nesting_depths(value)
    return f"ragged list (depth {lo}-{hi}, outer length {len(value)})"


def regular_shape(value):
    """Tuple shape of a regular nested list, or None if ragged/scalar."""
    if not isinstance(value, (list, tuple)):
        return None

    def _shape(v):
        if not isinstance(v, (list, tuple)):
            return ()
        if len(v) == 0:
            return (0,)
        subs = {_shape(x) for x in v}
        if None in subs or len(subs) != 1:
            return None
        return (len(v),) + subs.pop()

    return _shape(value)


def leaves(value):
    """Yield the non-list leaves of a nested list."""
    if isinstance(value, (list, tuple)):
        for v in value:
            yield from leaves(v)
    else:
        yield value


def leaf_type_problem(leaf, ptype, nullable):
    """Return a message if leaf does not fit OG-Core's type, else None."""
    if leaf is None:
        return None if nullable else "null where OG-Core expects a value"
    if ptype == "bool":
        if not isinstance(leaf, bool):
            return f"{type(leaf).__name__} {leaf!r} where bool expected"
    elif ptype == "int":
        if isinstance(leaf, bool) or not isinstance(leaf, (int, float)):
            return f"{type(leaf).__name__} {leaf!r} where int expected"
        if isinstance(leaf, float) and not leaf.is_integer():
            return f"non-integer {leaf!r} where int expected"
    elif ptype == "float":
        if isinstance(leaf, bool) or not isinstance(leaf, (int, float)):
            return f"{type(leaf).__name__} {leaf!r} where float expected"
        if isinstance(leaf, float) and not math.isfinite(leaf):
            return f"non-finite {leaf!r}"
    elif ptype == "str":
        if not isinstance(leaf, str):
            return f"{type(leaf).__name__} {leaf!r} where str expected"
    return None


def expected_depth(meta):
    """Nesting depth OG-Core's ParamTools schema expects (0 = scalar)."""
    nd = meta.get("number_dims")
    return int(nd) if nd else 0


# ----------------------------------------------------------------------
# Checks
# ----------------------------------------------------------------------
def check_value(name, value, meta):
    """Return a list of problems with one value against OG-Core metadata."""
    problems = []
    want = expected_depth(meta)
    nullable = default_value(meta) is None
    if value is None:
        if not nullable:
            problems.append("null where OG-Core expects a value")
        return problems
    lo, hi = nesting_depths(value)
    if (lo, hi) != (want, want):
        got = f"{lo}" if lo == hi else f"{lo}-{hi}"
        problems.append(
            f"nesting depth {got} (shape {shape_of(value)}) but OG-Core "
            f"number_dims is {meta.get('number_dims')} (depth {want})"
        )
    ptype = meta.get("type")
    bad_types = []
    for leaf in leaves(value):
        msg = leaf_type_problem(leaf, ptype, nullable)
        if msg:
            bad_types.append(msg)
    if bad_types:
        extra = (
            f" (and {len(bad_types) - 1} more)" if len(bad_types) > 1 else ""
        )
        problems.append(f"type: {bad_types[0]}{extra}")
    validators = meta.get("validators") or {}
    rng = validators.get("range")
    if isinstance(rng, dict) and not bad_types:
        lo_b, hi_b = rng.get("min"), rng.get("max")
        nums = [
            x
            for x in leaves(value)
            if isinstance(x, (int, float)) and not isinstance(x, bool)
        ]
        if nums:
            vmin, vmax = min(nums), max(nums)
            if isinstance(lo_b, (int, float)) and vmin < lo_b:
                problems.append(f"range: value {vmin} below min {lo_b}")
            if isinstance(hi_b, (int, float)) and vmax > hi_b:
                problems.append(f"range: value {vmax} above max {hi_b}")
    choice = validators.get("choice")
    if isinstance(choice, dict) and "choices" in choice:
        choices = choice["choices"]
        bad = [x for x in leaves(value) if x not in choices]
        if bad:
            problems.append(f"choice: {bad[0]!r} not in {choices}")
    return problems


def get_dim(country, ogcore_meta, key):
    """Integer S or J from the country file, else OG-Core's default."""
    for source in (country.get(key), default_value(ogcore_meta.get(key, {}))):
        vals = country_values(source) if source is not None else []
        for v in vals:
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                return int(v)
            if isinstance(v, list) and len(v) == 1:
                return int(v[0])
    return None


def check_dims(country, ogcore_meta):
    """Return {name: [problems]} for S and J size mismatches."""
    S = get_dim(country, ogcore_meta, "S")
    J = get_dim(country, ogcore_meta, "J")
    sizes = {"S": S, "J": J}
    out = defaultdict(list)
    for name in J_VECTORS_EXACT:
        if name in country and J is not None:
            for v in country_values(country[name]):
                shp = regular_shape(v)
                if shp is not None and shp != (J,):
                    out[name].append(f"length {shp} but J = {J}")
    for name in J_VECTORS_BROADCAST:
        if name in country and J is not None:
            for v in country_values(country[name]):
                flat = list(leaves(v)) if isinstance(v, list) else [v]
                if len(flat) not in (1, J) and len(set(flat)) > 1:
                    out[name].append(
                        f"{len(flat)} non-uniform values but J = {J}; "
                        "Specifications raises ValueError (OG-Core >= 0.16.2)"
                    )
    for name, trailing in TRAILING_DIMS.items():
        if name not in country:
            continue
        need = tuple(sizes[s] for s in trailing)
        if None in need:
            continue
        for v in country_values(country[name]):
            shp = regular_shape(v)
            if shp is None or len(shp) < len(need):
                continue
            if shp[-len(need) :] != need:
                out[name].append(
                    f"shape {'x'.join(map(str, shp))} but trailing dims "
                    f"should be {trailing} = {need}"
                )
    return out


def compare(country, ogcore_json, renamed=None):
    """Compare a country dict with an OG-Core default_parameters dict.

    Args:
        country (dict): the country's parameter JSON.
        ogcore_json (dict): OG-Core's default_parameters.json.
        renamed (dict): old name -> new name accepted by OG-Core
            (RENAMED_PARAMS); defaults to DEFAULT_RENAMED.

    Returns:
        dict with keys
            "unknown": {name: hint or ""} keys OG-Core rejects,
            "deprecated": {old: new} names OG-Core renames with a warning,
            "special": {name: note} keys handled outside ParamTools,
            "incompatible": {name: [problems]},
            "unset": {section_1: {section_2: [names]}}.
    """
    if not isinstance(country, dict):
        raise TypeError("the country JSON must be an object {name: value}")
    renamed = DEFAULT_RENAMED if renamed is None else renamed
    meta = ogcore_metadata(ogcore_json)
    result = {
        "unknown": {},
        "deprecated": {},
        "special": {},
        "incompatible": defaultdict(list),
        "unset": defaultdict(lambda: defaultdict(list)),
    }
    for name, raw in country.items():
        if name in SPECIAL_KEYS:
            result["special"][name] = SPECIAL_KEYS[name]
            continue
        target = name
        if name not in meta and name in renamed and renamed[name] in meta:
            result["deprecated"][name] = renamed[name]
            target = renamed[name]
        if target not in meta:
            result["unknown"][name] = REMOVED_HINTS.get(name, "")
            continue
        for value in country_values(raw):
            for prob in check_value(target, value, meta[target]):
                if prob not in result["incompatible"][name]:
                    result["incompatible"][name].append(prob)
    for name, probs in check_dims(country, meta).items():
        for prob in probs:
            if prob not in result["incompatible"][name]:
                result["incompatible"][name].append(prob)
    set_names = set(country) | {renamed[n] for n in country if n in renamed}
    for name, m in meta.items():
        if name not in set_names:
            s1 = m.get("section_1") or "(no section)"
            s2 = m.get("section_2") or "(no subsection)"
            result["unset"][s1][s2].append(name)
    result["incompatible"] = dict(result["incompatible"])
    result["unset"] = {k: dict(v) for k, v in result["unset"].items()}
    return result


# ----------------------------------------------------------------------
# Report
# ----------------------------------------------------------------------
def format_report(
    result,
    country_path,
    ogcore_path,
    ogcore_version=None,
    show_unset=True,
    max_items=0,
):
    """Return the text report for a compare() result."""
    lines = []
    ver = f" (ogcore {ogcore_version})" if ogcore_version else ""
    lines.append(f"Country file: {country_path}")
    lines.append(f"OG-Core file: {ogcore_path}{ver}")
    lines.append("")

    def cap(items):
        items = list(items)
        if max_items and len(items) > max_items:
            return items[:max_items] + [f"... {len(items) - max_items} more"]
        return items

    unknown = result["unknown"]
    lines.append(
        f"1. Keys unknown to OG-Core ({len(unknown)}): "
        "Specifications rejects these"
    )
    for name in cap(sorted(unknown)):
        hint = unknown.get(name, "")
        lines.append(f"   - {name}" + (f"  [{hint}]" if hint else ""))
    if result["deprecated"]:
        lines.append(
            f"   Deprecated names OG-Core still maps, with a "
            f"DeprecationWarning ({len(result['deprecated'])}):"
        )
        for old, new in sorted(result["deprecated"].items()):
            lines.append(f"   - {old} -> {new}")
    if result["special"]:
        lines.append("   Accepted outside ParamTools:")
        for name, note in sorted(result["special"].items()):
            lines.append(f"   - {name}: {note}")
    lines.append("")

    inc = result["incompatible"]
    lines.append(
        f"2. Values OG-Core would reject or misread ({len(inc)} parameters)"
    )
    for name in cap(sorted(inc)):
        for prob in inc[name]:
            lines.append(f"   - {name}: {prob}")
    lines.append("")

    unset = result["unset"]
    n_unset = sum(len(v) for s in unset.values() for v in s.values())
    lines.append(
        f"3. OG-Core parameters the country never sets ({n_unset}; "
        "informational, OG-Core defaults apply)"
    )
    if show_unset:
        for s1 in sorted(unset):
            lines.append(f"   {s1}")
            for s2 in sorted(unset[s1]):
                names = ", ".join(sorted(unset[s1][s2]))
                lines.append(f"     {s2}: {names}")
    else:
        lines.append("   (hidden; drop --no-unset to list them)")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Compare a country parameter JSON with OG-Core's "
        "default_parameters.json (unknown keys, incompatible shapes and "
        "types, and OG-Core parameters the country does not set)."
    )
    parser.add_argument("country_json", help="country default parameters JSON")
    parser.add_argument(
        "--ogcore-json",
        help="OG-Core default_parameters.json (default: the installed "
        "ogcore's copy)",
    )
    parser.add_argument(
        "--no-unset",
        action="store_true",
        help="do not list the OG-Core parameters the country leaves unset",
    )
    parser.add_argument(
        "--max-items",
        type=int,
        default=0,
        help="list at most this many names per section (0 = all)",
    )
    args = parser.parse_args(argv)
    try:
        if args.ogcore_json:
            ogcore_path = Path(args.ogcore_json)
            version = None
        else:
            ogcore_path = find_installed_ogcore_json()
            version = installed_ogcore_version()
        ogcore_json = load_json(ogcore_path)
        country = load_json(args.country_json)
        result = compare(
            country, ogcore_json, read_renamed_params(ogcore_path)
        )
    except (FileNotFoundError, ValueError, TypeError) as err:
        print(f"error: {err}", file=sys.stderr)
        return 2
    print(
        format_report(
            result,
            args.country_json,
            ogcore_path,
            version,
            show_unset=not args.no_unset,
            max_items=args.max_items,
        )
    )
    return 1 if (result["unknown"] or result["incompatible"]) else 0


if __name__ == "__main__":
    sys.exit(main())
