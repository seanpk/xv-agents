# Learnings

Judgement rules no check can hold, waiting for a second sighting. Agents do not read Open while working; it is evidence, not rules. When an entry has been seen twice, the watch puts its promotion in front of the person who set the work going: into `standards.md` or `rules.md`, with a line in Promoted. Do not promote from one sighting. An entry seen in two repos is a candidate for the shared skills (`xv promote`).

Open entries, newest first:

```
### <date>: <the pattern, named>
- added: <date> by <name>
- from: <slice id>, <the moment in the record>
- miss: <what went wrong>
- said: "<the words, verbatim>"
- rule: <condition> -> <behaviour>, with no project facts in it
- seen: [<repo>@<date>]
```

An entry with three or more sightings that still splits people is marked `(watch)` and waits for a third that settles it.

## Open

### 2026-11-29: The watch added a mechanism to the scenario that the person had not asked for
- added: 2026-11-29 by Sean Kennedy
- from: 2026-11-29-brief-marks, the scenario edit c0be77e (outcome 3 became a new `tests.wall_files` list with a send-back), Sean's question after it ("did you invent a new list, or was that list already there?"), amendment outcome 8 (drops outcomes 3 and 4), and pairing 1 `why`
- miss: Sean asked that outcomes 5 and 6 read the existing `tests.slice_only_files` from the config instead of a hard-coded default. The watch, rewriting the scenario, also turned outcome 3 into a new config list and a new send-back that nobody had asked for. The maker built it before Sean saw it, and Sean dropped it. It cost about $1.90 of thrown-away work (test writer, maker, cleaner, first inspector), a pairing, and a second inspector pass. The lesson: when the watch writes or rewrites a scenario, it asks before adding a new setting, stop or send-back the person did not name.
- rule: The watch added a mechanism to the scenario that the person had not asked for
- seen: [seanpk/xv-agents@2026-11-29]


### 2026-11-29: The watch's words to an agent asked it to change a protected file
- added: 2026-11-29 by Sean Kennedy
- from: 2026-11-29-steps-tools, `protected_changed` at 2026-11-30T01:47:00 (cause "watch: the amendment asked the maker to change a protected file"; `maker.protected_changed: [".xv/estimation.md"]`)
- miss: Amendment point 18 told the maker to add a line to `.xv/estimation.md`, which only people change. The same could happen through any text the watch writes for an agent: an amendment, a `settled` line, or an offer. `protected_changed` caught it as designed, and it cost one stop. One sighting: it may be a fluke. If it repeats, the fix is in what the watch writes (a protected file's change is the person's own commit), not in `xv slice amend` alone.
- rule: The watch's words to an agent asked it to change a protected file
- seen: [seanpk/xv-agents@2026-11-29]


### 2026-11-29: An amendment written from an inspector finding names the setup the red needs
- added: 2026-11-29 by Sean Kennedy
- from: 2026-11-29-red-lands, `test_writer_stopped` at 2026-11-30T00:16:04; pairing 1 `why` ("13 needs a full landing before the partial one; 14 needs an uncommitted change to a tracked file and a one-change landing that fails"); the third `moved_tests` row, by Sean Kennedy
- miss: Amendment points 13 and 14 came from an inspector's "plausible" regression and an `reset --hard` gap, and each named the outcome but not the state that reaches the path. The test writer's cases passed on the old code, so they were red on nothing. It stopped correctly, and a person paired for 358 s and $0 reported (the pairing spend has no usd), then rewrote the tests. One sighting. It is not a check: the stop on a green red already held the miss. A person can see whether a second slice repeats it.
- rule: An amendment written from an inspector finding names the setup the red needs
- seen: [seanpk/xv-agents@2026-11-29]


### 2026-11-29: A brief's report-block example must not copy a value that triggers an exemption
- added: 2026-11-29 by Sean Kennedy
- from: 2026-11-27-changelog-at-merge, inspector at 2026-11-28T18:46:09 ("the report block's example checks is the one listed slice-only file"), fixed in pairing 2 at 18:50:19
- miss: The test writer brief's example for `not_covered.checks` named `CHANGELOG.md`, the one file that skips the stop, so a copied example would have skipped it. The inspector caught it only on the re-pass after the first pairing. One sighting. A check could be a test that no brief example uses a value from `tests.slice_only_files`; wait for a second sighting before building it.
- rule: A brief's report-block example must not copy a value that triggers an exemption
- seen: [seanpk/xv-agents@2026-11-29]


### 2026-11-27: The counts file records one slice-only rule under seven phrasings
- added: 2026-11-27 by Sean Kennedy
- from: 2026-11-25-test-remove, `.xv/retro/2026-11-27.counts.json`: seven rows ("slice-only test removal (recorded move)", "slice_only: removed slice-only test, recorded move", and five more), each `fired: 1`, `overridden: 0`
- miss: Each phrasing is counted on its own, so no row reaches `min_fires: 5`. The 2026-11-05 rule about slice-only CHANGELOG tests therefore cannot be flagged for probation, whichever way its override rate goes. This is evidence only. The fix may be a fixed label per rule, which belongs to whoever owns `xv retro counts`.
- rule: The counts file records one slice-only rule under seven phrasings
- seen: [seanpk/xv-agents@2026-11-27]


### 2026-11-27: `expected_moves` was missing from the packet's front matter
- added: 2026-11-27 by Sean Kennedy
- from: 2026-11-25-failed-step, `expected_moves_wrong` at 19:38:49 ("front matter expected_moves is missing"), answered "1" at 19:48:06
- miss: The slice had no moved tests and the inspector reported "expected_moves 0 added". The packet still omitted the field, and the slice stopped on it. It was seen once and no check holds it yet. A person can see whether a second slice repeats it. If it does, it is a check: the packet writer or `xv record` defaults the field to 0 when no move is recorded.
- rule: `expected_moves` was missing from the packet's front matter
- seen: [seanpk/xv-agents@2026-11-27]
- shared: seanpk/xv-agents#229


### 2026-11-25: The `unrecorded_move` stop fires on a test helper the scenario agent had to edit
- added: 2026-11-25 by Sean Kennedy
- from: 2026-11-24-cleaner-commit, `unrecorded_move` at 14:07:57 (`tests/fake_agent.py`), answered "1" at 15:03:17, about an hour; the `moved_tests` row for it says "the fake cleaner must leave its edit uncommitted"
- miss: The wall counts a change to `tests/fake_agent.py` as an old test changed. It is a helper that holds no assertions. The new behaviour needed an env switch in it, so the stop was certain from the start and the answer was a rubber stamp. One sighting, and the closest entry in Open (the build rename) is a different cause. Evidence only: a person can see whether a second helper edit repeats it.
- rule: The `unrecorded_move` stop fires on a test helper the scenario agent had to edit
- seen: [seanpk/xv-agents@2026-11-25]


### 2026-11-23: The cleaner left two slice-only test removals in the tree
- added: 2026-11-23 by Sean Kennedy
- from: 2026-11-20-names, `removal_not_made` at 2026-11-23T14:52:39 (`test_changelog_has_a_line_for_the_new_names`, `test_the_readme_upgrade_notes_say_what_an_adopter_changes`); the cleaner's log at 14:52:07 reports only one unrelated fix
- miss: The record names these as slice-only removals. The cleaner finished without removing them, and the check stopped the slice. Sean answered "1". The same two-test shape (CHANGELOG and README notes) is in the rules about slice-only CHANGELOG tests, and nothing tells the cleaner to remove the README-notes test.
- rule: The cleaner left two slice-only test removals in the tree
- seen: [seanpk/xv-agents@2026-11-23]


### 2026-11-19: A rebase puts a slice's CHANGELOG line under the newest release heading
- added: 2026-11-19 by Sean Kennedy
- from: 2026-11-19-wall-keep, `xv slice rebase` onto v0.5.1 (commit 07af240), then the watch's fix commit 745db5f ("Keep the slice's CHANGELOG line under Unreleased after the rebase"); 2026-11-27-changelog-at-merge, `moves_to_accept` answer at 2026-11-28T18:37:14 ("the CHANGELOG line sits under released 0.6.5"); the inspector at 18:46:09 confirms it is under Unreleased after pairing 1
- miss: The release had renamed `## Unreleased` to `## 0.5.1, 2026-11-19` on main. The rebase kept the slice's line, but under the 0.5.1 heading, so it would have shipped listed as a 0.5.1 change. The watch moved it back by hand before the PR. Sean asked for it to be recorded to prioritize later.
- rule: A rebase puts a slice's CHANGELOG line under the newest release heading
- seen: [seanpk/xv-agents@2026-11-19, seanpk/xv-agents@2026-11-29]


### 2026-11-19: The guardian counts a slice-only removal as an expected move
- added: 2026-11-19 by Sean Kennedy
- from: 2026-11-19-wall-keep, `expected_moves_wrong` at 23:57:43 (front matter `expected_moves` is 1, the record holds 0); the answer settled "the guardian counted a slice-only removal as an expected move"
- miss: `packet_problems` caught the mismatch mechanically, which is the check doing its job. The guardian still wrote 1 where the record holds 0, and a person had to answer a stop to say so. One sighting. It is not a rule, because the existing check already holds the miss and the guardian's count rule is in its brief.
- rule: The guardian counts a slice-only removal as an expected move
- seen: [seanpk/xv-agents@2026-11-19]


### 2026-11-19: A test-only slice, where the tests pass on the current code, has no path
- added: 2026-11-19 by Sean Kennedy
- from: 2026-11-19-pick-tests, `scenario_stopped` at 01:21:42 (cause "tool: XV has no path for a slice that only adds tests"; the stop bundled four `red_misses_scenario` firings); the forecaster's close says the maker never ran
- miss: Both new tests passed on the current code, so no red was possible. The scenario agent had to stop, a person had to answer 1 ("keep as green pins"), and the slice went on to the cleaner with no maker. The stop, its answer and the missing path all concern a standing order, and the order table is not mine to change.
- rule: A test-only slice, where the tests pass on the current code, has no path
- seen: [seanpk/xv-agents@2026-11-19]


### 2026-11-18: A check that cannot read its input must stop, and each slice found one more input shape it passes
- added: 2026-11-18 by Sean Kennedy
- from: 2026-11-18-report-tree, `change_misses_scenario` at 04:29:34, 12:32:58, 13:10:41 and 18:24:04 and the guardian summary at 18:52:00 (`::`, `#`, hyphenated paths, prose assertions, a prose assertion ending in a plain word, each still passing unchecked in `test_names`, `scripts/record.py:892-909`); 2026-11-16-repass, `change_misses_scenario` at 20:23:50 (the re-pass `git` helper ignores the exit status, so a failed diff reads as an empty diff, `scripts/prompt.py:212`); 2026-11-19-removal-line, guardian `change_misses_scenario` at 03:21:44 (`scripts/run.py:1283-1285` still reads the slice-only `--assertion` that outcome 1 says nothing reads); 2026-11-18-move-names, guardian `change_misses_scenario` at 21:16:33 (the command checks form but never reads the file, `scripts/record.py:253`)
- miss: Decision 12 says a check whose input cannot run "stops for a person; it never passes". On two slices the guardian found a check that passed when it could not read its input. On `report-tree` it was found four times, one input shape at a time, and the same stop fired as a stall. No lint can see it. A test over a table of input shapes, with the default being "stop", would hold it, but that is a design change to write once, not a check to bolt on. Evidence only.
- rule: A check that cannot read its input must stop, and each slice found one more input shape it passes
- seen: [seanpk/xv-agents@2026-11-18, seanpk/xv-agents@2026-11-19]


### 2026-11-12: Renaming a test file a build added trips the wall hook as an unrecorded move
- added: 2026-11-12 by Sean Kennedy
- from: 2026-11-11-pairing-b, the rename of the build's tests/test_pairing.py to tests/test_pairing_build.py, refused by the wall hook until the move was recorded at 2026-11-11T20:15:59
- miss: A file the build added is not on the wall at the base, but its rename still needed `xv record move --to` before the commit went in. One sighting, with a workaround; added by the watch at Sean's direction.
- rule: Renaming a test file a build added trips the wall hook as an unrecorded move
- seen: [seanpk/xv-agents@2026-11-12]


### 2026-11-12: A slice rebase replays an old red point in the slice's history, and the maker stops on it
- added: 2026-11-12 by Sean Kennedy
- from: 2026-11-09-kept-pick, `rebase_stuck` at 2026-11-13T01:59:58 (the maker, resolving a conflict at the old "make it work" commit, stopped on the budget-spent test that a later commit, still to be replayed, rewrites); Sean answered 1, continue, at 02:01:34, and the rebase ended green
- miss: The rebase stops at a commit where the slice was red in its own history, and the maker asks again a question a person already answered on 2026-11-11. One sighting; added by the watch at Sean's direction.
- rule: A slice rebase replays an old red point in the slice's history, and the maker stops on it
- seen: [seanpk/xv-agents@2026-11-12]


### 2026-11-12: A scenario point or a red test that contradicts an old test or the harness is found only when the maker stops
- added: 2026-11-12 by Sean Kennedy
- from: 2026-11-09-retro-fixes, `maker_stopped` at 16:39:46 (point 3 reversed `SliceOnlyGateTest`, five tests the scenario report did not name); 2026-11-11-pairing-b, `maker_stopped` at 2026-11-11T23:02:33 (the red expects no transcript while the build defaults to the ambient session id); 2026-11-09-kept-pick, `maker_stopped` at 2026-11-10T03:00:11 (a red that cannot pass on the sh harness); 2026-11-20-names, `maker_stopped` (needs_move) at 2026-11-23T14:25:33: both red tests failed only on `.xv/picture.md` line 289, and `may_not_files_needed` was empty; 2026-11-25-test-remove, `maker_stopped` at 02:49:25 (`test_test_remove_removes_the_whole_test_and_commits_it` asserts `self.store.use("eggs", 2)` is absent, but `evals/fixture/tests/test_store.py` line 29 contains it); `maker_sendbacks: 1`; pairings 1 to 3; the budget raised from $6.00 to $7.50
- miss: Three slices stopped at the maker, a step after the red was written, because a red test could not pass beside what already existed. `maker_stopped` fired on 4 slices. Each cost a person's answer and a round of scenario and maker work. No check can see it before the maker runs the old suite against the new red. Evidence only; no rule yet.
- rule: A scenario point or a red test that contradicts an old test or the harness is found only when the maker stops
- seen: [seanpk/xv-agents@2026-11-12, seanpk/xv-agents@2026-11-23, seanpk/xv-agents@2026-11-27]


### 2026-11-09: A new assertion's expected value is read from an independent source, not from what it checks
- added: 2026-11-09 by Sean Kennedy
- from: 2026-11-09-defects-tools, `maker_stopped` at 13:43:14 (the expected value was a commit taken before the slice's base); guardian pass 1 summary at 14:36:19 ("one unrecorded sortie test edit whose new assertion is self-referential"); `moved_tests` entry at 14:55:02
- miss: The first assertion compared the wall baseline with a stale `self.main`. The sortie's replacement compared it with the record's own base, which is the value the tool supplies. The guardian asked for a value from `git` after `setUp`. This took two rounds to reach an independent value.
- rule: A new assertion's expected value is read from an independent source, not from what it checks
- seen: [seanpk/xv-agents@2026-11-09]


### 2026-11-05: A worker's late background notice can push its report out of the last message
- added: 2026-11-05 by Sean Kennedy
- from: 2026-11-04-suite-speed, the maker's `no_report` stop at 2026-11-05T05:13:05; 2026-11-07-defects-stops, `no_report` stop at 2026-11-09T00:37:45 (scenario step), cause line: "the agent ran the red in the background, was woken when it ended, and ended without its report"
- miss: the maker ran the whole suite in the background, twice, and wrote its report. One background run then ended, and the maker's reply to that notice ("It adds nothing new ... my report above stands") became its last message. `xv step` reads the report from the last message, so it found none. The report was applied from the maker's log.
- said: "that seems like a (likely) rare timing issue. at best we could add it as a Learning so we can track sightings of it"
- rule: a worker runs a command in the background and its run can end before the command does -> the worker waits for the command in the foreground, so its report is its last message
- seen: [seanpk/xv-agents@2026-11-05, seanpk/xv-agents@2026-11-09]

### 2026-11-04: A slice whose original scenario points were missed twice shows the same two-pass spend as an overrun
- added: 2026-11-04 by Sean Kennedy
- from: 2026-11-04-scenario-catches, `overran its budget` flag and four `red_misses_point` stops; 2026-11-04-orders-home, stops 17:13:16 to 19:04:00; 2026-11-04-refactor-kind, the forecaster's close note ("one reopen became about six", sonnet +51% tokens) and the `shape_or_pitch` stop at 05:17:57 that added points 12-15; 2026-11-04-slice-rebase, 21 scenario points after eight guardian passes, with `scenario_miss` at 05:11, 06:12, 06:38, 07:04, 07:53, 08:13 and 09:10 and the budget raised; 2026-11-05-directed-edit, `spend` 1,692,933 tokens against a forecast of 700,000, with `scenario_stopped` x2, `red_misses_point` x4, `scenario_miss` and `maker_stopped`; 2026-11-05-scenario-checks and 2026-11-05-rework-signal, overran their budget; 2026-11-19-removal-line, spend lines (scenario ran 5 times, maker 3, cleaner 2, guardian 2), the `budget_spent` stop at 03:26:37, and the forecaster's close at 04:17:06 ("the scenario ran five times, not once"); the forecast priced `rounds: 2`
- miss: the scenario-catches overrun follows four answered stops that each sent the slice back for a full scenario pass. This repeats the existing rule on answered stops that add work; evidence only, no new rule. It would count as a sighting for that rule's entry.
- rule: A slice whose original scenario points were missed twice shows the same two-pass spend as an overrun
- seen: [seanpk/xv-agents@2026-11-04, seanpk/xv-agents@2026-11-05, seanpk/xv-agents@2026-11-06, seanpk/xv-agents@2026-11-19]


### 2026-10-27: A test that asserts less can be found by a check, not only by judgement
- added: 2026-10-27 by Sean Kennedy
- from: no slice; a read of unclebob/ub-mode and its companion tool unclebob/mutator
- miss: None yet. The cleaner finds a test that now asserts less by judgement only, and no check counts it. Mutation testing breaks the changed code on purpose and reports each break the tests do not catch. A trial in a cleaner step is the first sighting.
- said: "it seems like it might be something we could leverage or use as reference"
- rule: a slice changes code and its tests -> run mutation testing on the changed lines and report each surviving mutant as a test that asserts too little
- trial: 2026-10-27, on slice 2026-10-27-prototype-budgets, with unclebob/mutator. It measured nothing. With coverage on, it found 0 tests and ran no mutant. With `--no-coverage` it ran 25.5 minutes: 5 of 234 mutants killed, 229 survived. Most tests run `bin/xv`, which follows `os.path.realpath` back to the real checkout, so the mutated copy in mutator's worker folder was never tested. It also installed `coverage` into the Python on PATH.
- decided: 2026-10-27, Sean: "our conclusion is that the value of mutator is questionable. independent (not unclebob) praise for it is needed before we'll try it again". The next try, if any, is on a TypeScript slice in the Rails and TypeScript trial app.
- seen: []

### 2026-10-24: init checks its own guesses before the person relies on them
- from: init, the test command and the source roots in `.xv/config.yml`
- said: "ImportError: Start directory is not importable"
- rule: xv init writes a guessed setting the agents depend on -> it tries the setting once (runs the test command, counts the modules) and shows what failed or looks thin before the interview
- seen: [seanpk/xv-agents@2026-10-24]
- shared: seanpk/xv-agents#14

### 2026-10-24: in a tool repo, binding decisions are about changes to its code
- from: init, the interview, decisions that bind and the pitch's "never"
- said: "it seems to me that our focus should be on the code in this repo, not the xv skill itself"
- rule: the repo's product is a tool or a method -> draft binding decisions that constrain a change to this repo's code, not the method the tool carries out; and accept a pitch with no product "never"
- seen: [seanpk/xv-agents@2026-10-24]

## Promoted

One line per promotion: date, the entry, where it went. So nothing is promoted twice.
- 2026-11-02: "an answer at a stop adds work the forecast said would not change -> read the gap at close as added work, not as a forecast miss" to rules.md, by Sean Kennedy, after 2 sightings
