---
id: 2026-11-28-init-new-repo
title: "xv init fits a new repo: the Python guesses, a private repo's name, and what the brief asks (#219, #221, #76, #79, #218, #222)"
kind: feature
status: stopped
originator: Sean Kennedy
created: 2026-11-28
branch: xv/2026-11-28-init-new-repo
base: 352d2028548eba51ff3f024703e6d99f4d68afba
next: test-writer
build: none
build_shared: no
forecast: {"rows": [{"harness": "claude", "model": "sonnet", "tokens": 400000, "turns": null, "usd": 2.4, "basis": ["2026-10-27-init-no-try", "2026-11-04-promote-fields", "2026-11-27-changelog-at-merge"]}, {"harness": "claude", "model": "opus", "tokens": 250000, "turns": null, "usd": 3.0, "basis": ["2026-10-27-init-no-try", "2026-11-04-promote-fields", "2026-11-27-changelog-at-merge"]}, {"harness": "claude", "model": "haiku", "tokens": 55000, "turns": null, "usd": 0.01, "basis": ["2026-11-24-cleaner-commit", "2026-11-25-build-moves", "2026-11-25-test-remove", "2026-11-27-changelog-at-merge"]}], "wall_s": 2000, "rounds": 2, "rounds_reason": "Init detection and promote-setting slices reopened in the basis (init-no-try, changelog-at-merge), and this one has ten points across init, promote, brief, hook and CHANGELOG, so one send-back is likely.", "shape_breadth": "narrow", "shape_note": "Changes stay in init, promote config, the xv-init brief, the hook message and CHANGELOG; the brief's picture text (points 5 to 7) is what is most likely to move."}
budget: {"tokens": 1400000, "usd": 11, "set_by": "Sean Kennedy"}
red: {"files": ["tests/test_init.py"], "command": "cd tests && python3 -m unittest test_init", "failure": "AssertionError: 'python3 -m unittest discover -s tests -t .' != 'python3 -m unittest discover -s tests'", "watch_before_merge": "Run `xv init` in a repo whose tests/ has no __init__.py and see the command without `-t .`. Run it in a repo with only tools/<m>/tests/test_*.py and see that folder guessed. Run it with no gh on PATH and see include_name false with a line saying why. Read the xv-init brief's opening and step 5 aloud. The zero-modules reason is tested as a `modules_*` key in init's JSON output (for example `modules_why`); the scenario names no key, so check that wording reads well."}
wall_baseline: {"commit": "3d5efcc30d378d3327c5b5da832d5d7946529b60", "count": 104, "digest": "59e7777525b8d6eb", "file": ".xv/slices/2026-11-28-init-new-repo.wall.json"}
moved_tests: []
slice_only: [{"file": "tests/test_init.py", "test": "InitChangelogTest.test_changelog_has_an_unreleased_line_for_the_init_fixes", "why": "checks one CHANGELOG line, which has no value after the slice", "checks": "CHANGELOG.md", "accepted": true}]
wall_recommendations: []
suite: null
cleaner_commit: null
packet: null
shape_change: null
pitch_contradiction: null
spend: [{"harness": "claude", "model": "haiku", "model_id": "claude-haiku-5-5", "tokens_in": 6, "tokens_out": 6247, "cache_read": 65362, "cache_write": 50647, "tokens": 56900, "usd": 0.0139, "turns": 4, "wall_s": 29.0, "session": "21cdef76-57be-4fd5-9d7d-a9a08bd29c92", "step": "forecaster", "at": "2026-11-28T19:27:40+00:00", "exit": 0, "log": "/home/sean/Making/Personal/xv-agents/.git/xv/runs/2026-11-28-init-new-repo/01-forecaster.out"}, {"harness": "claude", "model": "sonnet", "model_id": "claude-sonnet-5-5", "tokens_in": 32, "tokens_out": 17122, "cache_read": 675502, "cache_write": 55877, "tokens": 73031, "usd": 0.4623, "turns": 19, "wall_s": 111.6, "session": "88fd442c-6e85-43e1-bfc2-cc3229b42446", "step": "test-writer", "at": "2026-11-28T19:34:22+00:00", "exit": 0, "log": "/home/sean/Making/Personal/xv-agents/.git/xv/runs/2026-11-28-init-new-repo/02-test-writer.out"}]
stops: [{"at": "2026-11-28T19:27:40+00:00", "step": "forecaster", "order": "budget_not_set", "seat": "originator", "question": "Sean Kennedy: set the budget from the forecast (`xv record set 2026-11-28-init-new-repo budget ... --by <name>`).", "answered_by": ["Sean Kennedy"], "answer": "c", "also": [], "fired_questions": [], "answered_at": "2026-11-28T19:32:29+00:00", "pick": "other", "settled": "The budget is 1,400,000 tokens and $11: double the forecast", "new_info": "none", "cause": "decision: the budget is set from the forecast with headroom", "budget_change": {"from": null, "to": {"tokens": 1400000, "usd": 11}}}, {"at": "2026-11-28T19:34:26+00:00", "step": "test-writer", "order": "unrecorded_move", "seat": "originator", "question": "The test writer changed or removed old tests or assertions in old test files that existed at the base: tests/test_init.py. Revert them, or record why the scenario forces it.", "answered_by": [], "answer": null, "also": [], "budget_seen": {"tokens": 1400000, "usd": 11, "set_by": "Sean Kennedy"}, "fired_questions": []}]
decisions: []
prototypes: []
overrides: []
checks: {"reports": [{"agent": "forecaster", "status": "done", "summary": "Forecast ~400k sonnet, ~250k opus, ~55k haiku tokens for two rounds; about $5.5 total, about 2000 s wall.", "at": "2026-11-28T19:27:40+00:00"}, {"agent": "test-writer", "status": "red", "summary": "Red tests in tests/test_init.py for init's Python guesses, shebang modules, include_name when privacy is unknown, the xv-init brief, the hooksPath message and the CHANGELOG line; 18 fail for the scenario's reasons.", "at": "2026-11-28T19:34:22+00:00"}], "forecaster": {"at": "2026-11-28T19:27:40+00:00", "wrote": [], "removal_not_made": []}, "test-writer": {"at": "2026-11-28T19:34:22+00:00", "protected_changed": [], "outside_tests": [], "red_fails": true, "red_output": "it.InitTest.test_init_writes_the_layer_and_guesses_tests_and_roots)\n----------------------------------------------------------------------\nTraceback (most recent call last):\n  File \"/home/sean/Making/Personal/xv-agents/.xv/worktrees/2026-11-28-init-new-repo/tests/test_init.py\", line 25, in test_init_writes_the_layer_and_guesses_tests_and_roots\n    self.assertFalse(config[\"promote\"][\"include_name\"], \"no gh and no remote: init cannot tell, so the name stays out\")\n    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\nAssertionError: True is not false : no gh and no remote: init cannot tell, so the name stays out\n\n----------------------------------------------------------------------\nRan 39 tests in 3.559s\n\nFAILED (failures=18)\n", "old_red_changed": ["tests/test_init.py"], "red_gaps": [], "covered_kept": [{"outcome": "1", "test": ["InitPythonGuessesTest.test_tests_without_an_init_file_get_no_top_level_flag", "InitPythonGuessesTest.test_tests_with_an_init_file_keep_the_top_level_flag"]}, {"outcome": "2", "test": ["InitPythonGuessesTest.test_tests_below_the_code_give_the_command_and_paths_for_that_folder", "InitPythonGuessesTest.test_a_nested_tests_folder_with_an_init_file_keeps_the_top_level_flag"]}, {"outcome": "3", "test": ["InitPythonGuessesTest.test_an_executable_with_a_python_shebang_and_no_extension_is_a_module", "InitPythonGuessesTest.test_a_file_that_cannot_run_or_has_no_python_shebang_is_not_a_module", "InitPythonGuessesTest.test_zero_modules_says_why", "InitPythonGuessesTest.test_a_repo_with_modules_gives_no_zero_modules_reason"]}, {"outcome": "4", "test": ["InitPrivateRepoNameTest.test_no_gh_and_no_remote_writes_false_and_says_why", "InitPrivateRepoNameTest.test_no_gh_with_a_remote_writes_false", "InitPrivateRepoNameTest.test_a_failed_gh_writes_false_and_says_why", "InitPrivateRepoNameTest.test_a_known_public_repo_keeps_true_and_says_nothing_about_it"]}, {"outcome": "5", "test": ["InitBriefTest.test_the_sharing_step_says_where_each_promote_setting_lives", "InitBriefTest.test_the_sharing_step_says_what_reads_the_settings", "InitBriefTest.test_the_sharing_step_gives_an_example_description"]}, {"outcome": "6", "test": ["InitBriefTest.test_the_brief_offers_to_leave_attribution_empty_so_the_drafter_names_itself"]}, {"outcome": "7", "test": ["InitBriefTest.test_the_picture_rules_are_in_the_outsider_read_and_the_interview"]}, {"outcome": "8", "test": ["InitBriefTest.test_the_brief_tells_the_person_to_set_up_before_xv_init", "InitBriefTest.test_the_brief_says_xv_init_with_no_git_stops", "InitNoGitTest.test_init_in_a_folder_with_no_git_stops_and_says_so"]}, {"outcome": "9", "test": ["HooksPathInsideRepoTest.test_a_hooks_path_inside_the_repo_says_the_hook_becomes_a_tracked_file", "HooksPathInsideRepoTest.test_a_hooks_path_outside_the_repo_says_nothing_about_tracking", "HooksPathInsideRepoTest.test_the_default_hooks_folder_says_nothing_about_tracking", "InitBriefTest.test_the_brief_tells_the_person_to_commit_or_exclude_the_hook_file"]}], "unreadable": [], "not_covered": [], "missed_outcomes": [], "removal_not_made": []}}
step_start: {"agent": "test-writer", "commit": "3d5efcc30d378d3327c5b5da832d5d7946529b60", "ended": true}
old_tests_to_move: [{"file": "tests/test_init.py", "test": "InitTest.test_init_writes_the_layer_and_guesses_tests_and_roots", "why": "I changed this assertion myself, as scenario 4 forces it. It was `assertTrue(config['promote']['include_name'])` and is now `assertFalse(...)`, because that repo has no gh and no remote, so init cannot tell whether it is private."}]
may_not_files_needed: []
---
# xv init fits a new repo: the Python guesses, a private repo's name, and what the brief asks (#219, #221, #76, #79, #218, #222)

## Scenario

1. On a Python repo whose `tests/` has no `__init__.py`, `xv init` guesses `python3 -m unittest discover -s tests`, without `-t .`. When `tests/` has `__init__.py`, it keeps `-t .`. (#219)
2. When there are no tests at the default paths, init looks for test files below the code, such as `tools/<module>/tests/test_*.py`. It guesses the command and `tests.paths` for the folder it finds. (#219)
3. A file that can run, has a Python shebang, and has no `.py` ending counts as a module. When the module count is 0, init says why. (#219)
4. When init cannot tell whether the repo is private (no `gh`, a failed `gh`, or no remote), it writes `promote.include_name: false` and says why. A repo init knows is public keeps `true`. (#221)
5. The `xv-init` brief says where each promote setting lives (`.xv/config.yml`) and what reads it. It gives an example description. (#79)
6. The brief offers to leave `promote.attribution` empty, so whoever drafts a learning names itself. (#79, #220)
7. The picture leaves out facts the tools force (these go in the shape), details that go stale (such as a size the shape already counts), open questions (these go to the issue tracker), and disagreements already settled. "Decisions that bind" lists only choices that had a real other option. This applies to the outsider read and to the interview. (#218)
8. The `xv-init` brief tells the person to set things up first: seed code, one passing test, a first commit. Then they run `xv init`. `xv init` in a folder with no git stops and says so. (#76)
9. When `core.hooksPath` points inside the repo, `xv wall install-hook` says the hook becomes a file in that tracked folder. The brief tells the person to commit that file or exclude it. (#222)
10. There is a line in `CHANGELOG.md`.

## May ignore

- Init starting from an empty folder (#231).
- Slice worktrees inside a folder a file-sync tool copies (#223).
- Who settles the first architecture in a repo with no code (#75).
- Test command guesses for languages other than Python.
- Repos that already ran xv init; their .xv/ stays as it is.

## Recording

None. A feature starts from words.

## Log
- 2026-11-28T19:27:11+00:00 watch: slice opened by Sean Kennedy
- 2026-11-28T19:27:40+00:00 forecaster: done: Forecast ~400k sonnet, ~250k opus, ~55k haiku tokens for two rounds; about $5.5 total, about 2000 s wall.
- 2026-11-28T19:27:40+00:00 watch: stop (budget_not_set) for originator: Sean Kennedy: set the budget from the forecast (`xv record set 2026-11-28-init-new-repo budget ... --by <name>`).
- 2026-11-28T19:32:29+00:00 Sean Kennedy: set budget
- 2026-11-28T19:32:29+00:00 Sean Kennedy: answered budget_not_set: c
- 2026-11-28T19:32:29+00:00 watch: scribe: wrote settled, new_info, cause for budget_not_set as the scribe of Sean Kennedy
- 2026-11-28T19:34:22+00:00 test-writer: red: Red tests in tests/test_init.py for init's Python guesses, shebang modules, include_name when privacy is unknown, the xv-init brief, the hooksPath message and the CHANGELOG line; 18 fail for the scenario's reasons.
- 2026-11-28T19:34:22+00:00 watch: slice-only mark on InitChangelogTest.test_changelog_has_an_unreleased_line_for_the_init_fixes accepted: it checks CHANGELOG.md, which the config lists in tests.slice_only_files
- 2026-11-28T19:34:22+00:00 watch: not-covered outcome '10' goes on to the merge: it checks CHANGELOG.md, which the config lists in tests.slice_only_files
- 2026-11-28T19:34:26+00:00 watch: stop (unrecorded_move) for originator: The test writer changed or removed old tests or assertions in old test files that existed at the base: tests/test_init.py. Revert them, or record why the scenario forces it.
