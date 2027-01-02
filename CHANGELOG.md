# Changelog

All notable changes to hermes-rich-ui are documented here.

## Unreleased

- ci: track Hermes Agent v1.1.3 in the latest-stable compatibility job; the supported floor is unchanged. [est-q2u6n]
- ci: track Hermes Agent v1.1.2 in the latest-stable compatibility job; the supported floor is unchanged. [est-ix69j]
- ci: track Hermes Agent v1.1.1 in the latest-stable compatibility job; the supported floor is unchanged. [est-94uh7]
- ci: track Hermes Agent v1.1.0 in the latest-stable compatibility job; the supported floor is unchanged. [est-5rawc]
- ci: drop the GitHub-side dependabot config — the GitHub repo is a read-only push mirror with Actions disabled, so dependabot PRs opened there (e.g. #318) can never pass the required `gates` check; the mirror version-update PR stream stops [est-gmd5x]
- ci: track Hermes Agent v1.0.8 in the latest-stable compatibility job; the supported floor is unchanged. [est-58sp8]
- ci: track Hermes Agent v1.0.7 in the latest-stable compatibility job; the supported floor is unchanged. [est-gbvk8]
- ci: track Hermes Agent v1.0.6 in the latest-stable compatibility job; the supported floor is unchanged. [est-kpags]
- ci: drop the retired estate-ci contract pin comment from the workflow header (the reusable-contract repo is retired into the ops design record; this workflow never called it; no job or gate changes). [est-bd0za]
- ci: track Hermes Agent v1.0.4 in the latest-stable compatibility job; the supported floor is unchanged. [est-xt63i]
- fix(store): `_LOCK_WAIT_ERRNOS` now reads the contention errno through `getattr(errno, "EDEADLOCK", errno.EDEADLK)`, so an interpreter without the glibc/Windows alias (macOS defines EDEADLK=11 only) imports `engine/store.py` instead of dying with `AttributeError` at `store.py:119` and taking the whole gateway half with it; the wait-set still holds exactly the contention errno, so the `:144` retry predicate is unchanged (EDEADLK/EDEADLOCK retry, EBADF/EACCES raise at once) and no errno number is hardcoded; `tests/test_store_lock_portable.py` gains the absent-EDEADLOCK subprocess proof (`test_module_imports_where_edeadlock_is_absent`) and the wait-set/predicate pin (`test_lock_wait_set_is_the_contention_errno_only`), and the `tests/test_store_lock_harderr.py` Windows-simulation fixture takes the same guard so its three hard-error/contention pins no longer raise `AttributeError` on macOS once the import works; `tests/registry.json` byte-identical (no new test file, no burn token) [est-u2qs6]
- ci: track Hermes Agent v1.0.3 in the latest-stable compatibility job; the supported floor is unchanged. [est-069ww]
- test(formatter): cover the chart readout’s UTC fallback at the Unix epoch and with subsecond precision.
- ci: roll the `HERMES_LATEST` compat sentinel v1.0.0 -> v1.0.2 (nightly upstream-drift sweep; consumed-symbol + SDK-name census at the tag proves the roll contract-neutral — `compat-latest` at head is the gate of record) [est-xpmgu]
- test(store): pin the card/view id-grammar boundaries and the API's corrupt/removed-card 404 mapping — new `tests/test_id_grammar.py` (60 lines, stdlib only) asserts `valid_card_id` accepts exactly `ru-[0-9a-f]{12}` (literal + a freshly minted id) and rejects uppercase hex, 11-hex, 13-hex, leading/trailing newline (the REVIEW-C0 E7 fullmatch law; the 11-hex boundary was carried by no test before), empty and non-str; `valid_view_id` accepts `v`, `my-view` and a 64-char total id (the `{0,63}` upper boundary — only the 65-char rejection was pinned before) and rejects empty, leading digit, either uppercase spelling, 65 chars, `None` and non-str; at the API edge `card_view` is pinned to the exact `(404, {ok: false, error: "not found"})` tuple for corrupt JSON, invalid UTF-8 and a valid-JSON non-dict record, plus a real record's 200 and the same 404 after out-of-band deletion — exact-tuple equality so a raising (500) branch cannot pass; six mutants (match-not-fullmatch, `{11,12}` width, `{0,62}` and `{0,64}` view widths, dropped `ValueError` catch, dropped non-dict guard) each flip exactly one check red; test-only diff, zero production lines touched, `tests/registry.json` byte-identical (the new file mints no burn token) [est-g4fed]
- ci: roll the `HERMES_LATEST` compat sentinel v0.23.6 -> v1.0.0 (nightly upstream-drift sweep; consumed-symbol + SDK-name census at the tag proves the roll contract-neutral — `compat-latest` at head is the gate of record) [est-ldgka]
- test(registry): pin the `header_text` window/replace and `origin_commit` census laws of `scripts/gen_registry.py` — new `tests/test_gen_registry_origin.py` (60 lines, stdlib only) importlib-loads the generator with the burn_token sibling's idiom and pins, against the imported `HEADER_LINES` and never a literal or a source-text read: the header window truncates at exactly the imported count (widened and narrowed window mutants both flip that check), a shorter file returns verbatim with the trailing newline dropped by the splitlines+join design, and undecodable bytes degrade to replacement characters instead of raising (an `errors=strict` mutant dies with `UnicodeDecodeError`); `origin_commit` returns the original add sha across a modify, a rename and a delete+re-add — the re-add gives two add commits so the last-line-wins pick is actually discriminating, and `lines[0]`, a dropped `--follow` and a `""`-instead-of-`None` return each flip a named check — while an untracked path (rc 0, empty stdout) and a non-repo directory (rc 128, fenced by `GIT_CEILING_DIRECTORIES` so ancestor walk-up cannot leak a parent repo) both pin to `None`; the `--diff-filter=A` and `returncode == 0` guards survive mutation honestly, being redundant with the last-line pick and the empty-stdout branch on these histories; test-only diff, zero production lines touched, `tests/registry.json` byte-identical (the new file mints no burn token) [est-tuk2t]
- test(suite): pin the `case_timeout` law-set of `scripts/suite.py` at unit level — new `tests/test_suite_case_timeout.py` importlib-loads the runner with argv pinned to a scratch root holding an empty `tests/` dir (no main guard: the module body runs at import and the fail-closed `SystemExit` lands after the symbols exist) and asserts all six groups against the imported `DEFAULT_TIMEOUT`, never a literal — absent marker keeps the default; the header marker is honored in lines 1-5 only, earliest line wins, tab/no-space-after-hash/multi-space-after-colon variants included; the `max(1, min(600, N))` clamp holds at 0→1, 1→1, 600→600, 601→600; a line-6 marker is out of window; malformed (`abc`, no digits, `1x` digit run) and unreadable paths keep the default; red-if-broken proven against three mutants (clamp cap, window slice, `OSError` catch) on a scratch copy — shipped diff mutates zero production code; the marker's wall-enforcement stays pinned end-to-end in `tests/test_suite_gate.py` [est-cv7lp]
- test(api): pin the `/views` route surface in `tests/test_api.py` — `{ok: true, views: []}` on an empty store from both `views_view()` and the `get_views` coroutine, a view saved through the `rich_present` door (`save_view_as`) surfaces as the one-entry list (the tool-save -> list leg `tests/test_context_identity_views.py` reaches only via `store.save_view`), and a directory `a-dir.json` plus a stray `junk.tmp` in the views dir neither surface nor raise; dict-shape pin only — the HTTP-level 200 for `GET /views` stays pinned over TestClient there, and the non-file pair overlaps that store-level pin deliberately to hold the contract at the route [est-5iggk]
- test(store): extend the `card_count()` non-file pin to the route surface and the quota ledger — new `tests/test_card_count_nonfile_entries.py` builds a mixed `cards/` layout (one real card, one card-shaped directory, one symlink-to-card with a different valid stem, one broken symlink) and asserts `read_card` truths (dir and broken link -> None, symlink -> the real record), `card_count() == 2`, `health_view()["cards"] == 2` at the dashboard route surface, and `dir_bytes(cards_dir) == ` the real card's on-disk byte size (symlink lstat bytes and the broken link never enter the ledger); coverage pin re-filed from closed PR #280's test file — the engine guard itself landed via 74757a1, so this diff is test-only [est-bt8gn]
- fix(store): `card_count()` gains an `is_file()` guard so directories and dangling symlinks with a valid `ru-<12hex>` stem no longer count in `/health` while `read_card` 404s on them; symlink-to-card entries still count (is_file follows links, matching readability); new `tests/test_store.py::test_card_count_skips_nonregular_entries` pins count-agrees-with-readability both ways [est-2w270]
- ci: roll the `HERMES_LATEST` compat sentinel v0.23.5 -> v0.23.6 (nightly upstream-drift sweep; consumed-symbol census at the tag proves the roll contract-neutral — `compat-latest` at head is the gate of record) [est-si2hh]
- docs(readme): document the third mounted route `GET /cards/{card_id}` in the serve-verify block — 200 card body on found; 404 `{ok:false, error:"not found"}` for unknown, malformed, or unreadable-on-disk cards (ids validated before any disk access) [est-nd9xy]
- test(census): pin the `catalog or load_catalog()` default-catalog path of the tool_description builders — new `tests/test_tool_description_default_catalog.py` asserts no-arg calls equal explicit-catalog calls, the implicit read is cwd-stable (path is `__file__`-derived), and the no-arg agent-visible union honors the module cap; red-if-broken verified against a cwd-relative path and a dropped fallback [est-ac0h1]

## v0.1.15 — 2026-11-28

Clean-path patch cut, 7 merged PRs since v0.1.14: the HERMES_LATEST compat-sentinel
roll to v0.23.5, the declarative per-test suite wall, and the corrupt-record
contract pins; four routine graph rebuilds are chores. No P0/P1 fixes ride this
train. Prior Unreleased entries folded verbatim:

- ci: roll `HERMES_LATEST` compat sentinel v0.23.4 -> v0.23.5 — upstream-drift sweep found the new stable; consumed-surface census at the tag is green (hermes_state.py byte-identical, SDK exports 1:1, python symbols present; the `sdk/index.ts` delta is an `openWorkspace` signature refactor + additive `approvalScope`, neither consumed here) [est-k8uuh] (#271)
- test(suite): declarative per-test suite wall — `# suite-timeout: N` header marker (first five lines, clamped 1-600 s, default 90 s unchanged) ends the recurring `test_release_check.py` rc=124 load flake; the gate declares 300 s [est-fj5os] (#269, 2026-11-26)
- test(store): pin the corrupt-record contract — valid-named unparseable/non-object card and view files read None from read_card/load_view, count in card_count, skip in list_views [est-0mxpr] (#267, 2026-11-25)
- chore(graph): rebuild graphify knowledge graph (5c7ca2c) (#266, 2026-11-24)
- chore(graph): rebuild graphify knowledge graph (459ebb2) (#268, 2026-11-25)
- chore(graph): rebuild graphify knowledge graph (ae4da20) (#270, 2026-11-26)
- chore(graph): rebuild graphify knowledge graph (6772922) (#272, 2026-11-28)

## v0.1.14 — 2026-11-24

Clean-path patch cut, 10 merged PRs since v0.1.13: the HERMES_LATEST compat-sentinel
re-pin to v0.23.4, the gen_registry burn_token census-law battery, the publish-scrub
hardening (#255), two @json-render dependency bumps (0.22.0 -> 0.23.2) and one
doc-literal de-versioning pass; four routine graph rebuilds are chores. No P0/P1
fixes ride this train. Prior Unreleased entries folded verbatim:

- ci: roll `HERMES_LATEST` compat sentinel v0.23.3 -> v0.23.4 — upstream-drift sweep found the new stable; consumed-surface census at the tag is green, additive-only SDK diff [est-19stb] (#263)
- test(registry): pin the `scripts/gen_registry.py` burn_token census laws — pure-filesystem law battery `tests/test_gen_registry_burn_token.py` (name-token-wins, fifteen-line header window, earliest-line and title-beats-keyword precedence, comment-mark lstrip, keyword digit range, no-token None) [est-c8e9q] (#258, 2026-11-22)
- fix(scrub): gitignore the make_public export target `/scratch/` + regression test `tests/test_scratch_export_guard.py` — a nightly scratch export can no longer foul the publishable-file scan [est-v3phb] (#255, 2026-11-21)
- chore(deps): bump @json-render/core from 0.22.0 to 0.23.2 (#260, 2026-11-23)
- chore(deps): bump @json-render/react from 0.22.0 to 0.23.2 (#261, 2026-11-23)
- docs: de-version the @json-render doc literals, sync the SECURITY reverse-edge (#262, 2026-11-23)
- chore(graph): rebuild graphify knowledge graph (f5ec851) (#256, 2026-11-21)
- chore(graph): rebuild graphify knowledge graph (75feb00) (#257, 2026-11-21)
- chore(graph): rebuild graphify knowledge graph (a49bbd4) (#259, 2026-11-22)
- chore(graph): rebuild graphify knowledge graph (09ab079) (#264, 2026-11-24)

## v0.1.13 — 2026-11-21

Clean-path patch cut, 9 merged PRs since v0.1.12: two HERMES_LATEST compat-sentinel
rolls (v0.23.2, v0.23.3) and the est-d3wra dashboard route-surface documentation +
drift-gate pair (#248 + #250); five routine graph rebuilds are chores. No P0/P1
fixes ride this train. Owner lines follow the house `(#n, date)` format so the
public-string scrub stays clean. Prior Unreleased entries folded verbatim:

- ci: roll HERMES_LATEST compat sentinel v0.23.2 -> v0.23.3 [est-fb0e5] (#252, 2026-11-20)
- docs(gate): document the GET /views saved-views route and drift-gate the dashboard route surface — source-parsed `tests/test_docs_endpoint_surface.py`, §5/README/INSTALL/ARCHITECTURE enumeration [est-d3wra] (#248)
- ci: roll HERMES_LATEST compat sentinel v0.23.1 -> v0.23.2 [est-lhzix] (#245, 2026-11-18)

- chore(graph): rebuild graphify knowledge graph (8c5ab34) (#246, 2026-11-18)
- ci: roll HERMES_LATEST compat sentinel v0.23.1 -> v0.23.2 (#245, 2026-11-18)
- chore(graph): rebuild graphify knowledge graph (17beb98) (#247, 2026-11-18)
- docs(gate): document + drift-gate the dashboard route surface — GET /views (#248, 2026-11-19)
- chore(graph): rebuild graphify knowledge graph (9c7aa3d) (#249, 2026-11-19)
- docs(gate): spec-complete the est-d3wra route-surface drift gate + doc sweep (#250, 2026-11-19)
- chore(graph): rebuild graphify knowledge graph (66d8bab) (#251, 2026-11-19)
- ci: roll HERMES_LATEST compat sentinel v0.23.2 -> v0.23.3 (#252, 2026-11-20)
- chore(graph): rebuild graphify knowledge graph (ffe26db) (#253, 2026-11-20)

## v0.1.12 — 2026-11-18

Clean-path patch cut, 6 merged PRs since v0.1.11: the citation-freshness gate pair
is the substantive change — the docs/*.md `path:line` gate itself (#239, entry
below) and the scan-set extension raising CITATION_FLOOR to 60 (#242). The jsdom
31.0.0 -> 31.0.1 dependency bump and three routine graph rebuilds are chores.
External-author lines carry the author handle; owner lines follow the house
`(#n, date)` format so the public-string scrub stays clean — the owner handle
trips the scrub guard, so no owner line carries a literal handle. The v0.1.11
release-cut record (#237, the tag commit itself) is listed with the batch.
Prior Unreleased entry folded verbatim:

- test(docs): citation-freshness gate for docs/*.md — every `path:line` citation must resolve
  inside the cited file's bounds at HEAD (suffix/basename resolution, fail-closed citation floor,
  any-candidate leniency for bare names documented in-file); red-on-base caught the 3 drifted
  `__init__.py` anchors, re-anchored to the thin-door layout (101-104 register, 95-98 schema)
  in both the markdown and its rendered twin [est-gyuq1]

- test(docs): citation-freshness gate for docs/*.md path:line cites (#239, 2026-11-15)
- test(docs): extend citation-freshness scan set to tracked root docs, raise CITATION_FLOOR to 60 (#242, 2026-11-16)
- chore(deps): bump jsdom from 31.0.0 to 31.0.1 (#241, @dependabot[bot], 2026-11-16)
- chore(graph): rebuild graphify knowledge graph (7524087) (#238, 2026-11-15)
- chore(graph): rebuild graphify knowledge graph (cd0882f) (#240, 2026-11-15)
- chore(graph): rebuild graphify knowledge graph (4c9f215) (#243, 2026-11-16)
- release: v0.1.11 cut, catalog pin hermes-agent#156092 (#237, 2026-11-15)

## v0.1.11 — 2026-11-15

Clean-path patch cut, 12 merged PRs since v0.1.10: the publish list_files blob fix
(nested-repo dir entries crashed --repo export), the version-pin derivation that
removes the undeclared 10th version literal, and direct behavior pins for unitSpec
and build_tool_schema, plus the routine graph rebuilds. Owner lines follow the house
`(#n, date)` format so the public-string scrub stays clean. Prior Unreleased entries
folded verbatim:

- test(api): health_view version pin now derived from plugin.yaml — removes the undeclared
  10th version-literal surface so release trains never edit tests/test_api.py again;
  mutant-proven (manifest-only bump goes red) [est-ne1sl]

- fix(publish): list_files exported nested-repo dirs as files — a one-line blob
  filter keeps lane worktrees out of the publish tree (IsADirectoryError repro,
  nightly 2026-11-12) plus a red/green regression test for both shapes [est-g0dds]
- test(fmt): direct behavior pins for the unitSpec export (AD-11 format x unit matrix) — closes the
  0-direct-test-reference gap flagged by the 2026-11-12 nightly census sweep-c; the SECURITY.md
  pass-count literal moves 736 -> 750 [est-yue73]
- test(tool-description): behavior pins for `build_tool_schema` — an explicit falsy catalog must be
  replaced by the loaded one before the description is built, the door's `parameters` ride out
  verbatim (identity, `None` included), and an explicit non-empty catalog never touches disk;
  60 lines of red/green pins, 6-red mutant battery, closes the thin-test gap flagged by the
  2026-11-13 nightly census sweep-c [est-odamo]
- test(tool-description): pin build_tool_schema's fallback law — falsy catalogs serve disk,
  truthy-empty never fall back, explicit catalogs need no disk, door parameters ride the
  wrapped shape verbatim (4 mutant-proven pins; suite rows unchanged) [est-odamo]

- chore(graph): rebuild graphify knowledge graph (041fcb1) (#224, 2026-11-12)
- chore(graph): rebuild graphify knowledge graph (2663591) (#228, 2026-11-12)
- chore(graph): rebuild graphify knowledge graph (849560a) (#229, 2026-11-12)
- chore(graph): rebuild graphify knowledge graph (29a62cf) (#232, 2026-11-13)
- chore(graph): rebuild graphify knowledge graph (2feb69b) (#233, 2026-11-13)
- chore(graph): rebuild graphify knowledge graph (c04580f) (#235, 2026-11-14)
- chore(graph): rebuild graphify knowledge graph (5cae3c3) (#236, 2026-11-14)

## v0.1.10 — 2026-11-12

Clean-path patch cut, 18 merged PRs since v0.1.9: the zod 4.6.5 -> 4.6.7 security roll
(GHSA-mrhx-c7xc-m3w5), the compat-latest CI sentinel roll to HERMES_LATEST v0.23.1,
the @json-render 0.22.0 dependency bumps, direct behavior pins for the clean15,
rowValuesFrom and DynamicArray/NullableDynamicNumber admission surfaces, jsdom-29
CSSOM pin adaptations, the changelog pre-restructure folds, and the routine graph
rebuilds. Owner lines follow the house `(#n, date)` format so the public-string scrub
stays clean. Merged since v0.1.9:

- chore(graph): rebuild graphify knowledge graph (14cb637) (#202, 2026-11-08)
- test(admission): direct admission-invariant pins for DynamicArray + NullableDynamicNumber (est-phtc7) (#203, 2026-11-08)
- chore(graph): rebuild graphify knowledge graph (bb1ca87) (#204, 2026-11-08)
- chore(deps): bump @json-render/core from 0.21.3 to 0.22.0 (#205, 2026-11-09, @dependabot)
- chore(deps): bump @json-render/react from 0.21.3 to 0.22.0 (#207, 2026-11-09, @dependabot)
- chore(graph): rebuild graphify knowledge graph (6bcf11f) (#209, 2026-11-09)
- ci: roll HERMES_LATEST compat sentinel v0.23.0 -> v0.23.1 [est-lkjwf] (#210, 2026-11-10)
- docs(changelog): fold pre-restructure duplicate Unreleased block into v0.1.4 [est-k8wya] (#211, 2026-11-10)
- chore(graph): rebuild graphify knowledge graph (e9666f1) (#212, 2026-11-10)
- docs(changelog): reland est-k8wya fold at its true release section (v0.1.5) (#213, 2026-11-10)
- chore(graph): rebuild graphify knowledge graph (754a304) (#214, 2026-11-10)
- test: adapt CSS-resolution pins to the jsdom 29 CSSOM rewrite; pin jsdom 31 [est-trz4b] (#215, 2026-11-11)
- chore(graph): rebuild graphify knowledge graph (c254439) (#218, 2026-11-11)
- chore(deps): roll zod 4.6.5 -> 4.6.7 (GHSA-mrhx-c7xc-m3w5) + docs/SECURITY.md register entry (#219, 2026-11-11)
- chore(graph): rebuild graphify knowledge graph (dd20be5) (#220, 2026-11-11)
- chore(graph): rebuild graphify knowledge graph (47a758e) (#221, 2026-11-11)
- test(fmt): direct behavior pins for the clean15 float-hygiene export — closes the
  0-direct-test-reference gap flagged by the #39 printer census [est-vgmex]
- test(rowfmt): direct behavior pins for the rowValuesFrom KPI-row export — closes the
  0-direct-test-reference gap flagged by the 2026-11-11 nightly census [est-yehb8]

## v0.1.9 — 2026-11-08

Clean-path patch cut, 2 merged PRs since v0.1.8: the routine graph rebuild and the
compat-latest CI sentinel roll to HERMES_LATEST v0.23.0. Owner lines follow the house
`(#n, date)` format so the public-string scrub stays clean. Merged since v0.1.8:

- chore(graph): rebuild graphify knowledge graph (9ce3323) (#199, 2026-11-05)
- ci: roll HERMES_LATEST compat sentinel v0.22.6 -> v0.23.0 [est-ac2b6] (#200, 2026-11-07)

## v0.1.8 — 2026-11-05

Clean-path patch cut, 8 merged PRs since v0.1.7: the compat-latest CI instrument at
HERMES_LATEST v0.22.6, the scrub-gate out-dir ignore, direct invariant tests for
tool_description generation (#193, est-jwlt2) and the build_record §1 record-builder
invariants (#196, est-m49z7), plus the routine graph rebuilds. Owner lines follow the
house `(#n, date)` format so the public-string scrub stays clean. Merged since v0.1.7:

- chore(graph): rebuild graphify knowledge graph (3461ee4) (#190, 2026-11-02)
- Ignore suite-outdir variants (out-*/) so an in-tree ledger cannot redden the scrub gate (#189, 2026-11-02)
- chore(graph): rebuild graphify knowledge graph (90196e8) (#191, 2026-11-02)
- ci: compat-latest uv pip install + HERMES_LATEST v0.22.6 [est-kap83] (#192, 2026-11-02)
- test(desc): pin tool_description generation invariants (est-jwlt2) (#193, 2026-11-03)
- chore(graph): rebuild graphify knowledge graph (815e858) (#194, 2026-11-03)
- test(build_record): pin §1 record-builder invariants (est-m49z7) (#196, 2026-11-05)
- chore(graph): rebuild graphify knowledge graph (abf5242) (#197, 2026-11-05)

## v0.1.7 — 2026-11-02

Clean-path patch cut, 12 merged PRs since v0.1.6: the release-merge gate port (est-lafig), three direct boundary-test drops (unescape_token, vintageOf, dir_bytes), the SECURITY.md standards-parity close, and the @json-render 0.21.3 dependency bump. Owner lines follow the house `(#n, date)` format so the public-string scrub stays clean. Merged since v0.1.6:

- chore(graph): rebuild graphify knowledge graph (16c526a) (#174, 2026-10-26)
- feat(release): port release-merge gate from hermes-workflows #547 (est-lafig) (#175, 2026-10-26)
- chore(graph): rebuild graphify knowledge graph (44d0fae) (#176, 2026-10-26)
- test(admission): direct boundary tests for unescape_token (RFC 6901 strict decode) (#177, 2026-10-27)
- chore(graph): rebuild graphify knowledge graph (53fcdbb) (#178, 2026-10-27)
- test(desktop): direct boundary coverage for vintageOf — the legacy-vs-house saved-card gate (#179, 2026-10-29)
- chore(graph): rebuild graphify knowledge graph (49df382) (#180, 2026-10-29)
- test(store): direct boundary coverage for dir_bytes — the quota path's size oracle (#181, 2026-10-30)
- chore(graph): rebuild graphify knowledge graph (9ac0133) (#183, 2026-10-30)
- chore(standards): ship SECURITY.md — close the standards-parity MISSING finding (#184, 2026-11-01)
- chore(graph): rebuild graphify knowledge graph (58b4d52) (#185, 2026-11-01)
- chore(deps): bump @json-render/react from 0.21.1 to 0.21.3 (#186, @dependabot[bot], 2026-11-02)

## v0.1.6 — 2026-10-26

Clean-path patch cut, 26 merged PRs since v0.1.5: defaults-epic bundles (media & containers, design-language cohesion, Checklist S2-S4), store-lock hardening including the first external fix (@apoapostolov), and the CI observe instruments (P1). External-contributor lines carry the author handle; owner lines follow the house `(#n, date)` format so the public-string scrub stays clean. Merged since v0.1.5:

- chore(graph): rebuild graphify knowledge graph (60f4c10) (#140, 2026-10-15)
- feat(#37): media & containers bundle — wf s3 (#138, 2026-10-15)
- chore(graph): rebuild graphify knowledge graph (ad9580a) (#142, 2026-10-15)
- chore(pr-compliance): v0.3 C8 teeth mirror (#130, 2026-10-16)
- fix(desktop): key every array child citeMarker/CardBody produce (#141, 2026-10-16)
- fix(tests): pin harness chrome-headless-shell ahead of ambient discovery (est-jqwuy) (#144, 2026-10-16)
- feat(#39): design-language cohesion — the composed system locked as gates (#145, 2026-10-16)
- feat(#57 S2-S4): Checklist item state+note, PhaseTracker, hostile evidence (#143, 2026-10-16)
- chore(graph): rebuild graphify knowledge graph (65d8e74) (#149, 2026-10-17)
- test(readme): pin README prose type counts to the catalog; fix stale '26' → 27 (#150, 2026-10-17)
- docs(manifest): refresh stale component-type counts 18/26 -> 27 (#152, 2026-10-17)
- fix(ci): graph regen PR body carries the C2 pr-diagram exempt token (#151, 2026-10-17)
- chore(graph): rebuild graphify knowledge graph (56df59e) (#154, 2026-10-17)
- test(fixtures): surface-all-types subtitle 'all 26 types' -> 27 (#155, 2026-10-17)
- chore(graph): rebuild graphify knowledge graph (00846af) (#153, 2026-10-17)
- test(store): direct unit tests for engine/store.py view layer — list_views order/skip/no-mkdir, save_view rejects, hermes_home override (mutant-proven) (#156, 2026-10-18)
- chore(graph): rebuild graphify knowledge graph (d05683e) (#157, 2026-10-18)
- chore(deps): react 19.3.1 + @json-render 0.21.1 consolidated (supersedes #158 #160 #161 #162) (#163, 2026-10-19)
- chore(graph): rebuild graphify knowledge graph (828bb68) (#164, 2026-10-19)
- fix(store): exclusive store lock without fcntl (fixes #165) (#166, @apoapostolov, 2026-10-20)
- chore(graph): rebuild graphify knowledge graph (a1aaf60) (#167, 2026-10-20)
- fix(store): raise hard errors in the msvcrt lock loop instead of hanging (#168, 2026-10-20)
- chore(graph): rebuild graphify knowledge graph (02602ff) (#169, 2026-10-20)
- ci(P1): observe instruments — budget.json interim, estate-ci@v1 pin, attempt-stamped ledger, burn-token registry (#170, 2026-10-21)
- chore(graph): rebuild graphify knowledge graph (0905b2d) (#171, 2026-10-22)
- chore(ci): bump actions/upload-artifact from 4 to 7 (#172, @dependabot[bot], 2026-10-26)
## v0.1.5 — 2026-10-15

Clean-path cut at the nirvana-7 cert merges; supersedes stale-conflicting #95. Merged since v0.1.4:

- test: pin ::richui directive against the upstream transcript-directive grammar (#22, 2026-09-29)
- feat(fmt): shared number/money/unit/date formatter (defaults slice 1, #24) (#42, 2026-09-30)
- ci: rename the gates check (build-test -> gates) — team standard #41 (#44, 2026-09-30)
- feat(type): nine-step type ramp through one token table (defaults slice 2, #25) (#45, 2026-10-01)
- feat(tokens): one constants module, surfaces, tone, shared citation marker (defaults slice 3, #26) (#49, 2026-10-01)
- fix(ci): graph step-6 branch+PR+auto-merge under protect-main (#46) (#48, 2026-10-01)
- feat: absent means house — admission stops baking defaults; generated tool description (#27 slice 4, part of #23) (#51, 2026-10-01)
- chore(graph): rebuild graphify knowledge graph (f49d7c2) (#52, 2026-10-01)
- fix(suite): fail-closed merge gate + ledger invalidated at start (fixes #53) (#58, 2026-10-02)
- chore(graph): rebuild graphify knowledge graph (b9c531e) (#62, 2026-10-02)
- fix(tool): view-save OSError keeps the publication receipt (#55) (#59, 2026-10-02)
- chore(graph): rebuild graphify knowledge graph (c426f10) (#63, 2026-10-02)
- fix(tool): source-args rejection names only registered tools, gives embedded-only recovery (#56) (#61, 2026-10-02)
- chore(graph): rebuild graphify knowledge graph (566acce) (#65, 2026-10-02)
- test(#21): registration repro harness — hot-swap baseline pin + counterfactual (keep #21 open, P2) (#67, 2026-10-03)
- chore(graph): rebuild graphify knowledge graph (9a498f5) (#68, 2026-10-03)
- fix(store): serialize quota check + commit under a cross-process store lock (fixes #54) (#60, 2026-10-03)
- chore(graph): rebuild graphify knowledge graph (e77d0f7) (#69, 2026-10-03)
- test(teeth): cascade-aware jsdom resolver sees !important LONGHAND mutants (#47) (#70, 2026-10-04)
- chore(graph): rebuild graphify knowledge graph (ccfe1fb) (#72, 2026-10-04)
- test(#47): Chromium-computed host-border control (blocker 2) (#73, 2026-10-04)
- chore(graph): rebuild graphify knowledge graph (53315cb) (#74, 2026-10-04)
- feat(desc): state item shapes + numeric caps on signature lines (est-2ek.1.173) (#76, 2026-10-05)
- defaults(#34): DataTable — inferred columns, one rung per column, columns that sum (slice 11) (#75, 2026-10-05)
- chore(graph): rebuild graphify knowledge graph (3f60d67) (#79, 2026-10-05)
- feat(defaults): text family inherits one table (#32, slice 9) (#78, 2026-10-05)
- docs(contributing): R5 PUBLIC-release-only carve-out (#77, 2026-10-05)
- chore(graph): rebuild graphify knowledge graph (d014c53) (#82, 2026-10-05)
- feat(defaults): microviz: BarList, Sparkline, HeatMap (defaults epic #33) (#80, 2026-10-06)
- chore(graph): rebuild graphify knowledge graph (64c0931) (#85, 2026-10-06)
- test(gate): chromium locator finds playwright caches; gate decision is mutant-tested (#86, 2026-10-06)
- chore(graph): rebuild graphify knowledge graph (e425fdc) (#87, 2026-10-06)
- fix(gate): CI lane never live-runs the runner's ambient system chrome (est-nm1g) (#89, 2026-10-07)
- chore(graph): rebuild graphify knowledge graph (d670c0a) (#90, 2026-10-07)
- test(readme): pin the README type table to the live catalog surface (#91, 2026-10-07)
- chore(graph): rebuild graphify knowledge graph (19cba61) (#92, 2026-10-07)
- feat(card-chrome): one frame, title once, honest header, nested ladder (slice 7, #30) (#64, 2026-10-08)
- chore(graph): rebuild graphify knowledge graph (44a4ba9) (#96, 2026-10-08)
- feat(defaults): number tiles inherit metric defaults (#29) (#84, 2026-10-08)
- chore(graph): rebuild graphify knowledge graph (48091bd) (#97, 2026-10-08)
- fix: card profile attribution and saved-view discovery (est-2ek.1.530) (#93, 2026-10-09)
- chore(graph): rebuild graphify knowledge graph (25d0d66) (#99, 2026-10-09)
- feat(defaults): Chart default view inherits house tokens (#35) (#83, 2026-10-09)
- chore(graph): rebuild graphify knowledge graph (5f77d1f) (#100, 2026-10-09)
- feat(release): scripts/release_check.py — version parity + publish dry-run gate (#43) (#98, 2026-10-09)
- chore(graph): rebuild graphify knowledge graph (d7e8cc2) (#104, 2026-10-09)
- feat(defaults): the composer and RowContext — compose(), auto-row, h-Stack flex, Grid as a maximum (#28) (#102, 2026-10-09)
- chore(graph): rebuild graphify knowledge graph (a1103e3) (#105, 2026-10-09)
- feat(defaults): #29 residual — Progress token EXEMPT retired (slice 6 acceptance) (#103, 2026-10-09)
- feat(defaults): DataTable aggregations — Total/Average/Median/Min/Max/Count rows (#40, G6 generalized) (#101, 2026-10-09)
- chore(graph): rebuild graphify knowledge graph (351e492) (#106, 2026-10-09)
- chore(graph): rebuild graphify knowledge graph (c67e84a) (#107, 2026-10-09)
- feat(defaults): #31 card cap toggles only on overflow, footer outside (#108, 2026-10-09)
- chore(graph): rebuild graphify knowledge graph (67c4fe6) (#109, 2026-10-09)
- feat(defaults): evidence primitives per #36 (13b) (#110, 2026-10-10)
- chore(deps): pin source-map-js 1.2.2 (GHSA-68fv-2mgg-jv7q) + docs/SECURITY.md disposition (#112, 2026-10-10)
- chore(graph): rebuild graphify knowledge graph (0fa1b57) (#111, 2026-10-10)
- chore: drop stale lowercase .github/pull_request_template.md (#117, 2026-10-10)
- feat(stage-state): five-token stage vocabulary — one state+color source (est-6i54 S1) (#114, 2026-10-11)
- fix(door): actionable field errors and combined admission reply (#38) (#121, 2026-10-11)
- docs(maintaining): scope R5 version rule to public releases (#119, 2026-10-11)
- chore(gitignore): drop dead GRAPH_REPORT.md allow-list entry (#122, 2026-10-11)
- test(helpers): discover chrome-headless-shell in the Hermes chrome cache (#116, 2026-10-11)
- chore(docs): drop stale GRAPH_REPORT.md commit claims after #122 (#128, 2026-10-11)
- ci: validate against latest stable hermes (v0.21.7), not just the floor (#133, 2026-10-12)
- chore(graph): rebuild graphify knowledge graph (0966bd9) (#134, 2026-10-12)
- ci(graph): pin graphifyy==0.9.89 and rebuild graph at the pin (#136, 2026-10-14)
- ci: state HERMES_LATEST is human/owner-maintained; deslop pin comments (N4/N5/N6) (#137, 2026-10-15)
- chore(graph.yml): drop the [ -f ]-guarded GRAPH_REPORT.md git add (post-#122 dead-end) (#131, 2026-10-15)
- **DataTable aggregations (#40, G6 generalized):** `aggregations?: AggSpec[]`
  (`{agg: sum|mean|median|min|max|count, label?, columns?}`) — every value computed
  by the RENDERER (contract L6); rows pin at the bottom, excluded from sort, filter
  and the bar scale; caption-ink label with a top hairline. `aggregations: true`
  (or sugar `totals: true`) renders ONE smart row: sum for additive number/currency/bar,
  mean for percent/fraction (never guessed from values), row-count for text/sources,
  date silent. nulls are skipped by every agg; an all-null column shows the
  unavailable glyph, never 0; unknown `columns` reject names the valid columns.
  `countDistinct` is a documented v1 non-goal. Old tables render byte-identically.
  (Folded 2026-11-10, est-k8wya: this spec record sat in a stale pre-restructure
  `## Unreleased` section stranded mid-file. It belongs to #40, which shipped in
  this release via #101 (2026-10-09); its one-line record is the matching feat
  line in this section's merged list.
  Text preserved verbatim, fold-only — no contributor entry was changed.)

## v0.1.4 — 2026-09-29

- **Waterfall balance walk (#15, #16):** sign-coded bars for single-series
  waterfalls, signed value labels, connector lines, and a first-point
  `total: true`+`value` opening anchor; multi-series waterfalls keep per-series colours.
- **Waterfall first-point totals (semantic change, #15/#16):** a FIRST point with
  `total: true` and a numeric `value` is now the opening anchor — it pins 0→value and
  starts the running balance (main drew a zero-height bar for that shape, which is
  never what an author meant; 0 saved cards used it). Later `total: true` rows still
  pin the base to zero and show the renderer-computed running total, and their
  `value` is ignored. Catalog description updated (text-only, no shape change).
  Cross-bot review #16 fixes: key banner positioned from the uPlot plot box (with a
  top-right headroom fallback sized from the same per-item width sum the painter draws),
  per-series bar-slot value labels with one overlap walk across all series, and the
  anchor bound on each series' first non-gap index. Sign (increase/decrease/total)
  colours apply to single-series waterfalls only; multi-series waterfalls keep the
  per-series colours and the uPlot series legend, exactly as before #15.
- Waterfall colour key is skipped entirely on charts too narrow to hold it (value
  labels and bar colours still carry the meaning).

## v0.1.3 — 2026-09-28

- **Install fix (P1):** `requires_hermes` now uses the semver release (`>=0.21.5`,
  the v2026.9.24 release). The date-tag form `>=v2026.9.24` was compared by core as
  version 2026.9.24 and blocked every install on 0.21.5 (#13).

## v0.1.2 — 2026-09-28

- Tool description parity with the v0.1.1 catalog: the 8 new types, Chart kinds
  area/waterfall/range with point shapes, and new enum values are now in the
  `rich_present` description (#9, #10).
- HeatMap cells reference declared row/col LABELS (strings), not indices; documented.
- Chart `series` is always a literal array; bind per-series `data` instead (tool
  description + skill).
- New test `tests/test_tool_description.py`: catalog-to-description parity plus
  admission-level checks of the documented examples.

## v0.1.1 — 2026-09-28 (counsel-ratified expansion)

26 component types (was 18), all additive; catalog id stays `hermes-rich-ui/1`.

- **New types:** CodeBlock (literal `pre`, caption + language label, 4 KiB cap),
  Checklist (tri-state read-only, renderer-computed tally, null = UNKNOWN ≠ false),
  ChipSet (one flex-wrap row of N badges), AsOf (evidence strip: published/observed
  ISO dates, honest absent), ImageGallery (≤8 tiles, alt fallback), Sparkline (inline
  trend strip, first-vs-last-non-null chip, null gaps), BarList (ranked rows, width
  shares computed, nulls sink last as `unavailable`), HeatMap (DOM matrix, observed
  min→max accent alpha ramp, hatched nulls, 12×12 cap).
- **Chart:** kinds `+= area | waterfall | range` (waterfall deltas computed in the
  renderer; range admits zero-width intervals and both-null unavailable rows, rejects
  exactly-one-null); props `stack` (custom stack path — uPlot dist has no stackGroup),
  `stepped` (via uPlot paths.stepped), `sortDesc` (bar/histogram only), `height`
  (120–480 clamp). Admission gains cross-series x-type discipline (E16).
- **E-pack on existing types:** Card footer, Stack align, Divider orientation,
  Tabs defaultTab, Metric previous/invertTone, Progress target/unit, KeyValueList
  item format/unit/precision, DataTable bar column + defaultSort, Text variant mono,
  Heading level 4, Badge/Callout tone += error|outline, Timeline status += failed.
- Evidence grammar extended: Checklist and BarList per-item `sourceIds`, Sparkline
  bound values resolve through the dataModel.
- Skill + 10 recipes cover the full surface; fixtures admit end-to-end through the
  real engine (`tests/test_expansion_integration.mjs`).

## Publish prep — 2026-09-27

- Publish gate: `scripts/make_public.py` (private-string guard + clean-tree exporter,
  allow-list with mandatory reasons) and `tests/test_public_strings.py` (same guard over
  the repo, 0 un-allow-listed hits; picked up by the suite glob).
- Estate particulars neutralized in-tree: screenshot drivers (`round.sh` portable ssh/scp
  via `RU_SHOT_HOST`, legacy private shot-cache dir renamed to `ru-shots`), gallery seed
  (`demo-cluster`, `demo-model`),
  absolute hermes-agent paths in test/review comments → repo-relative, DECISIONS D9/D10
  prose genericized (revision line added; decisions unchanged).

## C1 polish — 2026-09-25

Measured on the Mac dev instance (10-card gallery, `scripts/screenshots/round.sh`; r1 → r4):

- Card root ships a scoped prose reset (`[data-ru-card] …`): the app's markdown `.prose` gave
  table 24px margins, li 6px + decimal markers, dt/dd margins, 20.57px line-height. handoff card
  940 → 793 px, structure 1286 → 1053 px, table 882 → 747 px at 2×.
- Horizontal Stack: 20px column-gap floor + 16px Metric right-pad — uppercase labels never touch.
  Text/Callout inside a horizontal Stack share the row (`flex:1 1 200px`); chips keep their size.
- SourceList flush-left, no marker indent. KeyValueList baseline-aligned.
- Chart: legend left-aligned, x-series legend row hidden (static card); long bar category labels
  rotate -35° instead of overlapping (8 dealer labels in 530px measured illegible).
- Image: a load error swaps the `<img>` for the dashed alt box — no broken-image glyph.
- Metric currency without explicit precision: whole dollars at |n| ≥ 1000, cents below.
- Tool schema: components doc states the FLAT shape (no `props` wrapper), every enum, that Metric
  value must be numeric, and a minimal valid example; `title` doc states it is required at top
  level. (Three rejected calls on the first live use — all three now answered by the schema.)
- `scripts/suite.py` writes a fresh ledger per run (append-only kept a stale FAIL alive).
- `scripts/screenshots/`: gallery seeder (every card through the real `rich_present` door), CDP
  card shooter with settle + overlap guards, `round.sh` push/shoot/pull loop.

## v0.1.0

First public-shaped release (C0–C3 scope; public repo/catalog PR held per D8).

- A2UI v1.0 `createSurface` records on our own read-only catalog
  `hermes-rich-ui/1` (18 component types; contracts frozen in docs/CONTRACTS.md).
- Gateway half: `rich_present` tool (source-free door), stdlib-only admission
  engine (rejects, never truncates), atomic card store under
  `$HERMES_HOME/rich-ui/cards/`, read-only REST (`/cards/{id}`, `/health`).
- Desktop half: single bundled ESM plugin registering ONE
  `TRANSCRIPT_DIRECTIVE_AREA` contribution (`richui`); deterministic lowering
  from A2UI to the zod-stubbed `@json-render/react` 0.21.0 Renderer; uPlot 1.6.32
  charts (bar/line/histogram/scatter); inline styles on `--ui-*` theme vars only.
- Agent skill: `skill/SKILL.md` (one-call flow, restraint, evidence rules, error
  repair etiquette) + `skill/references/recipes.md` (five recipes: compare,
  distribution, change-over-time, explain-a-plan, monitor).
- Docs: README, AGENTS (laws), INSTALL with negative-control section, CI that
  rebuilds and asserts the committed bundle equals a fresh `scripts/build.mjs`
  output.
- Held for C2: `rich_present_source`, capture/manual/poll refresh, views polling.

### C0 review (2026-09-25)

C0 review: 0 P0 / 15 P1 / 17 P2 → all P1 fixed, P2 fixed or deferred (list). Triage
and lane ownership in `docs/REVIEW-C0.md`; three independent adversarial reviews
(security, desktop, semantics), every finding reproduced by an executed probe.

- Fixed, engine (E1–E12): fail-closed admission on hostile structure (non-string
  child refs, NaN guard, recursion cap, ints > 2^53); `rich_present` no longer leaks
  a `trace`; id pattern `^[A-Za-z0-9_.:-]{1,128}$` for component/column/source/
  derivation ids with forbidden keys barred as ids; URL strings reject Unicode
  Cc/Cf/Zs/Zl/Zp; closed `/meta/sources` and `derivations` shapes; `re.fullmatch`
  for card/view ids; strict RFC 6901 pointer tokens; 64 KiB components budget on
  the normalized list; `view`/`components` exclusivity + `save_view_as` overwrite
  warning; DataTable `sources` column resolved under its declared key; line `x`
  must be number or ISO-8601 (unmixed); histogram bins ordered, non-overlapping.
- Fixed, desktop (D1–D10): null-prototype element maps and own-property row reads
  (no prototype pollution); `accessibility.label` honoured by Chart and DataTable;
  uPlot CSS scoped under `[data-richui="chart-canvas"]`, injected once; SourceList
  non-link fallback when the host cannot open externals; no unconditional
  `/health` probe at register; Badge/Tip/Skeleton props verified against the SDK;
  build scan bans `document.`/`window.` (single uPlot env-guard allowlisted);
  Chart/DataTable render component-level `sourceIds`; SourceList `sourceIds: []`
  is an explicit empty state; stable keys.
- Fixed, docs (W1–W5): this entry; CONTRACTS revision line 2026-09-25c (a)–(h) and
  the §6 uPlot CSS revision; every recipe in `skill/references/recipes.md` admits
  (Compare declares a `sources` column, Distribution cites a source, not a
  derivation) and `tests/test_skill_docs.py` now runs `admit()` on each; README
  drops the placeholder screenshot reference.
- Deferred (C1+): resolved-value type/size strictness (string-typed numbers under
  number columns, chars-vs-bytes on strings) pending a coercion contract decision;
  Image `<img>` to arbitrary https hosts (IP/UA disclosure) pending an owner ruling
  on allowlist-or-proxy at C3; the stale merge report is superseded by
  `docs/REVIEW-C0.md`.
- Pinned (E13): data depth counts the `/data` object as depth 1 — 11 nested lists
  under `/data/x` admit, 12 reject; documented, not changed.
- Integration verify (2026-09-25, after merging c0/fix-engine, c0/fix-desktop,
  c0/fix-docs in that order): `review/sec/attack.py` + `attack2.py` re-run against the
  merged engine — 43 of 123 cases changed verdict (N6 via a manual re-run: attack2.py now dies at its N5 `store.read_card` line because N5 is rejected, so N6/N7 were replayed by hand — N6 rejects with the finite-number error and no `trace`, N7 unchanged), every `!!`/P1 case now REJECTED;
  5 P2-listed cases remain ACCEPTED by design (B10 empty pointer key, F11/G5
  deferred resolved-type strictness, I4 admitted-with-empty-state per D9, N2 now
  warns on overwrite per E10). All 5 recipes + both examples ADMIT. Suite
  `scripts/suite.py`: 16/16 green — 8 python files (435 checks: admission 80,
  hostile_admission 212, skill_docs 105, fixtures_admit 17, tool 9, store 7, api 4,
  placeholder 1) + 8 node files (70 tests). Bundle `desktop/plugin.js` 233241 bytes,
  sha256 2a1e54a96300268cf8e7ac73a6dc82579708e52bfd282db46e554b6eba05bda1 (unchanged
  by rebuild). `hermes plugins validate .` → Validation passed (1 caution:
  system_passwd_access in test_hostile_admission.py:143 — the `../../etc/passwd`
  id-pattern probe). Fixture `tests/fixtures/table-basic.json` sources column key
  settled on `src` (rows agree).
