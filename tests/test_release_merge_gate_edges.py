#!/usr/bin/env python3
"""release_merge_gate.py edge branches — marker sources and fail-closed paths.

Pins the branches scripts/release_merge_gate.py documents that the base gate
test (tests/test_release_merge_gate.py) never reaches:
  E1  a marker carried in a pull REVIEW (submitted_at) is a real marker source,
      not dead code: comments empty + review at head -> merge.
  E2  the newest marker across BOTH sources decides: a newer review verdict
      supersedes an older comment merge seal -> refuse verdict-changes.
  E3  a comment marker without updated_at falls back to created_at.
  E4  a marker with no reviewer= refuses marker-no-reviewer (never merges).
  E5  a 7-hex reviewed= prefix of --head is accepted; a wrong 7-hex prefix
      refuses marker-stale-head.
  E6  an unreadable marker census (HTTP 500 or a non-list body) raises
      RuntimeError out of latest_marker/gate with zero writes — never
      "no-peer-marker".
  E7  a failed merge PUT (HTTP 500) or a 200 with no sha refuses
      merge-write-failed before any read-back GET.

Stdlib only, fake transport seam (same FakeGitHub shape as the base test).
Run: python3 tests/test_release_merge_gate_edges.py   (exit 0 = green)
"""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "release_merge_gate.py"

spec = importlib.util.spec_from_file_location("_release_merge_gate_edges", SCRIPT)
fails = 0


def check(label, cond, detail: object = ""):
    global fails
    print(("PASS " if cond else "FAIL ") + label +
          (f"  {str(detail)[:400]}" if detail and not cond else ""))
    if not cond:
        fails += 1


if spec is None or spec.loader is None:
    check("scripts/release_merge_gate.py exists", False, str(SCRIPT))
    print("DONE release_merge_gate_edges FAIL")
    sys.exit(1)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

REPO = "octo/widgets"
PR = 4243
HEAD = "9f3c1d2be45a7680c1d2e3f405162738495a6b7c"
MERGE_SHA = "d4c3b2a1f0e9d8c7b6a594837261504f3e2d1c0b"
AUTHOR_BODY = "test: edges\n\n<!-- repo-admin bot-id=widgets-bot -->"


def marker(sha, verdict, reviewer="octo-bot", profile="bot"):
    rev = f" reviewer={reviewer}" if reviewer is not None else ""
    return (f"findings...\n<!-- repo-admin reviewed={sha} verdict={verdict} "
            f"profile={profile}{rev} -->")


class FakeGitHub:
    def __init__(self, head=HEAD, body=AUTHOR_BODY, comments=(), reviews=(),
                 comments_reply=None, reviews_reply=None,
                 merge_reply=(200, None)):
        self.calls = []
        self.pr = {"state": "open", "head": {"sha": head}, "body": body,
                   "merged": False, "merge_commit_sha": ""}
        self.comments = list(comments)
        self.reviews = list(reviews)
        self.comments_reply = comments_reply
        self.reviews_reply = reviews_reply
        self.merge_reply = merge_reply

    def __call__(self, method, url, body, token):
        self.calls.append((method, url, body, token))
        p = url.replace(mod.API, "")
        base = f"/repos/{REPO}"
        if method == "GET" and p == f"{base}/pulls/{PR}":
            return 200, dict(self.pr)
        if method == "GET" and p.startswith(f"{base}/issues/{PR}/comments"):
            if self.comments_reply is not None:
                return self.comments_reply
            return 200, list(self.comments)
        if method == "GET" and p.startswith(f"{base}/pulls/{PR}/reviews"):
            if self.reviews_reply is not None:
                return self.reviews_reply
            return 200, list(self.reviews)
        if method == "PUT" and p == f"{base}/pulls/{PR}/merge":
            status, payload = self.merge_reply
            if payload is None:
                self.pr["merged"] = True
                self.pr["merge_commit_sha"] = MERGE_SHA
                payload = {"sha": MERGE_SHA, "merged": True}
            return status, payload
        raise AssertionError(f"unexpected call {method} {url}")

    def writes(self):
        return [c for c in self.calls if c[0] in ("PUT", "POST", "PATCH", "DELETE")]


# ---- E1 marker in a pull review is a marker source
g = FakeGitHub(reviews=({"body": marker(HEAD, "merge"),
                         "submitted_at": "2026-10-25T20:00:00Z"},))
out = mod.gate(REPO, PR, HEAD, token="t0ken", transport=g)
check("E1 review-borne marker at exact head merges",
      out.get("merged") is True and out.get("marker", {}).get("reviewer") == "octo-bot"
      and any("/reviews" in c[1] for c in g.calls)
      and out.get("marker", {}).get("ts") == "2026-10-25T20:00:00Z", out)

# ---- E2 newest marker across BOTH sources decides
g2 = FakeGitHub(
    comments=({"body": marker(HEAD, "merge"),
               "updated_at": "2026-10-25T19:40:00Z"},),
    reviews=({"body": marker(HEAD, "changes"),
              "submitted_at": "2026-10-25T20:00:00Z"},))
out2 = mod.gate(REPO, PR, HEAD, token="t0ken", transport=g2)
check("E2 newer review verdict supersedes older comment seal",
      out2.get("merged") is False and out2.get("reason") == "verdict-changes"
      and g2.writes() == [], (out2, g2.writes()))

# ---- E3 created_at fallback when updated_at is absent
g3 = FakeGitHub(comments=({"body": marker(HEAD, "merge"),
                           "created_at": "2026-10-25T19:59:00Z"},))
out3 = mod.gate(REPO, PR, HEAD, token="t0ken", transport=g3)
check("E3 comment marker with only created_at still merges",
      out3.get("merged") is True
      and out3.get("marker", {}).get("ts") == "2026-10-25T19:59:00Z", out3)

# ---- E4 marker without reviewer= refuses (never merges)
g4 = FakeGitHub(comments=({"body": marker(HEAD, "merge", reviewer=None),
                           "updated_at": "2026-10-25T19:59:00Z"},))
out4 = mod.gate(REPO, PR, HEAD, token="t0ken", transport=g4)
check("E4 marker with no reviewer refuses marker-no-reviewer",
      out4.get("merged") is False and out4.get("reason") == "marker-no-reviewer"
      and g4.writes() == [], (out4, g4.writes()))

# ---- E5 7-hex reviewed prefix accepted; wrong prefix refuses
g5 = FakeGitHub(comments=({"body": marker(HEAD[:7], "merge"),
                           "updated_at": "2026-10-25T19:59:00Z"},))
out5 = mod.gate(REPO, PR, HEAD, token="t0ken", transport=g5)
check("E5 reviewed=7-hex prefix of head is accepted",
      out5.get("merged") is True and out5.get("marker", {}).get("reviewed") == HEAD[:7],
      out5)
g5b = FakeGitHub(comments=({"body": marker("a1b2c3d", "merge"),
                            "updated_at": "2026-10-25T19:59:00Z"},))
out5b = mod.gate(REPO, PR, HEAD, token="t0ken", transport=g5b)
check("E5b wrong 7-hex prefix refuses marker-stale-head",
      out5b.get("merged") is False and out5b.get("reason") == "marker-stale-head"
      and g5b.writes() == [], (out5b, g5b.writes()))

# ---- E6 unreadable marker census raises, never "no marker", zero writes
g6 = FakeGitHub(comments_reply=(500, {}))
try:
    mod.latest_marker(REPO, PR, "t0ken", g6)
    raised = None
except RuntimeError as exc:
    raised = exc
check("E6 HTTP 500 on marker census raises RuntimeError (latest_marker)",
      raised is not None and "marker-read-failed" in str(raised), raised)
g6b = FakeGitHub(comments_reply=(200, {"message": "not a list"}))
try:
    out6 = mod.gate(REPO, PR, HEAD, token="t0ken", transport=g6b)
    raised2 = None
except RuntimeError as exc:
    raised2 = exc
    out6 = None
check("E6b non-list marker body raises out of gate, zero writes attempted",
      raised2 is not None and g6b.writes() == [], (raised2, g6b.writes()))

# ---- E7 failed merge PUT / empty sha refuses before any read-back
g7 = FakeGitHub(comments=({"body": marker(HEAD, "merge"),
                           "updated_at": "2026-10-25T19:59:00Z"},),
                merge_reply=(500, {"message": "boom"}))
out7 = mod.gate(REPO, PR, HEAD, token="t0ken", transport=g7)
check("E7 merge PUT 500 refuses merge-write-failed with no read-back GET",
      out7.get("merged") is False and out7.get("reason") == "merge-write-failed"
      and g7.calls[-1][0] == "PUT", (out7, g7.calls[-1]))
g7b = FakeGitHub(comments=({"body": marker(HEAD, "merge"),
                            "updated_at": "2026-10-25T19:59:00Z"},),
                 merge_reply=(200, {}))
out7b = mod.gate(REPO, PR, HEAD, token="t0ken", transport=g7b)
check("E7b merge PUT 200 with no sha refuses merge-write-failed",
      out7b.get("merged") is False and out7b.get("reason") == "merge-write-failed"
      and g7b.calls[-1][0] == "PUT", (out7b, g7b.calls[-1]))

print("DONE release_merge_gate_edges", "OK" if fails == 0 else "FAIL")
sys.exit(0 if fails == 0 else 1)
