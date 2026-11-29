"""Pins for the ``catalog or load_catalog()`` default-catalog path: no-arg
calls equal explicit-catalog calls; the implicit read is cwd-stable (the
catalog path is ``__file__``-derived; the plugin entry loads it at import
from any cwd); the no-arg union honors DESCRIPTION_CAP like the explicit
union. A cwd-relative path or a dropped fallback anywhere flips these red.
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _lane_backend import ROOT  # noqa: E402
sys.path.insert(0, str(ROOT))
from engine import tool_description as td  # noqa: E402

PARAMS = {"type": "object", "properties": {}}


def test_no_arg_builders_equal_the_explicit_catalog_builders():
    loaded = td.load_catalog()
    assert td.build_components_description() == td.build_components_description(loaded)
    assert td.build_tool_description() == td.build_tool_description(loaded)
    # catalog is positional, so the default call passes parameters by keyword.
    assert td.build_tool_schema(parameters=PARAMS) == td.build_tool_schema(loaded, PARAMS)


def test_default_catalog_read_is_cwd_stable():
    before = (td.build_tool_description(), td.build_components_description(),
              td.build_tool_schema(parameters=PARAMS))
    old = os.getcwd()
    try:
        os.chdir(tempfile.mkdtemp(prefix="rui-cwd-pin-"))
        after = (td.build_tool_description(), td.build_components_description(),
                 td.build_tool_schema(parameters=PARAMS))
    finally:
        os.chdir(old)
    assert before == after, "the implicit catalog read drifted with the cwd"


def test_no_arg_union_pins_the_cap_too():
    union = td.build_tool_description() + "\n" + td.build_components_description()
    loaded = td.load_catalog()
    assert union == td.build_tool_description(loaded) + "\n" + td.build_components_description(loaded)
    assert len(union) <= td.DESCRIPTION_CAP, "union is %d chars" % len(union)


if __name__ == "__main__":
    failed = 0
    for _fn in list(globals().values()):
        if callable(_fn) and getattr(_fn, "__name__", "").startswith("test_"):
            try:
                _fn()
            except Exception as exc:
                failed += 1
                print("FAIL %s: %s" % (_fn.__name__, exc))
    print("default-catalog pins: %d failed" % failed)
    sys.exit(1 if failed else 0)
