---
id: 2026-11-29-steps-tools
title: "Steps, setup and tools leave the record right (#226, #230, #229, #223, #237, #234, #196, #227)"
kind: feature
status: stopped
originator: Sean Kennedy
created: 2026-11-29
branch: xv/2026-11-29-steps-tools
base: a5bde089406641baeea5874541720a4756c6a90a
next: forecaster
build: none
build_shared: no
forecast: {"rows": [{"harness": "claude", "model": "sonnet", "tokens": 500000, "turns": null, "usd": 3.2, "basis": ["2026-11-29-red-lands", "2026-11-28-init-new-repo", "2026-11-27-changelog-at-merge", "2026-11-19-removal-line"]}, {"harness": "claude", "model": "opus", "tokens": 250000, "turns": null, "usd": 3.0, "basis": ["2026-11-29-red-lands", "2026-11-28-init-new-repo", "2026-11-27-changelog-at-merge", "2026-11-19-removal-line"]}, {"harness": "claude", "model": "haiku", "tokens": 55000, "turns": null, "usd": 0.01, "basis": ["2026-11-28-init-new-repo", "2026-11-29-red-lands", "2026-11-27-changelog-at-merge"]}], "wall_s": 3000, "rounds": 2, "rounds_reason": "Seventeen points across xv init, record packet, pairing end, promote, boundary, retro counts, amend/close and docs; the closest recent slices took two to three rounds, so a second round is likely and a third possible.", "shape_breadth": "narrow", "shape_note": "Many subsystems change, but each change is additive: an optional worktrees_why field, a retro unlisted row, and reopen-on-amend; no existing field changes meaning."}
budget: null
red: null
wall_baseline: null
moved_tests: []
slice_only: []
wall_recommendations: []
suite: null
cleaner_commit: null
packet: null
shape_change: null
pitch_contradiction: null
spend: [{"harness": "claude", "model": "haiku", "model_id": "claude-haiku-5-5", "tokens_in": 8, "tokens_out": 7110, "cache_read": 102420, "cache_write": 54645, "tokens": 61763, "usd": 0.0155, "turns": 6, "wall_s": 36.1, "session": "b85146f7-33bf-42d8-bed4-40c1c2f9c305", "step": "forecaster", "at": "2026-11-30T01:01:35+00:00", "exit": 0, "log": "/home/sean/Making/Personal/xv-agents/.git/xv/runs/2026-11-29-steps-tools/01-forecaster.out"}]
stops: [{"at": "2026-11-30T01:01:35+00:00", "step": "forecaster", "order": "budget_not_set", "seat": "originator", "question": "Sean Kennedy: set the budget from the forecast (`xv record set 2026-11-29-steps-tools budget ... --by <name>`).", "answered_by": [], "answer": null, "also": [], "budget_seen": null, "fired_questions": []}]
decisions: []
prototypes: []
overrides: []
checks: {"reports": [{"agent": "forecaster", "status": "done", "summary": "Forecast sonnet 500k tokens and opus 250k tokens for 17 points over 2 rounds; wall 3000 s; shape narrow.", "at": "2026-11-30T01:01:35+00:00"}], "forecaster": {"at": "2026-11-30T01:01:35+00:00", "wrote": [], "removal_not_made": []}}
step_start: {"agent": "forecaster", "commit": "ecc50cfb86b2abd3e010c0669f37d44d118c96ce", "ended": true}
---
# Steps, setup and tools leave the record right (#226, #230, #229, #223, #237, #234, #196, #227)

## Scenario

1. When a read-only step (the forecaster or the inspector) leaves a file in the worktree that its report does not own (for the inspector, anything but its packet), `xv step` does not commit that file. The step stops with `read_only_changed` naming the file, and the file is left in the worktree, uncommitted. (#226)
2. `xv pairing end` runs the suite (`tests.command`) and writes the result to the record's `suite`, with its output, so the inspector reads the run after the pairing, not the last one before it. (#230)
3. When the packet's front matter has no `expected_moves`, `xv record packet` writes the record's count into it, and the slice does not stop on `expected_moves_wrong`. (#229)
4. When the packet's `expected_moves` differs from the record's count, `xv record packet` writes the record's count into it, says so in the slice log, and the slice does not stop. (#229)
5. When `xv init` finds a file-sync marker in the repo or a folder above it (`.stfolder` for Syncthing, `.dropbox` for Dropbox, a `.sync_*.db` file for Nextcloud or ownCloud, or a path under `Library/Mobile Documents` for iCloud), it writes a `worktrees` path outside the repo, under the user's cache folder (`$XDG_CACHE_HOME`, or `~/.cache`, then `xv/worktrees/<repo name>`), and says why in `worktrees_why`, naming the marker it found. (#223)
6. When `xv init` finds no sync marker, it writes `.xv/worktrees` as it does today. (#223)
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
- File-sync tools other than the four named.

## Recording

None. A feature starts from words.

## Log
- 2026-11-30T01:00:55+00:00 watch: slice opened by Sean Kennedy
- 2026-11-30T01:01:35+00:00 forecaster: done: Forecast sonnet 500k tokens and opus 250k tokens for 17 points over 2 rounds; wall 3000 s; shape narrow.
- 2026-11-30T01:01:35+00:00 watch: stop (budget_not_set) for originator: Sean Kennedy: set the budget from the forecast (`xv record set 2026-11-29-steps-tools budget ... --by <name>`).
