---
slice: 2026-11-29-steps-tools
shape_change: no
pitch_contradiction: no
change_misses_scenario: no
picture_change: yes
shape_breadth: narrow
moved_tests_count: 14
expected_moves: 17
door: two-way
blast_radius: small
---

# Packet: Steps, setup and tools leave the record right (re-pass)

This pass reviews only what changed since `3ecbecf`. Nothing stops this for two people. The merge is the originator's (Sean Kennedy).

Before the merge, the originator should look at three things:

- **E.** Three moved tests still have names that say the opposite of what they assert. My first pass listed only five, so this miss is mine (check 3).
- **F.** The line in `.xv/estimation.md` was committed in Sean's name, but Claude wrote it (check 3).
- The picture edits from the first pass, plus one more for point 18 (check 4).

Finding A from the first pass is settled: `skills/watch/SKILL.md:134` now reads `- Approve. Merge or push to the main line on its own judgment; it runs a merge or push a person decided, on that person's word.`, which agrees with rule 6, "none approves" (`docs/core.md:13`).

## The scenario

Points 1 to 17 are unchanged from the first pass.

The amendment adds point 18. The forecaster brief tells the forecaster to add a slice's "after amendment" rows to that slice's earlier rows with the same harness and model, and both estimation headers say the same.

May ignore: unchanged.

## The recording

None; this is a feature. To replay: `cd tests && python3 -m unittest test_steps_tools`.

- Red (record `red`): `'(?i)after amendment' not found in '2. Pick the rows most like this slice: …'`.
- After: I ran it at `HEAD` (`91cce1f`) and got `Ran 28 tests in 14.344s OK`.
- The record logs the whole suite as green after the maker, with 1636 tests, and the cleaner says it is still green. I did not run the whole suite.

## The boundary diagram

The diagram is unchanged by this pass, as given in `.xv/slices/2026-11-29-steps-tools.boundary.md`. The pass touches only briefs, an estimation header, a template string in `scripts/record.py:1291`, and tests. It adds no module, edge, table or surface.

## What the suite asserts after

Two tests were added to `tests/test_steps_tools.py`, and both are on the wall, because Sean unmarked them at `slice_only_marks`:

- `BriefsTest.test_the_watch_brief_keeps_approval_unconditional_in_its_own_line` (`tests/test_steps_tools.py:252-257`) requires the exact may-not line.
- `AfterAmendmentRowsInTheGuideReadingTest.test_the_forecaster_brief_adds_after_amendment_rows_in_the_step_that_picks_rows` (`:397-405`) requires the row-picking step to say "after amendment", "add" and "same harness and model".

The slice-only test on the two estimation headers ran in the red and the green. The cleaner then removed it as a recorded move.

## 1. Shape

shape_change: no.

- `defaults/estimation.md:8`, `scripts/record.py:1291` and `.xv/estimation.md:8` each gain the same header sentence. `skills/forecaster/SKILL.md:26` gains one clause in step 2.
- All of these are wording inside existing files. They add no module, edge, table or surface, and state stays in files (`.xv/picture.md:192`).
- `scripts/record.py:1291` is the starter header that `xv init` writes, so new repos get the line too. That is inside the current shape.
- Breadth stays narrow, as the forecast expected ("each change is additive", record `forecast.shape_note`).

## 2. Pitch

pitch_contradiction: no.

- Point 18 changes how the forecaster reads its own guide (`skills/forecaster/SKILL.md:26`). I read `.xv/pitch.md:7`, `:17`, `:21` and `:25`; none speaks to it, and silence is not a contradiction.
- Finding A is fixed: approval is no longer under "on its own judgment" (`skills/watch/SKILL.md:134`). Binding decision 1 (`.xv/picture.md:383`) is kept.

## 3. Moved tests

There are 14 changed tests: the 9 assertion changes from the first pass, plus 5 renames from this pass. The record holds 17 move entries: those 14, the two duplicate entries noted on the first pass, and one slice-only removal.

`xv wall diff` against baseline `46ae6e0` gives:

- `tests/test_record.py`: 565 → 565.
- `tests/test_refactor_kind.py`: 60 → 60.
- `tests/test_steps_tools.py`: 82 → 80, flagged `fewer_assertions`.

The drop of 2 is the slice-only header test the cleaner removed. It had 2 assertions; `git show d07c533:tests/test_steps_tools.py` counts 82. The flag is not a weakened test. The baseline says commit `46ae6e0`, but its count matches the red at `d07c533` (75 assertions at `46ae6e0`).

The renames change no assertion. The maker recorded each one, and the `moves_to_accept` answer (settled at 01:37:29) asked for them:

| File | Before | After |
| --- | --- | --- |
| `tests/test_record.py:2675` | `test_record_packet_stops_when_the_packets_expected_moves_differs_from_the_record` | `test_record_packet_corrects_the_packets_expected_moves_and_does_not_stop` |
| `tests/test_refactor_kind.py:173` | `…without_expected_moves_is_a_problem` | `…without_expected_moves_is_not_a_problem` |
| `tests/test_refactor_kind.py:179` | `…differs_from_the_record_is_a_problem` | `…differs_from_the_record_is_not_a_problem` |
| `tests/test_refactor_kind.py:216` | `…without_expected_moves_stops_the_originator` | `…without_expected_moves_does_not_stop_the_originator` |
| `tests/test_refactor_kind.py:226` | `…differs_from_the_record_stops_the_originator` | `…differs_from_the_record_does_not_stop_the_originator` |

- **E. Three moved tests still say the opposite of what they assert.** My first pass missed them, so the `moves_to_accept` answer did not name them (its `settled` lists only `tests/test_record.py:2675` and `tests/test_refactor_kind.py:173, :179, :216, :226`):
  - `tests/test_record.py:2680` `test_record_packet_stops_when_the_packet_has_no_expected_moves` asserts `assertNotIn("expected_moves_wrong", …)`.
  - `tests/test_refactor_kind.py:182` `test_a_packet_claiming_zero_when_the_record_holds_one_is_a_problem` asserts `packet_problems("0") == []`.
  - `tests/test_refactor_kind.py:231` `test_the_expected_moves_stop_applies_to_a_feature_slice_too` asserts `ready_to_merge`, under the comment `# 12. a wrong expected_moves stops` (`:215`).

  Each rename would be a recorded move, so it is the originator's call. A directed `--kind test-rename` edit would do it.

Slice-only tests removed (accepted at `slice_only_marks`, 01:38:46): `AfterAmendmentRowsInTheGuideReadingTest.test_both_estimation_headers_say_after_amendment_rows_add_to_earlier_rows`. Kept: the two above, which Sean unmarked so they join the wall.

May-not files the test writer was allowed to change: none (`may_not_files_needed: []`).

- **F. A file only people change, committed in a person's name by an agent.** Point 18 asks for a line in this repo's `.xv/estimation.md`.
  - The watch caught the maker's edit (record log, `protected_changed`, 2026-11-30T01:47:00), and it was reverted in `0d6c5bf` (`git show 0d6c5bf -- .xv/estimation.md`).
  - The same line was then committed as `80231ac`, with Sean Kennedy as author. Its message reads "committed in Sean's name by Claude under his standing instruction for this slice".
  - The line itself is right: `.xv/estimation.md:8` matches `defaults/estimation.md:8`.
  - The picture says "No other protected file is exempt (`run.post_step`)" (`.xv/picture.md:330`). Here a protected file passed as a person's edit because of who is named as author, not because a person wrote it. The commit message does say so openly.
  - Each answer says "Sean reviews every pick at the merge" (record log, 2026-11-30T01:47:36). This commit is the one to read: `.xv/estimation.md:8`.

Not-covered outcome through its `checks`: outcome 17 (`CHANGELOG.md`), unchanged since the first pass and in place at `CHANGELOG.md:5-18`. The CHANGELOG has no line for point 18. Point 17 asks only for "a line", so this is not a miss.

Build tests removed: none (`build: none`).

## 4. The picture

The eight edits from the first pass still stand. This pass adds one more.

- The picture has no line on how the forecaster reads guide rows; `.xv/picture.md:349` defines only "tokens". Add, next to it:
  A forecast adds a slice's "after amendment" guide rows to that slice's earlier rows with the same harness and model, so an amended slice counts as one slice.
  (`skills/forecaster/SKILL.md:26`, `defaults/estimation.md:8`)

Note D from the first pass, that a second close counts the first close's own forecaster run, now matters more. Point 18 makes the forecaster read the first-close rows and the after-amendment rows as one slice. A forecaster run at the first close (`scripts/run.py:1676-1678`) would then count in the slice's spend, which the comment at `:1678` says is "not the slice's work".

Note C from the first pass still stands: a later step's `git add -A` can commit a stray file that a read-only step left (`scripts/run.py:305`).

## 5. The wall

No recommendation.

- `tests/test_steps_tools.py:252-257` pins the exact may-not line, so any rewording breaks it. That is what Sean chose when he unmarked it, and briefs are guarded the same way elsewhere (`test_briefs_picture.py`).
- `tests/test_steps_tools.py:397-405` repeats no wall test I found.
- No test on the wall is made dead by point 18.

## Door

**Door:** two-way. A revert undoes the briefs, the headers and the renames. The `.xv/estimation.md` header line is text, not a row, and `xv record guide-verify` checks rows (`.xv/estimation.md:5`). **Blast radius:** small.

## Raw data

- Slice record: `.xv/slices/2026-11-29-steps-tools.md`
- Diff since the first packet: `git diff 3ecbecfc85ca..HEAD`. Whole slice: `git diff a5bde089406641baeea5874541720a4756c6a90a..HEAD`
- Wall: `xv wall diff 2026-11-29-steps-tools`
- Boundary: `.xv/slices/2026-11-29-steps-tools.boundary.md`
- First packet: `git show 46ae6e0:.xv/slices/2026-11-29-steps-tools.packet.md`

Note: the picture should hold one sentence per line; more than one sentence on .xv/picture.md:265.
