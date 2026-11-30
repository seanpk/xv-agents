---
slice: 2026-11-29-brief-marks
shape_change: no
pitch_contradiction: no
change_misses_scenario: no
picture_change: no
shape_breadth: none
moved_tests_count: 2
expected_moves: 0
door: two-way
blast_radius: small
---

# Packet: Brief tests stay on the wall: the test writer brief agrees with the rule (#246)

No stop for two people. The merge is Sean Kennedy's. There are three wall recommendations to weigh (check 5): each new test restates a test already on the wall, or guards only that a key which never shipped stays absent.
This is a re-pass after pairing 1 (`0661896`), which dropped `tests.wall_files` (outcome 8). My earlier picture edit and my two wall-file findings are withdrawn, because the code they were about is gone.

## The scenario

Step 6 of the test writer brief says that a test of a brief, a may-not line, or a rule in `docs/core.md` is never `slice_only`, and stays on the wall.
It also says that "a reworded doc item" is a note for people only, such as a README line or the header of `.xv/estimation.md`, and is not a brief.
Amendment 8 drops outcomes 3 and 4: there is no `tests.wall_files` and no send-back, so a mark on a brief stops as `slice_only_marks`, as it does today.
Marks on the configured `tests.slice_only_files` still go on with no stop, and marks on any other file still stop (outcomes 5 and 6). The lists are read from the config.
The slice adds a CHANGELOG line (outcome 7).
It may ignore tests of briefs that earlier slices removed, and a mark with no `checks` field.

## The recording

None; this is a feature. Replay: `cd tests && python3 -m unittest test_run.SliceOnlyFilesListTest test_briefs_picture.TestWriterCatchesTest`.
Before (red `b4e3fa8`): failures=6 (record `checks.test-writer.red_output`).
After (HEAD `0661896`, run by me): `Ran 21 tests ... OK`. The pairing's whole-suite run: 1642 tests, OK (record `checks.pairing.suite_output`).

## The boundary diagram

From `.xv/slices/2026-11-29-brief-marks.boundary.md`, as given: modules touched none, added none, removed none; edges added none, removed none; outbound none; tables none; surfaces none; shape hints none.

## What the suite asserts after

- `tests/test_briefs_picture.py:136`: step 6 has a paragraph that contains "never", `slice_only`, "stays on the wall", `docs/core.md` and "may-not".
- `tests/test_briefs_picture.py:141`: a paragraph contains "reworded doc item", "people" and `.xv/estimation.md`.
- `tests/test_run.py:1969`: `defaults/config.yml` does not contain `wall_files`.
- `tests/test_run.py:1973`: with `slice_only_files: ["docs/release-notes.md"]`, a mark on that file goes on to the maker.
- `tests/test_run.py:1979`: with `["CHANGELOG.md"]`, a mark on `README.md` stops as `slice_only_marks` for the originator.
- `tests/test_run.py:1983`: with `["docs/release-notes.md"]`, a mark on `CHANGELOG.md` stops.
- No code changed: `git diff b12abbd..HEAD --stat` touches only `CHANGELOG.md`, `skills/test-writer/SKILL.md`, the two test files and the slice files. `scripts/orders.py`, `scripts/xvlib.py` and `defaults/config.yml` are back at the base.

## 1. Shape

shape_change: no. shape_breadth: none. This is narrower than the forecast's "narrow", which expected "one slice_only check in the marks code".

- The boundary diagram lists no touched module and no shape hints (`.xv/slices/2026-11-29-brief-marks.boundary.md`, "touched: none", "Shape hints: none").
- The pairing removed the only code and config changes. It removed `-from fnmatch import fnmatchcase`, `-DEFAULT_WALL_FILES` and `-def wall_marks` (`scripts/orders.py:18-50`), `-"wall_files": [...]` (`scripts/xvlib.py:387`) and `-  wall_files: [...]` (`defaults/config.yml:48`). No config key and no order is added.

## 2. Pitch

pitch_contradiction: no. I read `.xv/pitch.md:19-25`.
A brief rule that keeps brief tests on the wall serves "to vibe with discipline" (`.xv/pitch.md:7`).
It touches no one named under "Who it is not for" (`.xv/pitch.md:25`).

## 3. Moved tests

Against the slice's base, no test that was on the wall changed: the test-file diff from `b12abbd` is additions only.
`xv wall diff` reports `tests/test_run.py` 703 → 688 assertions, but its baseline (`.xv/slices/2026-11-29-brief-marks.wall.json`) was written at the red `b4e3fa8`, so the drop is the slice's own red tests.

| File | Before | After | Why (the record) | Forced by the scenario? |
| --- | --- | --- | --- | --- |
| `tests/test_briefs_picture.py:136` | step 6 paragraph must contain `wall_files` | must contain "stays on the wall" | "Sean dropped outcomes 3 and 4 (tests.wall_files); outcome 8 says the brief states the rule without a config list." (Sean Kennedy, pairing 1) | Yes. Outcome 8: "the brief test for outcome 1 finds the rule in step 6 without a config list". It asserts the same number of terms, so it does not assert less. |
| `tests/test_run.py:1930-1985` | `WallFilesTest`: 8 tests, including send-back, naming, the default list and the repeat stop | `SliceOnlyFilesListTest`: 4 tests; the 5 wall-file tests are removed, and `test_the_default_config_has_no_wall_files` is added | "Sean dropped outcomes 3 and 4 (outcome 8); the tests for 5 and 6 stay and read the list from the config." (Sean Kennedy, pairing 1) | Yes. Outcome 8 drops outcomes 3 and 4, which those five tests covered (record `covered_kept`). The tests for outcomes 5 and 6 keep their assertions; only the `wall_files` argument goes. |

The pairing wrote these tests, so they are not blind. I checked each one against the scenario and not against the code. None restates the code under test or checks itself, and the red command passes at HEAD.
Slice-only tests removed: none. Kept: none (record `slice_only: []`).
May-not files the test writer allowed: none (`may_not_files_needed: []`).
Not-covered outcome 7 (`CHANGELOG.md`, which `tests.slice_only_files` lists): the line is there and in the right place, as the first item under `## Unreleased` (`CHANGELOG.md:7-10`). It names #246 and Sean Kennedy, and it says "It moves no position on xtremevibing.com", as `.xv/rules.md:17` asks.
Build tests removed: none (`build: none`).

## 4. The picture

picture_change: no.
`.xv/picture.md:146-149` describes `slice_only_marks` and `tests.slice_only_files`, and both are still true because the watch code is back at the base.
No line of `.xv/picture.md` states which tests the test writer marks slice-only. I searched for "reworded" and "never `slice_only`" and found none.
The rule the brief now states is `.xv/rules.md:35`: "a test of a brief sentence that matches a code rule stays on the wall". The brief no longer contradicts it.
No other brief, doc, README or picture line keeps the old wording "reworded doc item" (search of `skills/`, `docs/`, `README.md` and `.xv/picture.md`).

## 5. The wall

- `tests/test_run.py:1969` `SliceOnlyFilesListTest.test_the_default_config_has_no_wall_files`: **mark slice-only**.
  It guards a one-time change: the absence of a key that the slice added and then dropped before merge.
  It passes at the base too, since there is no `wall_files` in `defaults/config.yml` at `b12abbd`. After the merge it would only stop a later slice that adds the key on purpose.
- `tests/test_run.py:1979` `SliceOnlyFilesListTest.test_a_mark_on_a_file_not_on_the_list_stops_with_slice_only_marks`: **mark slice-only**.
  It restates `SliceOnlyFilesTest.test_a_mark_on_a_file_that_is_not_listed_still_stops` (`tests/test_run.py:1888`).
  Both put a mark on `README.md` while `CHANGELOG.md` is the only listed file, which is the default, and both expect `slice_only_marks`.
- `tests/test_run.py:1973` `SliceOnlyFilesListTest.test_a_mark_on_a_file_the_config_lists_as_slice_only_goes_on_with_no_stop`: **mark slice-only**.
  It restates `SliceOnlyFilesTest.test_a_file_the_config_lists_is_accepted` (`tests/test_run.py:1914`).
  Both list a non-default file and expect no stop; the new test adds only `next == "maker"`.
  The person may keep it for that one extra assertion.

I looked at `tests/test_run.py:1983`, the CHANGELOG-dropped case, and the two brief tests (`tests/test_briefs_picture.py:136`, `:141`). No test on the wall covers those cases, so they should join the wall.
No test that was on the wall before the slice is made dead by the scenario.

## Door

**Door:** two-way. A revert restores one sentence of step 6, the CHANGELOG line and the tests; no data or contract moves. **Blast radius:** small.

## Raw data

- Slice record: `.xv/slices/2026-11-29-brief-marks.md`
- Diff: `git diff b12abbd467819f8f7e268b5ea242ce5a57055fd9..0661896095efa780fd263dd4351fcc4909f0f69e`. Since the earlier packet: `git diff 50c114f..0661896`.
- Wall: `xv wall diff 2026-11-29-brief-marks` (baseline `c0be77e`, counts from the red `b4e3fa8`)
- Boundary: `.xv/slices/2026-11-29-brief-marks.boundary.md` (`xv boundary --base b12abbd467819f8f7e268b5ea242ce5a57055fd9`)

Note: the picture should hold one sentence per line; more than one sentence on .xv/picture.md:274.

## Pairings

- Pairing 1: Sean Kennedy with Claude (claude-session session cb299610-0e8d-419c-a825-f2048a338265), because: Sean dropped outcomes 3 and 4 (tests.wall_files) after the maker had started; removing the list, its check and its tests is smaller than another pass through the test writer and the maker. Under Sean's grant for this slice.. Commits: 0661896095. Resumed at inspector. Spend: 17986 tokens (in 14, out 6369, cache write 11603; cache read 2643708 not counted), 7 turns, usd not reported. Not blind (written or changed in the pairing): tests/test_briefs_picture.py, tests/test_run.py.

## From the cleaner

- Shape proposal, for people: DEFAULT_WALL_FILES in scripts/orders.py repeats DEFAULT_CONFIG['tests']['wall_files'] in scripts/xvlib.py; one shared constant would remove the duplicate, but it touches another module and changes where the fallback lives, so I left it.

## Directed edits after the inspector

- tests/test_run.py (test-remove): directed by Sean Kennedy
- tests/test_run.py (test-remove): directed by Sean Kennedy
- tests/test_run.py (test-remove): directed by Sean Kennedy
