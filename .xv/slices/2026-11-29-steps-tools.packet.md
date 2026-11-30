---
slice: 2026-11-29-steps-tools
shape_change: no
pitch_contradiction: no
change_misses_scenario: no
picture_change: yes
shape_breadth: narrow
moved_tests_count: 17
expected_moves: 20
door: two-way
blast_radius: small
---

# Packet: Steps, setup and tools leave the record right (re-pass after pairing 1)

This pass reviews only pairing 1's commit, `d176e66`, made after `91cce1f`. Nothing stops this for two people. The merge is the originator's (Sean Kennedy).

Before the merge, the originator should look at these:

- Finding E from the last pass is settled: the three tests are renamed, each as a recorded move (check 3). Two of the new names in `tests/test_record.py` claim a correction their tests do not assert (nit G, check 3).
- Note D from the last pass is settled by a reorder in `close` (`scripts/run.py:1675-1678`). Its test was written in the pairing by the same session that wrote the fix, so it is not blind. I checked it by reading (check 3).
- Finding F from the last pass is unchanged: Claude committed the `.xv/estimation.md:8` line in Sean's name (`80231ac`). Sean should read it at the merge.
- One more picture edit, for the second close (check 4).

## The scenario

Points 1 to 18 are unchanged since the last pass. The pairing did not amend the scenario.

## The recording

None; this is a feature. To replay: `cd tests && python3 -m unittest test_steps_tools`.

- At `HEAD` (`d176e66`), `python3 -m unittest test_steps_tools test_refactor_kind` gave `Ran 65 tests in 42.308s OK`.
- Whole suite at `HEAD`: I ran `python3 tests/run.py` and got `Ran 1636 tests in shard 1/1, 22 jobs OK`.
- The record's `suite: green` is from the cleaner, before the pairing. The pairing ended under main's `bin/xv`, which does not yet run the suite at pairing end (point 2; settled answer of `expected_moves_wrong`). The log has no suite line after `2026-11-30T02:00:20`.

## The boundary diagram

Unchanged, as given in `.xv/slices/2026-11-29-steps-tools.boundary.md`. The pairing touched `CHANGELOG.md`, the order of two statements inside `run.close` (`scripts/run.py:1675-1678`), and tests. It adds no module, edge, table or surface.

## What the suite asserts after

- `AmendReopensTest.test_the_after_amendment_rows_leave_out_the_first_closes_own_forecaster_run` (`tests/test_steps_tools.py:344-355`) is new. A slice is amended, then closed with a forecaster run, then amended and closed again. The test requires that the second close adds exactly one row, with actual tokens `700`: the spend after the earlier close, without that close's own forecaster run.
- Three tests are renamed, with their assertions unchanged.

## 1. Shape

shape_change: no.

- `scripts/run.py:1675-1678`: `data["guide_spend"] = len(data["spend"])` now runs after the close's own spend row is appended, not before it. It is the same two statements inside one function, with no new module, edge, table or surface. State stays in files (`.xv/picture.md:192`).
- `CHANGELOG.md:15,17` adds two sentences.
- Breadth stays narrow, as the forecast expected (`.xv/slices/2026-11-29-steps-tools.md:13`, `shape_note`).

## 2. Pitch

pitch_contradiction: no. The reorder changes which spend goes into a guide row after an amendment. I read `.xv/pitch.md:7`, `:17`, `:21` and `:25`, and none of them speaks to it. Silence is not a contradiction.

## 3. Moved tests

There are 17 changed tests: the 14 from the last pass, plus 3 renames in the pairing. The record holds 20 move entries. That is 17 plus two duplicates from the first pass (`tests/test_retro.py` and `tests/test_refactor_kind.py` `'omit'`, logged twice) and one slice-only removal. The pairing's 3 renames are recorded as moves by Sean Kennedy, `pairing: 1`, at 2026-11-30T02:00:20.

`xv wall diff` against baseline `46ae6e0` gives:

- `tests/test_record.py`: 565 → 565.
- `tests/test_refactor_kind.py`: 60 → 60.
- `tests/test_steps_tools.py`: 82 → 82, with no `fewer_assertions` flag.

`tests/test_steps_tools.py` is back at 82 because the new test adds two assertions, and those make up for the removed slice-only test's two.

The renames change no assertion:

| File | Before | After | Asserts |
| --- | --- | --- | --- |
| `tests/test_record.py:2680` | `test_record_packet_stops_when_the_packet_has_no_expected_moves` | `test_record_packet_fills_in_a_missing_expected_moves_and_does_not_stop` | `assertNotIn("expected_moves_wrong", …)` |
| `tests/test_refactor_kind.py:182` | `…claiming_zero_when_the_record_holds_one_is_a_problem` | `…is_not_a_problem` | `packet_problems("0") == []` |
| `tests/test_refactor_kind.py:231` | `test_the_expected_moves_stop_applies_to_a_feature_slice_too` | `test_a_wrong_expected_moves_does_not_stop_a_feature_slice_either` | `ready_to_merge` |

- The comment at `tests/test_refactor_kind.py:215` now reads `# 12. a wrong expected_moves is corrected from the record, not a stop; one that is not a number still stops`. The test at `:221-224` (`"many"` → `expected_moves_wrong`) backs the second half.
- **G (nit). Two names claim more than their tests assert.** `tests/test_record.py:2675` ("corrects") and `:2680` ("fills in") each assert only `assertNotIn("expected_moves_wrong", self.open_stops(wt))`. They do not check that the packet's count was written in. `PacketExpectedMovesTest` in `tests/test_steps_tools.py` asserts that (outcomes 3 and 4, record `covered_kept`), so nothing is unguarded. The names do not say the opposite, so this is not E again.
- **The new test is not blind** (`tests/test_steps_tools.py:344`, listed in pairing 1's `not_blind`). I checked that it would fail on the old order, by reading, not by running:
  - The second, forecaster-run close appends a `step: close` spend row. The test asserts this at `tests/test_steps_tools.py:349`.
  - `FakeAgentCase` sets `agents.default` to the Python stand-in (`tests/test_steps_tools.py:29-30`), so that row's harness is not `claude`. `spend.from_run` gives it its own key (`scripts/spend.py:246-247`).
  - Under the old order, `guide_spend` was set before that row was appended. The third close would then read the row as new spend (`scripts/record.py:1328`) and write a second guide row, so `["700"]` would fail.
  - The assertion reads column 5, the actual tokens (`scripts/record.py:1343`). It does not restate the code.

Slice-only tests removed: unchanged since the last pass (`test_both_estimation_headers_say_after_amendment_rows_add_to_earlier_rows`, accepted at `slice_only_marks`). Kept: unchanged.

May-not files the test writer was allowed to change: none (`may_not_files_needed: []`).

Not-covered outcome through its `checks`: outcome 17 (`CHANGELOG.md`). It is in place: `CHANGELOG.md:17` now names point 18, and `:15` adds "It still never approves."

Build tests removed: none (`build: none`).

## 4. The picture

The nine edits from the earlier passes still stand. This pass adds one.

- The picture has no line on what a second close counts (`scripts/run.py:1678`). Next to the point 14 edit from the first pass, add:
  A second close after an amendment writes rows for the spend after the earlier close, and leaves out that close's own forecaster run.
  (`scripts/run.py:1675-1678`, `tests/test_steps_tools.py:344-355`)

Note C from the first pass still stands: a later step's `git add -A` can commit a stray file that a read-only step left (`scripts/run.py:305`).

## 5. The wall

No recommendation. `tests/test_steps_tools.py:344-355` guards lasting behaviour (`scripts/run.py:1678`) and repeats no other test. `test_a_second_close_adds_rows_after_amendment_and_keeps_the_first` (`:330-342`) closes with `--why`, so it never makes a close spend row. No wall test is made dead.

## Door

**Door:** two-way. A revert undoes the reorder, the renames and the CHANGELOG sentences. The reorder changes only which spend rows a future second close reads; it rewrites no existing guide row. **Blast radius:** small.

## Raw data

- Slice record: `.xv/slices/2026-11-29-steps-tools.md`
- Diff since the last packet: `git diff 91cce1f3b68c..HEAD`. Whole slice: `git diff a5bde089406641baeea5874541720a4756c6a90a..HEAD`
- Wall: `xv wall diff 2026-11-29-steps-tools`
- Boundary: `.xv/slices/2026-11-29-steps-tools.boundary.md`
- Last packet: `git show a389a4f:.xv/slices/2026-11-29-steps-tools.packet.md`

Note: the picture should hold one sentence per line; more than one sentence on .xv/picture.md:265.

## Pairings

- Pairing 1: Sean Kennedy with Claude (claude-session session cb299610-0e8d-419c-a825-f2048a338265), because: Small items left after the inspector's re-pass: three moved tests whose names say the opposite (E), the second close counting the first close's forecaster run (D), and a CHANGELOG sentence for point 18. The open expected_moves_wrong stop is #229 itself, which this slice fixes; bin/xv runs main's code. Pairing under Sean's standing instruction for this slice; he offered pairing on 2026-11-29.. Commits: d176e66337. Resumed at inspector. Spend: 13096 tokens (in 12, out 3932, cache write 9152; cache read 1854698 not counted), 6 turns, usd not reported. Not blind (written or changed in the pairing): tests/test_record.py, tests/test_refactor_kind.py, tests/test_steps_tools.py.
