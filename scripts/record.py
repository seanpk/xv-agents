#!/usr/bin/env python3
"""Create and update a slice record, and keep the estimation guide append-only.

A slice record is `.xv/slices/<id>.md`: fixed fields in front matter, prose in
the body. See docs/slice-record.md for every field. The estimation guide,
the standards file and the retro read slice records and nothing else.

Usage: xv record <command> ...   (run `xv record -h` for the list)
"""

import argparse
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import moves  # noqa: E402
from names import COVERED_SEPARATOR, covered_name_found, joined_unsafely, move_test_name  # noqa: E402
import orders  # noqa: E402
import packet as packetlib  # noqa: E402
import wall  # noqa: E402
from spend import claude_session_texts, claude_transcript, row_tokens  # noqa: E402
from suite import failing_tests, in_own_red, own_red_names, run_suite  # noqa: E402
from xvlib import (OLD_AGENTS, XV_DIR, XVError, agent_name, die, emit, git, load_config, match_any, names_test, now, read_doc, solo,  # noqa: E402
                   record_path, repo_root, slice_root, today, write_doc)

FIELDS = [
    # name, default
    ("id", None), ("title", ""), ("kind", "feature"), ("status", "open"),
    ("originator", ""), ("created", None), ("branch", ""), ("base", None), ("next", "forecaster"),
    ("build", "none"), ("build_shared", "no"),
    ("forecast", None), ("budget", None), ("red", None), ("wall_baseline", None),
    ("moved_tests", []), ("slice_only", []), ("wall_recommendations", []), ("suite", None), ("cleaner_commit", None),
    ("packet", None), ("shape_change", None), ("pitch_contradiction", None),
    ("spend", []), ("stops", []), ("decisions", []), ("prototypes", []), ("overrides", []), ("checks", {}),
]
LIST_FIELDS = {"moved_tests", "slice_only", "wall_recommendations", "spend", "stops", "decisions", "prototypes", "overrides"}
STATUSES = {"open", "working", "stopped", "ready", "pairing", "closed", "abandoned"}
STEPS = ["forecaster", "test-writer", "maker", "cleaner", "inspector", "close", "none"]
SEATS = {"originator", "two_people", "chief_engineer"}
CAUSES = {"decision", "environment", "tool", "agent", "watch"}

BODY_TEMPLATE = """# {title}

## Scenario

{scenario}

## May ignore

{ignore}

## Recording

{recording}

## Log

"""


# ---------------------------------------------------------------- load and save

def load(root, slice_id):
    path = record_path(root, slice_id)
    data, body = read_doc(path)
    for name, default in FIELDS:
        data.setdefault(name, json.loads(json.dumps(default)))
    if not data.get("cleaner_commit"):
        data["cleaner_commit"] = cleaner_pass_commit(root, data)
    return path, data, body


def cleaner_pass_commit(root, data):
    """The commit the watch made after the cleaner (`xv(<id>): record the cleaner's pass`): a commit cannot hold its
    own hash, so the record names it by finding it. None when the cleaner changed nothing."""
    if not data.get("base") or not any(s.get("step") == "cleaner" for s in data.get("spend") or []):
        return None
    p = subprocess.run(["git", "log", "--reverse", "--format=%H", "--fixed-strings",
                        f"--grep=xv({data['id']}): record the cleaner's pass", f"{data['base']}..HEAD"],
                       cwd=root, capture_output=True, text=True)
    found = p.stdout.split() if p.returncode == 0 else []
    return found[0] if found else None


def save(path, data, body):
    ordered = {name: data.get(name) for name, _ in FIELDS}
    for k, v in data.items():  # keep any field a team added
        ordered.setdefault(k, v)
    write_doc(path, ordered, body)


def log_line(body, who, text):
    text = " ".join(str(text).split())
    return body.rstrip("\n") + f"\n- {now()} {who}: {text}\n"


# ---------------------------------------------------------------- pairings

def open_pairing(data):
    """The pairing that is open on this slice, or None. `xv pairing start` opens one and `xv pairing end` closes it."""
    return next((p for p in reversed(data.get("pairings") or []) if isinstance(p, dict) and not p.get("ended_at")),
                None)


def refuse_in_pairing(data, what):
    """While a pairing is open, the watch's session is the person's pair: no agent step runs on the slice."""
    p = open_pairing(data)
    if p:
        raise XVError(f"{what} is refused: pairing {p['n']} is open on {data.get('id')} ({p.get('by')} with "
                      f"{p.get('agent')}, since {p.get('started_at')}: {p.get('why')}). End it first with "
                      f"`xv pairing end {data.get('id')} --next maker|cleaner|inspector`")


# ---------------------------------------------------------------- commands

MOVE_KINDS = ("imports", "renames")


def parse_expect_moves(text):
    kinds = [k.strip() for k in text.split(",")]
    bad = [k for k in kinds if k not in MOVE_KINDS]
    if bad:
        raise XVError(f"--expect-moves takes {' and/or '.join(MOVE_KINDS)}, comma-separated; not {bad[0]!r}")
    return sorted(set(kinds), key=MOVE_KINDS.index)


def parse_renames(pairs):
    out = {}
    for pair in pairs:
        old, eq, new = pair.partition("=")
        if not (old.strip() and eq and new.strip()):
            raise XVError(f"--rename takes Old=New, both names given; not {pair!r}")
        out[old.strip()] = new.strip()
    return out


def cmd_new(a):
    root = repo_root()
    if not re.match(r"^[A-Za-z0-9][A-Za-z0-9._-]*$", a.id):
        raise XVError("a slice id is letters, digits, dot, dash and underscore")
    path = os.path.join(root, XV_DIR, "slices", f"{a.id}.md")
    if os.path.exists(path):
        raise XVError(f"{path} exists; a slice id is used once")
    if not a.by:
        raise XVError("--by is required: a slice record names who set the work going")
    scenario = open(a.scenario_file).read().strip() if a.scenario_file else (a.scenario or "")
    if not scenario:
        raise XVError("a slice needs its scenario in words (--scenario or --scenario-file)")
    data = {name: json.loads(json.dumps(d)) for name, d in FIELDS}
    data.update(id=a.id, title=a.title or a.id, kind=a.kind, originator=a.by,
                created=today(), branch=a.branch or f"xv/{a.id}")
    if a.kind == "prototype":
        data["next"] = "prototype"
        data["axis"] = a.axis
    if a.expect_moves is not None:
        data["expect_moves"] = parse_expect_moves(a.expect_moves)
    if a.rename:
        data["renames"] = parse_renames(a.rename)
    body = BODY_TEMPLATE.format(title=data["title"], scenario=scenario,
                                ignore=("\n".join("- " + v for v in a.ignore) if len(a.ignore) > 1 else a.ignore[0]) if a.ignore
                                else "Nothing stated.",
                                recording=a.recording or "None. A feature starts from words.")
    body = log_line(body, "watch", f"slice opened by {a.by}")
    save(path, data, body)
    print(os.path.relpath(path, root))


def cmd_show(a):
    path, data, body = load(repo_root(), a.id)
    if a.json:
        emit(data, True)
    else:
        print(open(path).read())


def cmd_get(a):
    _, data, _ = load(repo_root(), a.id)
    value = data.get(a.field)
    print(value if isinstance(value, str) else json.dumps(value))


def parse_value(text):
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return text


def cmd_set(a):
    path, data, body = load(repo_root(), a.id)
    value = parse_value(a.value)
    if a.field == "pairings":
        raise XVError("pairings are written by `xv pairing start` and `xv pairing end` only")
    if a.field in LIST_FIELDS:
        raise XVError(f"{a.field} is a list; use `xv record add` so nothing is overwritten")
    if a.field == "status" and value not in STATUSES:
        raise XVError(f"status is one of {sorted(STATUSES)}")
    if a.field == "next":
        value = agent_name(value)
    if a.field == "next" and value not in STEPS + ["prototype"]:
        raise XVError(f"next is one of {STEPS + ['prototype']}")
    if a.field == "forecast" and data.get("forecast") and not a.force:
        raise XVError("the forecast is written once, before the work; the actual goes in spend")
    if a.field == "budget":
        check_budget_change(data, value, a.by)
    data[a.field] = value
    body = log_line(body, a.by or "watch", f"set {a.field}")
    save(path, data, body)


def check_budget_change(data, value, by):
    """A budget is a person's call. Raising one past the team limit is two people's."""
    if not by:
        raise XVError("a budget is set by a person: pass --by <name>")
    old = data.get("budget") or {}
    if not isinstance(value, dict):
        raise XVError("budget is a JSON object, e.g. {\"tokens\": 400000, \"usd\": 3}")
    value["set_by"] = by  # who set the budget: not the originator of the slice
    if old and any(value.get(k, 0) > old.get(k, 0) for k in ("tokens", "usd", "turns") if old.get(k)):
        value["raised_from"] = {k: old.get(k) for k in ("tokens", "usd", "turns") if k in old}


def cmd_add(a):
    path, data, body = load(repo_root(), a.id)
    if a.field not in LIST_FIELDS:
        raise XVError(f"add works on {sorted(LIST_FIELDS)}" + ("; pairings are written by `xv pairing` only"
                                                                if a.field == "pairings" else ""))
    item = parse_value(a.value)
    if not isinstance(item, dict):
        raise XVError("an item is a JSON object")
    if a.field != "slice_only":
        item.setdefault("at", now())
    data[a.field].append(item)
    body = log_line(body, a.by or "watch", f"added to {a.field}")
    save(path, data, body)


def cmd_unmark(a):
    path, data, body = load(repo_root(), a.id)
    marks = data.get("slice_only") or []
    left = [m for m in marks if not (isinstance(m, dict) and m.get("test") == a.test)]
    if len(left) == len(marks):
        raise XVError(f"{a.test} is not marked slice-only")
    data["slice_only"] = left
    body = log_line(body, a.by or "watch", f"unmarked {a.test}; it joins the wall")
    save(path, data, body)


def move_words(assertion):
    """An assertion for comparing: its whitespace and commas dropped, so two tellings of one move that differ
    only there are one. Other punctuation stays, because `==` and `!=` are different moves."""
    return re.sub(r"[\s,]+", "", assertion) if isinstance(assertion, str) else assertion


def same_move(moves, entry):
    """The move already recorded for this file and assertion, if any: one move is recorded once. A slice-only
    move with a line is the same move when the file and the line are the same."""
    if entry.get("line"):
        return next((m for m in moves if m.get("file") == entry.get("file") and m.get("line") == entry["line"]), None)
    return next((m for m in moves if m.get("file") == entry.get("file")
                 and move_words(m.get("assertion")) == move_words(entry.get("assertion"))), None)


def start_commit(data):
    """The commit a slice-only line is read from: where the open pairing began, else where the step began, else HEAD."""
    p = open_pairing(data)
    if p and p.get("start_commit"):
        return p["start_commit"]
    step = data.get("step_start") or {}
    return "HEAD" if step.get("ended") else step.get("commit") or "HEAD"


def cmd_move(a):
    path, data, body = load(repo_root(), a.id)
    for name in ("file", "assertion", "why"):
        if not getattr(a, name):
            raise XVError(f"a moved test names its {name}")
    line_no, line_text, line_count = None, None, None
    if a.slice_only:
        if a.line is None:
            raise XVError("a slice-only move names the line where the removed test starts: --line <n>")
        if a.line < 1:
            raise XVError("--line is a line number, one or more")
        shown = subprocess.run(["git", "show", start_commit(data) + ":" + a.file], cwd=repo_root(),
                               capture_output=True)
        if shown.returncode != 0:  # a file the step made is not there at its start: it is read at HEAD
            shown = subprocess.run(["git", "show", "HEAD:" + a.file], cwd=repo_root(), capture_output=True)
        if shown.returncode != 0:
            raise XVError(f"{a.file} is not in the tree as it was when the step began")
        text = shown.stdout.decode("utf-8", "replace")
        rows = text.split("\n")
        if text.endswith("\n"):
            rows.pop()
        if a.line > len(rows):
            raise XVError(f"{a.file} has {len(rows)} lines as it was when the step began: no line {a.line}")
        line_text = rows[a.line - 1].strip()
        if not line_text:
            raise XVError(f"line {a.line} of {a.file} is blank: name the line where the removed test starts")
        line_no, line_count = a.line, text.count(line_text)
    by = a.by or "maker"
    pairing = open_pairing(data)
    if pairing:
        # a move recorded in a pairing is the person's: they directed the change
        if a.by and a.by != pairing["by"]:
            raise XVError(f"pairing {pairing['n']} is open: a move recorded now is {pairing['by']}'s, "
                          f"not {a.by}'s (pass --by {pairing['by']!r}, or leave --by out)")
        by = pairing["by"]
    entry = {"file": a.file, "assertion": a.assertion, "why": a.why, "by": by, "at": now()}
    if pairing:
        entry["pairing"] = pairing["n"]
    listed = line_text is not None and any(
        s.get("file") == a.file and s.get("test") and any(names_test(line_text, n) for n in test_names(s["test"]))
        for s in data.get("slice_only") or [] if isinstance(s, dict))
    if a.slice_only and listed:
        entry["slice_only"] = True
    if a.deleted:
        entry["deleted"] = True
    if a.slice_only:
        entry.update(line=line_no, line_text=line_text, line_count=line_count)
        entry["removal_named"] = True  # the move says a test was removed, whether or not the wall lists it
    same = same_move(data["moved_tests"], entry)
    if same:
        same.update({k: v for k, v in entry.items() if k in ("slice_only", "deleted", "removal_named")})
    else:
        data["moved_tests"].append(entry)
    body = log_line(body, by, f"moved a test in {a.file}: {a.why}"
                    + (f" (in pairing {pairing['n']})" if pairing else ""))
    if a.to and a.deleted:
        raise XVError("a moved test goes --to a path or is --deleted, not both")
    red = data.get("red")
    if (a.to or a.deleted) and red and a.file in (red.get("files") or []):
        module_of = lambda f: f[:-3].replace("/", ".") if f.endswith(".py") else f
        bare_of = lambda f: module_of(os.path.basename(f))
        files, cmd = list(red["files"]), red.get("command")
        old_cmd = cmd
        if a.deleted:
            files.remove(a.file)
            if cmd:
                gone = (a.file, module_of(a.file), bare_of(a.file))
                cmd = " ".join(t for t in cmd.split(" ") if t not in gone) if files else None
        else:
            files = [a.to if f == a.file else f for f in files]
            if cmd:
                swap = {a.file: a.to, module_of(a.file): module_of(a.to), bare_of(a.file): bare_of(a.to)}
                cmd = " ".join(swap.get(t, t) for t in cmd.split(" "))
        red["files"], red["command"] = files, cmd
        body = log_line(body, by,
                        f"red.files no longer names {a.file}" + (f", now {a.to}" if a.to else "")
                        + ("; red.command is now null: no red file is left" if cmd is None else
                           "; red.command updated to match" if cmd != old_cmd else ""))
    save(path, data, body)


def cmd_override(a):
    """A person declines a standard's fix on this slice. The retro counts these."""
    path, data, body = load(repo_root(), a.id)
    data["overrides"].append({"rule": a.rule, "by": a.by, "why": a.why, "at": now()})
    body = log_line(body, a.by, f"overrode the rule \"{a.rule}\": {a.why}")
    save(path, data, body)


def cmd_stop(a):
    path, data, body = load(repo_root(), a.id)
    if a.seat not in SEATS:
        raise XVError(f"seat is one of {sorted(SEATS)}")
    data["stops"].append({"at": now(), "order": a.order, "seat": a.seat,
                          "question": a.question, "answered_by": [], "answer": None,
                          "budget_seen": data.get("budget")})
    if a.step:
        data["stops"][-1]["step"] = a.step
    data["status"] = "stopped"
    body = log_line(body, "watch", f"stop ({a.order}) for {a.seat}: {a.question}")
    save(path, data, body)


EDIT_FLAGS = {"--edit": "file", "--old": "old", "--new": "new", "--kind": "kind"}
EDIT_KINDS = ("changelog", "test-rename", "test-remove", "doc")
TEST_DECL = re.compile(r"\s*(?:async\s+)?(?:(?:def|func|fn|function)\s+(test\w*)|(?:it|test|specify)\(\s*[\"'])")
BLANK_LINE = re.compile(r"\n[ \t]*\n")
BLOCK_CLOSER = re.compile(r"\s*[})\]]|\s*end\b")


def indent_of(line):
    return len(line) - len(line.lstrip())


def decorator_start(lines, d):
    """Index of the first decorator line above the declaration at `d`, or `d` when it has none."""
    start, depth = d, indent_of(lines[d])
    for j in range(d - 1, -1, -1):
        stripped = lines[j].strip()
        at_depth = indent_of(lines[j]) == depth
        if not stripped or not (indent_of(lines[j]) > depth or (at_depth and stripped.startswith(("@", "#")))):
            break
        if at_depth and stripped.startswith("@"):
            start = j
    return start


def is_whole_test(text, old):
    """Whether `old` is one test from its first decorator to its last line, with no other declaration in it."""
    lines = old.lstrip("\n").splitlines()
    if not old.endswith("\n") or not lines:
        return False
    first = text.count("\n", 0, text.index(old) + len(old) - len(old.lstrip("\n")))
    decl = next((i for i, ln in enumerate(lines) if TEST_DECL.match(ln)), None)
    if decl is None or decorator_start(text.splitlines(), first + decl) != first:
        return False
    lines = lines[decl:]
    depth = indent_of(lines[0])
    rest = [ln for ln in lines[1:] if ln.strip()]
    if not rest:
        return False
    inner = rest[:-1] if BLOCK_CLOSER.match(rest[-1]) and indent_of(rest[-1]) == depth else rest
    if any(indent_of(ln) <= depth for ln in inner):
        return False
    after = [ln for ln in text.split(old, 1)[1].splitlines() if ln.strip()]
    return not after or indent_of(after[0]) <= depth


class OfferAction(argparse.Action):
    """--option starts an option; --settles, --amends and the edit flags belong to the --option just before them."""

    def __call__(self, parser, ns, values, option_string=None):
        opts = ns.options = list(getattr(ns, "options", None) or [])
        if option_string == "--option":
            opts.append({"text": values, "settles": None, "amends": False})
            return
        if not opts:
            parser.error(f"{option_string} needs an --option before it")
        if option_string == "--settles":
            opts[-1]["settles"] = values
        elif option_string in EDIT_FLAGS:
            opts[-1].setdefault("edit", {})[EDIT_FLAGS[option_string]] = values
        else:
            opts[-1]["amends"] = True


def name_change(old, new):
    """(old name, new name) where new differs from old in one stretch, widened to whole identifiers."""
    n = min(len(old), len(new))
    i = 0
    while i < n and old[i] == new[i]:
        i += 1
    j = 0
    while j < n - i and old[len(old) - 1 - j] == new[len(new) - 1 - j]:
        j += 1
    word = lambda c: c.isalnum() or c == "_"
    while i > 0 and word(old[i - 1]):
        i -= 1
    while j > 0 and word(old[len(old) - j]):
        j -= 1
    return old[i:len(old) - j], new[i:len(new) - j]


def check_edit(root, config, n, edit):
    """Refuse an offered edit unless it is exactly one of the four kinds, and exact."""
    for key in EDIT_FLAGS.values():
        if edit.get(key) is None:
            raise XVError(f"option {n}: an edit needs --edit, --old, --new and --kind; {key} is missing")
    file, old, new, kind = edit["file"], edit["old"], edit["new"], edit["kind"]
    if kind not in EDIT_KINDS:
        raise XVError(f"option {n}: --kind is one of {', '.join(EDIT_KINDS)}; not {kind!r}")
    full = os.path.normpath(os.path.join(root, file))
    rel = os.path.relpath(full, root)
    if os.path.isabs(file) or rel.startswith("..") or not os.path.isfile(full):
        raise XVError(f"option {n}: {file} is not a file in this repo")
    if kind == "changelog":
        fits = rel == "CHANGELOG.md"
    elif kind == "doc":
        fits = (rel.endswith(".md") and rel != "CHANGELOG.md" and os.path.basename(rel) != "SKILL.md"
                and not rel.startswith(XV_DIR + os.sep))
    else:
        fits = match_any(rel, (config.get("tests") or {}).get("paths") or [])
    if not fits:
        raise XVError(f"option {n}: a {kind} edit does not fit {file}")
    if not old:
        raise XVError(f"option {n}: --old is empty")
    with open(full) as f:
        text = f.read()
    found = text.count(old)
    if found != 1:
        raise XVError(f"option {n}: --old is found {found} times in {file}; it must be found exactly once")
    if kind in ("changelog", "doc") and (BLANK_LINE.search(old) or BLANK_LINE.search(new)):
        raise XVError(f"option {n}: a {kind} edit holds no blank line, in --old or --new")
    if kind == "test-rename":
        one_line = "\n" not in old + new and old != new and TEST_DECL.match(old) and TEST_DECL.match(new)
        names = name_change(old, new)
        if not one_line or not all(re.fullmatch(r"\w+", x) for x in names):
            raise XVError(f"option {n}: a rename changes one test's name to another test's name and nothing else")
        name = names[0]
        if len(re.findall(rf"(?<!\w){re.escape(name)}(?!\w)", text)) != 1:
            raise XVError(f"option {n}: the name {name} also appears elsewhere in {file}; a rename is one line")
        if re.search(rf"(?<!\w){re.escape(names[1])}(?!\w)", text):
            raise XVError(f"option {n}: the name {names[1]} is already used in {file}")
    if kind == "test-remove" and (new != "" or not is_whole_test(text, old)):
        raise XVError(f"option {n}: a removal's --new is empty, and --old is a whole test")


def cmd_offer(a):
    path, data, body = load(repo_root(), a.id)
    open_stops = [s for s in data["stops"] if s.get("answer") is None]
    if not open_stops:
        raise XVError("no open stop on this slice")
    options = a.options or []
    if not options:
        raise XVError("an offer needs at least one --option")
    for i, o in enumerate(options, 1):
        if not o["settles"]:
            raise XVError(f"option {i} has no --settles: say what is settled if it is picked")
    root = slice_root(path)
    config = load_config(root)
    for i, o in enumerate(options, 1):
        if "edit" in o:
            check_edit(root, config, i, o["edit"])
    if a.recommend is not None and not 1 <= a.recommend <= len(options):
        raise XVError(f"--recommend is one of 1..{len(options)}")
    stop = open_stops[-1]
    stop["options"] = options
    stop["recommended"] = a.recommend
    stop.setdefault("budget_seen", data.get("budget"))
    body = log_line(body, "watch", f"offered {len(options)} options for {stop['order']}")
    save(path, data, body)


def wall_matches(recs, spec, root=None):
    """The recommendations a --accept-wall or --refuse-wall value names: a bare test name, or the same forms the
    coverage check takes (`file::test`, `Class#test`, `module.Class.test`, a path prefix, ` > `). Class and module
    parts are looked for in the recommendation's file, as the coverage check does."""
    named = [r for r in recs if r.get("test") == spec]
    if named:
        return named
    last = lambda name: COVERED_SEPARATOR.split(name or "")[-1].strip()
    for r in recs:
        if last(r.get("test")) != last(spec):
            continue
        text = r.get("test") or ""
        if root and r.get("file") and os.path.isfile(os.path.join(root, r["file"])):
            with open(os.path.join(root, r["file"]), encoding="utf-8", errors="replace") as f:
                text = f.read()
        if covered_name_found(spec, {r.get("file") or "": text}):
            named.append(r)
    return named


def test_block(text, name):
    """The whole test `name` with its decorators and the blank lines that follow it, as text; None when the file
    has no such test; "" when it has one that cannot be removed whole."""
    lines = text.splitlines(keepends=True)
    last = COVERED_SEPARATOR.split(name or "")[-1].strip()
    decls = [i for i, ln in enumerate(lines)
             if (m := TEST_DECL.match(ln)) and m.group(1) == last]
    if not decls:
        return None
    if len(decls) > 1:
        return ""
    d = decls[0]
    start, depth = decorator_start([ln.rstrip("\n") for ln in lines], d), indent_of(lines[d])
    end = d + 1
    while end < len(lines) and (not lines[end].strip() or indent_of(lines[end]) > depth):
        end += 1
    while end > d + 1 and not lines[end - 1].strip():
        end -= 1
    nxt = end
    while nxt < len(lines) and not lines[nxt].strip():
        nxt += 1
    if nxt < len(lines) and indent_of(lines[nxt]) == depth:
        end = nxt
    old = "".join(lines[start:end])
    return old if text.count(old) == 1 and is_whole_test(text, old) else ""


def removal_edits(root, config, recs, picked):
    """The test-remove edits for the recommendations picked; a test already gone from its file is skipped, one that
    cannot be removed cleanly refuses the answer."""
    edits = []
    for n, i in enumerate(sorted(picked), 1):
        r = recs[i]
        full = os.path.join(root, r.get("file") or "")
        if not os.path.isfile(full):
            continue
        with open(full) as f:
            old = test_block(f.read(), r.get("test"))
        if old is None:
            continue
        if not old:
            raise XVError(f"{r['file']}::{r.get('test')} cannot be removed cleanly: it is not one whole test "
                          "with its decorators; nothing was removed")
        edit = {"file": r["file"], "old": old, "new": "", "kind": "test-remove"}
        check_edit(root, config, n, edit)
        edits.append(edit)
    return edits


def answer_wall(data, stop, a, root=None):
    """--test-remove (and the deprecated --accept-wall and --refuse-wall) answer a moves_to_accept stop's wall
    recommendations, and only that. Returns the removal edits the answer makes."""
    wall_flags = (("--test-remove", a.test_remove), ("--accept-wall", a.accept_wall),
                  ("--refuse-wall", a.refuse_wall))
    if stop["order"] != "moves_to_accept":
        for flag, names in wall_flags:
            if names:
                raise XVError(f"{flag} only answers a moves_to_accept stop, not {stop['order']}")
        return []
    recs = data.get("wall_recommendations") or []
    picked = {}  # flag -> the recommendations (by position) its values name
    for flag, names in wall_flags:
        picked[flag] = set()
        for t in names or []:
            found = wall_matches(recs, t, root)
            if not found:
                raise XVError(f"{flag} {t}: no wall recommendation names that test")
            if len(found) > 1:
                files = ", ".join(f"{r.get('file')}::{r.get('test')}" for r in found)
                raise XVError(f"{flag} {t}: {len(found)} wall recommendations have that name ({files}); "
                              "give the file too, as file::test")
            picked[flag].add(next(i for i, r in enumerate(recs) if r is found[0]))
    for i in sorted((picked["--accept-wall"] | picked["--test-remove"]) & picked["--refuse-wall"]):
        raise XVError(f"{recs[i].get('test')} in {recs[i].get('file')} is both accepted and refused; give one")
    if a.accept_wall:
        print("warning: --accept-wall is deprecated (#216); use --test-remove <test>", file=sys.stderr)
    if a.refuse_wall:
        print("warning: --refuse-wall is deprecated (#216); use `xv record unmark` for a test marked slice-only",
              file=sys.stderr)
    removing = picked["--test-remove"] | picked["--accept-wall"]  # every kind of advice takes the test off the wall
    edits = removal_edits(root, load_config(root), recs, removing) if root else []
    picked["--accept-wall"] |= picked["--test-remove"]
    stop["accepted_wall"] = list(a.accept_wall or []) + list(a.test_remove or [])
    stop["refused_wall"] = list(a.refuse_wall or [])
    for i, r in enumerate(recs):
        test = r.get("test")
        r["accepted"] = i in picked["--accept-wall"] or (bool(r.get("accepted")) and i not in picked["--refuse-wall"])
        if r["accepted"]:
            r.pop("refused", None)
            if r.get("recommend") == "mark slice-only" and not any(
                    isinstance(m, dict) and (m.get("file"), m.get("test")) == (r.get("file"), test)
                    for m in data.get("slice_only") or []):
                data.setdefault("slice_only", []).append(
                    {"file": r.get("file"), "test": test, "why": r.get("why"), "accepted": True})
        else:
            r["refused"] = True
            if i in picked["--refuse-wall"]:
                data["slice_only"] = [m for m in data.get("slice_only") or [] if not (
                    isinstance(m, dict) and (m.get("file"), m.get("test")) == (r.get("file"), test))]
    return edits


def stop_outcomes(stop):
    """The outcomes the stop says the test writer did not cover, as the stop wrote them."""
    out = []
    for q in [*(stop.get("fired_questions") or []), stop.get("question") or ""]:
        for o in re.findall(r"did not cover (.+?): ", q):
            if o not in out:
                out.append(o)
    return out


def outcome_named(name, outcome):
    """Whether `--no-test name` names the outcome: by its number, or by its words."""
    name = name.strip()
    m = re.match(r"(\d+)\b", name)
    if m:
        o = re.match(r"\s*(\d+)\b", outcome)
        return bool(o) and o.group(1) == m.group(1)
    words = lambda t: " ".join(t.lower().rstrip(". ").split())
    return bool(name) and words(name) == words(outcome)


def cmd_answer(a):
    root = repo_root()
    path, data, body = load(root, a.id)
    open_stops = [s for s in data["stops"] if s.get("answer") is None]
    if not open_stops:
        raise XVError("no open stop on this slice")
    stop = open_stops[-1]
    who = [w.strip() for w in a.by.split(",") if w.strip()]
    if not who:
        raise XVError("an answer names who gave it")
    alone = stop["seat"] == "two_people" and len(set(who)) < 2
    if alone and not solo(load_config(slice_root(path))):
        raise XVError("this stop is for two people: name both with --by a,b "
                      "(a one-person team sets seats.two_people: solo in .xv/config.yml)")
    if alone:
        stop["solo"] = True
    if a.cause and a.cause.split(":")[0].strip() not in CAUSES:
        raise XVError(f"cause is one of {sorted(CAUSES)}, then a free line after a colon")
    if a.resume and not a.next:
        raise XVError("--resume needs --next: every answer says where the slice goes")
    if a.no_test:
        listed = stop_outcomes(stop)
        shown = "".join(f"\n  {o}" for o in listed) or "\n  (none)"
        for n in a.no_test:
            if not any(outcome_named(n, o) for o in listed):
                raise XVError(f"--no-test {n!r}: no outcome in the open stop is named by that. Name the outcome by "
                              f"its number, such as --no-test 7, or by its words. The stop lists:{shown}")
    pick, settled, edit = None, a.settled, None
    if a.pick is not None:
        options = stop.get("options") or []
        if a.pick == "other":
            pick = "other"
        elif a.pick.isdigit() and 1 <= int(a.pick) <= len(options):
            pick = int(a.pick)
            settled = settled or options[pick - 1]["settles"]
            edit = options[pick - 1].get("edit")
        else:
            raise XVError("--pick is the number of an offered option, or other")
    if edit:
        edit_root = slice_root(path)
        check_edit(edit_root, load_config(edit_root), pick, edit)
    stopped_at = stop.get("step") or data["next"]
    # a stop raised before its work started has nothing to send back; `xv step` marks
    # its pre-step budget stop `pre_step`, and a prototype that ran out of budget has started
    not_started = ((stop["order"] == "setup_failed" and stop.get("step") == "setup")
                   or (stop.get("step") == "prototype"
                       and stop["order"] not in ("prototypes_ready", "prototype_budget_spent"))
                   or (stop["order"] == "budget_spent" and stop.get("pre_step") and a.next == stop.get("step")))
    sends_back = bool(a.next) and a.next != "close" and not not_started and not (
        a.next in STEPS and stopped_at in STEPS and STEPS.index(a.next) > STEPS.index(stopped_at))
    if (pick == "other" and not a.settled) or (sends_back and not settled):
        raise XVError("--settled is required when the answer sends work back or the pick is other: "
                      "say what is now true, so the next agent can act without the chat")
    stop["answered_by"], stop["answer"], stop["answered_at"] = who, a.answer, now()
    if sends_back:
        stop["sendback"] = True
        stop["sendback_to"] = a.next
    for key, value in (("pick", pick), ("settled", settled), ("new_info", a.new_info),
                       ("cause", a.cause), ("why", a.why)):
        if value is not None:
            stop[key] = value
    if a.bundle:
        stop["bundle"] = [b.strip() for b in a.bundle.split(",") if b.strip()]
    if a.no_test:
        stop["no_test"] = [n.strip() for n in a.no_test if n.strip()]
    had_seen = "budget_seen" in stop
    seen = stop.pop("budget_seen", None)
    if had_seen and seen != data.get("budget"):
        amounts = lambda b: b and {k: b[k] for k in ("tokens", "usd", "turns") if k in b}
        stop["budget_change"] = {"from": amounts(seen), "to": amounts(data.get("budget"))}
    scribed = [name for name, value in (("settled", settled), ("new_info", a.new_info),
                                        ("cause", a.cause)) if value]
    edits = ([edit] if edit else []) + answer_wall(data, stop, a, slice_root(path))
    if "slice_only_marks" in [stop["order"], *(stop.get("bundle") or [])]:
        for m in data.get("slice_only") or []:
            if isinstance(m, dict):
                m["accepted"] = True
    data["status"] = "working" if a.resume else data["status"]
    if a.next:
        data["next"] = a.next
    if stop["seat"] == "two_people" or stop["order"] == "ready_to_merge" or a.decision:
        rec = write_decision(slice_root(path), data["id"], who, stop, a.answer
                             + ("\n\nDecided by one person: this repo runs solo (seats.two_people: solo)."
                                if stop.get("solo") else ""))
        entry = {"date": today(), "who": who, "decision": a.answer, "record": rec}
        if stop.get("settled"):
            entry["settled"] = stop["settled"]
        data["decisions"].append(entry)
    body = log_line(body, ",".join(who), f"answered {stop['order']}: {a.answer}")
    if scribed:
        body = log_line(body, "watch", f"scribe: wrote {', '.join(scribed)} for {stop['order']} "
                                       f"as the scribe of {','.join(who)}")
    if edits:
        make_directed_edit(slice_root(path), path, data, body, stop, edits, who)
        return
    save(path, data, body)


def rename_in_record(data, file, old_name, new_name):
    """A renamed test keeps its place in slice_only and wall_recommendations; other names are left alone."""
    for field in ("slice_only", "wall_recommendations"):
        for entry in data.get(field) or []:
            test = entry.get("test") if isinstance(entry, dict) else None
            if test and entry.get("file") in (None, file) and test.rsplit(".", 1)[-1] == old_name:
                entry["test"] = test[:len(test) - len(old_name)] + new_name


def make_directed_edit(root, path, data, body, stop, edits, who):
    """Make exactly the edits the person picked, in their own commit, then run the suite and the orders."""
    by = " and ".join(who)
    before = {}  # each file as it was, to undo the edits when they turn the suite red
    for edit in edits:
        file, old, new, kind = edit["file"], edit["old"], edit["new"], edit["kind"]
        full = os.path.join(root, file)
        with open(full) as f:
            text = f.read()
        before.setdefault(full, text)
        with open(full, "w") as f:
            f.write(text.replace(old, new, 1))
        if kind in ("test-rename", "test-remove"):
            data["moved_tests"].append({"file": file, "assertion": f"was: {old.strip()}; now: {new.strip() or 'removed'}",
                                        "why": f"directed by {by}: {kind}", "by": ",".join(who), "at": now()})
            if kind == "test-rename":
                rename_in_record(data, file, *name_change(old, new))
        body = log_line(body, ",".join(who), f"directed a {kind} edit in {file}")
    files = list(dict.fromkeys(e["file"] for e in edits))
    file = ", ".join(files)
    kind = edits[0]["kind"] if len({e["kind"] for e in edits}) == 1 else "directed"
    config = load_config(root)
    data["suite"], suite_out = run_suite(root, config, data.get("base"), data.get("id"))
    if stop["order"] == "moves_to_accept" and data["suite"] == "red":
        # the suite was green at the inspector; a removal that breaks it is undone, in any language.
        # With no tests.command there is no suite to break, so the removal stands
        for full, text in before.items():
            with open(full, "w") as f:
                f.write(text)
        failing = [n for n in failing_tests(suite_out or "") if not n.startswith(("(failures=", "(errors="))]
        raise XVError(f"the suite is red after removing the tests from {file}"
                      + (f" (failing: {', '.join(failing)})" if failing else "")
                      + "; every removal is undone and nothing is recorded")
    step = stop.get("step") or data["next"]
    if data["suite"] == "red" and step == "test-writer":
        # at the test-writer step the slice's own red is meant to fail; only a failure outside it makes the suite red
        failing = [n for n in failing_tests(suite_out or "") if not n.startswith(("(failures=", "(errors="))]
        own = own_red_names(root, data, data.get("base"))
        if failing and all(in_own_red(own, n) for n in failing):
            data["suite"] = "green"
    # the stop this answer closed, and the ones bundled with it, do not fire again from the packet they came from
    closed = {stop["order"], *(stop.get("bundle") or [])}
    v = orders.verdict(data, step, config, closed=closed)
    body = apply_verdict(data, body, step, v)
    save(path, data, body)
    rel = os.path.relpath(path, root)
    paths = [*files, rel]
    if data.get("packet"):
        packet = os.path.join(root, data["packet"])
        with open(packet) as f:
            packet_text = f.read()
        heading = "## Directed edits after the inspector"
        had = heading in packet_text or "## Directed edits after the guardian" in packet_text  # the heading before #168
        packet_text = packet_text.rstrip("\n") + ("\n" if had else f"\n\n{heading}\n\n") \
            + "".join(f"- {e['file']} ({e['kind']}): directed by {by}\n" for e in edits)
        with open(packet, "w") as f:
            f.write(packet_text)
        paths.append(data["packet"])
    git(["add", "--", *paths], root)
    git(["commit", "-q", "--no-verify", "-m", f"xv({data['id']}): {kind} edit in {file}, directed by {by}",
         "--", *paths], root)
    emit(v, True)
    if v["stop"]:
        sys.exit(10)


def write_decision(root, slice_id, who, stop, answer):
    """A short record of a decision, with who took part. Binds later agents."""
    d = os.path.join(root, XV_DIR, "decisions")
    os.makedirs(d, exist_ok=True)
    base = f"{today()}-{slice_id}"
    path, n = os.path.join(d, base + ".md"), 2
    while os.path.exists(path):
        path, n = os.path.join(d, f"{base}-{n}.md"), n + 1
    with open(path, "w") as f:
        f.write(f"---\ndate: {today()}\nslice: {slice_id}\nwho: {json.dumps(who)}\n"
                f"order: {stop['order']}\n---\n\n# {stop['question']}\n\n{answer}\n"
                + (f"\n## Settled\n\n{stop['settled']}\n" if stop.get("settled") else ""))
    return os.path.relpath(path, root)


REPORT_RE = re.compile(r"```xv-report\s*\n(.*?)\n```", re.S)


def extract_report(text):
    found = REPORT_RE.findall(text)
    if not found:
        # Claude's JSON output wraps the final message in "result", Grok's in "text"
        try:
            outer = json.loads(text)
            for key in ("result", "text"):
                if isinstance(outer, dict) and isinstance(outer.get(key), str) and REPORT_RE.search(outer[key]):
                    return extract_report(outer[key])
        except json.JSONDecodeError:
            pass
        # opencode --format json: one event per line, text parts carry the message
        texts = []
        last_codex = None
        for line in text.splitlines():
            try:
                ev = json.loads(line)
            except json.JSONDecodeError:
                continue
            item = ev.get("item") if isinstance(ev, dict) else None
            if isinstance(item, dict) and item.get("type") == "agent_message":
                last_codex = item.get("text", "")
            part = ev.get("part") if isinstance(ev, dict) else None
            if isinstance(part, dict) and part.get("type") == "text":
                texts.append(part.get("text", ""))
        # codex exec --json: the report is in the last agent_message
        if last_codex is not None:
            return extract_report(last_codex) if REPORT_RE.search(last_codex) else None
        if texts:
            joined = "\n".join(texts)
            if REPORT_RE.search(joined):
                return extract_report(joined)
        return None
    try:
        return json.loads(found[-1])
    except json.JSONDecodeError as e:
        raise XVError(f"the xv-report block is not JSON: {e}")


def claude_session_messages(text):
    """Claude's result JSON holds the last message only: the run's messages are in its session transcript."""
    try:
        outer = json.loads(text)
    except json.JSONDecodeError:
        return []
    session_id = outer.get("session_id") if isinstance(outer, dict) else None
    path = claude_transcript(session_id) if isinstance(session_id, str) else None
    return claude_session_texts(path) if path else []


def extract_run_report(text):
    """The last report block of the whole run, for a harness that shows every message: codex's agent messages or
    opencode's text parts. The last message is read first (`extract_report`)."""
    report = extract_report(text)
    if report is not None:
        return report
    texts = []
    for line in text.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(event, dict):
            continue
        item, part = event.get("item"), event.get("part")
        if isinstance(item, dict) and item.get("type") == "agent_message":
            texts.append(item.get("text", ""))
        elif isinstance(part, dict) and part.get("type") == "text":
            texts.append(part.get("text", ""))
    if not texts:
        texts = claude_session_messages(text)
    for message in reversed(texts):
        if isinstance(message, str) and REPORT_RE.search(message):
            return extract_report(message)
    return None


def apply_report(data, body, agent, text):
    """Apply a worker's final message to the record. Returns (body, report)."""
    report = extract_run_report(text)
    checks = data.setdefault("checks", {})
    if report is None:
        report = {"agent": agent, "status": "no-report", "summary": "ended without an xv-report block"}
        checks.setdefault("reports", []).append(report)
        return log_line(body, agent, report["summary"]), None
    if report.get("agent") in OLD_AGENTS:
        report["agent"] = OLD_AGENTS[report["agent"]]  # a report that names its agent as before #168
    report.setdefault("agent", agent)
    # only the agents that may move a test record one; the inspector's count is not a record
    moves = report.get("moved_tests") if agent in ("maker", "cleaner") else None
    for mv in moves if isinstance(moves, list) else []:
        if isinstance(mv, dict) and all(mv.get(k) for k in ("file", "assertion", "why")):
            mv.setdefault("by", agent)
            mv.setdefault("at", now())
            if not same_move(data["moved_tests"], mv):
                data["moved_tests"].append(mv)
    if agent == "test-writer" and report.get("red"):
        old = data.get("red")
        if old and any(s.get("step") == "maker" for s in data.get("spend") or []):
            files = list(old.get("files") or [])
            files += [f for f in report["red"].get("files") or [] if f not in files]
            data["red"] = {**report["red"], "files": files}
        else:
            data["red"] = report["red"]
    if agent == "test-writer":
        for key, need in (("old_tests_to_move", ("file", "test", "why")), ("may_not_files_needed", ("file", "why"))):
            listed = report.get(key) if isinstance(report.get(key), list) else []
            data[key] = [e for e in listed
                         if isinstance(e, dict) and all(isinstance(e.get(k), str) and e[k] for k in need)]
    if agent == "test-writer" and isinstance(report.get("slice_only"), list):
        kept = [m for m in data.get("slice_only") or []
                if not any(isinstance(n, dict) and n.get("test") == m.get("test")
                           for n in report["slice_only"])]
        accepted = {m.get("test"): m for m in data.get("slice_only") or [] if isinstance(m, dict) and m.get("accepted")}
        # an agent cannot accept its own mark; only a person's answer, or the config's listed files, do
        data["slice_only"] = kept + [accepted.get(n.get("test"), {k: v for k, v in n.items() if k != "accepted"})
                                     if isinstance(n, dict) else n for n in report["slice_only"]]
    if agent == "inspector" and isinstance(report.get("wall_recommendations"), list):
        old = data.get("wall_recommendations") or []

        def mark_key(r):
            return (r.get("file"), r.get("test"))
        accepted_before = {mark_key(r) for r in old if r.get("accepted")}
        refused = {mark_key(r) for r in old if r.get("refused")}
        data["wall_recommendations"] = [
            {**{k: v for k, v in r.items() if k != "refused"},
             "accepted": mark_key(r) in accepted_before,
             **({"refused": True} if mark_key(r) in refused else {})}
            for r in report["wall_recommendations"] if isinstance(r, dict)]
        said = {mark_key(r) for r in data["wall_recommendations"]}
        # a recommendation a person accepted stays on the record when the next pass leaves it out
        data["wall_recommendations"] += [r for r in old if isinstance(r, dict) and r.get("accepted")
                                         and mark_key(r) not in said]
    if agent == "forecaster" and report.get("forecast") and not data.get("forecast"):
        data["forecast"] = report["forecast"]
    keep = {k: report.get(k) for k in ("agent", "status", "summary", "stop", "why", "shape_actual",
                                       "picture_change", "shape_breadth", "shape_proposals",
                                       "candidate_standards", "applied") if report.get(k) is not None}
    keep["at"] = now()
    checks.setdefault("reports", []).append(keep)
    return log_line(body, agent, f"{report.get('status', '?')}: {report.get('summary', '')}"), report


def has_build(data):
    return isinstance(data.get("build"), dict)


def build_commit(root, data):
    """The build's commit as the slice opened with it; for a record that has none, the ref as it resolves now.
    "" when neither resolves (the branch was deleted)."""
    stored = data["build"].get("commit")
    if stored and subprocess.run(["git", "cat-file", "-e", stored + "^{commit}"], cwd=root,
                                 capture_output=True).returncode == 0:
        return stored
    return git(["rev-parse", "--verify", "-q", data["build"]["ref"] + "^{commit}"], root, check=False).strip()


def wall_for_build(root, data, res):
    if has_build(data) and res.get("unrecorded"):
        # the build's own change to a test file stops once: a person has answered, and the file is still as the build left it
        asked = " ".join(s.get("question") or "" for s in data["stops"]
                         if s.get("order") == "unrecorded_move" and s.get("answer") is not None)
        build = build_commit(root, data)
        if not build:
            # a check that cannot run stops for a person and never passes: the files stay unrecorded
            res["note"] = (f"the build {data['build'].get('ref')} no longer resolves and the record holds no commit "
                           "for it, so the build's own changes to test files cannot be told from the slice's")
            return res
        seen = {}  # the file's content at each answered stop: a person accepted it as it was then
        for s in data["stops"]:
            if s.get("order") == "unrecorded_move" and s.get("answer") is not None:
                for f, blob in (s.get("blobs") or {}).items():
                    seen.setdefault(f, set()).add(blob)
        blobs = {f: git(["hash-object", f], root, check=False).strip() for f in res["unrecorded"]}
        res["unrecorded"] = [f for f in res["unrecorded"] if f not in asked or (
            blobs[f] not in seen.get(f, ()) and
            subprocess.run(["git", "diff", "--quiet", build, "--", f], cwd=root).returncode != 0)]
        res["blobs"] = {f: b for f, b in blobs.items() if f in res["unrecorded"]}
        res["ok"] = not res["unrecorded"]
    return res


def expected_moves(root, data, config):
    """Record the moves the slice expects; the wall reads the record from disk, so it is saved first."""
    if not data.get("expect_moves"):
        return
    moves.apply(root, data, config)
    path, _, body = load(root, data["id"])
    save(path, data, body)


def test_names(text):
    """The names a test may be found by: `Class > name` gives `name`, `Class.name` gives `name`, a title stays
    whole. A name with `::` or `#` is cut at the last one; what is left must be a plain name. Empty when no name
    can be read."""
    seg = str(text).split(";")[0].split(">")[-1].strip()
    if re.search(r"::|#", seg):
        seg = re.split(r"::|#", seg)[-1]
        if not re.fullmatch(r"[\w.]*\w", seg):
            return []
    if not seg:
        return []
    names = [seg]
    last = seg.split(".")[-1]
    if last != seg and re.fullmatch(r"\w+", last) and re.fullmatch(r"[\w.]+", seg):
        names.append(last)
    return names


def test_still_there(root, file, names):
    path = os.path.join(root, file)
    if not os.path.isfile(path):
        return False
    with open(path, encoding="utf-8", errors="replace") as f:
        body = f.read()
    return any(re.search(r"(?<!\w)" + re.escape(n) + r"(?!\w)", body) for n in names)


def removals_not_made(root, data, agent, report):
    """What the record says was removed, or the cleaner owed, and is still in the tree: "file: test", or a file.
    A test name that cannot be read is listed too: the check never passes on a name it cannot read."""
    kept = {(k.get("file"), (test_names(k.get("test") or "") or [""])[-1]) for k in (report or {}).get("kept") or []
            if agent == "cleaner" and isinstance(k, dict) and str(k.get("why") or "").strip()}
    left = []

    def check(file, names):
        if not names:
            item = f"{file}: the test name could not be read"
        elif (file, names[-1]) not in kept and test_still_there(root, file, names):
            item = f"{file}: {names[-1]}"
        else:
            return
        if item not in left:
            left.append(item)

    if agent == "cleaner":
        for m in data.get("slice_only") or []:
            if isinstance(m, dict) and m.get("accepted") and m.get("file") and m.get("test"):
                check(m["file"], test_names(m["test"]))
    for m in data.get("moved_tests") or []:
        if not isinstance(m, dict) or not m.get("file"):
            continue
        if m.get("deleted") and os.path.exists(os.path.join(root, m["file"])):
            if m["file"] not in left:
                left.append(m["file"])
        elif m.get("line") and m.get("line_text"):
            path = os.path.join(root, m["file"])
            if os.path.isfile(path):
                with open(path, encoding="utf-8", errors="replace") as f:
                    now_count = f.read().count(m["line_text"])
                if now_count >= m.get("line_count", 1):
                    item = f"{m['file']}: line {m['line']}: {m['line_text']}"
                    if item not in left:
                        left.append(item)
        elif (m.get("slice_only") or m.get("removal_named")) and isinstance(m.get("assertion"), str):
            name = move_test_name(m["assertion"])
            check(m["file"], [name] if name else [])
    return left


def cmd_report(a):
    path, data, body = load(repo_root(), a.id)
    refuse_in_pairing(data, f"a {a.agent} report")
    text = sys.stdin.read() if a.file == "-" else open(a.file).read()
    red_before = data.get("red")
    body, report = apply_report(data, body, a.agent, text)
    reported = ((report or {}).get("red") or {}).get("command") if a.agent == "test-writer" else None
    if reported and joined_unsafely(reported):
        data["red"] = red_before  # as `xv step` does: a refused red is not kept, and red_joined_unsafely is set
        if not has_build(data):  # no landing on a slice not from a build, so it is set here
            writer = data.setdefault("checks", {}).setdefault("test-writer", {})
            writer["red_fails"] = None
            writer["red_joined_unsafely"] = reported
    save(path, data, body)
    if a.agent == "test-writer" and has_build(data):
        # a session-mode test-writer step left a checkout at the base: land the red written there, as `xv step` does
        # (record does not import run: the landing runs there, with the whole report on its stdin)
        p = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "run.py"),
                            "land-test-writer", a.id], cwd=slice_root(path), input=json.dumps(report or {}),
                           capture_output=True, text=True)
        if p.returncode != 0:
            raise XVError(p.stderr.strip() or "landing the test writer's red failed")
    if a.agent in ("maker", "cleaner"):
        # the same move checks `xv step` runs after these agents; the wall reads the record from disk
        root = repo_root()
        config = load_config(slice_root(path))
        expected_moves(root, data, config)
        data["checks"].setdefault(a.agent, {})["wall"] = wall_for_build(
            root, data, wall.check_or_note(root, data["id"], config))
        save(path, data, body)
    if a.agent != "test-writer" or not has_build(data):
        # as `xv step` does after every step: a removal the record names, still in the tree
        data["checks"].setdefault(a.agent, {})["removal_not_made"] = removals_not_made(
            slice_root(path), data, a.agent, report)
        save(path, data, body)
    emit(report or {"agent": a.agent, "status": "no-report"}, True)


def accepted_by_listed_decision(root, data, pdata):
    """accepted holds only when accepted_by is a decision on this slice that answered a shape_or_pitch stop."""
    rel = pdata.get("accepted_by")
    if not rel or rel not in [d.get("record") for d in data.get("decisions") or []]:
        return False
    full = os.path.join(root, rel)
    if not os.path.exists(full):
        return False
    ddata, _ = read_doc(full)
    return ddata.get("order") == "shape_or_pitch"


def record_sendback(data, body, agent, order, keys, summary, target):
    """The watch's own send-back, kept like an answered stop so that `xv prompt` and `xv decisions` read it."""
    at = now()
    question = f"The {agent} step missed the scenario: {summary}"
    data["stops"].append({"at": at, "step": agent, "order": order, "seat": "watch", "question": question,
                          "answered_by": ["watch"], "answer": f"sent back to the {target}", "answered_at": at,
                          "settled": f"The slice came back to the {target} without a stop. {summary}",
                          "cause": "watch: the slice missed its scenario", "keys": keys,
                          "report_n": orders.report_index(data, agent), "packet": data.get("packet")})
    data["next"] = target
    return log_line(body, "watch", f"sent back to the {target}, answered {order}: {summary}")


def cmd_packet(a):
    """Attach the inspection report and copy its two fixed fields."""
    root = repo_root()
    path, data, body = load(root, a.id)
    pdata, _ = read_doc(a.file)
    for field, allowed in packetlib.ALLOWED.items():
        if pdata.get(field) not in allowed:
            raise XVError(f"the packet's {field} must be {' or '.join(allowed)}, found {pdata.get(field)!r}")
    checks = data.setdefault("checks", {}).setdefault("inspector", {})
    # the packet checks `xv step` runs: the lint, and the packet's count of expected moves
    try:
        checks.update(packetlib.packet_checks(a.file, data, slice_root(path)))
    except XVError as e:
        checks["packet_problems"] = [str(e)]
    inspector_facts(slice_root(path), data, checks, os.path.abspath(a.file))
    if checks.get("expected_moves_fixed"):
        body = log_line(body, "watch", checks["expected_moves_fixed"])
    body = log_line(body, "inspector", f"packet: shape_change={data['shape_change']}, "
                                      f"pitch_contradiction={data['pitch_contradiction']}")
    v = orders.verdict(data, "inspector", load_config(slice_root(path)))
    body = apply_verdict(data, body, "inspector", v)
    save(path, data, body)


def inspector_facts(root, data, checks, packet_file):
    """The inspection report, as facts in the record: the fields the watch reads, and the checks orders reads."""
    pdata, pbody = read_doc(packet_file)
    for field in packetlib.ALLOWED:
        v = pdata.get(field)
        # a missing or malformed field waits for people, never for no one
        if field == "shape_change" and v == "accepted" and accepted_by_listed_decision(root, data, pdata):
            data[field] = v
        else:
            data[field] = v if v in packetlib.YES_NO else "yes"
    found = packetlib.misses(pbody) if pdata.get("change_misses_scenario") == "yes" else []
    data["change_misses_scenario"] = "yes" if found else "no"
    # a miss listed under a front matter that says no: the packet disagrees with itself, and a person settles it
    checks["miss_disagreement"] = packetlib.misses(pbody) if pdata.get("change_misses_scenario") == "no" else []
    report = orders.last_report(data, "inspector") or {}
    checks["misses"] = found
    checks["miss_amend"] = any(m["amend"] for m in found)
    checks["picture_change"] = pdata.get("picture_change") or report.get("picture_change")
    checks["shape_breadth"] = pdata.get("shape_breadth") or report.get("shape_breadth")
    data["packet"] = os.path.relpath(packet_file, root)
    # where the work stood when this pass wrote its packet: a re-pass reads only what comes after
    checks["packet_head"] = git(["rev-parse", "HEAD"], root).strip()


def apply_verdict(data, body, agent, v):
    """Write what orders returned into the record: the stop, or the send-backs, and where `next` goes."""
    st = v["stop"]
    if st:
        already = any(s.get("order") == st["order"] and not s.get("answer") for s in data["stops"])
        if not already:
            blobs = ((data.get("checks", {}).get(agent) or {}).get("wall") or {}).get("blobs")
            data["stops"].append({"at": now(), "step": agent, "order": st["order"], "seat": st["seat"],
                                  "question": st["question"], "answered_by": [], "answer": None,
                                  "also": [f["order"] for f in v["fired"] if f is not st],
                                  "budget_seen": data.get("budget"),
                                  "fired_questions": [f["question"] for f in v["fired"]
                                                      if f["order"] == "red_misses_scenario"],
                                  **({"blobs": blobs} if blobs and st["order"] == "unrecorded_move" else {}),
                                  **({"breadth": st["breadth"]} if st.get("breadth") else {})})
            body = log_line(body, "watch", f"stop ({st['order']}) for {st['seat']}: {st['question']}")
        data["status"] = "ready" if st["order"] == "ready_to_merge" else "stopped"
    else:
        for f in v["fired"]:
            if f.get("sendback"):
                body = record_sendback(data, body, agent, f["order"], f["sendback"]["misses"],
                                       f["question"], f["sendback"]["to"])
    if v.get("next"):
        data["next"] = v["next"]
    return body


def cmd_export(a):
    """The record as a pull request body, for teams whose record home is the PR."""
    path, data, body = load(repo_root(), a.id)
    out = [f"## {data['title']}", "", f"Slice `{data['id']}`, set going by {data['originator']}.", ""]
    m = re.search(r"## Scenario\n\n(.*?)\n\n## ", body, re.S)
    if m:
        out += ["### Scenario", "", m.group(1).strip(), ""]
    if data["moved_tests"]:
        out += ["### Moved tests", ""] + [f"- `{t['file']}`: {t['assertion']} ({t['why']})"
                                          for t in data["moved_tests"]] + [""]
    out += [f"shape_change: {data['shape_change']} · pitch_contradiction: {data['pitch_contradiction']}", ""]
    if data.get("packet"):
        ppath = os.path.join(slice_root(path), data["packet"])
        if os.path.exists(ppath):
            out += ["<details><summary>Inspection report</summary>", "",
                    read_doc(ppath)[1].strip(), "", "</details>", ""]
    out += ["<details><summary>Slice record</summary>", "", "```", open(path).read(), "```",
            "", "</details>"]
    print("\n".join(out))


# ---------------------------------------------------------------- estimation guide

GUIDE_HEADER = """# Estimation guide

One row per harness and model per closed slice. The forecaster appends the rows
when a slice closes; nobody edits a row in place. Anyone may revert a row by
deleting it. `xv record guide-verify` refuses an edited or reordered row.

A forecast uses only rows with the same harness and model.
A row whose why starts with "after amendment" adds to the earlier rows of the same slice, harness and model; read them as one slice.

| slice | closed | harness | model | forecast tokens | actual tokens | gap | forecast usd | actual usd | wall s | shape forecast | shape actual | why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
"""


def guide_path(root):
    return os.path.join(root, XV_DIR, "estimation.md")


def guide_rows(text):
    return [line for line in text.splitlines()
            if line.startswith("| ") and not line.startswith("| slice ") and not line.startswith("| ---")]


def actual_by_key(spend):
    keys = {}
    for s in spend:
        key = (s.get("harness") or "?", s.get("model") or "?")
        k = keys.setdefault(key, {"tokens": 0, "usd": 0.0, "wall_s": 0.0})
        k["tokens"] += row_tokens(s)
        k["usd"] += float(s.get("usd") or 0)
        k["wall_s"] += float(s.get("wall_s") or 0)
    return keys


def cmd_guide_append(a):
    root = repo_root()
    path, data, _ = load(root, a.id)
    gpath = guide_path(slice_root(path))
    text = open(gpath).read() if os.path.exists(gpath) else GUIDE_HEADER
    spend, why, after = data.get("spend"), a.why, False
    if any(r.split("|")[1].strip() == data["id"] for r in guide_rows(text)):
        if data.get("guide_spend") is None:
            raise XVError(f"the guide already has {data['id']}; one entry per closed slice")
        # closed again after an amendment: rows for the spend since the first close; the first rows stay as they are
        spend, after = spend[data["guide_spend"]:], True
        if not spend:
            raise XVError(f"no spend in the record since {data['id']} was first closed")
        why = f"after amendment: {a.why}" if a.why else a.why
    if not data.get("spend"):
        raise XVError("no actual spend in the record; the watch writes it as the work runs")
    if not a.why:
        raise XVError("one line on why the gap is what it is (--why)")
    forecast = data.get("forecast") or {}
    by_key = {(f.get("harness"), f.get("model")): f for f in forecast.get("rows", [])} if not after else {}
    rows = []
    for (harness, model), act in sorted(actual_by_key(spend).items()):
        f = by_key.get((harness, model), {})
        ftok = f.get("tokens")
        gap = f"{(act['tokens'] - ftok) / ftok:+.0%}" if ftok else "no forecast"
        cells = [data["id"], today(), harness, model, ftok if ftok is not None else "",
                 act["tokens"], gap, f.get("usd", ""), f"{act['usd']:.2f}", f"{act['wall_s']:.0f}",
                 forecast.get("shape_breadth", ""), a.shape or "", why]
        rows.append("| " + " | ".join(str(c).replace("|", "/") for c in cells) + " |")
    with open(gpath, "w") as fh:
        fh.write(text.rstrip("\n") + "\n" + "\n".join(rows) + "\n")
    print("\n".join(rows))


def cmd_guide_verify(a):
    """Append-only: every row at HEAD is a row from the base, unchanged and in order,
    or a new row after all of them. A deleted row is a revert and is allowed."""
    root = repo_root()
    rel = os.path.join(XV_DIR, "estimation.md")
    now_path = os.path.join(root, rel)
    if not os.path.exists(now_path):
        print("no estimation guide")
        return
    current = guide_rows(open(now_path).read())
    base_text = git(["show", f"{a.base}:{rel}"], root, check=False)
    base = guide_rows(base_text)
    base_set = set(base)
    seen_new, last_base_index = False, -1
    problems = []
    for row in current:
        if row in base_set:
            if seen_new:
                problems.append(f"an older row was moved after a new one: {row[:80]}")
            idx = base.index(row)
            if idx < last_base_index:
                problems.append(f"rows were reordered: {row[:80]}")
            last_base_index = idx
        else:
            seen_new = True
            slice_id = row.split("|")[1].strip()
            if any(b.split("|")[1].strip() == slice_id for b in base):
                problems.append(f"row for {slice_id} was edited in place (or added twice)")
    if problems:
        die("the estimation guide is append-only:\n  " + "\n  ".join(problems), 2)
    print(f"estimation guide ok: {len(current)} rows, {len([r for r in current if r not in base_set])} new")


# ---------------------------------------------------------------- main

def main(argv=None):
    p = argparse.ArgumentParser(prog="xv record", description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("new", help="open a slice record")
    s.add_argument("id")
    s.add_argument("--title")
    s.add_argument("--by", help="who set the work going")
    s.add_argument("--kind", choices=["feature", "defect", "prototype", "refactor"], default="feature")
    s.add_argument("--scenario")
    s.add_argument("--scenario-file")
    s.add_argument("--expect-moves", help="the test changes the person expects: imports, renames, or both")
    s.add_argument("--rename", action="append", help="Old=New, a name this slice renames; one flag per pair")
    s.add_argument("--ignore", action="append", help="what this slice may ignore; repeat the flag for more")
    s.add_argument("--recording", help="path to the recording, for a defect")
    s.add_argument("--branch")
    s.add_argument("--axis", help="for a prototype slice: the one axis the three differ on")
    s.set_defaults(fn=cmd_new)

    s = sub.add_parser("show")
    s.add_argument("id")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_show)

    s = sub.add_parser("get")
    s.add_argument("id")
    s.add_argument("field")
    s.set_defaults(fn=cmd_get)

    s = sub.add_parser("set", help="set one field (not a list)")
    s.add_argument("id")
    s.add_argument("field")
    s.add_argument("value")
    s.add_argument("--by")
    s.add_argument("--force", action="store_true")
    s.set_defaults(fn=cmd_set)

    s = sub.add_parser("add", help="append one item to a list field")
    s.add_argument("id")
    s.add_argument("field")
    s.add_argument("value")
    s.add_argument("--by")
    s.set_defaults(fn=cmd_add)

    s = sub.add_parser("move", help="record a moved test")
    s.add_argument("id")
    s.add_argument("--file")
    s.add_argument("--assertion")
    s.add_argument("--why")
    s.add_argument("--to", help="the new path of a file that moved")
    s.add_argument("--deleted", action="store_true", help="the whole file was removed")
    s.add_argument("--slice-only", action="store_true", help="a slice-only test removed after green")
    s.add_argument("--line", type=int, help="with --slice-only: the line where the removed test starts, in the file "
                   "at the commit where the step (or pairing) began")
    s.add_argument("--by")
    s.set_defaults(fn=cmd_move)

    s = sub.add_parser("unmark", help="take a test off slice_only so it joins the wall")
    s.add_argument("id")
    s.add_argument("--test", required=True)
    s.add_argument("--by")
    s.set_defaults(fn=cmd_unmark)

    s = sub.add_parser("override", help="a person declines a standard's fix on this slice")
    s.add_argument("id")
    s.add_argument("--rule", required=True, help="the rule, as it reads in .xv/standards.md")
    s.add_argument("--by", required=True)
    s.add_argument("--why", required=True)
    s.set_defaults(fn=cmd_override)

    s = sub.add_parser("stop", help="raise a stop for a seat")
    s.add_argument("id")
    s.add_argument("--order", required=True)
    s.add_argument("--seat", required=True)
    s.add_argument("--question", required=True)
    s.add_argument("--step", type=agent_name, help="the step the stop was raised at")
    s.set_defaults(fn=cmd_stop)

    s = sub.add_parser("offer", help="put the choices to the person on the open stop")
    s.add_argument("id")
    s.add_argument("--option", action=OfferAction)
    s.add_argument("--settles", action=OfferAction)
    s.add_argument("--amends", action=OfferAction, nargs=0)
    for flag in EDIT_FLAGS:
        s.add_argument(flag, action=OfferAction, help="a directed edit on the --option before it")
    s.add_argument("--recommend", type=int)
    s.set_defaults(fn=cmd_offer)

    s = sub.add_parser("answer", help="a person answers the open stop")
    s.add_argument("id")
    s.add_argument("--by", required=True, help="comma-separated names")
    s.add_argument("--answer", required=True)
    s.add_argument("--next", type=agent_name, choices=STEPS + ["prototype"])
    s.add_argument("--resume", action="store_true")
    s.add_argument("--decision", action="store_true", help="write a decision record")
    s.add_argument("--pick", help="the number of the offered option, or other")
    s.add_argument("--settled", help="what is now true, for the next agent")
    s.add_argument("--new-info", dest="new_info", help="what the person brought that no agent had, or none")
    s.add_argument("--cause", help="decision, environment, tool, agent or watch, then a free line")
    s.add_argument("--why", help="the person's reason")
    s.add_argument("--bundle", help="comma-separated orders the same reply answered")
    s.add_argument("--no-test", dest="no_test", action="append", metavar="N",
                   help="settle scenario outcome N as having no test, so it does not stop again; repeat per outcome")
    s.add_argument("--test-remove", dest="test_remove", action="append", metavar="TEST",
                   help="take the inspector's advice to remove this test (or file::test) and remove it from its "
                        "file; repeat per test")
    s.add_argument("--accept-wall", dest="accept_wall", action="append", metavar="TEST",
                   help="deprecated (#216): use --test-remove")
    s.add_argument("--refuse-wall", dest="refuse_wall", action="append", metavar="TEST",
                   help="deprecated (#216): use `xv record unmark`")
    s.set_defaults(fn=cmd_answer)

    s = sub.add_parser("report", help="apply a worker's xv-report block")
    s.add_argument("id")
    s.add_argument("agent", type=agent_name)
    s.add_argument("file", help="the worker's output, or - for stdin")
    s.set_defaults(fn=cmd_report)

    s = sub.add_parser("packet", help="attach the inspection report (its packet file)")
    s.add_argument("id")
    s.add_argument("file")
    s.set_defaults(fn=cmd_packet)

    s = sub.add_parser("export", help="render the record as a PR body")
    s.add_argument("id")
    s.set_defaults(fn=cmd_export)

    s = sub.add_parser("guide-append", help="append the closed slice to the estimation guide")
    s.add_argument("id")
    s.add_argument("--why", required=True)
    s.add_argument("--shape", help="the shape change that actually happened")
    s.set_defaults(fn=cmd_guide_append)

    s = sub.add_parser("guide-verify", help="fail if the guide was edited, not appended")
    s.add_argument("--base", default="HEAD")
    s.set_defaults(fn=cmd_guide_verify)

    a = p.parse_args(argv)
    try:
        a.fn(a)
    except XVError as e:
        die(str(e), 2)


if __name__ == "__main__":
    main()
