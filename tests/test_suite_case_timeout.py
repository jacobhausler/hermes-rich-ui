#!/usr/bin/env python3
"""Unit-level pins for scripts/suite.py case_timeout [est-cv7lp]: the
suite-timeout marker is honored in lines 1-5 only (earliest line wins),
clamped 1-600, whitespace-tolerant; absent, malformed or unreadable keeps
the imported default. suite.py has no main guard, so its body RUNS AT
IMPORT: load with argv pinned to a scratch root with an empty tests dir,
swallowing the fail-closed SystemExit that lands after symbols exist.
"""
from __future__ import annotations

import importlib.util, sys, tempfile  # noqa: E401
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "suite", Path(__file__).resolve().parents[1] / "scripts" / "suite.py")
suite = importlib.util.module_from_spec(_spec)
_argv = sys.argv
try:
    with tempfile.TemporaryDirectory() as _root:
        (Path(_root) / "tests").mkdir()
        sys.argv = ["suite.py", _root, str(Path(_root) / "out")]
        try:
            _spec.loader.exec_module(suite)
        except SystemExit:
            pass  # fail-closed at 'if not cases' — after DEFAULT_TIMEOUT exists
finally:
    sys.argv = _argv

FAILURES = []


def check(name, ok):
    print("PASS %s" % name if ok else "FAIL %s" % name)
    if not ok:
        FAILURES.append(name)


def probe(tmp, name, header):
    (Path(tmp) / name).write_text(header, encoding="utf-8")
    return suite.case_timeout(Path(tmp) / name)


D = suite.DEFAULT_TIMEOUT
with tempfile.TemporaryDirectory() as tmp:
    check("absent_keeps_default", probe(tmp, "a.py", "no marker\n") == D)
    check("marker_line_1_and_5_whitespace_variants",
          probe(tmp, "b.py", "# suite-timeout: 300\n") == 300
          and probe(tmp, "c.py", "\n" * 4 + "\t#suite-timeout:  120\n") == 120)
    check("clamp_zero_to_one_and_601_to_600",
          all(probe(tmp, "c%d.py" % n, "# suite-timeout: %d\n" % n) == want
              for n, want in ((0, 1), (1, 1), (600, 600), (601, 600))))
    check("line_6_out_of_window_and_earliest_wins",
          probe(tmp, "h.py", "\n" * 5 + "# suite-timeout: 45\n") == D
          and probe(tmp, "i.py", "# suite-timeout: 30\n# suite-timeout: 40\n") == 30)
    check("malformed_keeps_default", all(
        probe(tmp, "m%d.py" % i, s) == D for i, s in enumerate(
            ("# suite-timeout: abc\n", "# suite-timeout:\n", "# suite-timeout: 1x\n"))))
_gone = Path(tempfile.mkdtemp()) / "gone.py"; _gone.parent.rmdir()
check("unreadable_keeps_default", suite.case_timeout(_gone) == D)
print("case_timeout laws: %d checks, %d failures" % (6, len(FAILURES))); raise SystemExit(1 if FAILURES else 0)
