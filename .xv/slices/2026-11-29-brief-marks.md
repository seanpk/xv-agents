---
id: 2026-11-29-brief-marks
title: "Brief tests stay on the wall: the test writer brief agrees with the rule (#246)"
kind: feature
status: open
originator: Sean Kennedy
created: 2026-11-29
branch: xv/2026-11-29-brief-marks
base: b12abbd467819f8f7e268b5ea242ce5a57055fd9
next: forecaster
build: none
build_shared: no
forecast: null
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
spend: []
stops: []
decisions: []
prototypes: []
overrides: []
checks: {}
---
# Brief tests stay on the wall: the test writer brief agrees with the rule (#246)

## Scenario

1. Step 6 of the test writer brief (`skills/test-writer/SKILL.md`) says a test of a brief (`skills/*/SKILL.md`), a may-not line, or a rule in `docs/core.md` is never `slice_only`: it stays on the wall. (#246)
2. The same step says "a reworded doc item" means a note for people only, such as a README line or the header of `.xv/estimation.md`, and not a brief. (#246)
3. A `slice_only` mark whose `checks` names a file under `skills/` or `docs/core.md` sends the slice back to the test writer with no stop, naming the test and the file. (#246)
4. The same mark on the next pass stops for the person who set the work going, as `slice_only_marks` does today. (#246)
5. A `slice_only` mark whose `checks` names only files in `tests.slice_only_files` (such as `CHANGELOG.md`) still goes on with no stop, as today. (#246)
6. A `slice_only` mark whose `checks` names another file, such as `README.md`, still stops with `slice_only_marks`, as today. (#246)
7. There is a line in `CHANGELOG.md`.

## May ignore

- Tests of briefs already removed by earlier slices.
- A slice-only mark with no checks field; it stops as today.

## Recording

None. A feature starts from words.

## Log
- 2026-11-30T03:23:47+00:00 watch: slice opened by Sean Kennedy
