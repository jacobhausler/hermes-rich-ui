#!/usr/bin/env python3
"""gen_registry.py header_text window/replace and origin_commit ADD-follow pins.

Temp-dir fixtures with an inline git identity; every assertion reads the
imported module, never a literal nor source text; each law is its check name."""
from __future__ import annotations

import importlib.util, os, subprocess, tempfile
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "gen_registry", Path(__file__).resolve().parents[1] / "scripts" / "gen_registry.py")
gr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gr)

FAILURES = []
GIT = ["git", "-c", "user.name=t", "-c", "user.email=t@t"]


def check(name, ok, detail=""):
    print("%s %s %s" % ("PASS" if ok else "FAIL", name, detail))
    if not ok:
        FAILURES.append(name)


def git(repo, *cmds):
    """Run each git command in order; hand back the last one's stripped stdout."""
    return [subprocess.run(GIT + c, cwd=str(repo), capture_output=True,
                           text=True).stdout for c in cmds][-1].strip()


with tempfile.TemporaryDirectory() as tmp:
    n = gr.HEADER_LINES; body = ["row %d" % i for i in range(1, n + 4)]
    wide = Path(tmp) / "wide.txt"; wide.write_text("\n".join(body) + "\n")
    win = gr.header_text(wide)
    check("window_stops_at_the_imported_line_count",
          win == "\n".join(body[:n]) and len(win.splitlines()) == n and body[n] not in win)
    short = Path(tmp) / "short.txt"; short.write_text("a\nb\nc\n")
    check("shorter_file_verbatim_trailing_newline_dropped", gr.header_text(short) == "a\nb\nc")
    raw = Path(tmp) / "raw.txt"; raw.write_bytes(b"caf\xe9 \xff tail\n")
    check("undecodable_bytes_replace_without_raising", gr.header_text(raw) == "caf\ufffd \ufffd tail")
    repo = Path(tmp) / "repo"; repo.mkdir(); git(repo, ["init", "-q"]); (repo / "f.py").write_text("one\n")
    add = git(repo, ["add", "f.py"], ["commit", "-q", "-m", "add"], ["rev-parse", "HEAD"])
    (repo / "f.py").write_text("two\n"); git(repo, ["add", "f.py"], ["commit", "-q", "-m", "modify"])
    git(repo, ["mv", "f.py", "g.py"], ["commit", "-q", "-m", "rename"])
    git(repo, ["rm", "-q", "g.py"], ["commit", "-q", "-m", "delete"]); (repo / "g.py").write_text("again\n")
    readd = git(repo, ["add", "g.py"], ["commit", "-q", "-m", "re-add"], ["rev-parse", "HEAD"])
    check("origin_picks_the_oldest_add_across_modify_rename_and_readd",
          gr.origin_commit(repo, "g.py") == add != readd)
    (repo / "never_committed.py").write_text("x\n")
    check("untracked_path_yields_none", gr.origin_commit(repo, "never_committed.py") is None)
    keep = os.environ.get("GIT_CEILING_DIRECTORIES"); os.environ["GIT_CEILING_DIRECTORIES"] = tmp
    try:
        check("non_repo_directory_yields_none", gr.origin_commit(tmp, "any.py") is None)
    finally:
        os.environ.pop("GIT_CEILING_DIRECTORIES")
        if keep is not None: os.environ["GIT_CEILING_DIRECTORIES"] = keep

print("gen_registry header/origin laws: %d checks, %d failures" % (6, len(FAILURES)))
raise SystemExit(1 if FAILURES else 0)
