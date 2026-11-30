---
status: checked
checked_by: Sean Kennedy
generated_by: outsider read
date: 2026-10-24
---

# The shared operating picture

This picture is written one sentence per line, and a list item's extra lines line up with the item's text.

## What an outsider sees
A toolkit for running software changes through AI agents with people kept in charge.
It has two parts: prompts ("skills") for seven agents (watch, forecaster, test writer, maker, cleaner, inspector, field listener) and five person-facing skills, plus a standard-library Python CLI, `xv`, that does the checkable work: it keeps a per-change record, hashes the tests (the "wall"), computes stop conditions, and runs the agents headless or in CI.
Its stated rule is that no agent here says yes: an agent stops and hands the change to a person (README).
It is also the tool its own team uses to try XV on other repos (v0.2.0 came from one trial).
One known user so far (2026-10-24).

## Users
The people who use xv-agents directly are the team XV describes: people building software for users.
They could be a team of professionals, or a non-technical person with an idea.
Sean Kennedy sits with them.

- The seats inside a team: the person who set the work going, the two people, the chief engineer (`scripts/orders.py`, `defaults/config.yml`).
- The end users of an adopting system are indirect, reached only through the field listener (Sentry, PostHog, feedback files).

## The shape
- Runs on agent harnesses: Claude Code, opencode, Grok.
  Codex runs as a step (first run 2026-11-04, the scenario-defect eval, 6/6): the watch reads its `xv-report` from the last `agent_message` of `codex exec --json`, or, when that message has none, from the last earlier `agent_message` that has one (`record.extract_run_report`), `session_of` takes its `thread_id`, and `evals/harnesses.json` has a `codex` entry on `gpt-6.1-terra` with the sandbox off; AGENTS.md and the skills still load, so the brief is not the whole prompt.
  For Claude Code, whose `--output-format json` holds only the last message, `record.extract_run_report` reads the earlier messages from the session transcript that the result's `session_id` names (`spend.claude_transcript`, `spend.claude_session_texts`).
  Cursor reads the same skill format and has not been run (README).
  `xv init` gives Claude Code agent lines a starter Bash allow list; other harnesses' lines are left as written.
  `xv prompt` shows each Claude Code agent its own line's Bash rules as the commands it may run, with cautions: chain only listed forms, no extra flags in front, no pipe to an unlisted program.
- 27 modules, all flat Python files: `scripts/*.py` (24) and `evals/{run,grade,report}.py`.
  `.xv/boundary-all.md` shows 75 edges between them.
  `pairing` reaches `packet`, `record`, `spend`, `wall` and `xvlib`.
  `record` and `run` reach `suite`.
  `record` reaches `moves` and `wall`; `run` reaches `moves` through `record`; `moves` reaches `wall` and `xvlib`.
  `run` reaches most of the others: `agentcli`, `boundary`, `orders`, `packet`, `prompt`, `prototypes`, `record`, `retro`, `spend`, `wall` and `xvlib`.
  `orders` reaches `names`, `spend` and `xvlib`.
  `record` and `evals/report` reach `spend`.
  `record` reaches `orders`, `packet`, `moves` and `wall`.
  `names` holds `covered_name_found`, `COVERED_SEPARATOR`, `joined_unsafely`, `misses_red_form`, `red_command_form`, `MOVE_NOTE` and `move_test_name`, which `record` and `run` import.
  `orders` imports `red_command_form`.
- `bin/xv` is the only entry point.
  It maps each command name to one script and runs it.
  `init`, `slice`, `run`, `step`, `close` and `guard` all land in `run.py`, the largest script.
  `slice` also runs `xv slice rebase` (`--onto`, `--continue`, `--abort`).
- Roughly: `xvlib` is the shared base (config, git, record paths, and the shared test-name matcher `names_test`; `covered` names use `names.covered_name_found`).
  The removal check reads names with `record.test_names`, which keeps the part after the last `>`, the part after the last `::` or `#`, and the last `.` part of a dotted name.
  A part after `::` or `#` that is not a plain name cannot be read, and the check stops on it.
  For a move recorded before `--line` existed, it reads the move's assertion with `names.move_test_name`: one of `name`, `Class.name`, `Class > name`, `Class::name`, `Class#name` or `file::Class::name`, with an optional note in brackets that is not read.
  A move with a `--line` is checked by its line's text, and its assertion is not read.
  It finds names with `record.test_still_there`, which matches a name as a whole word anywhere in its file.
  `record` owns the slice record, and the build rules: `has_build`, `build_commit` and `wall_for_build`.
  `record.load` fills an empty `cleaner_commit` by finding the slice's `xv(<id>): record the cleaner's pass` commit between `base` and HEAD (`record.cleaner_pass_commit`).
  `suite` runs `tests.command` for `run` and `record`.
  `suite` also holds `failing_tests`, `own_red_names` and `in_own_red`, which `run` and `record` both import.
  `xv record offer` can put one directed edit on an option, and refuses one that does not fit its kind (`skills/watch/SKILL.md` lists the refusals).
  `xv record answer --pick` on that option makes the edit, runs the suite and the orders, and commits the file, the record and, after the inspector, the inspection report's line, in the person's name (`record.make_directed_edit`).
  Both the offer and the answer read and edit the file in the slice's worktree, wherever they are run from.
  `orders` holds the stop rules.
  After `rebase`, `orders` decides `rebase_conflict`, `rebase_dropped`, `rebase_stuck`, `rebase_suite_red` and `rebase_red_ref`; `record.apply_verdict` writes a rebase stop as it does any other, and `orders.budget_before` checks before each rebase maker run.
  On a slice from a build, `xv slice rebase` moves `refs/xv/<id>/red` onto the new base before it runs the suite, and stops with `rebase_red_ref` when the red does not apply there.
  `xv slice rebase` runs git with `merge.conflictStyle=diff3`, and keeping both sides drops a base line that the other side edited.
  A red file that both sides changed is hashed at the replayed baseline commit.
  `prompt.build` takes `part` (the rebase part of the maker's brief) and `saved` (the record from before the rebase).
  `wall.baseline` takes `keep` and `skip`, and `wall.hashes_at` hashes files at a ref.
  `shape_or_pitch` fires on `yes`, not on `accepted`; `accepted` holds only when `accepted_by` names a decision in the slice's `decisions` list with `order: shape_or_pitch` (`xv run`, `xv record packet`), and `xv inspect` always reads it as `yes`.
  `shape_wider_than_forecast` does not fire when `shape_change` is `accepted`, or when a stop of that order was answered without sending work back, at a breadth no narrower than the current one; the stop records `breadth`, and a stop with no `breadth` covers any (the answer marks a send-back `sendback`).
  `moves_to_accept` counts moves by file and assertion, except moves marked `expected` (`scripts/orders.py`).
  After every `xv step`, and after `xv record report` for any agent except a scenario on a slice from a build, `record.removals_not_made` looks in the tree for each removal the record names; `removal_not_made` then stops for the originator, naming what is still there.
  After the cleaner, that covers each accepted `slice_only` test, unless the cleaner's report lists it under `kept` with a `why`.
  On a slice from a build or a kept pick, the cleaner brief removes each build test that repeats a red test as a recorded `--slice-only` move naming the red test, and the inspector lists each removal.
  After any step, it covers each move marked `deleted` whose file is still there, and each move marked `slice_only` or `removal_named` that has a `--line`.
  For a move with a line, the check counts the line's text in the file now, and stops when the count is not lower than it was in the file at the start commit; it names the file, the line number and the text.
  The check on accepted slice-only marks finds a name as any whole word in the file, as before.
  `xv record move --slice-only` takes `--line <n>`, marks the move `removal_named`, and `--deleted` marks it `deleted`.
  `--slice-only` without `--line` is refused, as is a blank line or a number past the end of the file, and nothing is recorded; `--assertion` is a free note that nothing reads.
  The line is read from the open pairing's `start_commit`, which `xv pairing start` saves, else from `step_start`, which `xv step` saves before the agent runs, else from `HEAD`.
  `xv step` marks `step_start` ended once its checks are done, so a move between steps reads `HEAD`.
  A step that fails, also when its agent could not run, marks `step_start` ended before it fails, so a move after it reads `HEAD`.
  It reloads the record first, so anything the agent wrote with `xv record` before the failure stays.
  Two slice-only moves for the same file and line are one move.
  A move recorded before `--line` existed keeps the old name check.
  After the maker and the cleaner, `moves` compares each test file that changed since the wall baseline, or that the record already holds as expected, with the slice's base and a test file the slice added with its newest `red` commit, against `expect_moves` and `renames`.
  It records a fit as a move marked `expected`, which replaces a hand-recorded entry for the same file.
  After the inspector, `xv step` and `xv record packet` write the record's count into the packet's `expected_moves` when it is missing or differs, and the slice log says so (`packet.correct_expected_moves`).
  `expected_moves_wrong` stops for the originator only when the value is not a whole number.
  One move is recorded once.
  Two tellings that differ only in whitespace or commas are one move; `==` and `!=` stay two (`record.move_words`).
  `xv record report` for the maker and the cleaner runs the expected-move and wall checks.
  `packet.packet_checks` is the one place where `xv step` and `xv record packet` run the packet lint and the `expected_moves` count.
  It also writes a note, not a stop, naming each `.xv/picture.md` line that holds more than one sentence (`packet.crowded_picture_lines`); a second run replaces the note.
  An old note is stripped only where it starts a line (`packet.note_crowded_picture_lines`).
  When no stop blocks, `orders` also returns a send-back with seat `watch`, naming where the slice goes and the misses: `change_misses_scenario` after the inspector, `report_misses_outcome` after the test-writer step.
  `orders.verdict` also returns `next`.
  When `tests.structure_command` is set, the test-writer step runs it; a failure sends the slice back to the test writer with its output, and the same failure on the next pass stops for the originator (`structure_failed`).
  After the test-writer step, `next` is `cleaner` when the red failed on the base and passes on the build.
  The watch commits each step's work, the cleaner's too (`run.commit_step`, decision 94).
  A read-only step's files outside its own output are left uncommitted in the worktree (`run.commit_step`, `run.commit`'s `leave`).
  It makes the cleaner's commit only when a file outside `.xv/` changed; otherwise HEAD stays and the record's edits wait for the next commit.
  One function, `record.apply_verdict`, writes the stop or the send-backs, and `next`, on `xv step`, `xv run`, `xv record packet`, and `xv record answer` after a directed edit; it adds no second open stop of the same order.
  After a directed edit, `orders.verdict` does not fire the order the answer closed or any order bundled with it, `ready_to_merge` included, and the answer's `--next` stands.
  At the test-writer step, a directed edit counts the suite green when every failing test is one of the slice's own red tests.
  `record.inspector_facts` turns the inspection report into the record's fields on every path.
  `record.inspector_facts` also keeps `checks.inspector.packet_head`, the HEAD of the slice's worktree when `xv record packet` ran.
  `xv record packet` takes the packet head and the packet's path from the checkout that holds the record, whichever checkout it runs from.
  When the record names a packet whose file is there and whose head is found, the inspector's prompt is a re-pass.
  A re-pass prompt carries that packet and `git diff <packet_head>..HEAD` without `.xv/`, under `## This is a re-pass`.
  With the packet file missing or no head found, the prompt is a first pass.
  When the re-pass diff cannot run, `xv step inspector` runs no agent, writes a `repass_diff_failed` stop for the originator, and exits 10.
  `xv prompt inspector` writes no record, so on the same failure it exits 2 and gives no prompt.
  `xv step inspector` runs `agents.inspector_repass` only with a re-pass prompt, and falls back to `agents.inspector`, then `agents.default`.
  `xv step inspector` builds the re-pass section once and passes it to `prompt.build` as `repass`, so one diff picks both the prompt and the command.
  `xv inspect` always runs the inspector's first pass, with `agents.inspector`, then `agents.default`, even when the record names a packet.
  For `change_misses_scenario`, a miss is a repeat when an earlier pass sent back the same key, and the repeat stops for the originator.
  A packet whose front matter says `change_misses_scenario: no` while its `## Scenario misses` section lists a miss stops for the originator under `change_misses_scenario`, naming the disagreement.
  For `report_misses_outcome`, `orders.miss_run` counts the send-backs of the same outcome in an unbroken run of scenario reports.
  The third miss in a row stops for the originator.
  A pass that covered the outcome, an amendment (`reports_before_amend`, written by `xv slice amend`), or a person's answer ends the run.
  `xv prototype` still applies its own stop (#117).
  `wall` holds the test hash check and `red_gaps`, which lists each flag and `xv` command written in backticks in the scenario that no red file has (a command's words together, in order), except an `xv` command that is a subcommand at the slice's base (run checks this with the base's own `bin/xv <words> --help`, from `git archive`), nor a flag that the command it follows already has at the base (in its `--help` text), and a gap named in an answered `red_misses_scenario` stop that was not sent back.
  The base is read with `tarfile`.
  When the base has no `bin/xv`, the installed `xv` answers instead (`run.base_xv_dir`).
  In the CI form (`xv wall check --base`), a red file that existed at the base is covered only for the tests the slice added.
  A removed or changed line in it, other than a blank, comment or import line (matched per file type in `IMPORT_MATCHERS`), makes it unrecorded unless a recorded move names the file.
  A red file new in the slice is covered whole.
  `spend` reads harness logs and owns the one per-row token count (`row_tokens`) that the budget, the guide, the retro and the eval report use.
  `spend.slice_spend` is the count the slice budget uses: every step except the prototypes.
  `orders.budget_before` checks it before every step, `session` steps too; the after-maker check and the retro use the same count.
  `agentcli` and `prompt` build and run the agent calls.
  `agentcli.run` gives every agent CLI a closed stdin when the prompt is in argv.
  `agentcli.run` reports a working folder that is not there as gone, never as a missing agent CLI.
  When the agent ran but its run log cannot be written, `agentcli.run` raises `RanError`, which keeps the run's result.
  `boundary`, `packet` and `check` are the inspector's checks.
  `boundary` counts an executable file with a Python shebang and no extension as a module in `whole`, `graph` and `change` (`boundary.worktree_scripts`, and `boundary.ref_scripts` at a base commit).
  `packet` also holds the allowed field values (`ALLOWED`, `YES_NO`).
  `listen`, `retro`, `promote` and `prototypes` are the side loops.
  `run.close` writes `modules_touched`, from `boundary.change` against the slice's base, and `maker_sendbacks`.
  A person's answer that sends work back keeps `sendback_to: <step>`.
  A stop keeps `fired_questions`, the questions of every `red_misses_scenario` that fired with it; an answer given with `--no-test <N>` keeps `no_test`.
  `retro.reworked` finds the modules that at least `limits.rework_slices` closed, sent-back slices touched; `due` and the retro prompt both use it on slices created since the last retro.
  `retro.accept` only prints the `xv slice new --kind refactor` command for a candidate of kind `refactor`.
  `xv retro counts` counts a cleaner fire under the `.xv/standards.md` or `.xv/rules.md` entry whose title it names, and puts every other name in one `unlisted` row.
  After the test-writer step, `slice_only_marks` lists slice-only marks for the person who set the work going; they accept the marks or run `xv record unmark`.
  An answer to `slice_only_marks`, or an answer that bundles it, marks every listed mark `accepted`.
  An accepted mark is kept when the scenario runs again and is not asked about again.
  A mark whose `checks` names a file listed in `tests.slice_only_files` (default `CHANGELOG.md`) is accepted by the watch with a log line and is not asked about.
  An agent's report cannot set `accepted` on its own mark.
  The inspector's `wall_recommendations` go to the same person in `moves_to_accept`.
  A recommendation a person accepted stays on the record when the next inspector pass names no recommendation with its file and test.
  An accepted or refused mark carries to the next inspector pass only on a recommendation with the same file and test; the same test name in another file is a new, unmarked recommendation.
  A person's `--test-remove <test>` takes the inspector's advice on that test, of any kind, and removes the whole test, with its decorators, from its file.
  It uses the `test-remove` directed-edit check, commits the removal, and runs the suite.
  A named test already gone from its file is skipped.
  A named test that cannot be removed whole refuses the answer, and nothing is removed.
  When the suite is red after the removals, in any language, every removal is undone and the answer is refused, naming the failing tests.
  A repo with no `tests.command` has no suite to run, so the removal stands.
  `--accept-wall` and `--refuse-wall` are deprecated (#216) and print a warning that names the new way.
  `--accept-wall <test>` does what `--test-remove <test>` does, and `--refuse-wall <test>` does what `xv record unmark <test>` does.
  An accepted `mark slice-only` recommendation is listed in `slice_only`, and refusing it later takes it out, matched on file and test.
  A new recommendation not named is refused, and an agent's report sets neither.
  The flags take the test with its file, in the forms the coverage check takes (`file::test`, `file::Class.test`, `Class#test`, `module.Class.test`, `Class > test`).
  A bare name that two files share is refused, and the refusal names each `file::test`.
  Giving any of them on another kind of stop, or accepting and refusing one test in one answer, is refused.
  Each answered `moves_to_accept` stop keeps `accepted_wall`, which includes the `--test-remove` names, and `refused_wall`.
  `decisions` reads every slice record through `retro.records()` and counts answered stops per order: picks equal to the recommendation, `new_info: none`, and causes.
  `record.apply_report` keeps a scenario report's `old_tests_to_move` and `may_not_files_needed`, and a report without them clears them.
  `prompt` shows them to the maker only, and only the picture from `may_not_files_needed`.
  `recording` and `playwright_agents` serve the test writer.
  `install` and `adapt` handle distribution.
- Outbound calls: `evals/grade`, `boundary`, `check`, `listen`, `recording`.
  The docs add the agent CLIs, `gh`, and the fetched harness doc pages.
- `defaults/` is the starter `.xv/` that `xv init` copies into every adopting repo.
  A change there reaches every new adopter.
  `xv init` also writes a starter Claude Code `--allowedTools` list onto the default, forecaster and inspector lines, built from the test command it chose, so the written `config.yml` differs from `defaults/config.yml`.
  An `inspector_repass` line a team adds by hand gets no starter `--allowedTools` list.
  Changing the test command later does not change the list, and `xv prompt` then shows the agent that stale list as its allowed commands.
  `xv init` runs the guessed test command once to check it (`test_run` in its output).
  `xv init --no-try` skips that and prints `test_run_skipped` instead.
  The suite's `RepoCase` passes `--no-try` by default; `tests/test_init_tries.py` and the `--trial` test in `tests/test_install.py` opt out.
  `xv init` guesses `python3 -m unittest discover -s <folder>`, and adds `-t .` only when that folder has an `__init__.py` (`run.python_unittest`).
  With no `tests/` folder, it takes the folder of the first tracked `test_*.py` below the top (`run.nested_tests_folder`).
  When init cannot tell whether the repo is private (no `gh`, a failed `gh`, or no remote), it writes `promote.include_name: false` and says why in `include_name_why`.
  When it finds no module, it says why in `modules_why`.
  `worktrees:` may be a path or a block with `path`, `base`, `setup` and `teardown`; `{worktree}` is substituted already shell-quoted.
  `worktrees` (or its `path`) may start with `~`, which xv expands to the home folder, so the worktrees can live outside the repo.
- This repo's suite runs through `tests/run.py --shard i/n --jobs k` (standard library; unittest output, one process per job, each printed in turn).
  It fails, naming the file, when a `test_*.py` gives no test, and when fewer tests ran than were collected.
  So a test class that skips in `setUpClass` with `unittest.SkipTest` fails the run, because its tests never count as run.
  `.xv/config.yml` runs `--jobs 4`.
  The `tests` workflow runs four shards on each Python, eight jobs at once.
  No test class that holds tests is the base of another, and `tests/test_suite_runner.py` `NoRerunTest` guards this.
  No `.py` file under `tests/` or `scripts/` defines a top-level class or function name twice, or one method name twice in a class, and `tests/test_one_name.py` `OneNameOneDefinitionTest` guards this.
- No database.
  State is files: `.xv/slices/<id>.md` (front matter plus log), `.xv/decisions/`, `estimation.md`, `learnings.md`, `config.yml`.
  The slice record also holds `reports_before_amend`, the report count at the last amendment.
  `xv slice amend` on a closed slice sets it back to open, and the log says it was reopened.
  The slice record also holds `guide_spend`, the spend count at the last `xv close`, after that close's own forecaster run.
  A second `xv close` after an amendment writes guide rows for the spend after that count, with a `why` that starts with "after amendment", and leaves out the earlier close's own forecaster run.
  The slice record also holds `pairings`, one entry per pairing, which only `xv pairing start` and `xv pairing end` write.
  While a pairing is open, `xv step`, `xv run`, `xv close`, `xv slice rebase` and `xv record report` refuse on the slice.
  A pairing's spend row has `step: pairing` and counts in the budget.
  `xv pairing end` runs `tests.command` and writes `suite` and `checks.pairing.suite_output`.
  Each slice has a git branch `xv/<id>` and a worktree under the `worktrees` path, `.xv/worktrees/` by default.
  The branch starts from `--base`, else `worktrees.base`, else `origin/HEAD`, else HEAD.
  With `xv slice new --from <ref>` the branch starts at the build, and `base` stays the merge target.
  `xv slice new --from` sets each `.xv/` file the build changed back to the base's copy, and the slice log names each one with the build commit (`xvlib.drop_layer_edits`).
  The record holds `build` (`none`, `{kind: exploration, ref, commit}` from `xv slice new --from`, or `{kind: kept_pick, ref, variant, commit}` from `xv prototype pick --keep`) and `build_shared` (`yes` or `no`).
  `--share-build` needs `--from` on `xv slice new`, and `--keep` on `xv prototype pick`.
  A slice from a build also has a git ref, `refs/xv/<id>/red`, which holds its red at the base, and `xv close` deletes it.
  The slice also has `refs/xv/<id>/red-landed`, the last red ref commit that landed on the slice branch, and `xv close` deletes it too.
  It moves after each pick that lands, so a later conflict does not pick that commit again (`run.land_scratch`).
  `xv slice rebase` moves it with the red ref (`run.move_red_ref`).
  The record keeps the build's commit in `build.commit`, so the slice still finds the build when its ref is deleted.
  In session mode, `xv record report <id> test-writer -` runs `scripts/run.py land-test-writer` in a subprocess, which lands the red, runs it at the base and on the build, takes the wall baseline at the base, and drops the checkout.
  `bin/xv` does not route `land-test-writer`.
  `xv slice new` refuses a base without a committed `.xv/config.yml`, `pitch.md` and `picture.md`.
  The worktree's own config, from the base, gives `worktrees.setup`, which runs before the forecaster, and `worktrees.teardown`, which runs at close.
  Both run under `tests.timeout`, and a timed-out command keeps its output.
  A prototype slice's record holds `prototype_budgets`, one budget for each of a, b and c, in the shape of `budget` and free to differ; a variant's spend counts only against its own budget.
  A variant has run out when its spend, before the start or after its own run, reaches its budget.
  The others still run, and then `prototype_budget_spent` stops for the originator, naming each variant that ran out and its spend.
  `prototype_budget_spent` and `prototypes_ready` also name each variant that did not finish, with its error.
  `prototypes_ready` says the pick may be thrown away or kept as the build.
  The originator answers a budget raise alone; a pick, `none` included, is for two people unless the repo runs solo.
  A variant has finished when it has a recording and did not run out.
  A second `xv prototype start` reruns every variant that has not finished, from HEAD, on what is left of its budget, and keeps the finished ones.
  Each variant's git setup (worktree remove, branch delete, worktree add) runs one at a time under a lock in `prototypes`; the agents still run together.
  A variant whose setup or run raises any error is recorded with no recording and with its `error`, so it has not finished and a second start reruns it.
  A variant whose agent ran before the error keeps that run's spend and session, and the spend counts against its own budget, so a second start gives it only what is left (#121).
  An agent whose output is not text raises before `agentcli.run` has a result, so that variant keeps no spend.
  The error goes into its section of the side-by-side file and the slice log.
  A variant with an `error` cannot be picked, and the refusal says its setup or run failed.
  A new `--axis` keeps none.
  A variant that ran out cannot be picked.
  `xv prototype pick --keep` merges the pick's branch onto the slice branch as the build, and the record says `build: {kind: kept_pick, ref, variant, commit}`; the other two are removed.
  The pick, with or without `--keep`, refuses a missing `--scenario-file` before it changes anything, so the slice branch, the record and all three prototypes, their worktrees and their branches stay as they were.
  A `--keep` pick commits the variant's uncommitted work onto the variant's own branch before it merges, so a pick refused for a conflict outside `.xv/` leaves the record and the slice branch as they were but moves that variant's branch tip.
  The build's edits to `.xv/` are dropped and named in the log, except the pick's own prototypes folder.
  `xv prototype start` refuses once `kind` is not `prototype`.
  `xv close` deletes a kept pick's branch, never a `--from` ref.
  After the maker, a test-writer step checks the red in a temporary detached worktree at `pre_maker_commit`, saved before the maker's first run, with the red files copied from HEAD and `worktrees.setup` run first; in a slice from a build, it runs in the scratch checkout at the base instead.
  In that case, files that were already uncommitted in the slice worktree before the step do not count against the test writer's `outside_tests` check (`run.pre_step`, `run.post_step`).
  In a slice from a build, the test writer runs in a temporary detached worktree that starts at the tip of `refs/xv/<id>/red` when the base is an ancestor of that tip, and at the base otherwise.
  Unless the build is shared, the agent's record copy has `build: none`, `branch` set to the base, no `prototypes` and no `prototype_sessions`, and no commit that is not an ancestor of the base.
  The red runs there, and the wall baseline is hashed there.
  Its commit moves the ref.
  Every commit on the ref that the slice branch lacks is then cherry-picked onto the slice branch, even on a pass that makes no new commit, so a red that an earlier pass could not land lands once its conflict is cleared.
  Before any landing, a commit counts as already on the branch when its author time, subject and changed files match one there (`run.land_scratch`).
  After a landing, every red ref commit after `refs/xv/<id>/red-landed` is a candidate, and none is dropped by that match.
  When a pick conflicts and later picks remain, the watch lands the net change of the remaining picks as one commit (`run.land_as_one_change`).
  It stops with `red_conflicts_with_build` for the originator only when that change does not apply either.
  A landing that does not apply changes nothing, so uncommitted work in the slice worktree stays (`run.land_as_one_change`).
  The red then runs on the build, and the maker's prompt names the tests that fail.
  A session test-writer step makes that checkout and names it.
  The next `xv step test-writer` or `xv close` drops a checkout that no report landed.
  A red command joined at the top level by anything but `&&` (`;`, `||`, `|`, `&` or a new line, outside quotes) is not run and not kept as the slice's red; the test-writer step stops for the originator (`red_command_joined`), and `next` stays `test-writer`, so the test writer rewrites it with `&&`.
  `xv record report` applies the same rule in session mode, with or without a build (`record.cmd_report`).
  When `tests.red_command` names a form, such as `cd tests && python3 -m unittest {modules}`, a red command that does not fit it is not run and not kept.
  The first miss sends the slice back to the test writer with no stop; the same miss on the next pass stops for the originator (`red_command_form`).
  With no form set, nothing is checked (`names.misses_red_form`).
  A red that fails before any test runs (exit 126 or 127, a runner's own words that a file could not load or no tests were found, or a general error name with no real failing test) stops the test-writer step for the originator (`red_cannot_run`), and `next` stays `test-writer`.
  After the test-writer step, `red_misses_scenario` stops for the originator before the maker when the report lists a `not_covered` outcome, when `red_gaps` lists anything, or when the check cannot read its input: no `## Scenario` heading, `covered` or `not_covered` missing or not a list, `covered` empty, or with an item whose `test` is not one name, a list of non-empty strings, or a string joined with `,` or `;`, or a `covered` name that matches no whole word in any red file.
  In a slice from a build, the coverage check and the flags check read each red file from the red ref, and read every file that any red on the ref changed (`run.red_file_texts`).
  A `not_covered` outcome is settled by an earlier answered stop that did not send the slice back, when that stop is `red_misses_scenario` or the answer bundled `red_misses_scenario`.
  Every `red_misses_scenario` question that fired with such a stop counts (`fired_questions`).
  A `not_covered` outcome whose `checks` names only files listed in `tests.slice_only_files` (a string or a non-empty list of exact paths) does not stop (`run.checks_only_listed_files`).
  A missing, empty or non-string `checks`, or one that names any other file, still stops.
  The watch writes a log line naming each outcome that went through this way and its files, on the agent path and on the session-mode landing (`run.log_listed_outcomes`).
  The test writer brief tells the test writer to name `checks` on each `not_covered` outcome, and its report block shows `checks` on the item.
  The inspector reads those log lines and says in the inspection report whether the file change is there and in the right place.
  An outcome that starts with a number matches by that number, so "7", "7. A line" and "7. A line." are one outcome (`run.settled_outcome_numbers`).
  An answer that names an outcome with `xv record answer --no-test <N>` settles N, even when it sends the slice back; the flag repeats.
  `--no-test` refuses a number or words that name no outcome in the open stop, and the refusal lists the stop's outcomes (`record.outcome_named`).
  A number matches an outcome's leading number; words match an outcome's words, ignoring case and a final full stop.
  Words settle an unnumbered outcome for later passes (`run.settled_outcome_words`).
  On a later scenario pass, the coverage kept from earlier passes (`checks.scenario.covered_kept`) is added to the report's `covered` before the check, except when the record's `next` is `maker` (a pass that went on to the maker ends the run), so an empty `covered` does not stop when something was kept; each kept name is checked again against the red files.
  A kept entry is dropped when this pass covers the same outcome number and a kept test name is in no red file (`run.with_kept_covered`).
  A record written before the rename keeps its kept outcomes under `covers_kept`, and the check reads them when `covered_kept` is empty or missing (`scripts/run.py:1119`).
  A `covered` name whose last part is a test that the cleaner removed by a recorded `--slice-only` move does not stop.
  The test is found as a whole word in the move's `line_text`, or, for a move recorded before `--line`, read from its assertion with `names.move_test_name`.
  A `covered` name may start with a red file's path or module and is split by `::`, `.`, `#`, `/` or ` > `; it matches when each part after the path is a whole word in that red file, in order (`names.covered_name_found`); a name whose test part is empty stops, and the stop names the name that does not match.
  A numbered outcome of the scenario or an amendment that is in neither `covered` nor `not_covered` sends the slice back to the test writer (`xv step` and `xv run` compute this).
  The match ignores backticks, `*` and `_` in both the scenario's outcome and the report's (`run.norm`).
  The send-back lists each missed outcome as `<number>. <text>`, a form the check accepts, and says every outcome goes in on each pass.
  A `covered` outcome that is a number, or starts with one, covers the outcome of the scenario or of an amendment with that number, whatever words follow.
  When two outcomes share a number, the number covers only the first one; a later one needs its own words (`run.missed_outcomes`).
  After the test-writer step, `unrecorded_move` stops for the originator before the maker when any test file that existed at the base, under `tests.paths` or in the red, lost or changed a line other than a blank, comment or import, unless a recorded move names the file.
  In a slice from a build, a test file the build only added lines to is not unrecorded; a line the build changed or removed at the base still stops.
  In a slice from a build, the question names the old test files the build changed or removed as the build's, not the test writer's, measured from the base to the build's commit.
  It lists the test writer's own changes apart from them, measured from the build's commit to the tree, and a file both changed is in both lists (`checks.old_red_changed_build`, `checks.old_red_changed`).
  A line the build added that the maker or the cleaner later changes or removes stops too, measured from the build's commit (`wall.check`).
  An answered `unrecorded_move` stop records each file's content (`blobs`), and the same content does not stop again.
  The maker and the cleaner record a move in their own names (`--by maker`, `--by cleaner`).
  The test writer records none: it says what it moved in its report, and the stop puts it before the person.
  A person's name reaches the record only through an answer at a stop (#93), or through a move recorded while their pairing is open.
  A directed test edit records a move with `by` set to the person, through that answer (#132).
  Any step that stops, other than at `ready_to_merge`, or ends with no report keeps `next` on itself.
  So a `--resume` answer must name `--next`, and it must carry `settled` when `--next` is the stop's saved step or an earlier one, or when the pick is `other`, except for stops raised before their work started: `setup_failed` saved at step `setup`, a prototype stop other than `prototypes_ready` and `prototype_budget_spent`, and the `budget_spent` stop that `xv step` marks `pre_step`, answered with `--next` that step (#82, #84).
  `xv record stop` takes `--step`, as `xv step` saves one.
  A decision file and its `decisions` entry keep `settled` with the person's words.
  An answer to `ready_to_merge` also writes a decision.
  A decision's `who` is a list (an old record may hold a string).
  A rebase in progress keeps its notes in the git dir as `xv-rebase-<id>.json`: the stops, spend, budget and named commits from before it began.
  At a stop, the saved stops and budget are written over the tree's copy of the record.
  On finish they go into the record; on abort, spend, answered stops and a budget set during the stop are written back.
  The rebase maker's brief reads the record at the old head, with the stops, budget and log lines from the rebase applied.
  After an error mid-rebase, `--continue` and `--abort` read the notes' stops and budget.
  A staged record is put back before `--continue`.
  Leftover conflict markers stop as `rebase_stuck` before staging.
  A refactor slice's test-writer step runs no agent until the scenario is amended.
  It runs the suite, and `suite_not_green_at_start` stops for the originator unless the suite is green.
  After an amend, the test writer writes a red as on a feature slice, and only the amendment's outcomes need `covered` or `not_covered`.
- Surfaces: the `xv` CLI, `skills/*/SKILL.md`, three GitHub Actions examples in `ci/github/`, and `.github/workflows/` (tests, weekly drift check).
- `evals/` holds a small "pantry" fixture app, scenarios, and recorded runs on three harnesses.

## Names
- "Originator" and "the person who set the work going" mean the same seat; the record names that person in `originator` (`set_by` before #185; a budget's `set_by` still names who set the budget).
  Someone other than the `originator` may answer an `originator` stop, so a teammate can pick up the work; `answered_by` records who (#62).
- "Slice" is the unit of change.
  "Record" is the slice file.
  "The inspection report" is the inspector's output, and "the field report" the field listener's; "packet" stays the word for either one where people decide on it, and in commands (`xv packet lint`, `xv record packet`), file names (`<id>.packet.md`, `packet-<date>.md`) and record fields (`packet`, `packet_head`).
  `expected_moves` in a packet's front matter is the record's count of expected moves.
- "The wall" is the test hash check.
  "The shape" means the system's structure, but also "shape change" in a packet.
  Both senses are used.
  `shape_change` is `yes`, `no` or `accepted`; `pitch_contradiction` is `yes` or `no` (#85).
  `change_misses_scenario` is `yes` or `no` and optional; a missing one reads as `no` (#96, renamed in #185).
- A record or packet written before #185 is read under the new names (`xvlib.upgrade_names`, called by `split_front_matter`); saving it writes the new names.
- A record written before #168 that holds `scenario` or `guardian` as a step (in `next`, `checks`, `reports`, `step_start`, stops, spend, pairings or moved tests) is read under the new step names in the same place, with a warning that names #204.
  `xvlib.upgrade_config`, called by `load_config`, reads `agents.guardian`, `agents.guardian_repass`, `agents.scenario`, `agents.listener` and `listener:` the same way, and `xv step`, `xv prompt`, `xv orders --after`, `--next`, `--step` and `xv guard` take the old names, each with the warning.
- A pairing is the person who set the work going working on a slice with the watch's own session, from an open stop or a send-back to a resume step.
  A test written or changed in a pairing is not blind.
- The shape conversation opens on a shape change, and before and after a burst.
  A stall (`repeated_failure`, `diff_growing`) is not a shape conversation; it puts four choices to the person who set the work going: continue, reshape the slice, raise the budget, or bring in a second person (#86).
- The maker and the test writer read the picture and pull its binding decisions; they do not edit it, with one exception: the maker may edit `.xv/picture.md` only when the scenario report names it in `may_not_files_needed`.
  No other protected file is exempt (`run.post_step`).
  The inspector lists the edit.
  The rebase maker may not edit a test file or `.xv/picture.md`: on a conflict replay such an edit stops with `rebase_conflict`, and on a replay with no conflict it stops with `rebase_conflict` too.
  The edit is left uncommitted in the worktree, and the question says `--continue` keeps it and `git checkout -- <file>` drops it.
  For a file the maker added, the question names `rm <file>` or `git rm -f <file>` and says `git status` shows it and `git diff` does not (`orders.drop_edit`).
  The watch edits it only when a person directs it, in its own commit naming that person.
  This is not a directed `doc` edit, because that kind refuses `.xv/`.
  Accepting a picture change is a person's (#88, #68, #90).
- "Picture" is `.xv/picture.md`; the inspection report carries a "boundary diagram".
  These are different things.
- "Skill" and "agent" are used almost interchangeably.
  A skill is the file.
  An agent is a fresh context running it.
- Hyphen means skill and space means command (`xv-init` and `xv init`).
  The README states this.
- "Seat": `originator`, `two_people`, `chief_engineer`.
  `watch` is the seat on a send-back the watch made itself; no person fills it.
- `maker_sendbacks` is the larger of two counts: the maker's spend rows minus one, and the stops answered "sent back to the maker" or with `sendback_to: maker`.
  A maker run inside `xv slice rebase` counts too (Sean, 2026-11-05).
- "Tokens" in a budget, forecast, guide row or retro means input + output + cache write, with no cache reads, since 2026-10-26 (#28).
  Guide rows from before then counted cache reads and are not rewritten.
  A forecast adds a slice's "after amendment" guide rows to that slice's earlier rows with the same harness and model, so an amended slice counts as one slice.
- "The budget" is the slice budget and covers every step after the pick.
  "Prototype budgets" are the per-variant ones (2026-10-27, #34, #36).
- `settled` is what an answer made true, written by the watch as the person's scribe; the person's words stay in `answer`.
  An offer is the numbered options the watch puts on an open stop (`xv record offer`), each with the `settled` text it would record (2026-10-29, #80).
  An option may carry one directed edit (#132).
- A build of the person's own is a way to Build to find out: a build made with an agent outside XV.
  A slice opens from it with `--from`, and the record calls it `kind: exploration`.

## Where the code and the docs disagree
Settled with Sean on 2026-10-24.
The code is right in each case; the README is behind.
- README line 38 says the method has not run on a real change; 0.2.0 came from a real init, and a first slice is running in a trial repo.
  The Status section was brought up to date by slice 2026-10-24-readme-drift.
- The README's generated block is written from https://xtremevibing.com/map/ by `bin/publish-readme.py` in seanpk/xtremevibing.com.
  Edit it there, not here.

## Questions an outsider would ask
Answered by Sean on 2026-10-24.
- Run under XV? Yes, from 2026-10-24.
- Harnesses: Sean mostly uses Claude Code.
  Any harness that reads skills must stay possible.
- `evals/results/runs/` belongs in the repo: the runs are evidence for the evals.
- Who triages learning issues on this repo: Sean.
- Who decides: a one-person team (`seats.two_people: solo`), Sean as chief engineer.

## Vision
Through use, xv-agents is becoming the set of agents that help teams vibe with discipline: hold XV's values, adhere to its principles, and easily implement its practices.
At the same time, the shared learnings from people and teams using xv-agents will help XV itself get better.

## Decisions that bind
Drafted from the repo's docs; Sean cut and added on 2026-10-24.

1. A change to a brief, a may-not list, a standing order, or a check an agent is judged by needs two people and a line in `CHANGELOG.md`.
   (`CHANGELOG.md`, opening)
2. Each skill is in the open Agent Skills format, for any harness, and each brief works as the whole prompt of a fresh context.
   (`README.md:3`, `docs/briefs.md`)
3. The scripts are Python 3.10 or later, standard library only.
   `bin/xv` is the one entry point.
   (`README.md:200`, `docs/decisions.md` 3)
4. Learnings travel as issues on this repo.
   Adopt an open learning before inventing one.
   No count of sightings triggers a pull request; two people decide.
   (`docs/positions.md`)
5. Nothing is posted in public without a person's approval.
   (`docs/positions.md`)
6. Dollars are recorded only where a harness reports them, never estimated.
   (`docs/decisions.md` 19, 48)
7. Agent run logs stay local and are never committed.
   (`docs/decisions.md` 17)
8. In docs read on GitHub, file references are relative Markdown links.
   (commit `a242c96`)
9. Records and front matter are YAML whose values are JSON, so every file is valid YAML.
   The config parser fails loudly on what it cannot read.
   (`docs/decisions.md` 1, 2)
10. The standing orders all live in `scripts/orders.py`, a pure function of the record and the config.
    A stop raised because an action failed (`setup_failed`, `axis_not_named`) is not a standing order; the command that failed raises it, or `orders` raises it from what the record says failed.
    (`docs/decisions.md` 10, 11)
11. Exit codes are a contract with CI: 10 a person must act, 0 nothing left, 2 an error or a refusal.
    (`docs/decisions.md` 12)
12. A check whose input is broken or that cannot run stops for a person; it never passes.
    A red that cannot run is not a failing red: the test-writer step stops for the person who set the work going.
    Read-only agents are checked, not trusted.
    (`docs/decisions.md` 13, 51, 78)
13. Every brief opens with Own the result, ends with its may-not list, what it writes to the record, and when to stop, and points to files rather than restating them.
    (`docs/briefs.md`, "Every brief")
14. A version that renames anything in `.xv/` carries its upgrade steps in `CHANGELOG.md`.
    (`docs/decisions.md` 74)
15. Python 3.10 through 3.13 are supported; CI tests both.
    (`.github/workflows/tests.yml`)

The builder's other choices are in [`docs/decisions.md`](../docs/decisions.md); they do not bind on their own.

## In motion
Nothing (2026-10-24).
Sean and Claude work on this repo one change at a time.

## Runtime budgets
None yet (2026-10-24).
Set them when use shows one is needed.
