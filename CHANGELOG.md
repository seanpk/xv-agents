# Changelog

Every change to a brief, a may-not list, a standing order, or a check an agent is judged by, with who agreed it. A change to an agent is Decide from evidence: two people, written down short. A version line without two names is a draft.

## 0.6.9, 2026-11-30

- Docs only; no brief, may-not list, standing order or check changed.
  - The README installs from a release tag and upgrades by checking out the next one, so a person gets a release and its patches, not the next version's work on `main`.
  - `RELEASING.md` says how a release is cut, and how a patch reaches a release line, such as `release/0.6`, while `main` holds the next version.

## 0.6.8, 2026-11-29

- A test of a brief, a may-not line, or a rule in `docs/core.md` stays on the wall (#246, decided by Sean Kennedy).
  - The test writer brief says such a test is never `slice_only`, and that "a reworded doc item" is a note for people only, such as a README line or the header of `.xv/estimation.md`.
  - Before, the brief called any reworded doc item slice-only, which disagreed with `.xv/rules.md`, so five slices stopped on `slice_only_marks` for a question whose answer was known.
  - It moves no position on xtremevibing.com.
- Steps, setup and tools leave the record right (#226, #230, #229, #223, #237, #234, #196, #227, decided by Sean Kennedy).
  - A read-only step (the forecaster or the inspector) that leaves a stray file stops with `read_only_changed`, and the file is not committed.
  - `xv pairing end` runs the suite and writes the result and its output to the record.
  - `xv record packet` writes the record's count into the packet's `expected_moves` when it is missing or differs, and the log says so.
  - `worktrees` may start with `~`; `defaults/config.yml` shows such a path as a commented example.
  - `xv promote post` posts a draft with no local entry.
  - A deleted or whole-repo Python script with no `.py` ending is read by `xv boundary`.
  - The cleaner names a rule by the exact title of its entry; `xv retro counts` counts by that title and puts every other name in one `unlisted` row.
  - The watch never merges or pushes to the main line on its own judgment; it runs a merge or push a person decided, on their word (the watch brief's may-not line and rule 6 in `docs/core.md`). It still never approves.
  - `xv slice amend` reopens a closed slice, and a second `xv close` adds guide rows "after amendment".
  - The forecaster brief and the estimation guide's header say a slice's "after amendment" rows add to its earlier rows for the same harness and model, so an amended slice counts as one slice.
  - `tests.structure_command` runs after the red; a failure goes back to the test writer once with no stop, and the same failure on the next pass stops.
  - It moves no position on xtremevibing.com.

## 0.6.7, 2026-11-29

- The red lands without stops a person must wave through (#225, #224, #232, #209, #238, decided by Sean Kennedy).
  - A kept `covered` entry is dropped when a later pass covers the same outcome number with a test no red file has.
  - `xv record answer --no-test` refuses a number or words that no outcome in the open stop has, and lists the outcomes. Words settle an outcome that has no number.
  - A red ref whose passes conflict one at a time with the build lands as one change from the base, and a later pass lands too.
  - A commit that landed is not picked again after a later conflict: the last landed tip is kept in `refs/xv/<id>/red-landed`, which `xv close` deletes.
  - A landing that does not apply leaves uncommitted work in the slice worktree alone.
  - A red command that misses `tests.red_command` goes back to the test writer once with no stop, and the same miss on the next pass stops. `defaults/config.yml` shows the setting as a commented example.
  - The cleaner removes each build test that repeats a red test as a recorded slice-only move naming the red test, and the inspector lists each removal.
  - It moves no position on xtremevibing.com.

## 0.6.6, 2026-11-29

- `xv init` fits a new repo, and the `xv-init` brief says more (#219, #221, #76, #79, #218, #222, decided by Sean Kennedy).
  - Init guesses `python3 -m unittest discover -s tests` and adds `-t .` only when `tests/` has an `__init__.py`; with no tests at the default paths it looks for `test_*.py` below the code and guesses that folder's command and `tests.paths`.
  - An executable file with a Python shebang and no extension counts as a module, and a count of 0 says why in `modules_why`.
  - An executable file with a Python shebang and no extension is a module in every boundary diagram too, so a slice that changes one shows it.
  - When init cannot tell whether the repo is private it writes `promote.include_name: false` and says why in `include_name_why`.
  - The brief says where each promote setting lives and what reads it, gives an example description, offers an empty `promote.attribution`, tells the person to seed code, add one passing test and make a first commit before `xv init`, and holds the picture to what the tools do not force, what does not go stale, and choices with a real other option, in the outsider read and the interview.
  - `xv wall install-hook` says the hook becomes a tracked file when `core.hooksPath` is inside the repo, and the brief says to commit or exclude it.
  - It moves no position on xtremevibing.com.

- A slice-only `not_covered` outcome is checked at the merge, not stopped at the red (#214, decided by Sean Kennedy).
  - A `not_covered` outcome whose `checks` name only files the config lists in `tests.slice_only_files` no longer stops with `red_misses_scenario`; any other `checks` value (missing, empty, the wrong type, or a file off the list) still stops.
  - The test writer brief tells the test writer to name `checks` on each `not_covered` outcome.
  - The watch writes a log line naming each outcome that went through this way and its files, in an agent step and in a session-mode landing.
  - The inspector brief reads each such outcome on its `checks` and says whether the file change is in the right place.
  - It moves no position on xtremevibing.com.

## 0.6.5, 2026-11-27

- `xv record answer --test-remove <test>` takes the inspector's advice on a test and removes the test from its file (#202, decided by Sean Kennedy).
  - It works for each kind of wall recommendation (`remove`, `mark slice-only` and `stay off the wall`), removes the whole test with its decorators, commits the removal and runs the suite.
  - A test already gone from its file is skipped.
  - A test that cannot be removed whole refuses the answer, and nothing is removed.
  - When the suite is red after the removals, in any language, every removal is undone and the answer is refused, naming the failing tests; before, such an answer closed the stop with no stop.
  - A repo with no `tests.command` has no suite to run, so the removal stands.
  - `--accept-wall` and `--refuse-wall` still work, with a warning that names the new way and #216.
  - The inspector brief names `--test-remove`.
  - The 15 tests that earlier slices accepted for removal, and that were still in their files, are removed.
  - It moves no position on xtremevibing.com.

## 0.6.4, 2026-11-25

- A step that fails because the agent could not run marks its `step_start` ended (#202, decided by Sean Kennedy).
  - When the agent CLI is missing or the worktree is gone, the record's `step_start` is marked ended as it is after a step that ran, so a slice-only move recorded after that failed step reads its line from `HEAD`, not from the failed step's start.
  - It moves no position on xtremevibing.com.

## 0.6.3, 2026-11-25

- In a slice from a build, the test writer's `unrecorded_move` stop names the build's changes to old tests apart from its own (#210, decided by Sean Kennedy).
  - The question lists the old test files the build changed or removed as the build's ("not the test writer"), and the test writer's own changes in a separate list; a file both changed is in both, and a file with a recorded move is in neither.
  - A slice with no build, or a build that changed no old test, stops as before.
  - It moves no position on xtremevibing.com.

## 0.6.2, 2026-11-24

- A settled not-covered outcome does not stop again (#205, decided by Sean Kennedy).
  - An outcome that a person settled in an answer that did not send the slice back, to a `red_misses_scenario` stop or to another stop that bundled it, is matched by its number on later passes, so "7", "7.
  - A line in CHANGELOG.md" and "7.
  - A line in CHANGELOG.md." are one outcome.
  - An answer that sends the slice back settles an outcome only when it names it with the new `xv record answer --no-test <N>` (the flag repeats, and refuses a value with no outcome number); a send-back without it still stops again.
  - The watch brief says to pass `--no-test`.
  - It moves no position on xtremevibing.com.

## 0.6.1, 2026-11-24

- The watch commits the cleaner's work (#206, decided by Sean Kennedy).
  - The cleaner's brief says to leave its changes uncommitted and puts "Commit, merge, or push" in its may-not list, as the maker's has; the watch commits them after its checks as `xv(<id>): record the cleaner's pass`, and `cleaner_commit` names that commit (empty when the cleaner changed nothing).
  - The brief's report has no `commit` field, and a report that still sends one is not refused.
  - It adds decision 94 and moves no position on xtremevibing.com.

## 0.6.0, 2026-11-23

- The agents carry the names on the method pages (#168, decided by Sean Kennedy).
  - The scenario agent is the test writer (`skills/test-writer`, the step `test-writer`, `agents.test-writer`), the guardian is the inspector (`skills/inspector`, the step `inspector`, `agents.inspector` and `agents.inspector_repass`, `xv inspect --base <ref>` in place of `xv guard`, and `ci/github/xv-inspector.yml`), and the listener is the field listener (`skills/field-listener`, `field_listener:` in `.xv/config.yml`; `xv listen` keeps its name).
  - In the briefs and the docs the guardian's packet is the inspection report and the listener's is the field report; "packet" stays in the commands, file names, record fields and packet headings, and for a report people decide on.
  - No brief opens with "An agent may stop.
  - It may not decide." any more, and the boundary picture is the boundary diagram.
  - The old names still work until #204 drops them, each with a one-line warning that names the new name and #204: `xv step scenario` and `xv step guardian`, `xv guard`, `agents.guardian`, `agents.guardian_repass`, `agents.scenario`, `agents.listener` and `listener:`, and an open slice record that holds an old step name; a closed or abandoned record reads its old names silently, since nothing writes it again.
  - `xv install` links the new skill folders and removes the links it made under the old names, and `xv adapt` removes the files it wrote under them.
  - The order a stopped agent raises is `test_writer_stopped` or `inspector_stopped` (was `scenario_stopped`, `guardian_stopped`), and the heading an inspection report gets for a directed edit is `## Directed edits after the inspector`.
  - To upgrade, see the README's upgrade notes.
- A slice-only removal names its line, and the check reads the tree (decided by Sean Kennedy).
  - `xv record move --slice-only` takes `--line <n>`, the line where the removed test starts in the file at the commit where the step (or pairing) began, and refuses a blank line or a number past the end; `--assertion` is a free note that nothing reads.
  - After a step the removal check counts that line's text in the file now and stops with `removal_not_made`, naming the file, the line number and the text, when the count is not lower.
  - `xv step` saves `step_start` and `xv pairing start` saves `start_commit`, so a removal committed before its move is recorded is taken.
  - Two slice-only moves for one file and line are one move.
  - The cleaner's brief says how to give the line, and the watch brief lists the stop for `change_misses_scenario: no` with a miss listed.
  - It moves no position on xtremevibing.com.

## 0.5.2, 2026-11-19

- Wall marks are kept by file and test (#190, decided by Sean Kennedy).
  - A wall recommendation a person accepted or refused on an earlier guardian pass keeps its mark only when the next pass names the same file and the same test; the same test name in another file is a new, unmarked recommendation.
  - In `xv step`, the budget stop and the `repass_diff_failed` stop share one piece of code, with the same record entry, log line, message and exit.
  - It moves no position on xtremevibing.com.

## 0.5.1, 2026-11-19

- The removal check reads only names it can find (#193, decided by Sean Kennedy).
  - `xv record move --slice-only` takes an `--assertion` only in the form of a test's name (`name`, `Class.name`, `Class > name`, `Class::name`, `Class#name` or `file::Class::name`), with an optional note in brackets after it, and refuses any other text and records nothing.
  - After a step the removal check looks for exactly that name, without its note, never reads a sentence for a name, and stops a move it cannot read with "the test name could not be read".
  - A packet whose front matter says `change_misses_scenario: no` while its `## Scenario misses` section lists a miss stops for the person who set the work going.
  - The cleaner's brief says what the note for a slice-only removal is.
  - It moves no position on xtremevibing.com.

## 0.5.0, 2026-11-18

Twenty-seven changes, most from this repo's own slices; refactor slices (#15) and rebasing a slice (#20) come from a trial on a large Rails and TypeScript app, and starting from a build (#113) from a call with a developer who builds with agents. A slice can start from a build, be a refactor, or be rebased; a person can pair with the watch; the checks stop less often for no reason, and check more of what an agent reports.

- The test suite runs in half the time (#192, decided by Sean Kennedy).
  - The fixture's API server polled for its shutdown every 0.5 seconds, so each of its four API tests waited half a second for nothing, and every xv step that ran the fixture suite paid that three times; it now polls every 0.01 seconds.
  - `tests/run.py` with no `--jobs` runs as many processes as the machine has cores, `.xv/config.yml` runs it that way, and `XV_TEST_JOBS=n` caps the processes at n so a person can keep cores free; CI keeps two jobs per shard.
  - On a 32-core machine `python3 tests/run.py --jobs 4` went from 4m01s to 1m49s, and `python3 tests/run.py` takes 35s.
  - The prototype tests' fake agent sleeps 1 second (was 2) and its fake git 0.1 (was 0.3), and the recording test waits until its server answers instead of half a second: `test_prototypes` runs in 37s one test at a time, from 68s.
  - It changes no brief and moves no position on xtremevibing.com.
- What an agent reports is checked against the tree (#183, decided by Sean Kennedy).
  - After the cleaner, an accepted slice-only test still in its file stops the step with `removal_not_made` for the person who set the work going, naming the file and the test, unless the cleaner's report lists it under `kept` with a why; after any step, a recorded move marked `--slice-only` or `--deleted` whose test or file is still there stops it the same way.
  - A step whose last message has no `xv-report` block reads the last block of the whole run, through the harness's reader, before it stops with `no_report`; for Claude Code that is the session transcript, found by the result's `session_id`.
  - The check finds a test by its name anywhere in its file (a `def`, an `it("…")` title, a `Class > test` name) and a name it cannot read stops with `removal_not_made`; it runs on `xv record report` too, so `session` steps are checked.
  - The cleaner's brief asks for the `kept` list.
  - It moves no position on xtremevibing.com.
- A slice from a build sees its own red (#182, decided by Sean Kennedy).
  - A scenario pass lands every commit on the red ref the slice branch lacks, even when it makes no new commit, so a red whose cherry-pick aborted on an earlier pass lands once the conflict is cleared; a conflict still stops with `red_conflicts_with_build`.
  - The coverage check and the flags checks read each red file as the red ref has it, and the coverage check finds a test in any red the slice has had.
  - A `covered` entry may name an amendment's outcome by its number, unless an earlier outcome already has that number.
  - It moves no position on xtremevibing.com.
- A guardian re-pass is short, and a forecast prices rounds (#178, decided by Sean Kennedy).
  - After a pairing or a send-back, the guardian's prompt carries its own earlier packet and only the diff made after that packet's commit, and the five checks stay; `agents.guardian_repass` in `.xv/config.yml` is a whole command list for that re-pass (absent, it runs `agents.guardian`, then `agents.default`), and the first pass never uses it.
  - A step is a re-pass only when the packet file is there and its head is found; `xv guard` in CI always runs a first pass.
  - When the re-pass diff cannot run, `xv step guardian` runs no agent, writes a `repass_diff_failed` stop for the originator and exits 10; `xv prompt guardian` exits 2.
  - A wall recommendation a person accepted stays on the record after the next guardian pass.
  - The forecaster's brief asks for the number of rounds (passes through the agents) with its reason, kept in the forecast beside the budget, says to include the forecaster's own spend, and names a pairing or a send-back as a cause of a gap at close; the forecaster's prompt lists the forecaster among the agents.
  - It changes the guardian's prompt, the forecaster's brief and the config.
  - It moves no position on xtremevibing.com.
- Report, record and stop names say what they hold (#185, decided by Sean Kennedy).
  - A numbered line of a scenario or an amendment is an outcome, not a point: the report key `item` is `outcome`, the check `missed_points` is `missed_outcomes`, and the stop `red_misses_point` is `report_misses_outcome`.
  - The packet and record field `scenario_miss` is `change_misses_scenario` (and so is its stop); `old_tests_forced` is `old_tests_to_move`; `may_not_files` is `may_not_files_needed`; `set_by` is `originator`; `amended_at_report` is `reports_before_amend`; the red's `watch_first_green` is `watch_before_merge`; the forecast's `keys`, `shape` and `breadth` are `rows`, `shape_breadth` and `shape_note`; `send_back`, `sent_back` and `sent_back_to` are `sendback` and `sendback_to`; the guardian report's `moved_tests` count is `moved_tests_count`; the stops `accept_moves` and `read_only_broken` are `moves_to_accept` and `read_only_changed`; the check `red_joined` is `red_joined_unsafely`, and the stop it fires is `red_command_joined`.
  - Every agent brief, the standing orders, the README and the slice-record doc show the new names.
  - A record or packet written before the rename is still read under the new names (`xvlib.upgrade_names`), so the forecaster's history, `xv retro counts`, `xv record show` and an open slice that resumes keep working.
  - Old slice records, decision files, eval results and docs/decisions.md keep the old names.
  - It changes the briefs, the checks and the standing orders; it moves no position on xtremevibing.com.
  - Upgrade `xv` in every checkout of the repo before you resume a slice: a record this version saves uses the new names, and an older `xv` cannot read them.
- The covers check reads as what it is (#184, decided by Sean Kennedy).
  - The scenario agent's report names its field `covered` (was `covers`), the record keeps the kept points under `checks.scenario.covered_kept` (was `covers_kept`; a record written before the rename keeps its points when it resumes), the code names become `with_kept_covered`, `covered_names`, `covered_name_found` and `COVERED_SEPARATOR`, and the briefs and README say "coverage check".
  - `not_covered` keeps its name.
  - No position on xtremevibing.com moves.
- A person can pair with the watch (#146, #175, decided by Sean Kennedy).
  - `xv pairing start <id> --by <name> --why <why> [--session <reader>:<id or file>]` answers an open stop or send-back for the person who set the work going and opens a `pairings` entry; while it is open `xv step`, `xv run`, `xv close`, `xv slice rebase` and `xv record report` refuse, and the watch's brief lets it do work only inside a pairing, in commits starting `pairing (<name> with <agent>):`.
  - `xv pairing end --next maker|cleaner|guardian|scenario` refuses while an old test changed in the pairing has no recorded move, adds a spend row (step `pairing`) cut to the pairing window, and the packet and the guardian's prompt name the tests that are not blind.
  - This changes the watch's may-not list: it does no agent's work outside a pairing.
  - No position on xtremevibing.com moves.
  - Decision 93.
- A prototype pick can be kept as the build its slice starts from (#117).
  - `xv prototype pick --keep [--share-build]` merges the pick's branch onto the slice branch and records `build: {kind: kept_pick, ...}`, and the slice runs as one from a build: the red is written blind at the base.
  - Decision 92 replaces 71.
  - A build's edits to `.xv/` are dropped and named in the slice log, for a kept pick and for `xv slice new --from`.
  - After a pick, `xv prototype start` refuses; `xv close` deletes a kept pick's branch, never a `--from` ref.
  - The `prototypes_ready` and `prototype_budget_spent` stops name each variant that did not finish, with its error, and `prototypes_ready` says the pick may be thrown away or kept.
  - The prototype brief no longer says the version is discarded and does not say it may be kept; the watch and xv-slice skills say Build to find out.
  - Decided by Sean, solo.
  - It moves no position on xtremevibing.com.
- Retro fixes (#172, #174).
  - On a slice from a build, a test file the build only added lines to is not an unrecorded move; a line the build changed or removed at the base still stops, and so does a later change or removal of a build-added test by the maker or the cleaner.
  - `xv record move --slice-only` keeps its gate, so a test not in `slice_only` stays a plain move (#173 dropped).
  - A `not_covered` item a person answered at a `red_misses_scenario` stop does not stop again on a later pass, unless that answer sent the slice back.
  - The scenario brief says a red that fails only on the build is reported without a stop, and to run the red command in the foreground, to its end, before the report.
  - Decided by Sean, solo.
  - It moves no position on xtremevibing.com.
- Tool fixes from v0.5's gaps (#147, #148, #154).
  - A session-mode scenario report lands the red through `scripts/run.py land-scenario`; a build's commit is kept in the record; a red joined with `;`, `||`, `|`, `&` or a newline is not kept; `refs/xv/<id>/red` is dropped on close; a rebase question says how to drop a new test file; `--accept-wall` and `--refuse-wall` take `file::test`; a red file main also changed keeps the slice's edits in the wall hash; a directed CHANGELOG edit replaces its old line after a rebase; `tests/run.py` names a test file that gives no test; the cleaner reports `brief:` steps; one move told twice is recorded once; `xv slice new` checks its paths first and `--ignore` can repeat.
  - Decided by Sean, solo.
  - It moves no position on xtremevibing.com.
- A red that cannot run stops the slice, and an answered stop stays answered (#141, #143, #151).
  - The new stop `red_cannot_run`, in `scripts/orders.py`, goes to the person who set the work going when the red command exits 126 or 127, prints a runner's own words that a test file could not load or no tests were found (the 11 runners `failing_tests` reads), or prints a general error name with no real failing test; `next` stays `scenario`.
  - An answer that bundles `slice_only_marks` accepts the slice-only marks, and after a directed edit the stop the answer closed, and any bundled with it, `ready_to_merge` included, does not fire again; the answer's `--next` stands.
  - Decision 12 in the picture names a red that cannot run.
  - Decided by Sean, solo.
  - It moves no position on xtremevibing.com.
- The picture is written one sentence per line, and a list item's extra lines line up with the item's text (two spaces after `-`, three after `1.`, four after `10.`).
  - The guardian, maker, watch and `xv-init` briefs state the rule, and `xv record packet` and `xv step` add a note to the packet naming each `.xv/picture.md` line that holds more than one sentence (a full stop and a space before a capital letter, outside backticks; a list marker such as `1.` does not count); it is a note, not a stop.
  - `.xv/picture.md` was rewrapped with the same words.
  - Decided by Sean, solo.
  - It moves no position on xtremevibing.com.
- A missed scenario point goes back with text the check accepts, and stops a person only on a real stall.
  - The send-back gives each missed point as the `item` to put in `covers` or `not_covered` and says every point of the scenario and its amendments goes in on each pass; the coverage check ignores backticks, `*` and `_` in both the point and the item; the `red_misses_point` trigger stops the person who set the work going only on the third miss of the same point in a row, and a send-back from before an amendment, a person's answer, or a pass that covered the point does not count.
  - Decided by Sean, solo.
  - It moves no position on xtremevibing.com.
- A stop option can carry a directed edit the person approves word for word (#132).
  - `xv record offer <id> --option T --settles S --edit <file> --old <text> --new <text> --kind changelog|test-rename|test-remove|doc` puts it on the option; the offer refuses an edit whose old text is not in the file exactly once, whose kind does not fit the file, a rename that changes more than the test's name, and a removal whose new text is not empty.
  - It also refuses a `doc` edit in a file under `.xv/` or a `SKILL.md`, a `changelog` or `doc` edit that holds a blank line, a test kind on `setUp` or a helper, a removal that is not a whole test (it takes the test's decorators with it, and one that leaves a decorator above is refused), a rename whose old name also appears elsewhere in the file, and a rename to a name the file already uses.
  - The offer and the answer both work in the slice's worktree, wherever they are run from.
  - The suite run moves to `scripts/suite.py`, which `record` and `run` both import.
  - `xv record answer --pick <n>` on that option makes exactly that edit in its own commit, which names the person who directed it, records a test edit as a move in the person's name, renames a renamed test in `slice_only` and `wall_recommendations`, runs the suite and `xv orders`, and adds a line under `## Directed edits after the guardian` in the packet, in the same commit, when the guardian has run.
  - The watch's brief states the rule (the person approved every word, the edit changes no behavior, the watch never words a change itself), and its may-not line admits only this edit.
  - Decided by Sean, solo.
  - It moves no position on xtremevibing.com.
- A retro is due when the same code needs rework (#114).
  - A closed slice's record keeps `modules_touched` and `maker_sendbacks`; `xv retro due` gives a reason when `limits.rework_slices` (default 3, 0 is off) closed slices since the last retro touched one module and each went back to the maker.
  - The retro brief names the module and asks for a candidate of `kind: refactor`; `xv retro accept` on it prints the `xv slice new --kind refactor` step and opens no slice.
  - Decided by Sean, solo.
  - It moves no position on xtremevibing.com.
- The same checks stop less often again (#120, #136, #140).
  - A flag in backticks is not raised when the `xv` command it follows already has that flag at the slice's base; in a repo whose base holds no xv source, the checks use the installed `xv`, and the base is read with Python's `tarfile`.
  - `tests.slice_only_files` in `.xv/config.yml` and `defaults/config.yml` lists the files whose slice-only marks are accepted with no stop, by default `CHANGELOG.md`; the scenario agent's report names the file each slice-only test checks (`checks`), and a mark on any other file still stops.
  - A `covers` name for a slice-only test the cleaner removed, as the record shows, does not stop the slice as a removed test.
  - Decided by Sean, solo.
  - It moves no position on xtremevibing.com.
- The checks after the scenario step stop less often for no reason (#120, #136, #140).
  - A `covers` name may start with a red file's path and be split by `::`, `.`, `#`, `/` or ` > `; it matches when each part after the path is a whole name in that red file, in order (`tests/test_x.py::Case::test_y`, `CaseTest#test_y`, `TestX/sub`, `x.test.js > Case > does y`).
  - A `red_gaps` name a person accepted at a stop is not raised again on that slice.
  - `wall.red_gaps` does not raise an `xv` command that is already a subcommand at the slice's base; a new flag, or a command that does not exist at the base, is still raised.
  - After a send-back the coverage from earlier passes stays: an empty `covers` does not stop the slice, and each kept name must still name a test.
  - After `xv slice amend` on a refactor slice only the amendment's points need `covers` or `not_covered`.
  - The scenario brief says each red test sets every stand-in setting its result depends on, and does not rely on a default.
  - Decided by Sean, solo.
  - It moves no position on xtremevibing.com.
- The guardian brief gives `mark slice-only` as the exact `recommend` value for a test that should be marked slice-only (#136, decided by Sean Kennedy); `xv record answer --refuse-wall` takes a test accepted earlier out of `slice_only`, matching on the file and the test.
  - No position on xtremevibing.com moves.
- Accepted answers and the rebase record stay right (#120, #136, #138).
  - `shape_wider_than_forecast` keeps the breadth it was accepted at and fires again when a later pass reports a wider shape; accepting a "mark slice-only" recommendation at `accept_moves` lists the test in `slice_only`, so the cleaner removes it; `xv record report` and `xv record packet` run the move and packet checks `xv step` runs, so `unrecorded_move` and `expected_moves_wrong` fire on the session path too; `scripts/moves.py` compares a test file the slice added with the file as the scenario step left it.
  - In `xv slice rebase`, the maker's brief reads the record with the answers given at a rebase stop; a maker edit to a test file or `.xv/picture.md` on a replay with no conflict stops with `rebase_conflict`, and the question names the maker's edit, not a conflict; `--continue` and `--abort` read the stops and budget of the record of truth after an error mid-rebase, and the slice log keeps the stop and answer lines written mid-rebase; a record the person staged is not committed into the replayed commit, and a conflict marker the maker left stops the rebase as `rebase_stuck` before `git add -A`.
  - Decided by Sean, solo.
  - It moves no position on xtremevibing.com.
- A slice can start from a build that already exists (#113).
  - `xv slice new --from <ref>` starts the slice branch at the build, keeps `base` as the branch it merges into, and records `build: {kind: exploration, ref}` and `build_shared`; `--share-build` names the build to the scenario agent as a reference only, and is refused without `--from`.
  - The scenario agent runs in a checkout at `base` and its red is cherry-picked onto the slice branch; the red must fail on the base, then runs on the build: a failing test goes to the maker as a miss with no stop, and a red that passes sends the slice to the cleaner with no maker.
  - The wall baseline hashes the test files at the base.
  - The `xv-slice` skill writes the scenario from what runs when there is a build, and offers a prototype slice or an exploration when the scenario will not settle; the `watch` skill says the same offer may be made at a stop after the scenario step, before the maker runs; the scenario agent's prompt names the build only with `--share-build`.
  - The red the scenario agent writes at the base is kept on `refs/xv/<id>/red`, and each later pass starts from it; `xv slice rebase` moves that ref onto the new base.
  - New stops: `red_conflicts_with_build` and `rebase_red_ref`, in `scripts/orders.py`.
  - Decided by Sean, solo.
  - It moves no position on xtremevibing.com.
- `xv slice rebase` brings a slice up to date with its base (#20).
  - It adds four standing orders in `scripts/orders.py`, `rebase_conflict`, `rebase_dropped`, `rebase_stuck` and `rebase_suite_red`, each for the person who set the work going, and a rebase part of the maker's brief (`skills/maker/rebase.md`) with its own may-not lines: the maker resolves a conflict in any file but a test file or `.xv/picture.md`, looks for changes in the new base that break the slice, and stops on what it cannot fix.
  - Decided by Sean, solo.
  - It moves no position on xtremevibing.com.
- A slice kind for refactors, and test moves a person expects (#15).
  - `xv slice new --kind refactor` opens a slice whose scenario step writes no red: it runs the suite, stops if it is not green, and otherwise records that as the oracle.
  - The maker's brief for it lifts "no refactor, no rename" for what the scenario names and sends a latent bug to `xv slice amend`.
  - `--expect-moves imports,renames` and `--rename Old=New` name the test changes the person expects; `scripts/moves.py` compares each moved test file after the maker and the cleaner, records a move that fits, and `accept_moves` does not count it.
  - Any other move still stops.
  - The packet's front matter has `expected_moves: <n>`, and the check after the guardian lists a packet problem, and the slice stops with `expected_moves_wrong` for the person who set the work going, when it is missing or differs from the record.
  - An amend on a refactor slice goes to the scenario agent for a red; a refactor slice with no amendment still writes none.
  - `scripts/moves.py` compares with the slice's base, so an expected move stays recorded while the file differs from base.
  - The `xv-slice` skill offers `--kind refactor`, `--expect-moves` and `--rename`.
  - New stops: `suite_not_green_at_start` and `expected_moves_wrong`, in `scripts/orders.py`.
  - Decided by Sean, solo.
  - It moves no position on xtremevibing.com.
- A number in a `covers` item names only the scenario's own point; the scenario brief says an amendment's point is named in its own words (#125).
  - `xv retro run` writes to `.xv/retro/<date>-2.md`, then `-3`, when `<date>.md` exists, and its counts file takes the same name (#130).
  - `skills/xv-retro/SKILL.md` and the `xv retro run` help text say a same-day run writes `<date>-2.md`, `<date>-3.md` and so on.
  - Decided by Sean, solo.
  - It moves no position on xtremevibing.com.
- The test suite runs each test once, in parallel (#131).
  - `tests/run.py --shard i/n --jobs k` runs one shard of the suite in k processes; `.xv/config.yml` runs it with `--jobs 4`, and the `tests` CI workflow runs four shards as a matrix on both Pythons.
  - A test class that held tests no longer serves as the base of others, so no test is collected twice.
  - The maker and cleaner briefs say to run the red command or the touched test files while working and the whole suite once before the report.
  - Decided by Sean, solo.
  - It moves no position on xtremevibing.com.
- `xv retro accept` adds a sighting to a named Open entry (`sighting of:`) and refuses an unknown title (#108); it writes no empty `from:` or `miss:` on a standard or rule, and the field readers in `check.py` and `promote.py` stop at an empty value (#49).
  - A sighting on an Open entry with no `from:` line adds one.
  - The retro brief and `skills/xv-retro/SKILL.md` tell the retro to mark a candidate with `sighting of:`.
  - Decided by Sean, solo.
  - It moves no position on xtremevibing.com.
- The scenario agent catches more before the maker starts (#119, with #110 and #111).
  - The scenario brief marks a test that only checks a one-time wording change (a README line, a version pin, a reworded doc item) slice-only; its report names each old test the red forces to change and each may-not file the red needs changed, and asks a red case for each way a value can be wrong (missing, empty, wrong type, off the list), with a case where a read-only agent claims what only a person may give.
  - The maker may change a named old test, and from the may-not list only `.xv/picture.md` when the report names it, and records the move; the guardian lists those changes in the packet.
  - Each amendment the watch drafts names four things (the exact test name, where it is checked, when it applies and what it does not cover, and any may-not line or binding decision it loosens).
  - A `covers` item may name a point by number: `"1"`, or an item that starts with the number.
  - Decided by Sean, solo.
  - It moves no position on xtremevibing.com.
- Every stop rule is decided in `scripts/orders.py` (#105, with #103, #84, #99, #109).
  - A repeated scenario miss is read from the record alone, and `xv step`, `xv run`, `xv record packet` and the session path leave the same verdict: one function applies what `orders` returns, including where `next` goes.
  - A shape the person accepted does not stop again as `shape_wider_than_forecast`; `accept_moves` counts moves, not record entries; a slice-only mark the person accepted is not asked about again; one move is recorded once; the pre-step `budget_spent` stop and `prototype_budget_spent` follow the `--settled` rule; a new decision writes `who` as a list.
  - A test fails when the docs miss an allowed value of `shape_change` or `pitch_contradiction`.
  - Decided by Sean, solo.
  - It moves no position on xtremevibing.com.

## 0.4.1, 2026-11-02

One change from this repo's own slices, run by the watch and decided by Sean solo: the briefs lead with Own the result, as the README and the method do since 2026-10-31.

- Own the result opens each brief.
  - The 15 brief openers say "Own the result: even when agents write all of the code, a person is responsible for what it does." before the stop line, and the "The one rule:" label is gone; the stop line, "An agent may stop.
  - It may not decide.", stays.
  - This changes every brief's opener and moves no rule; the CI example pins and README mentions move to `v0.4.1`.
  - The watch's opener drops "A person is responsible for every change, including one made entirely by agents.", which Own the result now says.
  - Sean decided it, solo (#107).
  - It moves no position on xtremevibing.com.

## 0.4.0, 2026-10-30

Nine changes from this repo's own slices, each run by the watch and decided by Sean solo. The center is #80: a stop now keeps what was decided, not only the words of the answer, so the next agent acts on it and `xv decisions` can count it. Around it: a slice that misses its own scenario, or a decision that binds, goes back without a stop (#96); a red that leaves part of the scenario untested stops before the maker (#64, #92); a person sees which tests stay on the wall (#87, #89); and the stops and briefs say what the method says since 2026-10-29 (#85, #86, #88, #90). `xv record answer --resume` now needs `--next`, and `--settled` when the answer sends work back; the release notes say how to upgrade.

- A stop keeps the decision, not only the answer.
  - `xv record offer` puts the options, each with the `settled` text it would record and whether it amends the scenario, and the watch's pick, on the open stop; `xv record answer` takes `--pick`, `--settled`, `--new-info`, `--cause`, `--why` and `--bundle`, and the stop keeps the person's words, the pick, `settled`, `new_info`, `cause`, a budget change and the bundle.
  - `xv prompt` gives the next agent `settled`, not the raw answer.
  - `xv decisions [--since <date>]` counts stops per order, picks taken, `new_info` none and causes.
  - The watch's brief uses `offer` and stops writing "Settled at" paragraphs into the scenario; an amending decision goes through `xv slice amend`.
  - The scenario brief says to write the form `settled` names (a lint rule, a script) or stop, not swap in a test.
  - A step that stops or ends with no report keeps `next` on that step.
  - `xv record answer --resume` needs `--next`, so every answer says where the slice goes; `--settled` is required only when `--next` sends the work back (to the step that stopped or an earlier one) or the pick is `other`.
  - The decision record and the `decisions` list keep `settled` with the person's words.
  - A stop seated `originator` may be answered by a name other than `set_by`.
  - This changes two briefs and a standing order's effect; Sean decided it, solo (#80, #62, #42, #73).
  - It moves no position on xtremevibing.com.
- Some stops need no `--settled` when the answer moves the slice forward.
  - A stop raised before its work started takes any `--next` without `--settled`: `setup_failed` saved at step `setup`, a prototype stop other than `prototypes_ready`, and a `budget_spent` stop raised before its step ran, answered with `--next` that step.
  - `setup_failed` raised after the scenario step, the `prototypes_ready` pick and the `budget_spent` stop raised after the maker left the suite red keep the rule.
  - `xv record stop` takes `--step`.
  - This changes the watch's brief and a check; Sean decided it, solo (#82).
  - It moves no position on xtremevibing.com.
- A slice that misses its own scenario, or a decision that binds, goes back without a stop.
  - The guardian's packet gains `scenario_miss: yes|no` (optional; a packet without it reads as `no`) and a `## Scenario misses` section: each miss names the scenario point (an amendment counts) or the binding decision number it breaks, its evidence, and `to: maker` or `to: scenario`; `xv packet lint` moves a miss with no point, decision or evidence out of the section, and with none left `scenario_miss` reads as `no`.
  - When it is `yes` and no shape or pitch stop fires, the slice goes back to the maker, or to the scenario agent when the red does not cover the line, and `accept_moves` and `ready_to_merge` do not fire on that pass.
  - After the scenario step, a numbered point of the scenario or an amendment that is in neither `covers` nor `not_covered` sends the slice back to the scenario agent; a point in `not_covered` still stops.
  - The watch records each send-back with the misses, `xv prompt` gives them to the next agent as it gives `settled`, and `xv decisions` counts them under `scenario_miss` and `red_misses_point`.
  - The same miss on the next pass, a miss marked `amend: yes`, or a spent budget stops for the person who set the work going.
  - The packet template shows `shape_change` as `yes`, `no` or `accepted` with `accepted_by`, and `scenario_miss`.
  - The `unrecorded_move` question and the matching setup message say "old test files that existed at the base", not "red files".
  - This changes two standing orders, a check, and the guardian's and the watch's briefs; Sean decided it, solo (#96, #102).
  - It moves no position on xtremevibing.com.
- A red that leaves part of the scenario untested stops before the maker.
  - The scenario agent's report gains `covers` (each item the scenario names, with its test) and `not_covered` (each item it did not cover, with why); an item in `not_covered` stops the slice for the person who set the work going.
  - After the scenario step a check, `wall.red_gaps`, lists every flag and `xv` command in backticks in the scenario, amendments included, that no red file has (a command's words must appear together, in order), and stops the slice the same way.
  - The check never passes on input it cannot read: a record with no `## Scenario` heading, or a report whose `covers` or `not_covered` is missing, not a list, or (for `covers`) empty or naming no test, stops the slice too.
  - So does a `covers` item whose test is in no red file; the test must match a whole test name, not part of a longer one.
  - This changes the scenario brief and adds a check; Sean decided it, solo (#64, retro candidate 1 of 2026-10-29).
  - It moves no position on xtremevibing.com.
- A `covers` item in the scenario report may name more than one test.
  - Its `test` may be one name or a list; a string joining names with `,` or `;` is read as that list; a name written `Class.test_name` or `file::test_name` matches only when both parts do, and a dotted name with a module in front matches only when that module is a red file with that class and test.
  - A list item that is not a non-empty string, or a name whose test part is empty, stops the slice.
  - Each name must match a whole test name in a red file, and the stop names the one that does not.
  - The scenario brief's report example shows the list form.
  - This changes the scenario brief and a check; Sean decided it, solo (#92).
- The stops, the briefs and the picture say what the method says (#85, #86, #88, #68, #90), decided by Sean Kennedy.
  - A packet may set `shape_change: accepted` for a shape a decision record on the slice already accepted, and `shape_or_pitch` fires on `yes`, not on `accepted`.
  - The stall stops (`repeated_failure`, `diff_growing`) name the stall and four choices (continue, reshape the slice, raise the budget, bring in a second person) instead of "the shape conversation opens".
  - `accept_moves` says the guardian proposes a change to the picture.
  - The maker and the scenario agent may read `.xv/picture.md` and not edit it; the watch may edit the picture when a person directs it, in its own commit naming that person.
  - Moves no position on xtremevibing.com.
- A person sees which tests stay on the wall and which leave it.
  - After the scenario step, a new standing order, `slice_only_marks`, stops for the person who set the work going when the scenario report marks tests slice-only: it lists each with the agent's reason, and the person accepts the marks or unmarks a test so it joins the wall and the cleaner keeps it; a slice with no marks adds no stop.
  - The guardian has a fifth check, the wall, recommending that a slice-only test stay off the wall, that a new unmarked test not join it, and that a test on the wall before the slice be removed; the packet has a fifth section, the recommendations reach the person in `accept_moves` (not two people), and the record's `wall_recommendations` keeps which they accepted.
  - The places that said four checks say five.
  - This adds a standing order and changes a brief and the packet template; Sean decided it, solo (#87, #89).
  - It moves no position on xtremevibing.com.
- An agent records a test move in its own name.
  - The maker brief says to record a move with `--by maker`, as the cleaner's already says `--by cleaner`; a person's name is written on the record only by a person's answer at a stop.
  - The scenario brief names no `--by`: a settled answer may force a change to an old assertion, and the agent says so in its report, and the scenario agent never records a move itself: the scenario step stops with `unrecorded_move` before the maker when any test file that existed at the base lost or changed old code.
  - This changes two briefs and a check; Sean decided it, solo (#93).
  - It moves no position on xtremevibing.com.
- The slice skill's read-back is the full scenario and its "may ignore" lines, written in the message to the person, not only a path to a file.
  - This changes a skill; Sean decided it, solo (#95).

## 0.3.1, 2026-10-28

Three changes from this repo's own slices, each run by the watch and decided by Sean solo: the wall reads old tests in a red file (#53), a prototype that runs out of budget comes back to a person (#55), and `xv init --no-try`, which the suite uses to run in about 80 seconds instead of 130 (#38). The last one changes no brief, standing order or check, so it has no line below.

- The wall sees old tests in a red file.
  - A red file that existed at the base is covered only for the tests the slice added: a changed or deleted line in it is `unrecorded` in the CI form (`xv wall check --base`) unless a recorded move names the file.
  - A red file new in the slice is covered whole, as before.
  - A blank, comment or import line changed or removed there is not a move; import lines are matched per file type in one table (`IMPORT_MATCHERS` in `scripts/wall.py`), a line that only contains the word `require` counts, and a file type with no matchers skips only blank and comment lines.
  - The slice's own run makes the same comparison after the scenario step and stops for the person who set the work going (`unrecorded_move`) before the maker runs; when that check cannot run (no `base` in the record, or the wall module cannot load) the slice stops with `setup_failed` instead of passing.
  - This changes a check; Sean decided it, solo ([#53](https://github.com/seanpk/xv-agents/issues/53)).
- A prototype that runs out of budget comes back to a person.
  - When a variant has spent its own budget, the others still run, and then `prototype_budget_spent` stops for the person who set the work going, naming each variant that ran out and what it spent.
  - They raise that variant's budget and run `xv prototype start` again, pick a variant that finished, or pick `none`; a variant that ran out cannot be picked, and when all three ran out `none` is the only pick.
  - A variant that passes its budget during its run counts as ran out too.
  - A variant has finished only when it has a recording and did not run out: a second start runs every variant that has not finished, on its raised budget, and keeps the finished ones with their worktrees, recordings and side-by-side rows; a start with a new `--axis` keeps none.
  - The stop words a run-out during the run apart from a variant that was not run, says to answer it before starting again, and says a budget raise is answered by the person who set the work going alone while a pick, `none` included, is for two people unless the repo runs solo.
  - `prototype_budgets_not_set` is raised by the rule in `scripts/orders.py` before any variant runs; `xv prototype start` no longer words its own copy.
  - This changes standing orders; Sean decided it, solo ([#55](https://github.com/seanpk/xv-agents/issues/55)).

## 0.3.0, 2026-10-27

The first changes from slices: this repo's own, each run by the watch and decided by Sean solo, and the first trial slices on a large existing Rails and TypeScript app, reported in issues. Built by Claude (Opus 5.5, with Haiku, Sonnet and Opus agents in each slice) on Sean Kennedy's direction of 2026-10-25 to 2026-10-27. Every brief, check and standing order change below was decided by one person; none has yet been agreed by two.

- A red that runs several test runners fails when any of them fails.
  - The scenario brief says to join the runners in `red.command` with `&&`, never `;`, `||`, `|`, `&` or a new line, and a command joined with a top-level `;`, `||`, `|`, `&` or newline (outside quotes) is not run and is not kept as the slice's red: the scenario step ends in the `scenario_stopped` stop for the person who set the work going, naming the command and saying to use `&&`, and `next` stays `scenario`, so answering the stop sends the work back to the scenario agent.
  - This changes a brief and a check; Sean decided it, solo ([#51](https://github.com/seanpk/xv-agents/issues/51)).
- The budget caps the whole slice, red or green.
  - Before each step, the watch compares the slice's spend, every step but the prototypes, with the budget.
  - A Claude step gets `--max-budget-usd` set to the dollars left and `--max-turns` set to the turns left.
  - When dollars, tokens or turns are used up, the step does not run, and `budget_spent` stops for the person who set the budget, whatever the suite says; `session` steps get the same check.
  - The after-maker check and the retro's overrun count use the same count.
  - A prototype slice takes one budget per variant, `xv record set <id> prototype_budgets '{"a": {...}, "b": {...}, "c": {...}}' --by <name>`, free to differ: each variant is capped at its own budget less its own spend, a variant that has spent it stops alone and the log and the side-by-side file say so, and `prototype_budgets_not_set` stops the slice until they are set.
  - The watch's stop table says so.
  - This changes standing orders and a brief; Sean decided it, solo ([#34](https://github.com/seanpk/xv-agents/issues/34), [#36](https://github.com/seanpk/xv-agents/issues/36)).
- A scenario run after the maker no longer costs the person needless stops.
  - Its report gives the whole red, every red file and one command for all of them (scenario brief step 7), and the record adds its files to `red.files` instead of replacing them.
  - The slice keeps the commit from before the maker's first run (`pre_maker_commit`, saved once), and the after-maker check runs the red against it, in a temporary worktree that runs `worktrees.setup` first; a failing setup there is the `setup_failed` stop, raised by `orders`.
  - A `--slice-only` move keeps its marker only for a test on the record's `slice_only` list, matched by file and test name exactly; any other move fires `accept_moves`.
  - This changes a brief, a check and a standing order; Sean decided it, solo ([#44](https://github.com/seanpk/xv-agents/issues/44)).
- `xv prompt` gives each agent a list of the shell commands it may run, read from the Bash rules in that agent's own `--allowedTools` in `.xv/config.yml` (its line, or the default line), with three cautions: chain commands only when every part is a listed form, add no flags in front of a listed form, and pipe to no unlisted program.
  - A rule in the `Bash(cmd:*)` or `Bash(cmd *)` form is listed as the plain command.
  - A line with no `--allowedTools`, or a harness other than Claude Code, gets no list.
  - This changes what every agent is given; Sean decided it, solo ([#48](https://github.com/seanpk/xv-agents/issues/48)).
- `xv boundary` tries the importing file's own folder first only when that folder has no `__init__.py`, so a bare import inside a package resolves the way Python does and flat scripts are unchanged.
  - This changes a check the guardian reads; Sean decided it, solo ([#26](https://github.com/seanpk/xv-agents/issues/26)).
  - This changes one of the guardian's checks; Sean decided it, solo ([#26](https://github.com/seanpk/xv-agents/issues/26)).
- Tests a slice leaves behind fit the layout and do not go stale.
  - The scenario brief asks for new tests in the existing test file for the code under test, and a new file only when none exists.
  - The scenario agent reports `slice_only` tests, ones that only prove the slice did its job, and the record keeps them.
  - After green, the cleaner removes each one as a recorded move marked `--slice-only`, unless it finds a reason to keep it, and `accept_moves` does not fire for those moves.
  - The packet lists the removed tests on one line and names each kept one with the reason.
  - `xv record move` takes `--to <path>`, `--deleted` (the whole file is gone) and `--slice-only`, and a move of a red file updates `red.files` and `red.command`, including a bare module name; `red.command` is null when no red file is left.
  - This changes three briefs, the packet template and a standing order; Sean decided it, solo ([#17](https://github.com/seanpk/xv-agents/issues/17)).
- A spend item's `tokens`, and so the budget's token cap, the forecast, new estimation guide rows and the retro's forecast check, count input, output and cache-write tokens, not cache reads; the four raw counts are still kept.
  - One count everywhere.
  - This changes a standing order's measure; Sean decided it, solo ([#28](https://github.com/seanpk/xv-agents/issues/28)).
- `xv slice new` starts the branch from `--base <ref>`, else `worktrees.base`, else the remote's default branch (`origin/HEAD`), else HEAD.
  - `worktrees:` in `.xv/config.yml` may be a block with `setup` and `teardown` commands; setup runs in the new worktree before the forecaster, and a non-zero exit is a new `setup_failed` stop for the person who set the work going, quoting the command's last lines.
  - Both read the worktree's own config, from the base, and run under `tests.timeout`; a timed-out command keeps its last output.
  - `{worktree}` is substituted already shell-quoted.
  - Teardown runs when the slice closes, and `xv check` lists both.
  - `xv slice new` refuses a base with no committed `.xv/config.yml`, `pitch.md` and `picture.md`, and says to push `.xv/` or pass `--base HEAD`.
  - This adds a stop; Sean decided it, solo ([#27](https://github.com/seanpk/xv-agents/issues/27)).
- The maker's and the cleaner's briefs say green means the suite command exited 0, and the `cleaner_broke_suite` and budget stops quote the first failing step of the whole suite output, kept in the record before its 800-character tail is cut.
  - Two briefs and two stop questions changed; Sean decided it, solo ([#19](https://github.com/seanpk/xv-agents/issues/19)).
- After a person answers a stop, `xv prompt` gives the next agent that answer word for word, under its own heading.
  - `xv slice amend <id> --by <name> --scenario-file <file>` adds to a slice's scenario with the date and the name, clears the red, and sends the slice back to the scenario agent.
  - This changes what every agent is given; Sean decided it, solo ([#18](https://github.com/seanpk/xv-agents/issues/18)).
- `xv init` writes a starter `--allowedTools` list on each Claude Code agent line: read-only shell and git commands, `git rm`, `git mv`, `xv record move`, and one rule per part of the test command it chose, never stopping at the program name, so a single test file runs as well as the suite.
  - The guardian also gets `xv wall diff`, `xv boundary` and `xv packet lint`.
  - `xv prompt` now names the `xv` command as plain `xv` when it is on the PATH, so these rules match what agents run.
  - The `xv-init` brief tells the person to keep the test rules in step with `tests.command`.
  - Sean decided it, solo ([#16](https://github.com/seanpk/xv-agents/issues/16)).
- `xv promote draft` cuts a title at a word boundary, writes "Applies to: any" when no `--applies-to` is given, names the draft file with one date, and ends the draft with `promote.attribution` when it is set.
  - The `xv-init` brief names the new setting; Sean decided it, solo ([#13](https://github.com/seanpk/xv-agents/issues/13)).
- `xv boundary` resolves a bare Python import from the importing file's own folder, then the repo root, then each source root, so a `src/` layout and flat scripts that import each other by name get their edges.
  - This changes one of the guardian's checks; Sean decided it, solo ([#12](https://github.com/seanpk/xv-agents/issues/12)).
- The `diff_growing` stop and `limits.max_diff_lines` count only files outside `.xv/`, so a packet or boundary file the guardian writes no longer makes the diff look like it grew.
  - This changes a standing order's measure; Sean decided it, solo ([#24](https://github.com/seanpk/xv-agents/issues/24)).
- `xv init` runs the test command it guessed once and reports `passed`, `failed` (with the tail) or `timed out`.
  - It also gives the module count and lists folders that git tracks and that look like fixtures.
  - The `xv-init` brief tells the agent to show each to the person, to ask for a command when none was guessed, and not to fix a failing command itself.
  - Sean decided it, solo ([#14](https://github.com/seanpk/xv-agents/issues/14)).

## 0.2.0, 2026-10-24

The first changes from use: one `xv init --trial` on a large existing Rails app, reported in [#6](https://github.com/seanpk/xv-agents/issues/6). Built by Claude (Opus 5.5, with Sonnet subagents) on Sean Kennedy's direction of 2026-10-24. The change to the `xv-init` brief has not yet been agreed by two people.

- `failing_tests` reads RSpec, Jasmine, vitest, minitest, mocha, cargo and Playwright failures, so the record names them when the suite is red ([#5](https://github.com/seanpk/xv-agents/issues/5)).
- `xv boundary` names a module under a source root other than `.` with the root, `app/controllers` and `app/javascript/controllers` instead of both `controllers`, so imports between them are edges.
  - This renames modules in any repo with such roots; accepted, since v0.1.0 has one known user ([#4](https://github.com/seanpk/xv-agents/issues/4)).
- `xv init` checks every test marker, not the first: a Rails app with a `package.json` gets `bundle exec rspec` (or `rake test`), the test paths of every runner, and a `runners` list in its output when there is more than one.
- `xv init` proposes `app`, `lib` and `app/javascript` as the source roots of a Rails layout.
- `.xv/config.yml` accepts a flow list or map split across lines.
- `xv init` sets `promote.include_name: false` when GitHub says the repo is private.
- `tests.command` runs with `XV_BASE` (the slice's base commit) and `XV_SLICE` (its id) in the environment, for a script that picks suites from the changed files.
- A trial whose `.xv/` is its own git repo no longer copies that repo into each slice's worktree.
- `xv init --trial --repo` makes `.xv/` its own repo for the trial; `xv init --adopt` refuses while it has uncommitted changes, then moves it to `<git dir>/xv-trial.git` and says where ([#6](https://github.com/seanpk/xv-agents/issues/6)).

A draft change to the `xv-init` brief and the outsider brief, by Claude (Opus 5.5) on Sean Kennedy's direction of 2026-10-24, from the first `xv init` on a large existing app ([#6](https://github.com/seanpk/xv-agents/issues/6)). Not yet agreed by two people.

- `defaults/pitch.md`: the one-sentence pitch under the title, then "The page" with "Why it exists", "Who uses it" and "Who it is not for, and what it will never do".
  - `xv-init` asks for the sentence on its own and holds the person to one sentence ([#3](https://github.com/seanpk/xv-agents/issues/3)).
- `xv-init` checks the setup with the person before the outsider read: which test runners to use, a script for a suite too big to run in minutes, the source roots against `.xv/boundary-all.md`, and the trial choices (`--trial`, `--trial --repo`, `--adopt`).
- `xv-init` says what the picture is for, who the outsider is, which agents load the picture, and what "in motion" is for.
  - It drafts the binding decisions from the repo's own agent files and docs for the person to cut and add to.
- The outsider read uses the repo's docs (`docs/`, AGENTS.md, CLAUDE.md, generated architecture docs) as claims to check, and lists where the code and the docs disagree.
- The first packet raises a gap only when settling it would change what a slice may do.
  - Supporting surfaces go on one "Noted, not raised" line.
- `xv-init` ends with a review of the init: the questions the person asked, the work outside the skill, the wall-clock time, drafted as learnings through `xv-promote` and posted only with the person's approval.

## 0.1.0, 2026-10-22

The first build of the agents, from the plan of 2026-10-21, all nine increments. Built by Claude (Opus 5.5) in one session on Sean Kennedy's direction of 2026-10-21. No brief or standing order in this version has been agreed by two people yet; v0.1 is the draft that use will correct.

- The seven agents as skills: the watch, the forecaster, the scenario agent, the maker, the cleaner, the guardian, the listener.
- The standing orders as a script, [`scripts/orders.py`](scripts/orders.py).
- The person-facing skills: `xv-init`, `xv-slice`, `xv-retro`, `xv-promote`, `xv-check`.
- Learnings travel between repos as "Learning:" issues on this repo, drafted by `xv promote` and posted only with a person's approval.
  - Sean's design, in [`docs/positions.md`](docs/positions.md).
- A one-person team declares `seats.two_people: solo`; every stop still fires.
  - The pitch comes before the first slice.
  - Sean's positions, in [`docs/positions.md`](docs/positions.md).
