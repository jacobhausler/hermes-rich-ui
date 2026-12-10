"""engine/store.py + dashboard/plugin_api.py - id-grammar boundaries and card_view 404s.

Pin-only (zero behavior change): both grammars are checked with fullmatch
(REVIEW-C0 E7: a bare `$` would accept a trailing newline), and every
corrupt/absent card must map to the 404 tuple at the API -- exact-tuple
equality so a raise (500) cannot pass.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _lane_backend import Runner, load  # noqa: E402

store = load("engine/store.py", "ig_store")
api = load("dashboard/plugin_api.py", "ig_api")

NOT_FOUND = (404, {"ok": False, "error": "not found"})


def test_card_id_grammar_boundaries():
    assert store.valid_card_id("ru-0123456789ab")
    assert store.valid_card_id(store.new_card_id())
    for bad in ("ru-0123456789ab\n", "\nru-0123456789ab",  # E7 trailing-newline trick
                "ru-ABCDEF123456", "ru-0123456789a", "ru-0123456789abc",  # upper, 11-hex, 13-hex
                "", None, 5):
        assert store.valid_card_id(bad) is False, bad


def test_view_id_grammar_boundaries():
    for good in ("v", "my-view", "v" + "a" * 63):  # 64-char total: the {0,63} upper boundary
        assert store.valid_view_id(good), good
    for bad in ("", "1abc", "My-View", "my-View", "v" * 65, None, 5):
        assert store.valid_view_id(bad) is False, bad


def test_card_view_corrupt_and_removed_are_404_not_500():
    cid = store.new_card_id()
    store.cards_dir().mkdir(parents=True)
    path = store.cards_dir() / (cid + ".json")
    for garbage in (b"{not json", b"\xff\xfe", b"[1,2]"):  # ValueError / UnicodeDecodeError / non-dict
        path.write_bytes(garbage)
        assert api.card_view(cid) == NOT_FOUND, garbage
    rec = {"envelope": {"card_id": cid}, "surface": {}}
    path.write_text(json.dumps(rec))
    status, body = api.card_view(cid)
    assert status == 200 and body["ok"] is True and body["card"] == rec
    os.remove(path)  # out-of-band deletion: the OSError branch must 404 too
    assert api.card_view(cid) == NOT_FOUND


if __name__ == "__main__":
    r = Runner()
    for t in (test_card_id_grammar_boundaries, test_view_id_grammar_boundaries,
              test_card_view_corrupt_and_removed_are_404_not_500):
        r.run(t)
    r.finish()
