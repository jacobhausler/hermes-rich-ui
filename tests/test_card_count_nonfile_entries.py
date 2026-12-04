"""engine/store.py card_count — /health counts only entries read_card can open.

A DIRECTORY named ru-<12hex>.json and a BROKEN SYMLINK of a valid stem share
the card name shape but open() cannot read them, so they must not count. A
SYMLINK resolving to a card JSON is readable and still counts; corrupt REGULAR
files keep counting (tests/test_store.py corrupt-bytes pin). est-2w270.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _lane_backend import Runner, load  # noqa: E402

store = load("engine/store.py", "store")
api = load("dashboard/plugin_api.py", "api")


def record(cid):
    return {"envelope": {"card_id": cid}, "surface": {"x": 1}}


def test_card_count_ignores_nonfile_entries():
    real = store.write_card(record("ru-000000000000"))
    d = store.cards_dir()
    (d / "ru-000000000001.json").mkdir()                        # directory, card-shaped name
    os.symlink(str(real), d / "ru-000000000002.json")           # symlink resolving to a card
    os.symlink(str(d / "gone.json"), d / "ru-000000000003.json")  # broken symlink

    # read_card already tells the truth: the dir and the broken link are not
    # cards; the symlink resolves and reads back the real record.
    assert store.read_card("ru-000000000001") is None
    assert store.read_card("ru-000000000003") is None
    assert store.read_card("ru-000000000002") == record("ru-000000000000")

    # the counter must agree with read_card (pre-fix it said 4 — the lie).
    assert store.card_count() == 2
    # ...and the same truth is asserted at the route surface.
    assert api.health_view()["cards"] == 2

    # dir_bytes semantics unchanged: regular files only — the symlink's lstat
    # bytes and the broken link must not enter the quota ledger.
    assert store.dir_bytes(d) == real.stat().st_size


if __name__ == "__main__":
    r = Runner()
    r.run(test_card_count_ignores_nonfile_entries)
    r.finish()
