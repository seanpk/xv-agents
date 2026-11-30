---
id: 2026-11-29-steps-tools
title: "Steps, setup and tools leave the record right (#226, #230, #229, #223, #237, #234, #196, #227)"
kind: feature
status: working
originator: Sean Kennedy
created: 2026-11-29
branch: xv/2026-11-29-steps-tools
base: a5bde089406641baeea5874541720a4756c6a90a
next: maker
build: none
build_shared: no
forecast: {"rows": [{"harness": "claude", "model": "sonnet", "tokens": 500000, "turns": null, "usd": 3.2, "basis": ["2026-11-29-red-lands", "2026-11-28-init-new-repo", "2026-11-27-changelog-at-merge", "2026-11-19-removal-line"]}, {"harness": "claude", "model": "opus", "tokens": 250000, "turns": null, "usd": 3.0, "basis": ["2026-11-29-red-lands", "2026-11-28-init-new-repo", "2026-11-27-changelog-at-merge", "2026-11-19-removal-line"]}, {"harness": "claude", "model": "haiku", "tokens": 55000, "turns": null, "usd": 0.01, "basis": ["2026-11-28-init-new-repo", "2026-11-29-red-lands", "2026-11-27-changelog-at-merge"]}], "wall_s": 3000, "rounds": 2, "rounds_reason": "Seventeen points across xv init, record packet, pairing end, promote, boundary, retro counts, amend/close and docs; the closest recent slices took two to three rounds, so a second round is likely and a third possible.", "shape_breadth": "narrow", "shape_note": "Many subsystems change, but each change is additive: an optional worktrees_why field, a retro unlisted row, and reopen-on-amend; no existing field changes meaning."}
budget: {"tokens": 1600000, "usd": 11, "set_by": "Sean Kennedy"}
red: {"files": ["tests/test_steps_tools.py"], "command": "cd tests && python3 -m unittest test_steps_tools", "failure": "AssertionError: 'stray_note.txt' unexpectedly found in the files committed at HEAD (point 1: a read-only step's stray file is committed, with no read_only_changed stop)", "watch_before_merge": "Nothing here is a user flow. Read the CHANGELOG line (point 17) and the reworded cleaner and watch brief lines and docs/core.md rule 6 by eye. Run one real `xv step test-writer` with `tests.structure_command` set to a failing command, and watch the slice go back to the test writer once and then stop."}
wall_baseline: {"commit": "066c32a200c592604671988dab3a0c5a427efa78", "count": 105, "digest": "19b13e5158e8942f", "file": ".xv/slices/2026-11-29-steps-tools.wall.json"}
moved_tests: []
slice_only: []
wall_recommendations: []
suite: null
cleaner_commit: null
packet: null
shape_change: null
pitch_contradiction: null
spend: [{"harness": "claude", "model": "haiku", "model_id": "claude-haiku-5-5", "tokens_in": 8, "tokens_out": 7110, "cache_read": 102420, "cache_write": 54645, "tokens": 61763, "usd": 0.0155, "turns": 6, "wall_s": 36.1, "session": "b85146f7-33bf-42d8-bed4-40c1c2f9c305", "step": "forecaster", "at": "2026-11-30T01:01:35+00:00", "exit": 0, "log": "/home/sean/Making/Personal/xv-agents/.git/xv/runs/2026-11-29-steps-tools/01-forecaster.out"}, {"harness": "claude", "model": "sonnet", "model_id": "claude-sonnet-5-5", "tokens_in": 66, "tokens_out": 23647, "cache_read": 2161560, "cache_write": 102863, "tokens": 126576, "usd": 0.8642, "turns": 36, "wall_s": 202.3, "session": "a3538529-457f-4ae9-a3ec-a712095f057d", "step": "test-writer", "at": "2026-11-30T01:10:22+00:00", "exit": 0, "log": "/home/sean/Making/Personal/xv-agents/.git/xv/runs/2026-11-29-steps-tools/02-test-writer.out"}]
stops: [{"at": "2026-11-30T01:01:35+00:00", "step": "forecaster", "order": "budget_not_set", "seat": "originator", "question": "Sean Kennedy: set the budget from the forecast (`xv record set 2026-11-29-steps-tools budget ... --by <name>`).", "answered_by": ["Sean Kennedy"], "answer": "the $11 budget is good enough for starting", "also": [], "fired_questions": [], "answered_at": "2026-11-30T01:06:57+00:00", "pick": "other", "settled": "budget set at 1,600,000 tokens and $11", "new_info": "none", "cause": "decision: the budget is set from the forecast", "budget_change": {"from": null, "to": {"tokens": 1600000, "usd": 11}}}]
decisions: []
prototypes: []
overrides: []
checks: {"reports": [{"agent": "forecaster", "status": "done", "summary": "Forecast sonnet 500k tokens and opus 250k tokens for 17 points over 2 rounds; wall 3000 s; shape narrow.", "at": "2026-11-30T01:01:35+00:00"}, {"agent": "test-writer", "status": "red", "summary": "26 tests in tests/test_steps_tools.py cover scenario points 1-16; 20 fail on the current code and 6 pass as controls", "at": "2026-11-30T01:10:22+00:00"}], "forecaster": {"at": "2026-11-30T01:01:35+00:00", "wrote": [], "removal_not_made": []}, "test-writer": {"at": "2026-11-30T01:10:22+00:00", "protected_changed": [], "outside_tests": [], "red_fails": true, "red_output": ": \"https://us.posthog.com\"\\n#     project_id: 1234\\n#     key_env: POSTHOG_API_KEY\\n#   feedback: [\"support/exports/*.txt\"]\\n#   days: 7\\n\\n# What this repo says about itself when it shares a learning on the shared\\n# xv-agents repo (the xv-promote skill). Nothing is posted without a person\\'s\\n# approval. xv-init asks these.\\npromote:\\n  shared_repo: seanpk/xv-agents\\n  include_name: true\\n  name: \"\"\\n  description: \"\"\\n  stack: []\\n  attribution: \"\"\\n\\n# How a person is reached on a stop, as a command with {seat} {question} {record}.\\n# Empty: the watch says it in the session, or `xv run` exits with it.\\nreach:\\n  command: []\\n\\nwall:\\n  require_record: true\\n'\n\n----------------------------------------------------------------------\nRan 26 tests in 10.814s\n\nFAILED (failures=19, errors=1)\n", "old_red_changed": [], "red_gaps": [], "covered_kept": [{"outcome": "1", "test": ["ReadOnlyStrayFileTest.test_a_stray_file_from_the_forecaster_stops_the_step_and_is_not_committed", "ReadOnlyStrayFileTest.test_a_stray_file_from_the_inspector_stops_the_step_and_is_not_committed"]}, {"outcome": "2", "test": ["PairingEndSuiteTest.test_pairing_end_runs_the_suite_and_writes_the_result_and_its_output", "PairingEndSuiteTest.test_a_suite_that_fails_after_the_pairing_is_written_as_red"]}, {"outcome": "3", "test": ["PacketExpectedMovesTest.test_a_packet_with_no_expected_moves_gets_the_records_count"]}, {"outcome": "4", "test": ["PacketExpectedMovesTest.test_a_packet_that_differs_is_corrected_and_the_log_says_so"]}, {"outcome": "5", "test": ["WorktreesPathTest.test_a_path_with_a_tilde_is_expanded_to_the_home_folder", "WorktreesPathTest.test_an_absolute_path_keeps_working", "WorktreesPathTest.test_a_slice_is_made_in_a_worktree_outside_the_repo"]}, {"outcome": "6", "test": ["WorktreesPathTest.test_the_defaults_show_such_a_path_as_a_commented_example_with_its_reason"]}, {"outcome": "7", "test": ["PromotePostNoEntryTest.test_posting_a_draft_with_no_local_entry_succeeds"]}, {"outcome": "8", "test": ["PythonScriptBoundaryTest.test_a_deleted_python_script_with_no_py_ending_is_touched", "PythonScriptBoundaryTest.test_a_deleted_py_file_is_touched_as_the_control"]}, {"outcome": "9", "test": ["PythonScriptBoundaryTest.test_the_whole_repo_boundary_lists_tables_and_surfaces_of_a_script"]}, {"outcome": "10", "test": ["BriefsTest.test_the_cleaner_brief_names_a_rule_by_the_exact_title_of_its_entry"]}, {"outcome": "11", "test": ["RetroUnlistedTest.test_a_rule_over_seven_slices_is_one_row_and_unmatched_names_are_one_unlisted_row"]}, {"outcome": "12", "test": ["BriefsTest.test_the_watch_brief_may_not_line_says_it_runs_a_merge_a_person_decided", "BriefsTest.test_rule_6_in_core_says_the_same"]}, {"outcome": "13", "test": ["AmendReopensTest.test_amend_on_a_closed_slice_opens_it_and_the_log_says_so"]}, {"outcome": "14", "test": ["AmendReopensTest.test_a_second_close_adds_rows_after_amendment_and_keeps_the_first"]}, {"outcome": "15", "test": ["StructureCommandTest.test_a_failing_structure_command_sends_the_slice_back_with_its_output_and_no_stop", "StructureCommandTest.test_the_same_failure_on_the_next_pass_stops_for_the_originator", "StructureCommandTest.test_a_passing_structure_command_goes_on_to_the_maker"]}, {"outcome": "16", "test": ["StructureCommandTest.test_with_no_structure_command_the_step_goes_on_as_before", "StructureCommandTest.test_the_defaults_show_structure_command_as_a_commented_example"]}], "unreadable": [], "not_covered": [], "missed_outcomes": [], "removal_not_made": []}}
step_start: {"agent": "test-writer", "commit": "066c32a200c592604671988dab3a0c5a427efa78", "ended": true}
old_tests_to_move: [{"file": "tests/test_retro.py", "test": "RetroTest.test_counts_skip_a_brief_line_and_count_a_standard_by_its_heading", "why": "It reports a cleaner rule named 'A standard heading', which matches no entry in .xv/standards.md or .xv/rules.md, and asserts it has its own row. Point 11 puts every name that matches no entry into the one `unlisted` row."}]
may_not_files_needed: []
---
# Steps, setup and tools leave the record right (#226, #230, #229, #223, #237, #234, #196, #227)

## Scenario

1. When a read-only step (the forecaster or the inspector) leaves a file in the worktree that its report does not own (for the inspector, anything but its packet), `xv step` does not commit that file. The step stops with `read_only_changed` naming the file, and the file is left in the worktree, uncommitted. (#226)
2. `xv pairing end` runs the suite (`tests.command`) and writes the result to the record's `suite`, with its output, so the inspector reads the run after the pairing, not the last one before it. (#230)
3. When the packet's front matter has no `expected_moves`, `xv record packet` writes the record's count into it, and the slice does not stop on `expected_moves_wrong`. (#229)
4. When the packet's `expected_moves` differs from the record's count, `xv record packet` writes the record's count into it, says so in the slice log, and the slice does not stop. (#229)
5. `worktrees` in `.xv/config.yml` (or its `path` in the block form) may start with `~`, which xv expands to the user's home folder, so a repo can keep its slice worktrees outside the repo, such as `~/.cache/xv/worktrees/<repo name>`. An absolute path keeps working as it does today. (#223)
6. `defaults/config.yml` shows such a path as a commented example, and says why a repo would use one: the repo sits in a folder that a sync tool or a test runner should not see the worktrees in. (#223)
7. `xv promote post` on a draft with no local entry (no `entry_file` in its front matter) posts it, writes the posted record, and exits 0 with the result, with no traceback. (#237)
8. A slice that deletes an executable file with a Python shebang and no `.py` ending lists it in `touched`, as it does for a deleted `.py` file. (#234)
9. `xv boundary` for the whole repo lists the tables and surface paths it finds in an executable file with a Python shebang and no `.py` ending, as it does in a `.py` file. (#234)
10. The cleaner brief tells the cleaner to name each rule it applied by the exact title of its entry in `.xv/standards.md` or `.xv/rules.md`. (#196)
11. `xv retro counts` counts each fire under the standards or rules entry whose title it names, so the same rule over seven slices is one row with 7 fires. Every name that matches no entry is counted in one `unlisted` row. (#196)
12. The watch brief's may-not line and rule 6 in `docs/core.md` say that the watch never merges or pushes to the main line on its own judgment, and that it runs a merge or push a person decided, on their word. (#227)
13. `xv slice amend` on a closed slice sets its status back to open, so `xv run`, `xv step` and `xv pairing start` work on it again, and the slice log says it was reopened.
14. A second `xv close` after an amendment adds guide rows for the spend since the first close, with a `why` that starts with "after amendment", instead of failing on "one entry per closed slice". The rows from the first close stay as they are.
15. When `tests.structure_command` in `.xv/config.yml` is set, the test-writer step runs it after the red. When it fails, the slice goes back to the test writer with its output and no stop; the same failure on the next pass stops for the person who set the work going. (retro 2026-11-29-2, candidate 1)
16. When `tests.structure_command` is not set, nothing changes. `defaults/config.yml` shows it as a commented example.
17. There is a line in `CHANGELOG.md`.

## May ignore

- Running read-only steps without edit permission in each harness (#226, part 1); the stray-file check is enough for this slice.
- Setting tests.structure_command in this repo's own .xv/config.yml; a person does that after the merge.
- Finding a sync tool on its own; the repo sets the path.

## Recording

None. A feature starts from words.

## Log
- 2026-11-30T01:00:55+00:00 watch: slice opened by Sean Kennedy
- 2026-11-30T01:01:35+00:00 forecaster: done: Forecast sonnet 500k tokens and opus 250k tokens for 17 points over 2 rounds; wall 3000 s; shape narrow.
- 2026-11-30T01:01:35+00:00 watch: stop (budget_not_set) for originator: Sean Kennedy: set the budget from the forecast (`xv record set 2026-11-29-steps-tools budget ... --by <name>`).
- 2026-11-30T01:06:57+00:00 Sean Kennedy: set budget
- 2026-11-30T01:06:57+00:00 Sean Kennedy: answered budget_not_set: the $11 budget is good enough for starting
- 2026-11-30T01:06:57+00:00 watch: scribe: wrote settled, new_info, cause for budget_not_set as the scribe of Sean Kennedy
- 2026-11-30T01:10:22+00:00 test-writer: red: 26 tests in tests/test_steps_tools.py cover scenario points 1-16; 20 fail on the current code and 6 pass as controls
- 2026-11-30T01:10:22+00:00 watch: not-covered outcome '17' goes on to the merge: it checks CHANGELOG.md, which the config lists in tests.slice_only_files
