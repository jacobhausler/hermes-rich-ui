"""engine/tool.py — rich_present: §1 record shape, source-field rejection, no write on
admission errors, view save+reuse, handler never raises. admit is monkeypatched."""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _lane_backend import COMPONENTS_OK, Runner, fake_admit_ok, load  # noqa: E402

tool = load("engine/tool.py", "tool")
store = tool.store
tool.admit = fake_admit_ok

ARGS = {"title": "Offers", "summary": "n is 3", "components": COMPONENTS_OK, "data": {"n": 3},
        "sources": [{"id": "s1", "kind": "web", "label": "x", "url": "https://x"}],
        "derivations": [{"id": "d1", "output_path": "/data/n", "input_paths": [], "method": "count"}]}


def test_happy_path_record_shape():
    os.environ["HERMES_SESSION_ID"] = "sess-1"
    os.environ["HERMES_PROFILE"] = "default"
    try:
        out = tool.rich_present(dict(ARGS))
    finally:
        os.environ.pop("HERMES_SESSION_ID"); os.environ.pop("HERMES_PROFILE")
    assert out["ok"] is True, out
    cid = out["card_id"]
    assert store.CARD_ID_RE.match(cid)
    assert out["directive"] == '::richui{id="%s"}' % cid
    assert out["summary"] == "n is 3" and out["warnings"] == []
    assert set(out) == {"ok", "card_id", "directive", "summary", "warnings"}
    rec = store.read_card(cid)
    assert set(rec) == {"envelope", "surface"}
    env = rec["envelope"]
    assert list(env) == ["card_id", "session_id", "profile", "created_at", "policy", "source", "revision"]
    assert env["card_id"] == cid and env["session_id"] == "sess-1" and env["profile"] == "default"
    assert re.match(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$", env["created_at"]), env["created_at"]
    assert env["policy"] == "embedded" and env["source"] is None and env["revision"] == 1
    assert set(rec["surface"]) == {"version", "createSurface"} and rec["surface"]["version"] == "v1.0"
    cs = rec["surface"]["createSurface"]
    assert list(cs) == ["surfaceId", "catalogId", "components", "dataModel", "metadata"]
    assert cs["surfaceId"] == cid and cs["catalogId"] == "hermes-rich-ui/1"
    assert cs["components"] == COMPONENTS_OK
    assert cs["metadata"] == {"extensions": {"hermes_policy": "embedded"}}
    dm = cs["dataModel"]
    assert set(dm) == {"data", "meta"}
    assert dm["data"] == {"n": 3}
    meta = dm["meta"]
    assert set(meta) == {"title", "summary", "authored_at", "dataset", "sources", "derivations"}
    assert meta["title"] == ARGS["title"]
    assert meta["summary"] == "n is 3" and meta["authored_at"] == env["created_at"]
    assert meta["dataset"] == {"id": "card:" + cid, "revision": 1, "observed_at": None,
                               "published_at": env["created_at"]}
    assert meta["sources"] == ARGS["sources"] and meta["derivations"] == ARGS["derivations"]


def test_session_env_absent_is_null():
    # Contract since est-2ek.1.530: no session id and no profile identity -> both null, whether or
    # not hermes_cli is importable (the core's 'custom'/'default' sentinels are never stamped).
    for key in ("HERMES_SESSION_ID", "HERMES_PROFILE", "HERMES_PROFILE_NAME"):
        os.environ.pop(key, None)
    out = tool.rich_present(dict(ARGS))
    env = store.read_card(out["card_id"])["envelope"]
    assert env["session_id"] is None and env["profile"] is None


def test_rejects_source_fields_before_admit():
    calls = []

    def spy(c, d):
        calls.append(1)
        return ([], list(c))
    tool.admit = spy
    try:
        for k in ("source_id", "mode", "poll_ms", "update_until"):
            out = tool.rich_present(dict(ARGS, **{k: "x"}))
            assert out["ok"] is False and len(out["errors"]) == 1, out
            assert k in out["errors"][0], out
            # issue #56: never name an unregistered tool in a rejection message
            assert "rich_present_source" not in out["errors"][0], out
            assert "rich_present" in out["errors"][0], out
        combined = tool.rich_present(dict(ARGS, source_id="x", mode="poll",
                                          poll_ms=1000, update_until="later"))
        assert combined["ok"] is False and len(combined["errors"]) == 1, combined
        for k in ("source_id", "mode", "poll_ms", "update_until"):
            assert k in combined["errors"][0], combined
        assert "rich_present_source" not in combined["errors"][0], combined
    finally:
        tool.admit = fake_admit_ok
    assert calls == []
    assert store.card_count() == 0


def test_rejection_guidance_only_names_registered_tools():
    """issue #56 acceptance #4: a caller following the rejection text can only be
    pointed at a tool register() actually publishes. Collect every name the door
    registers, then require every backtick-quoted token in each source-only
    rejection message to be a registered tool name or a non-tool word."""
    registered_names = set()

    class Ctx:
        def register_tool(self, name, toolset, schema, handler, **kw):
            registered_names.add(name)

        def register_skill(self, name, path, description=""):
            pass

    door = load("__init__.py", "door_guidance")
    door.register(Ctx())
    assert registered_names, "register() must publish at least one tool"
    non_tool_words = {"rich_present"}  # the tool under test itself
    for k in ("source_id", "mode", "poll_ms", "update_until"):
        out = tool.rich_present(dict(ARGS, **{k: "x"}))
        assert out["ok"] is False and len(out["errors"]) == 1, out
        msg = out["errors"][0]
        for token in re.findall(r"`([^`]+)`", msg):
            assert (token in registered_names or token in non_tool_words), (msg, token)


def test_admit_errors_write_nothing():
    tool.admit = lambda c, d: (["m: value must be DynamicNumber", "/data/x: unbound"], c)
    try:
        out = tool.rich_present(dict(ARGS))
    finally:
        tool.admit = fake_admit_ok
    assert out == {"ok": False, "errors": ["m: value must be DynamicNumber", "/data/x: unbound"]}
    assert not store.cards_dir().exists() or store.card_count() == 0


def test_admit_receives_data_model_and_normalized_is_stored():
    seen = {}

    def spy(c, d):
        seen["c"], seen["d"] = c, d
        return ([], [dict(x, normalized=True) for x in c])
    tool.admit = spy
    try:
        out = tool.rich_present(dict(ARGS))
    finally:
        tool.admit = fake_admit_ok
    assert seen["c"] == COMPONENTS_OK and set(seen["d"]) == {"data", "meta"}
    comps = store.read_card(out["card_id"])["surface"]["createSurface"]["components"]
    assert all(x.get("normalized") for x in comps)


def test_missing_required_fields():
    out = tool.rich_present({"summary": "x"})
    assert out["ok"] is False
    assert any(e.startswith("title:") for e in out["errors"])
    assert any(e.startswith("components:") for e in out["errors"])
    out = tool.rich_present(dict(ARGS, data=[1]))
    assert out["ok"] is False and any(e.startswith("data:") for e in out["errors"])
    assert store.card_count() == 0


def test_view_save_and_reuse():
    out = tool.rich_present(dict(ARGS, save_view_as="offers-v1"))
    assert out["ok"] is True and out["warnings"] == [], out
    v = store.load_view("offers-v1")
    assert v["title"] == "Offers" and v["components"] == COMPONENTS_OK
    out2 = tool.rich_present({"view": "offers-v1", "summary": "reuse", "data": {"n": 9}})
    assert out2["ok"] is True, out2
    cs = store.read_card(out2["card_id"])["surface"]["createSurface"]
    assert cs["components"] == COMPONENTS_OK and cs["dataModel"]["data"] == {"n": 9}
    out3 = tool.rich_present({"view": "absent", "summary": "x"})
    assert out3["ok"] is False and out3["errors"][0].startswith("view:")
    out4 = tool.rich_present({"view": "../etc", "summary": "x"})
    assert out4["ok"] is False and "invalid" in out4["errors"][0]
    out5 = tool.rich_present(dict(ARGS, save_view_as="Bad Id"))
    assert out5["ok"] is False and out5["errors"][0].startswith("save_view_as:")
    assert store.card_count() == 2
    # REVIEW-C0 E10: view + components together is refused; overwriting a view warns.
    out6 = tool.rich_present(dict(ARGS, view="offers-v1"))
    assert out6["ok"] is False and out6["errors"] == ["/: give view OR components, not both"], out6
    out7 = tool.rich_present(dict(ARGS, save_view_as="offers-v1"))
    assert out7["ok"] is True and out7["warnings"] == ["view 'offers-v1' overwritten"], out7
    out8 = tool.rich_present(dict(ARGS, save_view_as="offers-v2"))
    assert out8["ok"] is True and out8["warnings"] == [], out8
    # E7: a trailing newline in save_view_as is invalid (fullmatch), nothing written
    out9 = tool.rich_present(dict(ARGS, save_view_as="viewnl\n"))
    assert out9["ok"] is False and out9["errors"][0].startswith("save_view_as:"), out9
    assert not any("viewnl" in p.name for p in store.views_dir().iterdir())


def test_quota_error_surfaces_no_raise():
    orig = store.QUOTA_BYTES
    store.QUOTA_BYTES = 1
    try:
        out = tool.rich_present(dict(ARGS))
    finally:
        store.QUOTA_BYTES = orig
    assert out["ok"] is False and "quota" in out["errors"][0]


def test_handler_never_raises():
    # REVIEW-C0 E2: an internal exception is logged, never leaked (no trace key,
    # no exception text) — the error string is exactly "/: admission failed (internal)".
    import logging
    captured = []

    class _H(logging.Handler):
        def emit(self, rec):
            captured.append(rec)
    h = _H()
    logging.getLogger("hermes_rich_ui").addHandler(h)
    tool.admit = lambda c, d: 1 / 0
    try:
        s = tool.handle_present(dict(ARGS))
        out_direct = tool.rich_present(dict(ARGS))
    finally:
        tool.admit = fake_admit_ok
        logging.getLogger("hermes_rich_ui").removeHandler(h)
    out = json.loads(s)
    assert out["ok"] is False and out["errors"] == ["/: admission failed (internal)"], out
    assert "trace" not in out and "ZeroDivisionError" not in s
    assert out_direct == {"ok": False, "errors": ["/: admission failed (internal)"]}, out_direct
    assert captured and any(r.exc_info and r.exc_info[0] is ZeroDivisionError for r in captured), "exception must be logged"
    for bad in (None, "not json", "[1]", 7):
        out = json.loads(tool.handle_present(bad))
        assert out["ok"] is False and out["errors"], (bad, out)
    out = json.loads(tool.handle_present(json.dumps(ARGS)))
    assert out["ok"] is True


def _capture_logs():
    import logging

    captured = []

    class _H(logging.Handler):
        def emit(self, record):
            captured.append(record)
    h = _H()
    logging.getLogger("hermes_rich_ui").addHandler(h)
    return captured, h


def test_view_save_oserror_keeps_receipt():
    # #55: once the card commit succeeds, an OSError from the optional view save
    # must NOT swallow the publication receipt. Card persists, caller gets the
    # receipt + one sanitized warning; a retry gets a receipt again.
    import logging
    home = Path(os.environ["HERMES_HOME"])
    (home / "rich-ui" / "cards").mkdir(parents=True)
    (home / "rich-ui" / "views").write_bytes(b"not a directory")  # EEXIST on mkdir
    captured, h = _capture_logs()
    try:
        out = tool.rich_present(dict(ARGS, save_view_as="demo"))
        out2 = tool.rich_present(dict(ARGS, save_view_as="demo"))
    finally:
        logging.getLogger("hermes_rich_ui").removeHandler(h)
    assert out["ok"] is True, out
    cid = out["card_id"]
    assert store.CARD_ID_RE.match(cid), out
    assert out["directive"] == '::richui{id="%s"}' % cid
    assert set(out) == {"ok", "card_id", "directive", "summary", "warnings"}
    ws = [w for w in out["warnings"] if w.startswith("save_view_as: card published but view not saved")]
    assert len(ws) == 1, out
    # public-strings law: exception class name only, never str(e) (host paths).
    assert str(home) not in ws[0] and "/" not in ws[0] and "\\" not in ws[0], ws[0]
    assert "FileExistsError" in ws[0], ws[0]
    rec = store.read_card(cid)
    assert rec is not None and rec["surface"]["createSurface"]["components"] == COMPONENTS_OK
    assert store.card_count() == 2  # first call + retry, each published a receipt
    assert out2["ok"] is True and store.CARD_ID_RE.match(out2["card_id"]), out2
    # detail goes to the log, never to the response (REVIEW-C0 E2 log-never-leak)
    assert any(r.exc_info and issubclass(r.exc_info[0], OSError) for r in captured), captured


def test_card_write_failure_no_receipt():
    # #55 acceptance 2: a card-write failure BEFORE commit still fails with no
    # receipt and leaves zero cards (pins that the card-write catch stays put).
    home = Path(os.environ["HERMES_HOME"])
    (home / "rich-ui").mkdir(parents=True, exist_ok=True)
    (home / "rich-ui" / "cards").write_bytes(b"not a directory")  # EEXIST on mkdir
    out = tool.rich_present(dict(ARGS))
    assert out["ok"] is False, out
    assert "card_id" not in out, out
    # cards/ is a regular file, so store.card_count() cannot enumerate it;
    # count the real files directly (0 = nothing landed).
    assert not (home / "rich-ui" / "cards").is_dir()
    assert len(list(home.rglob("*.json"))) == 0


def test_door_error_literals_pinned():
    # R6 pin of the §4 door error literals (engine/tool.py): the exact wording of
    # the rejected-request contract, so a reword fails here while loose tests stay green.
    for bad in (None, [1], 7):
        assert tool.rich_present(bad) == {"ok": False, "errors": ["args: must be an object"]}, bad
    out = json.loads(tool.handle_present("not json"))
    assert out["ok"] is False and len(out["errors"]) == 1, out
    # prefix only: the suffix is the interpreter's JSONDecodeError text.
    assert out["errors"][0].startswith("args: not valid JSON: "), out
    assert tool.rich_present({"view": "../etc", "summary": "x"}) == {
        "ok": False, "errors": ["view: invalid view id '../etc' (expected ^[a-z][a-z0-9-]{0,63}$)"]}
    assert tool.rich_present({"view": "absent", "summary": "x"}) == {
        "ok": False, "errors": ["view: no saved view named 'absent'"]}
    orig = store.QUOTA_BYTES
    store.QUOTA_BYTES = 1
    try:
        out = tool.rich_present(dict(ARGS))
    finally:
        store.QUOTA_BYTES = orig
    assert out["ok"] is False and len(out["errors"]) == 1, out
    # prefix only: the tail embeds the cards dir absolute path (R9 private paths).
    assert out["errors"][0].startswith("store: card store quota exceeded:"), out
    # Field refusals (engine/tool.py:175-202): exact literals, order and count.
    assert tool.rich_present({"summary": "x"}) == {"ok": False, "errors": [
        'title: required non-empty string — add "title": "<short headline>"',
        'components: required non-empty array of A2UI components (one with id "root")'
        ' — use a non-empty components array with an id "root"']}
    assert tool.rich_present(dict(ARGS, summary="  ")) == {"ok": False, "errors": [
        'summary: required non-empty string (plain-text fallback for the card)'
        ' — add "summary": "<plain-text fallback>"']}
    assert tool.rich_present(dict(ARGS, data=[1])) == {"ok": False, "errors": [
        'data: must be an object (bound via {"path": "/data/..."}) — pass data as an object']}
    assert tool.rich_present(dict(ARGS, sources={"a": 1}, derivations="no")) == {"ok": False, "errors": [
        "sources: must be an array — pass sources as an array",
        "derivations: must be an array — pass derivations as an array"]}
    assert tool.rich_present(dict(ARGS, save_view_as="Bad Id")) == {"ok": False, "errors": [
        "save_view_as: invalid view id 'Bad Id' (expected ^[a-z][a-z0-9-]{0,63}$)"
        " — use a lowercase view id matching ^[a-z][a-z0-9-]{0,63}$"]}
    src_msg = ("%s: not accepted by rich_present — this build publishes embedded snapshots only; "
               "source-backed publication and polling refresh (source_id/mode/poll_ms/update_until) "
               "are not implemented. To present this data now, fetch it with available tools and "
               "pass it to `rich_present` as an embedded snapshot (components + data).")
    assert tool.rich_present(dict(ARGS, source_id="x")) == {"ok": False, "errors": [src_msg % "source_id"]}
    assert tool.rich_present(dict(ARGS, source_id="x", mode="poll")) == {
        "ok": False, "errors": [src_msg % "source_id, mode"]}
    assert store.card_count() == 0


if __name__ == "__main__":
    r = Runner()
    for t in (test_happy_path_record_shape, test_session_env_absent_is_null,
              test_rejects_source_fields_before_admit,
              test_rejection_guidance_only_names_registered_tools,
              test_admit_errors_write_nothing,
              test_admit_receives_data_model_and_normalized_is_stored, test_missing_required_fields,
              test_view_save_and_reuse, test_quota_error_surfaces_no_raise, test_handler_never_raises,
              test_view_save_oserror_keeps_receipt, test_card_write_failure_no_receipt,
              test_door_error_literals_pinned):
        r.run(t)
    r.finish()
