---
id: 2026-11-28-init-new-repo
title: "xv init fits a new repo: the Python guesses, a private repo's name, and what the brief asks (#219, #221, #76, #79, #218, #222)"
kind: feature
status: stopped
originator: Sean Kennedy
created: 2026-11-28
branch: xv/2026-11-28-init-new-repo
base: 352d2028548eba51ff3f024703e6d99f4d68afba
next: forecaster
build: none
build_shared: no
forecast: {"rows": [{"harness": "claude", "model": "sonnet", "tokens": 400000, "turns": null, "usd": 2.4, "basis": ["2026-10-27-init-no-try", "2026-11-04-promote-fields", "2026-11-27-changelog-at-merge"]}, {"harness": "claude", "model": "opus", "tokens": 250000, "turns": null, "usd": 3.0, "basis": ["2026-10-27-init-no-try", "2026-11-04-promote-fields", "2026-11-27-changelog-at-merge"]}, {"harness": "claude", "model": "haiku", "tokens": 55000, "turns": null, "usd": 0.01, "basis": ["2026-11-24-cleaner-commit", "2026-11-25-build-moves", "2026-11-25-test-remove", "2026-11-27-changelog-at-merge"]}], "wall_s": 2000, "rounds": 2, "rounds_reason": "Init detection and promote-setting slices reopened in the basis (init-no-try, changelog-at-merge), and this one has ten points across init, promote, brief, hook and CHANGELOG, so one send-back is likely.", "shape_breadth": "narrow", "shape_note": "Changes stay in init, promote config, the xv-init brief, the hook message and CHANGELOG; the brief's picture text (points 5 to 7) is what is most likely to move."}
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
spend: [{"harness": "claude", "model": "haiku", "model_id": "claude-haiku-5-5", "tokens_in": 6, "tokens_out": 6247, "cache_read": 65362, "cache_write": 50647, "tokens": 56900, "usd": 0.0139, "turns": 4, "wall_s": 29.0, "session": "21cdef76-57be-4fd5-9d7d-a9a08bd29c92", "step": "forecaster", "at": "2026-11-28T19:27:40+00:00", "exit": 0, "log": "/home/sean/Making/Personal/xv-agents/.git/xv/runs/2026-11-28-init-new-repo/01-forecaster.out"}]
stops: [{"at": "2026-11-28T19:27:40+00:00", "step": "forecaster", "order": "budget_not_set", "seat": "originator", "question": "Sean Kennedy: set the budget from the forecast (`xv record set 2026-11-28-init-new-repo budget ... --by <name>`).", "answered_by": [], "answer": null, "also": [], "budget_seen": null, "fired_questions": []}]
decisions: []
prototypes: []
overrides: []
checks: {"reports": [{"agent": "forecaster", "status": "done", "summary": "Forecast ~400k sonnet, ~250k opus, ~55k haiku tokens for two rounds; about $5.5 total, about 2000 s wall.", "at": "2026-11-28T19:27:40+00:00"}], "forecaster": {"at": "2026-11-28T19:27:40+00:00", "wrote": [], "removal_not_made": []}}
step_start: {"agent": "forecaster", "commit": "6dafe8d392ba18d1612574c878ea1640c2343d6c", "ended": true}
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
