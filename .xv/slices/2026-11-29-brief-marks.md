---
id: 2026-11-29-brief-marks
title: "Brief tests stay on the wall: the test writer brief agrees with the rule (#246)"
kind: feature
status: working
originator: Sean Kennedy
created: 2026-11-29
branch: xv/2026-11-29-brief-marks
base: b12abbd467819f8f7e268b5ea242ce5a57055fd9
next: cleaner
build: none
build_shared: no
forecast: {"rows": [{"harness": "claude", "model": "sonnet", "tokens": 260000, "turns": null, "usd": 1.7, "basis": ["2026-11-19-wall-keep", "2026-11-25-build-moves", "2026-11-24-cleaner-commit", "2026-11-29-steps-tools"], "note": "Test writer, maker and cleaner on sonnet. Median single pass about 140k, doubled for the expected second round. The guide has no turns column."}, {"harness": "claude", "model": "opus", "tokens": 160000, "turns": null, "usd": 2.0, "basis": ["2026-11-19-wall-keep", "2026-11-25-build-moves", "2026-11-24-cleaner-commit", "2026-11-29-steps-tools"], "note": "Inspector only. One pass is about 80k tokens and $1.0, doubled for the expected second round. Uses the 'opus' rows only; the 'claude-opus-5-5' rows for the same slices are not pooled."}, {"harness": "claude", "model": "haiku", "tokens": 55000, "turns": null, "usd": 0.01, "basis": ["2026-11-24-cleaner-commit", "2026-11-25-build-moves", "2026-11-24-settled-outcome", "2026-11-29-steps-tools"], "note": "The forecaster's own spend, about 52k to 62k tokens on comparable slices."}], "wall_s": 1200, "rounds": 2, "rounds_reason": "The step 6 wording and the slice_only stop have each sent work back on earlier slices, so a send-back or pairing on the brief wording is likely.", "shape_breadth": "narrow", "shape_note": "Expect the test writer brief's step 6 wording, one slice_only check in the marks code, the new tests and one CHANGELOG line to move."}
budget: {"tokens": 800000, "usd": 6, "set_by": "Sean Kennedy"}
red: {"files": ["tests/test_run.py", "tests/test_briefs_picture.py"], "command": "cd tests && python3 -m unittest test_run.WallFilesTest test_briefs_picture.TestWriterCatchesTest", "failure": "AssertionError: 10 == 10 : slice_only_marks stop where the mark on docs/rules-for-agents.md should go back to the test writer with no stop", "watch_before_merge": "Watch a slice_only mark on a configured wall file go back to the test writer with the test and file named, then stop as slice_only_marks on the next pass; and that marks on slice_only_files still go on and marks on neither list still stop."}
wall_baseline: {"commit": "c0be77e173761aa46bc0f055cd5784db700cfea4", "count": 105, "digest": "489ce38ff9f7e3e5", "file": ".xv/slices/2026-11-29-brief-marks.wall.json"}
moved_tests: []
slice_only: []
wall_recommendations: []
suite: green
cleaner_commit: null
packet: null
shape_change: null
pitch_contradiction: null
spend: [{"harness": "claude", "model": "haiku", "model_id": "claude-haiku-5-5", "tokens_in": 8, "tokens_out": 7288, "cache_read": 102512, "cache_write": 52758, "tokens": 60054, "usd": 0.0152, "turns": 6, "wall_s": 35.6, "session": "7e77a907-a0f9-4bdd-bc20-ebd5b43a2413", "step": "forecaster", "at": "2026-11-30T03:24:23+00:00", "exit": 0, "log": "/home/sean/Making/Personal/xv-agents/.git/xv/runs/2026-11-29-brief-marks/01-forecaster.out"}, {"harness": "claude", "model": "sonnet", "model_id": "claude-sonnet-5-5", "tokens_in": 30, "tokens_out": 9740, "cache_read": 551849, "cache_write": 42179, "tokens": 51949, "usd": 0.3214, "turns": 16, "wall_s": 73.1, "session": "0f85cd45-0297-4e39-8ee9-a81f199eab3f", "step": "test-writer", "at": "2026-11-30T03:36:13+00:00", "exit": 0, "log": "/home/sean/Making/Personal/xv-agents/.git/xv/runs/2026-11-29-brief-marks/02-test-writer.out"}, {"harness": "claude", "model": "sonnet", "model_id": "claude-sonnet-5-5", "tokens_in": 44, "tokens_out": 8242, "cache_read": 793546, "cache_write": 41800, "tokens": 50086, "usd": 0.3291, "turns": 31, "wall_s": 212.0, "session": "78934cec-a63e-4c6a-aeeb-2f6fadf79b0e", "step": "maker", "at": "2026-11-30T03:39:54+00:00", "exit": 0, "log": "/home/sean/Making/Personal/xv-agents/.git/xv/runs/2026-11-29-brief-marks/03-maker.out"}]
stops: [{"at": "2026-11-30T03:24:23+00:00", "step": "forecaster", "order": "budget_not_set", "seat": "originator", "question": "Sean Kennedy: set the budget from the forecast (`xv record set 2026-11-29-brief-marks budget ... --by <name>`).", "answered_by": ["Sean Kennedy"], "answer": "your budget pick is fine", "also": [], "fired_questions": [], "answered_at": "2026-11-30T03:34:58+00:00", "pick": "other", "settled": "budget set at 800,000 tokens and $6", "new_info": "none", "cause": "decision: the budget is set from the forecast", "budget_change": {"from": null, "to": {"tokens": 800000, "usd": 6}}}]
decisions: []
prototypes: []
overrides: []
checks: {"reports": [{"agent": "forecaster", "status": "done", "summary": "Forecast ~475k tokens and ~$3.7 across claude/sonnet, claude/opus and the forecaster's own haiku spend, over two rounds and about 1200 s wall.", "at": "2026-11-30T03:24:23+00:00"}, {"agent": "test-writer", "status": "red", "summary": "Red for tests.wall_files: marks on wall files go back with no stop, then stop on the next pass; brief step 6 wording tests.", "at": "2026-11-30T03:36:13+00:00"}, {"agent": "maker", "status": "green", "summary": "Added tests.wall_files and a watch send-back for slice_only marks on wall files (then stop as slice_only_marks), reworded step 6 of the test writer brief, and added a CHANGELOG line.", "at": "2026-11-30T03:39:54+00:00"}], "forecaster": {"at": "2026-11-30T03:24:23+00:00", "wrote": [], "removal_not_made": []}, "test-writer": {"at": "2026-11-30T03:36:13+00:00", "protected_changed": [], "outside_tests": [], "red_fails": true, "red_output": "-------------------------\nTraceback (most recent call last):\n  File \"/home/sean/Making/Personal/xv-agents/.xv/worktrees/2026-11-29-brief-marks/tests/test_briefs_picture.py\", line 144, in test_the_test_writer_brief_says_a_reworded_doc_item_is_a_note_for_people_not_a_brief\n    self.assertTrue(hits, \"step 6 does not say a reworded doc item is a note for people only, such as the header of .xv/estimation.md\")\n    ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\nAssertionError: [] is not true : step 6 does not say a reworded doc item is a note for people only, such as the header of .xv/estimation.md\n\n----------------------------------------------------------------------\nRan 25 tests in 5.577s\n\nFAILED (failures=6)\n", "old_red_changed": [], "red_gaps": [], "covered_kept": [{"outcome": "1", "test": ["test_the_test_writer_brief_keeps_a_test_of_a_brief_on_the_wall_and_names_wall_files"]}, {"outcome": "2", "test": ["test_the_test_writer_brief_says_a_reworded_doc_item_is_a_note_for_people_not_a_brief"]}, {"outcome": "3", "test": ["test_the_default_config_lists_the_briefs_and_the_core_doc_as_wall_files", "test_a_mark_on_a_file_the_config_lists_as_a_wall_file_goes_back_with_no_stop", "test_the_send_back_names_the_test_and_the_file", "test_a_default_wall_file_is_not_sent_back_when_the_config_lists_another_path"]}, {"outcome": "4", "test": ["test_the_same_mark_on_the_next_pass_stops_as_slice_only_marks"]}, {"outcome": "5", "test": ["test_a_mark_on_a_file_the_config_lists_as_slice_only_goes_on_with_no_stop"]}, {"outcome": "6", "test": ["test_a_mark_on_a_file_on_neither_list_stops_with_slice_only_marks", "test_a_mark_on_changelog_stops_when_the_config_drops_it_from_slice_only_files"]}], "unreadable": [], "not_covered": [], "missed_outcomes": [], "removal_not_made": []}, "maker": {"at": "2026-11-30T03:39:54+00:00", "protected_changed": [], "suite": "green", "suite_output": "------------------------------\nRan 75 tests in 118.811s\n\nOK\n----------------------------------------------------------------------\nRan 75 tests in 124.725s\n\nOK\n----------------------------------------------------------------------\nRan 75 tests in 122.165s\n\nOK\n----------------------------------------------------------------------\nRan 75 tests in 122.943s\n\nOK\n----------------------------------------------------------------------\nRan 74 tests in 119.781s\n\nOK\n----------------------------------------------------------------------\nRan 74 tests in 113.398s\n\nOK\n----------------------------------------------------------------------\nRan 74 tests in 115.045s\n\nOK\n----------------------------------------------------------------------\nRan 74 tests in 132.514s\n\nOK\nRan 1646 tests in shard 1/1, 22 jobs\nOK\n", "failing_step": "", "failing": [], "failing_history": [[]], "diff_lines": 134, "diff_history": [134], "wall": {"slice": "2026-11-29-brief-marks", "baseline": "c0be77e173761aa46bc0f055cd5784db700cfea4", "changed": [], "deleted": [], "added": [], "detail": {}, "fewer_assertions": [], "recorded": [], "unrecorded": [], "ok": true}, "removal_not_made": []}}
step_start: {"agent": "maker", "commit": "b4e3fa8420e5a5f3b772064ba7db87c70a94896d", "ended": true}
old_tests_to_move: []
may_not_files_needed: []
pre_maker_commit: b4e3fa8420e5a5f3b772064ba7db87c70a94896d
---
# Brief tests stay on the wall: the test writer brief agrees with the rule (#246)

## Scenario

1. Step 6 of the test writer brief (`skills/test-writer/SKILL.md`) says a test of a brief, a may-not line, or a rule in `docs/core.md` is never `slice_only`: it stays on the wall, and the config's `tests.wall_files` lists those files. (#246)
2. The same step says "a reworded doc item" means a note for people only, such as a README line or the header of `.xv/estimation.md`, and not a brief. (#246)
3. A new config list, `tests.wall_files` (default `["skills/*/SKILL.md", "docs/core.md"]`), names the files whose tests stay on the wall. A `slice_only` mark whose `checks` names a file on that list sends the slice back to the test writer with no stop, naming the test and the file. A test sets the list to a path that is not in the default, such as `docs/rules-for-agents.md`, and finds that a mark on that path goes back, read from the config and not from the default. (#246)
4. The same mark on the next pass stops for the person who set the work going, as `slice_only_marks` does today. (#246)
5. A `slice_only` mark whose `checks` names only files in the configured `tests.slice_only_files` still goes on with no stop, as today. A test sets that list to a path that is not in the default, such as `docs/release-notes.md`, and finds that a mark on that path goes on with no stop. (#246)
6. A `slice_only` mark whose `checks` names a file on neither list still stops with `slice_only_marks`, as today. A test drops `CHANGELOG.md` from `tests.slice_only_files` and finds that a mark on `CHANGELOG.md` then stops. (#246)
7. There is a line in `CHANGELOG.md`.

## May ignore

- Tests of briefs already removed by earlier slices.
- A slice-only mark with no checks field; it stops as today.

## Recording

None. A feature starts from words.

## Log
- 2026-11-30T03:23:47+00:00 watch: slice opened by Sean Kennedy
- 2026-11-30T03:24:23+00:00 forecaster: done: Forecast ~475k tokens and ~$3.7 across claude/sonnet, claude/opus and the forecaster's own haiku spend, over two rounds and about 1200 s wall.
- 2026-11-30T03:24:23+00:00 watch: stop (budget_not_set) for originator: Sean Kennedy: set the budget from the forecast (`xv record set 2026-11-29-brief-marks budget ... --by <name>`).
- 2026-11-30T03:34:58+00:00 Sean Kennedy: set budget
- 2026-11-30T03:34:58+00:00 Sean Kennedy: answered budget_not_set: your budget pick is fine
- 2026-11-30T03:34:58+00:00 watch: scribe: wrote settled, new_info, cause for budget_not_set as the scribe of Sean Kennedy
- 2026-11-30T03:36:13+00:00 test-writer: red: Red for tests.wall_files: marks on wall files go back with no stop, then stop on the next pass; brief step 6 wording tests.
- 2026-11-30T03:36:13+00:00 watch: not-covered outcome '7' goes on to the merge: it checks CHANGELOG.md, which the config lists in tests.slice_only_files
- 2026-11-30T03:39:54+00:00 maker: green: Added tests.wall_files and a watch send-back for slice_only marks on wall files (then stop as slice_only_marks), reworded step 6 of the test writer brief, and added a CHANGELOG line.
