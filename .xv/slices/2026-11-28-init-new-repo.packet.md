---
slice: 2026-11-28-init-new-repo
shape_change: no
pitch_contradiction: no
change_misses_scenario: no
picture_change: yes
shape_breadth: narrow
moved_tests_count: 2
expected_moves: 0
door: two-way
blast_radius: small
---

# Packet: xv init fits a new repo: the Python guesses, a private repo's name, and what the brief asks (#219, #221, #76, #79, #218, #222)

Nothing stops for two people. The merge is the originator's. You have two things to decide: the picture edits in check 4, and the two findings for you in checks 1 and 3 (a shebang module that only `boundary.whole` sees, and what "default paths" means in a `pyproject.toml` repo).

## The scenario

`xv init` makes better Python guesses:
- no `-t .` unless `tests/` has an `__init__.py`
- a nested `tools/<m>/tests/` folder when no tests are at the default paths
- an executable Python-shebang file with no `.py` ending counts as a module, and a count of 0 says why

When init cannot tell whether the repo is private, it writes `promote.include_name: false` and says why.

The `xv-init` brief:
- says where each promote setting lives and what reads it, with an example description
- offers an empty `promote.attribution`
- keeps tool-forced facts, stale details, open questions and settled disagreements out of the picture, in the outsider read and in the interview
- tells the person to set up first: seed code, one passing test, a first commit

`xv init` with no git stops. `xv wall install-hook` says when the hook becomes a tracked file. There is a CHANGELOG line.

The slice may ignore: init from an empty folder (#231), file-sync worktrees (#223), who settles the first architecture (#75), languages other than Python, and repos that already ran init.

## The recording

None, because this is a feature. Replay the red and the green with `cd tests && python3 -m unittest test_init`. I ran it at HEAD d241031: 38 tests, OK. The whole suite was green in the cleaner's run at d241031 (1567 tests, record `checks.cleaner.suite_output`). The record's `watch_before_merge` lists four hand checks: no `-t .`, a nested folder, no `gh`, and the brief read aloud.

## The boundary diagram

From `.xv/slices/2026-11-28-init-new-repo.boundary.md`, as given:
- Modules touched: `scripts/boundary`, `scripts/run`, `scripts/wall`.
- Modules, edges, outbound calls, tables and surface paths added or removed: none.
- Shape hints: none.

`xv boundary --all` on this repo still lists 27 modules, as `.xv/picture.md:34` says.

## What the suite asserts after

- `tests/test_init.py` `InitPythonGuessesTest`:
  - `-s tests` without `-t .`, and with it when there is an `__init__.py`
  - a nested `tools/foo/tests` folder gives that folder's command and `tests.paths`
  - an executable Python-shebang file is a module; a non-executable one, a plain file and a shell script are not
  - 0 modules gives a `modules_*` reason, and a repo with modules gives none
- `InitPrivateRepoNameTest`: no `gh`, `gh` with a remote, and a failed `gh` all write `include_name` false and name it in the output. A known public repo keeps true and says nothing.
- `InitNoGitTest`: init outside git exits non-zero, names git, and writes no `.xv/`.
- `HooksPathInsideRepoTest`: a hooks path inside the repo says "tracked" and "commit or exclude". A hooks path outside the repo, or the default one, does not.
- `InitBriefTest`: brief wording for outcomes 5 to 9, in `SKILL.md` and `outsider-read.md`.
- One old assertion moved: `InitTest.test_init_writes_the_layer_and_guesses_tests_and_roots` now expects `include_name` false.

## 1. Shape

shape_change: no.
- The boundary diagram shows no module, edge, outbound call, table or surface added or removed (`.xv/slices/2026-11-28-init-new-repo.boundary.md`, "Shape hints: none"). `run.nested_tests_folder` imports `xvlib.tracked_files` (`scripts/run.py:1760`), over the `run → xvlib` edge that already exists (`.xv/picture.md:39`).
- `shape_breadth: narrow`, as the forecast expected ("Changes stay in init, promote config, the xv-init brief, the hook message and CHANGELOG", record `forecast.shape_note`).
- Finding for the person: a shebang module counts in one place and not in others. `scripts/boundary.py:324` passes `root` to `source_files` in `whole`, so `.xv/boundary-all.md` and init's `modules` count include an executable Python-shebang file. `graph` (`scripts/boundary.py:153`) and `change` (`scripts/boundary.py:268`) call `source_files(paths, config)` without `root`. So that file has no node or edges in any mermaid, and a slice that edits it shows no touched module in its boundary diagram. Outcome 3 asks only that init counts it, so this is not a miss. It does mean an adopting repo's slice diagrams can be blind to modules that its `boundary-all.md` lists.

## 2. Pitch

pitch_contradiction: no.
- Read against `.xv/pitch.md:7` ("makes it easy for a team or an individual to adopt Xtreme Vibing in a repo"), `:17` ("sharing learnings between teams would be high friction") and `:25` ("not for people or projects that will not trust agents to write production code").
- Keeping the name out when privacy is unknown (`scripts/run.py:1954`) fits `.xv/picture.md:374` ("Nothing is posted in public without a person's approval").
- The brief now asks for seed code, one passing test and a first commit before `xv init` (`skills/xv-init/SKILL.md:13`). That is a step before init for the "Non-technical people" of `.xv/pitch.md:21`. It contradicts nothing, because init from an empty folder (#231) is listed under May ignore.

## 3. Moved tests

| File | Before | After | Why (the maker's record) | Forced by the scenario? |
| --- | --- | --- | --- | --- |
| `tests/test_init.py:25` `InitTest.test_init_writes_the_layer_and_guesses_tests_and_roots` | `assertTrue(config["promote"]["include_name"])` | `assertFalse(config["promote"]["include_name"], "no gh and no remote: ...")` | Point 4: no gh and no remote, so init cannot tell; true moves to false (Sean Kennedy, at the `unrecorded_move` stop) | Yes. The fixture has no remote, so `repo_identity` returns `None` (`scripts/run.py:1806`), and outcome 4 requires false. Same number of assertions; it does not assert less. |

Slice-only tests removed: `tests/test_init.py` `InitChangelogTest.test_changelog_has_an_unreleased_line_for_the_init_fixes`. The test writer added it and the cleaner removed it (`git diff de51741..HEAD -- tests/`). That accounts for the `xv wall diff` drop from 91 to 88 assertions. Kept: none.

Changes to may-not files allowed by the test writer (`may_not_files_needed`): none.

Outcome 10, `not_covered`, `checks: CHANGELOG.md`: the change is there and in the right place. It is the first item under `## Unreleased` (`CHANGELOG.md:7`). It names #219, #221, #76, #79, #218, #222 and "decided by Sean Kennedy", which meets `.xv/picture.md:363` (decision 1: a brief change needs a line in `CHANGELOG.md`).

Finding for the person, on outcome 2 ("When there are no tests at the default paths, init looks for test files below the code"):
- In a repo with `pyproject.toml` or `setup.py` and no `tests/`, `detect_tests` takes the command from `python_unittest` (`scripts/run.py:1733`, `command = unittest_command`). It still returns the marker's paths (`scripts/run.py:1709`: `tests/**`, `test/**`, `**/test_*.py`, `**/*_test.py`), not `tools/foo/tests/**`. Test files are on the wall through `**/test_*.py`, but a helper in the nested folder is not.
- With `pytest` on PATH, the command is pytest and no folder is named (`scripts/run.py:1732`, the swap happens only when `shutil.which("pytest") is None`).
- The red has no `pyproject.toml` case (`InitPythonGuessesTest` uses only `put` of `.py` files).
- I read it as meeting the scenario, because `**/test_*.py` counts as a default path for those markers. You may read "default paths" otherwise.

## 4. The picture

`.xv/picture.md` is incomplete, not untrue: no line there says `include_name` is always true or names `-t .`. I propose two additions.

After `.xv/picture.md:175` (inside the `defaults/` item, two spaces in):

```
  `xv init` guesses `python3 -m unittest discover -s <folder>`, and adds `-t .` only when that folder has an `__init__.py` (`run.python_unittest`).
  With no `tests/` folder, it takes the folder of the first tracked `test_*.py` below the top (`run.nested_tests_folder`).
  When init cannot tell whether the repo is private (no `gh`, a failed `gh`, or no remote), it writes `promote.include_name: false` and says why in `include_name_why`.
  When it finds no module, it says why in `modules_why`.
```

Evidence: `scripts/run.py:1752-1773`, `scripts/run.py:1954-1958`, `scripts/run.py:1979-1982`.

After `.xv/picture.md:131` ("`boundary`, `packet` and `check` are the inspector's checks."):

```
  `boundary.whole` counts an executable file with a Python shebang and no extension as a module (`boundary.is_python_script`).
  `boundary.graph` and `boundary.change` do not, so such a file is listed in `.xv/boundary-all.md` but has no node in a diagram and is not a touched module in a slice's boundary diagram.
```

Evidence: `scripts/boundary.py:48-58`, `:153`, `:268`, `:324`. If you settle the inconsistency in check 1 instead, drop the second line.

## 5. The wall

No recommendations. I looked at every new test class in `tests/test_init.py:122-339`.
- Each one guards ongoing behaviour or brief text that a later change could undo, so none guards a one-time change.
- `test_a_known_public_repo_keeps_true_and_says_nothing_about_it` overlaps the old `InitTest.test_a_public_repo_keeps_the_name_on` (`tests/test_init.py:101-104`). It is not a restatement: it also asserts that the output says nothing about `include_name`, and it runs with no fallback on PATH.
- No old test is made dead.
- The one slice-only test is already gone from its file.

## Door

**Door:** two-way. A revert undoes it. No data moves, and repos that already ran init keep their `.xv/`. **Blast radius:** small.

## Raw data

- Slice record: `.xv/slices/2026-11-28-init-new-repo.md`
- Diff: `git diff 352d2028548eba51ff3f024703e6d99f4d68afba..d241031a4b4ec221a3ff543a9ef332f046f1c23d`
- Wall: `xv wall diff 2026-11-28-init-new-repo`
- Boundary: `xv boundary --base 352d2028548eba51ff3f024703e6d99f4d68afba`

Note: the picture should hold one sentence per line; more than one sentence on .xv/picture.md:248.
