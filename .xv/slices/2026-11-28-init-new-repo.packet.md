---
slice: 2026-11-28-init-new-repo
shape_change: no
pitch_contradiction: no
change_misses_scenario: no
picture_change: yes
shape_breadth: narrow
moved_tests_count: 0
expected_moves: 0
door: two-way
blast_radius: small
---

# Packet (re-pass): shebang scripts in the boundary diagrams, and init's nested-tests branch folded

This re-pass covers what changed since d241031: amendment 11, its red, the green, and the cleaner's pass.

Nothing stops for two people. The merge is yours. You have two things to decide:
- a one-line picture edit in check 4
- two small findings in check 1: a deleted script is not listed as touched, and `whole` skips scripts when it looks for tables

## The scenario (what changed)

Amendment 11 (Sean Kennedy, record `## Scenario`, "Amended 2026-11-28"): `boundary.graph` and `boundary.change` count an executable file with a Python shebang and no `.py` ending as a module, as `boundary.whole` does. That way a slice's boundary diagram sees it. A file that cannot run, or whose shebang names another language, is not covered.

Outcomes 1 to 10 are as in the earlier packet. The cleaner's change to `detect_tests` keeps how they behave (check 1).

## The recording

None, because this is a feature. Replay with `cd tests && python3 -m unittest test_boundary test_init`. I ran it at HEAD 9242220: 50 tests, OK. I ran `python3 tests/run.py`: 1573 tests, OK.

The record's new `watch_before_merge`: commit an executable `bin/mytool` with a python3 shebang that imports a `.py` module, run `xv boundary`, and see `mytool` as a node with its edge.

## The boundary diagram

From `.xv/slices/2026-11-28-init-new-repo.boundary.md`, as given:
- Modules touched: `scripts/boundary`, `scripts/run`, `scripts/wall`.
- Modules, edges, outbound calls, tables and surface paths added or removed: none.
- `shape_hints: []`.

## What the suite asserts after (new since d241031)

`tests/test_boundary.py` `ShebangModuleTest`, in a repo whose source root is `bin`:
- An executable `bin/mytool` with a python3 shebang that imports `helper` is a node in the graph, with a `mytool → helper` edge.
- When a commit edits it, `change` lists it as touched and as a module after.
- When a commit adds it, `change` lists it in `modules_added`, with its edge in `edges_added`.
- When a commit removes it, `change` lists it in `modules_removed`, with its edge in `edges_removed`.
- A non-executable file, or one with a `#!/bin/sh` shebang, is neither a node nor touched.

## 1. Shape

shape_change: no.
- The boundary diagram adds or removes no module, edge, outbound call, table or surface (`.xv/slices/2026-11-28-init-new-repo.boundary.md:11-13`, `:496` `"shape_hints": []`).
- The new code stays inside `boundary` (`scripts/boundary.py:203-215`, `worktree_scripts` and `ref_scripts`; `scripts/boundary.py:61` and `:150`, a `scripts` argument on `source_files` and `graph`).
- In this repo, the only extensionless executable is `bin/xv`. It is outside the source roots `["scripts", "evals"]` (`.xv/config.yml:30`), so `.xv/picture.md:34` ("27 modules") still holds.
- `shape_breadth: narrow`. The same three modules are touched as in the earlier pass (`.xv/slices/2026-11-28-init-new-repo.boundary.md:11`). The forecast's note (record `forecast.shape_note`) came before amendment 11 and does not name `boundary`. The amendment is Sean's (`.xv/slices/2026-11-28-init-new-repo.md:53-55`), and it adds no module or edge.
- The cleaner's change to `run.detect_tests` behaves the same as before (`scripts/run.py:1744`: `... or unittest_paths != ["tests/**"]`). `python_unittest` gives paths other than `tests/**` only when `nested_tests_folder` found a folder (`scripts/run.py:1765-1770`), so it is the old nested branch merged into the `tests/` branch.

Findings for the person (not misses, because amendment 11 names neither case):
- **A deleted script is not touched.** `touched` is `source_files(changed, config, root)` (`scripts/boundary.py:284`). It reads the worktree through `is_python_script`, which returns false for a file that is not there (`scripts/boundary.py:51`). A slice that deletes `bin/mytool` lists it in `modules_removed` but not in `touched`, while a deleted `.py` file is in both. The same goes for a script whose shebang changes from python to sh. `test_change_sees_a_removed_script_in_the_base` asserts only `modules_removed` and `edges_removed`.
- **`whole` skips scripts when it looks for tables and surface paths.** It calls `source_files(wp, config)` with no `root` and no `scripts` (`scripts/boundary.py:332`), so `.xv/boundary-all.md` lists no tables or surface paths from a shebang script. `change` does see them, because `diff_mentions` does not filter by file ending (`scripts/boundary.py:256`). This was already true before the re-pass.

## 2. Pitch

pitch_contradiction: no.
- I read amendment 11 against `.xv/pitch.md:7` ("makes it easy for a team or an individual to adopt Xtreme Vibing in a repo").
- Slice diagrams that see an adopting repo's entry scripts (`scripts/boundary.py:279-280`) serve that line, and no line of the pitch says otherwise.

## 3. Moved tests

None this pass.
- `git diff d241031..HEAD -- tests/` only adds lines (`tests/test_boundary.py:52-132`).
- `xv wall diff` shows nothing changed, deleted or added, and no `fewer_assertions`, against the baseline in `.xv/slices/2026-11-28-init-new-repo.wall.json:108`.
- `old_tests_to_move` is `[]`. The earlier move, `InitTest.test_init_writes_the_layer_and_guesses_tests_and_roots`, was accepted at the `moves_to_accept` stop (record log, 2026-11-28T20:26:41, "Sean Kennedy: answered moves_to_accept: 1").

Note: the wall baseline was taken again at `ccf3ee2`, the red commit (`.xv/slices/2026-11-28-init-new-repo.wall.json`: `"commit": "ccf3ee29..."`, `test_boundary.py` 15 → 27, `test_init.py` 91 → 88). So `xv wall diff` now counts the new `ShebangModuleTest` tests and the earlier slice-only removal as part of the baseline. Use `git diff 352d202..HEAD -- tests/` to see what the whole slice did to the wall.

Slice-only tests removed: none new. Kept: none.

Changes to may-not files allowed by the test writer (`may_not_files_needed`): none.

Outcome 10, `not_covered`, `checks: CHANGELOG.md`: not changed since the earlier packet. It is still the first item under `## Unreleased` (`CHANGELOG.md:7`). The CHANGELOG line does not mention amendment 11, but outcome 10 asks only for a line.

## 4. The picture

The init lines proposed last pass are now in the picture (`.xv/picture.md:176-179`). After the `detect_tests` fold they still hold: `python_unittest` and `nested_tests_folder` (`scripts/run.py:1752-1770`).

The second edit I proposed last pass described an inconsistency, and amendment 11 removed it. Drop it, and add this after `.xv/picture.md:131` ("`boundary`, `packet` and `check` are the inspector's checks."):

```
  `boundary` counts an executable file with a Python shebang and no extension as a module in `whole`, `graph` and `change` (`boundary.worktree_scripts`, and `boundary.ref_scripts` at a base commit).
```

Evidence: `scripts/boundary.py:203-215`, `:279-280`, `:325`.

## 5. The wall

No recommendations. I read each of the six `ShebangModuleTest` tests (`tests/test_boundary.py:80-132`).
- Each one guards ongoing behaviour in `graph` or `change` that a later change could undo.
- None restates another: the edit, add and remove cases each check a different field of `change`, and the two negative cases check different conditions (`os.X_OK` and the shebang).
- No old test is made dead.

## Door

**Door:** two-way. A revert undoes it, and no data or public contract changes. **Blast radius:** small.

## Raw data

- Slice record: `.xv/slices/2026-11-28-init-new-repo.md`
- Diff for this pass: `git diff d241031a4b4ec221a3ff543a9ef332f046f1c23d..HEAD`
- Whole slice: `git diff 352d2028548eba51ff3f024703e6d99f4d68afba..HEAD`
- Wall: `xv wall diff 2026-11-28-init-new-repo` (baseline `ccf3ee2`)
- Boundary: `.xv/slices/2026-11-28-init-new-repo.boundary.md`

Note: the picture should hold one sentence per line; more than one sentence on .xv/picture.md:252.

## From the cleaner

- Shape proposal, for people: boundary.py is_python_script and ref_scripts both test for a Python shebang, one on a worktree file and one on a git ref. A shared shebang check would remove the repeat, but it needs a new helper that works on text from either source.
