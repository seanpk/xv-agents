---
slice: 2026-11-29-brief-marks
shape_change: no
pitch_contradiction: no
change_misses_scenario: no
picture_change: yes
shape_breadth: narrow
moved_tests_count: 0
expected_moves: 0
door: two-way
blast_radius: small
---

# Packet: Brief tests stay on the wall: the test writer brief agrees with the rule (#246)

No stop for two people. The merge is Sean Kennedy's, with one picture edit to accept and two gaps to weigh (a mixed set of marks, and the duplicated default), both under check 4.

## The scenario

Step 6 of the test writer brief says a test of a brief, a may-not line, or a rule in `docs/core.md` is never `slice_only`, and that "a reworded doc item" is a note for people only, not a brief.
A new config list, `tests.wall_files` (default `skills/*/SKILL.md`, `docs/core.md`), names files whose tests stay on the wall.
A `slice_only` mark that checks a file on that list goes back to the test writer once with no stop, naming the test and file; the same mark on the next pass stops as `slice_only_marks`.
Marks on `tests.slice_only_files` still go on with no stop; marks on neither list still stop.
Outcomes 3, 5 and 6 read the lists from the config, not the defaults.
A CHANGELOG line.
May ignore: tests of briefs removed by earlier slices; a mark with no `checks` field.

## The recording

None; a feature. Replay: `cd tests && python3 -m unittest test_run.WallFilesTest test_briefs_picture.TestWriterCatchesTest`.
Before (red commit `b4e3fa8`): failures=6, e.g. "step 6 does not say a reworded doc item is a note for people only" (record `checks.test-writer.red_output`).
After (HEAD `50c114f`, run by me): `Ran 25 tests ... OK`. Whole suite green after the maker and the cleaner (record `checks.cleaner.suite_output`: 1646 tests, OK).

## The boundary diagram

From `.xv/slices/2026-11-29-brief-marks.boundary.md`, as given:
modules touched `scripts/orders`, `scripts/xvlib`; modules added or removed: none; edges added or removed: none; outbound calls added: none; tables: none; surfaces added or removed: none; shape hints: none.

## What the suite asserts after

- `test_briefs_picture.TestWriterCatchesTest` (two new tests): step 6 of `skills/test-writer/SKILL.md` has a paragraph with "never", `slice_only`, `wall_files`, `docs/core.md` and "may-not"; and one with "reworded doc item", "people" and `.xv/estimation.md`.
- `test_run.WallFilesTest` (eight new tests), each setting both lists in the config:
  the default config lists `skills/*/SKILL.md` and `docs/core.md` as `wall_files`;
  a mark on a configured wall file (`docs/rules-for-agents.md`) sends the slice back to the test writer with no open stop and no maker run;
  the log and the next test-writer prompt name the test and the file;
  a default wall file (`docs/core.md`) is not sent back when the config lists another path, and stops as `slice_only_marks`;
  the same mark on the next pass stops as `slice_only_marks` for the originator;
  a mark on a configured slice-only file (`docs/release-notes.md`) goes on to the maker;
  a mark on a file on neither list (`README.md`) stops;
  a mark on `CHANGELOG.md` stops when the config drops it from `slice_only_files`.
- No old assertion moved: the test files' diff is additions only (`git diff --stat`: 2 deletions, in `scripts/orders.py` and `skills/test-writer/SKILL.md`).

## 1. Shape

shape_change: no. shape_breadth: narrow, as the forecast expected ("the test writer brief's step 6 wording, one slice_only check in the marks code, the new tests and one CHANGELOG line").

- The boundary diagram has no shape hints, no edges added or removed, and no module added (`.xv/slices/2026-11-29-brief-marks.boundary.md`, "Shape hints: none", "Edges: added: none").
- The one new import is the standard library: `scripts/orders.py:18` `+from fnmatch import fnmatchcase`. It is not an edge between modules; `.xv/picture.md:40` "`orders` reaches `names`, `spend` and `xvlib`" stays true.
- A new config key is not a new module or surface: `defaults/config.yml:48` `+  wall_files: ["skills/*/SKILL.md", "docs/core.md"]` and `scripts/xvlib.py:387`, beside the existing `slice_only_files`. The `xv` CLI gains no command or flag.
- The forecast did not name the two config defaults (`defaults/config.yml`, `scripts/xvlib.py`); they are the list outcome 3 asks for, so the breadth is still narrow.

## 2. Pitch

pitch_contradiction: no. I read `.xv/pitch.md:19-25`.
The change keeps brief tests on the wall, which serves "xv-agents makes it easy ... to vibe with discipline" (`.xv/pitch.md:7`).
It serves no one the pitch excludes and does not touch "not for people or projects that will not trust agents to write production code" (`.xv/pitch.md:25`).

## 3. Moved tests

| File | Before | After | Why (the maker's record) | Forced by the scenario? |
| --- | --- | --- | --- | --- |
| none | | | | |

`xv wall diff 2026-11-29-brief-marks`: changed `[]`, deleted `[]`, fewer_assertions `[]`. The record's `moved_tests` and `old_tests_to_move` are `[]`, and the maker's and cleaner's wall checks are `"ok": true` with no unrecorded moves.

Slice-only tests removed: none. Kept: none (the record's `slice_only` is `[]`).
May-not files the test writer allowed (`may_not_files_needed`): none.
Not-covered outcome 7 went on because it checks `CHANGELOG.md` (record log, 03:36:13). The line is there, in the right place: first item under `## Unreleased`, `CHANGELOG.md:7` `+- A test of a brief, a may-not line, or a rule in docs/core.md stays on the wall (#246, decided by Sean Kennedy)...`.

Build tests removed: none (`build: none`).

## 4. The picture

picture_change: yes.

- `.xv/picture.md:149` says only `tests.slice_only_files` decides a mark without asking; the slice adds a second list. Proposed lines after it, each indented as the lines around it:

  A mark whose `checks` matches a pattern in `tests.wall_files` (default `skills/*/SKILL.md` and `docs/core.md`, matched with `fnmatchcase`) goes back to the test writer as `slice_only_wall`, with no stop, naming the test and the file.
  The same mark on the next pass is listed in `slice_only_marks` for the person who set the work going.
  A test of a brief, a may-not line, or a rule in `docs/core.md` is never `slice_only`.

Findings for the person (not scenario misses; no scenario line covers them):

- **A wall mark beside another mark is never sent back and is not named in the stop** (`scripts/orders.py:246-249`).
  `scripts/orders.py:246-249` drops fresh wall marks from `marks` before `slice_only_marks` fires; the send-back sits under `if not any(f["blocking"] for f in out):` (`scripts/orders.py:448`, `:459`).
  With one mark on `docs/core.md` and one on `README.md` in the same report, the blocking `slice_only_marks` stop lists only the `README.md` mark, and the send-back does not fire.
  `.xv/picture.md:147` "An answer to `slice_only_marks` ... marks every listed mark `accepted`" means the wall mark stays unaccepted and unasked; what happens to it after the answer depends on `--next`.
  The scenario tests each mark alone (`tests/test_run.py:1953-1960`, one mark per `run_mark`), so the suite does not see this.
- **The default list lives in three places, and the orders' copy is dead** (`scripts/orders.py:25`).
  `scripts/orders.py:25` `+DEFAULT_WALL_FILES = ["skills/*/SKILL.md", "docs/core.md"]` repeats `scripts/xvlib.py:387`, and `load_config` deep-merges `DEFAULT_CONFIG` (`scripts/xvlib.py:433`), so `wall_marks`'s `listed is None` fallback (`scripts/orders.py:43`) runs only when a caller passes a config that skips `load_config`.
  The cleaner named this as a shape proposal and left it (record `checks.reports`, cleaner `shape_proposals`). `.xv/standards.md: baseline: Duplicated code`.
- **A path on both lists goes on as slice-only.** `scripts/run.py:937-943` (`accept_listed_marks`, unchanged) accepts a mark on `tests.slice_only_files` first, and `wall_marks` skips accepted marks (`scripts/orders.py:44`). A config that lists a file on both gets no warning. This only matters if someone misconfigures.

## 5. The wall

No recommendations.
I looked at the ten new tests (`tests/test_briefs_picture.py:136-144`, `tests/test_run.py:1930-2018`) and at the record's `slice_only: []`.
None is marked slice-only. Under the new step 6 they should not be: the two brief tests check `skills/test-writer/SKILL.md`, a wall file.
The eight `WallFilesTest` tests guard ongoing watch behaviour and the config default, not a one-time change.
No test that was on the wall before is made dead by the scenario.

## Door

**Door:** two-way; a revert removes the config key, the order and the brief wording, and no data is migrated. **Blast radius:** small.

## Raw data

- Slice record: `.xv/slices/2026-11-29-brief-marks.md`
- Diff: `git diff b12abbd467819f8f7e268b5ea242ce5a57055fd9..50c114fb827bd1f17f6acb4b9f9be0524dacf845`
- Wall: `xv wall diff 2026-11-29-brief-marks`
- Boundary: `.xv/slices/2026-11-29-brief-marks.boundary.md` (`xv boundary --base b12abbd467819f8f7e268b5ea242ce5a57055fd9`)

Note: the picture should hold one sentence per line; more than one sentence on .xv/picture.md:274.

## From the cleaner

- Shape proposal, for people: DEFAULT_WALL_FILES in scripts/orders.py repeats DEFAULT_CONFIG['tests']['wall_files'] in scripts/xvlib.py; one shared constant would remove the duplicate, but it touches another module and changes where the fallback lives, so I left it.
