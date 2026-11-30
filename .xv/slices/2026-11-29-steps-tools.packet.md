---
slice: 2026-11-29-steps-tools
shape_change: no
pitch_contradiction: no
change_misses_scenario: no
picture_change: yes
shape_breadth: narrow
moved_tests_count: 9
expected_moves: 0
door: two-way
blast_radius: small
---

# Packet: Steps, setup and tools leave the record right

Nothing stops this for two people. The merge is the originator's (Sean Kennedy). Two things need the originator's word first: the watch brief's new may-not line now puts "approve" under "on its own judgment" (Shape and pitch, finding A), and the picture edits in check 4.

## The scenario

There are seventeen points. A read-only step's stray file is not committed and stops with `read_only_changed` (1). `xv pairing end` runs the suite (2). `xv record packet` writes the record's `expected_moves` count into the packet instead of stopping (3, 4). `worktrees` may start with `~`, with a commented example (5, 6). `xv promote post` handles a draft with no local entry (7). Python scripts with no `.py` ending count in `xv boundary` when deleted and in the whole-repo view (8, 9). The cleaner names a rule by its exact entry title, and `xv retro counts` counts by title, with one `unlisted` row (10, 11). The watch's may-not line and core rule 6 say it runs a merge or push only on a person's word (12). Amend reopens a closed slice, and a second close adds "after amendment" guide rows (13, 14). `tests.structure_command` sends a failing red back once, then stops (15, 16). There is a CHANGELOG line (17).

May ignore: running read-only steps without edit permission in each harness; setting `tests.structure_command` in this repo's own config; finding a sync tool automatically.

## The recording

None; this is a feature. To replay: `cd tests && python3 -m unittest test_steps_tools`.

- Before (the record's `red_output`): 26 tests, 19 failures and 1 error. The first was `'stray_note.txt' unexpectedly found in the files committed at HEAD`.
- After (I ran it at `3ecbecf`): `Ran 26 tests in 13.047s OK`.
- The whole suite is green in the record after the maker and after the cleaner (`Ran 1633 tests ... OK`). I did not run the whole suite myself.

## The boundary diagram

From `.xv/slices/2026-11-29-steps-tools.boundary.md`, as given:

- Modules touched: scripts/boundary, orders, packet, pairing, promote, record, retro, run and xvlib. None added or removed. No new calls out of the process.
- Edges added: `scripts/pairing → scripts/suite` and `scripts/retro → scripts/check`. None removed.
- Tables: none. Surface paths: none.
- Shape hint: "an edge between modules was added".

## What the suite asserts after

- 26 new tests in `tests/test_steps_tools.py`, one group for each point from 1 to 16.
- Point 17 is checked by eye, because `CHANGELOG.md` is in `tests.slice_only_files`.
- Old assertions that moved:
  - A packet whose `expected_moves` is missing, or differs from the record, is no longer a problem or an `expected_moves_wrong` stop. The slice now goes on to `ready_to_merge`.
  - A packet whose `expected_moves` is not a whole number still stops (`tests/test_refactor_kind.py:176-177` and `:221-224`, unchanged).
  - `xv retro counts` counts a rule only under a real entry title, so the retro test now names a real fixture title.

## 1. Shape

shape_change: no.

- Edge `scripts/pairing → scripts/suite` (boundary diagram, "Edges added"; `scripts/pairing.py:28` `from suite import run_suite`). This is not a shape change. `run_suite` is already called from `record` and `run`, which are on the same list of edges. Pairing now runs the same suite command, as point 2 asks.
- Edge `scripts/retro → scripts/check` (`scripts/retro.py:24` `from check import parse_entries`). This is not a shape change. `retro` already reached `check` through `scripts/retro → scripts/promote → scripts/check`, both edges in the diagram. The picture names `check` among "the inspector's checks" (`.xv/picture.md:133`); reusing its entry parser for the retro does not join two modules that were apart.
- New order `structure_failed` (`scripts/orders.py:181-184`, `:438-442`). It lives in `orders.py`, as binding decision 10 requires (`.xv/picture.md:405`). It sits inside the current shape.
- New record field `guide_spend` (`scripts/run.py:1676`) and new config key `tests.structure_command` (`defaults/config.yml:45-47`). Both are additive and optional, and state stays in files (`.xv/picture.md:191-192`). Breadth is narrow, which matches the forecast (`shape_breadth: narrow`, "each change is additive").

## 2. Pitch

pitch_contradiction: no.

- I read `.xv/pitch.md:7`, ":17", ":21" and ":25". Nothing in the change serves someone the pitch excludes or breaks a promise it makes.
- `xv promote post` still takes `approved_by` (`scripts/promote.py:205`, the `post(root, draft_path, approved_by)` context). So binding decision 5, "Nothing is posted in public without a person's approval" (`.xv/picture.md:394`), still holds.
- **A. The watch's may-not line now qualifies "approve".** `skills/watch/SKILL.md:134` went from `- Merge, approve, or push to the main line.` to `- Merge, approve, or push to the main line on its own judgment. It runs a merge or push a person decided, on that person's word.` As written, "on its own judgment" covers "approve" too, so the line no longer forbids approval outright. Rule 6 keeps approval unconditional: "none approves" (`docs/core.md:13`). Point 12 asks only about merges and pushes. This is a may-not change under binding decision 1 (`.xv/picture.md:383`), so the originator should confirm the wording. One possible fix: `- Approve. Merge or push to the main line on its own judgment; it runs a merge or push a person decided, on that person's word.` This is not a scenario miss: the line does say what point 12 asks for.

## 3. Moved tests

There are 9 changed assertions. The record holds 11 move entries: the `test_retro.py` move and the `test_refactor_kind.py` 'omit' move were each recorded twice, in different words (record `moved_tests`, 01:12:32 and 01:25:43, and 01:23:00 and 01:25:43). The picture says "One move is recorded once" (`.xv/picture.md:89`).

`xv wall diff` lists `tests/test_record.py` (565→565), `tests/test_refactor_kind.py` (60→60) and `tests/test_retro.py` (59→59). No file has fewer assertions, and none is unrecorded.

| File | Before | After | Why (the maker's record) | Forced by the scenario? |
| --- | --- | --- | --- | --- |
| `tests/test_record.py:2678` | `assertIn("expected_moves_wrong", …)` for `expected="2"` | `assertNotIn` | Points 3, 4: the count is written in, with no stop | Yes, by point 4 |
| `tests/test_record.py:2683` | `assertIn("expected_moves_wrong", …)` with no `expected_moves` | `assertNotIn` | Points 3, 4 | Yes, by point 3 |
| `tests/test_refactor_kind.py:174` | `packet_problems("omit")` has an `expected_moves` problem | `== []` | Points 3, 4 | Yes, by point 3 |
| `tests/test_refactor_kind.py:180` | `packet_problems("2")` has a problem | `== []` | Points 3, 4 | Yes, by point 4 |
| `tests/test_refactor_kind.py:183` | `packet_problems("0")` with one move in the record has a problem | `== []` | Points 3, 4 | Yes, by point 4 |
| `tests/test_refactor_kind.py:219` | the stop is `(expected_moves_wrong, originator)` when `expected_moves` is omitted | `ready_to_merge` | Points 3, 4 | Yes, by point 3 |
| `tests/test_refactor_kind.py:229` | `expected_moves_wrong` when the packet says 0 and the record holds 1 | `ready_to_merge` | Points 3, 4 | Yes, by point 4 |
| `tests/test_refactor_kind.py:233` | `expected_moves_wrong` on a feature slice when the packet says 3 | `ready_to_merge` | Points 3, 4 | Yes, by point 4 |
| `tests/test_retro.py:337,345` | the rule `A standard heading` gets its own row | the rule is a real fixture title, `No \`print()\` in \`pantry/\`; the API reports errors as JSON` | Point 11: a name that matches no entry goes to `unlisted` | Yes, by point 11; the test writer named it in `old_tests_to_move` |

- None of these asserts less. Each check was flipped or kept, and none was dropped.
- The two `test_record.py` tests now check only that no stop fires; that the count is written in is covered by `PacketExpectedMovesTest` in the red.
- **B. The names of the moved tests now say the opposite of what they assert.** At `tests/test_record.py:2675`, `test_record_packet_stops_when_the_packets_expected_moves_differs_from_the_record` asserts that no stop fires. At `tests/test_refactor_kind.py:173` and `:179`, `…_is_a_problem` asserts `[]`. At `:216` and `:226`, `…_stops_the_originator` asserts `ready_to_merge`. A later reader will be misled. A rename is a recorded move, so it is a person's call.

Slice-only tests removed: none (the record's `slice_only: []`). Kept: none.

May-not files the test writer was allowed to change: none (`may_not_files_needed: []`).

Not-covered outcome that went through on its `checks`: outcome 17, on `CHANGELOG.md` (slice log 01:10:22). The change is there and in the right place: a new `## Unreleased` section above `## 0.6.7` (`CHANGELOG.md:5-18`). The line names one person, "decided by Sean Kennedy". That matches `seats.two_people: solo` (`.xv/config.yml:52`) and the 0.6.7 line before it.

Build tests removed: none (`build: none`).

## 4. The picture

The edits below are proposed, one sentence per line. The originator accepts them.

- `.xv/picture.md:88` is now untrue. Replace it with:
  After the inspector, `xv step` and `xv record packet` write the record's count into the packet's `expected_moves` when it is missing or differs, and the slice log says so (`packet.correct_expected_moves`).
  `expected_moves_wrong` stops for the originator only when the value is not a whole number.
  (Evidence: `scripts/packet.py:173,140-162`, `scripts/record.py:1201-1202`, `scripts/run.py:906-907`.)
- `.xv/picture.md:183` is incomplete. Add:
  `worktrees` (or its `path`) may start with `~`, which xv expands to the home folder, so the worktrees can live outside the repo.
  (`scripts/xvlib.py:497-498`)
- `.xv/picture.md:197` is now incomplete: "a worktree under `.xv/worktrees/`". Change it to:
  Each slice has a git branch `xv/<id>` and a worktree under the `worktrees` path, `.xv/worktrees/` by default.
- Under `.xv/picture.md:194`, add:
  `xv pairing end` runs `tests.command` and writes `suite` and `checks.pairing.suite_output`.
  (`scripts/pairing.py:210-213`)
- Under `.xv/picture.md:193`, add:
  `xv slice amend` on a closed slice sets it back to open, and the log says it was reopened.
  The slice record also holds `guide_spend`, the spend count at the first `xv close`.
  A second `xv close` after an amendment writes guide rows for the spend after that count, with a `why` that starts with "after amendment".
  (`scripts/run.py:315-317,1676`, `scripts/record.py:1322-1329`)
- Near `.xv/picture.md:95` (orders' send-backs), add:
  When `tests.structure_command` is set, the test-writer step runs it; a failure sends the slice back to the test writer with its output, and the same failure on the next pass stops for the originator (`structure_failed`).
  (`scripts/run.py:1293-1297`, `scripts/orders.py:181-184,438-442`)
- Near `.xv/picture.md:98` (the watch commits each step's work), add:
  A read-only step's files outside its own output are left uncommitted in the worktree (`run.commit_step`, `run.commit`'s `leave`).
- The picture has no line on `xv retro counts` (`scripts/retro.py:270-290`), which is a gap. Add, where the retro is described:
  `xv retro counts` counts a cleaner fire under the `.xv/standards.md` or `.xv/rules.md` entry whose title it names, and puts every other name in one `unlisted` row.
  (`scripts/retro.py:270-290`)

Two notes for the person, which are not picture lines:

- **C. A stray file from a read-only step can be committed by a later step.** It is left uncommitted (point 1), but every later step commits with `git add -A` (`scripts/run.py:305`, `commit_step` → `commit(root, …)` with no `paths`). Whether a later check catches it first depends on that step's own checks. "Read-only agents are checked, not trusted" (`.xv/picture.md:412`).
- **D. A second close counts the first close's own forecaster run.** At `scripts/run.py:1676-1678`, `guide_spend` is taken before the first close's spend row `s` is appended. So `spend[guide_spend:]` on a second close starts with that close-time run, which the comment at `:1678` says "is not the slice's work". This is not a miss of point 14: that run comes after the first guide rows.

## 5. The wall

No recommendation. I read every new test in `tests/test_steps_tools.py:57-387`.

- The brief-wording tests (`BriefsTest`, `:239-257`) follow this wall's practice of guarding briefs. `test_briefs_picture.py`, `test_agent_names.py` and others read `SKILL.md`. One of them guards a may-not line.
- The controls (`test_a_deleted_py_file_is_touched_as_the_control`, `:222`, and `test_an_absolute_path_keeps_working`, `:154`) restate no wall test I found. The closest, `tests/test_boundary.py:87`, covers an edited script, not a deleted `.py` file.
- No test already on the wall is made dead by the scenario: the moved tests above were changed, not orphaned.

## Door

**Door:** two-way. A revert undoes the code, the briefs and the config example. A worktree already made under a `~` path is a local folder, not a contract. **Blast radius:** small.

## Raw data

- Slice record: `.xv/slices/2026-11-29-steps-tools.md`
- Diff: `git diff a5bde089406641baeea5874541720a4756c6a90a..3ecbecfc85ca1d9b38f81e887f87c99df5455082`
- Wall: `xv wall diff 2026-11-29-steps-tools`
- Boundary: `.xv/slices/2026-11-29-steps-tools.boundary.md` (`xv boundary --base a5bde089406641baeea5874541720a4756c6a90a`)

Note: the picture should hold one sentence per line; more than one sentence on .xv/picture.md:265.
