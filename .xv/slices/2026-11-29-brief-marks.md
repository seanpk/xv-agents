---
id: 2026-11-29-brief-marks
title: "Brief tests stay on the wall: the test writer brief agrees with the rule (#246)"
kind: feature
status: stopped
originator: Sean Kennedy
created: 2026-11-29
branch: xv/2026-11-29-brief-marks
base: b12abbd467819f8f7e268b5ea242ce5a57055fd9
next: forecaster
build: none
build_shared: no
forecast: {"rows": [{"harness": "claude", "model": "sonnet", "tokens": 260000, "turns": null, "usd": 1.7, "basis": ["2026-11-19-wall-keep", "2026-11-25-build-moves", "2026-11-24-cleaner-commit", "2026-11-29-steps-tools"], "note": "Test writer, maker and cleaner on sonnet. Median single pass about 140k, doubled for the expected second round. The guide has no turns column."}, {"harness": "claude", "model": "opus", "tokens": 160000, "turns": null, "usd": 2.0, "basis": ["2026-11-19-wall-keep", "2026-11-25-build-moves", "2026-11-24-cleaner-commit", "2026-11-29-steps-tools"], "note": "Inspector only. One pass is about 80k tokens and $1.0, doubled for the expected second round. Uses the 'opus' rows only; the 'claude-opus-5-5' rows for the same slices are not pooled."}, {"harness": "claude", "model": "haiku", "tokens": 55000, "turns": null, "usd": 0.01, "basis": ["2026-11-24-cleaner-commit", "2026-11-25-build-moves", "2026-11-24-settled-outcome", "2026-11-29-steps-tools"], "note": "The forecaster's own spend, about 52k to 62k tokens on comparable slices."}], "wall_s": 1200, "rounds": 2, "rounds_reason": "The step 6 wording and the slice_only stop have each sent work back on earlier slices, so a send-back or pairing on the brief wording is likely.", "shape_breadth": "narrow", "shape_note": "Expect the test writer brief's step 6 wording, one slice_only check in the marks code, the new tests and one CHANGELOG line to move."}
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
spend: [{"harness": "claude", "model": "haiku", "model_id": "claude-haiku-5-5", "tokens_in": 8, "tokens_out": 7288, "cache_read": 102512, "cache_write": 52758, "tokens": 60054, "usd": 0.0152, "turns": 6, "wall_s": 35.6, "session": "7e77a907-a0f9-4bdd-bc20-ebd5b43a2413", "step": "forecaster", "at": "2026-11-30T03:24:23+00:00", "exit": 0, "log": "/home/sean/Making/Personal/xv-agents/.git/xv/runs/2026-11-29-brief-marks/01-forecaster.out"}]
stops: [{"at": "2026-11-30T03:24:23+00:00", "step": "forecaster", "order": "budget_not_set", "seat": "originator", "question": "Sean Kennedy: set the budget from the forecast (`xv record set 2026-11-29-brief-marks budget ... --by <name>`).", "answered_by": [], "answer": null, "also": [], "budget_seen": null, "fired_questions": []}]
decisions: []
prototypes: []
overrides: []
checks: {"reports": [{"agent": "forecaster", "status": "done", "summary": "Forecast ~475k tokens and ~$3.7 across claude/sonnet, claude/opus and the forecaster's own haiku spend, over two rounds and about 1200 s wall.", "at": "2026-11-30T03:24:23+00:00"}], "forecaster": {"at": "2026-11-30T03:24:23+00:00", "wrote": [], "removal_not_made": []}}
step_start: {"agent": "forecaster", "commit": "e8d6ba3c8a973e1afd5b59012d9a05ccb2093793", "ended": true}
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
