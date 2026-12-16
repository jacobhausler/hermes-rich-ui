"""engine/admission.py - check_id rejection-message branches.

Pin-only (zero behavior change): the non-string branch names the JSON type of
the value, and the grammar branch echoes at most the first 64 chars of a bad id.
Exact-string equality so a renamed _type_of arm or a dropped [:64] slice flips red.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _lane_backend import Runner, load  # noqa: E402

admission = load("engine/admission.py", "ck_admission")

GRAMMAR = "id %r does not match ^[A-Za-z0-9_.:-]{1,128}$"


def test_non_string_type_vocabulary():
    for value, word in [(None, "null"), (True, "boolean"), (3, "integer"),
                        (1.5, "number"), ([1], "array"), ({"a": 1}, "object")]:
        assert admission.check_id(value) == "id must be a string, got " + word, value


def test_echo_bound_is_64_chars():
    at_bound = "a" * 63 + "/"  # 64 chars: the full id is echoed, nothing truncated
    assert admission.check_id(at_bound) == GRAMMAR % (at_bound[:64],)
    over = "a" * 64 + "/" + "b" * 400  # the 65th char '/' and the b's must not appear
    msg = admission.check_id(over)
    assert msg == GRAMMAR % (over[:64],)
    assert "b" * 10 not in msg
    assert len(msg) < 130


if __name__ == "__main__":
    r = Runner()
    for t in (test_non_string_type_vocabulary, test_echo_bound_is_64_chars):
        r.run(t)
    r.finish()
