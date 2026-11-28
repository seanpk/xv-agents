#!/usr/bin/env python3
"""The test wall: hash every test file at a baseline, then fail when a test file
changed and the slice record does not name it.

The wall does not forbid a move. The maker may move an old test when the
scenario forces it, with a record: the file, the assertion, why. An unrecorded
change or deletion is the cheat, and this check fails on it. A person accepts
the moves from the inspection report.

Usage:
  xv wall baseline <id>          hash the test files now; after the test writer's red
  xv wall diff <id>              what changed since the baseline, with assertion counts
  xv wall check <id>             exit 1 when a changed or deleted test file has no record
  xv wall check --base <ref>     the CI form: every slice record changed since <ref>
  xv wall install-hook           a pre-commit hook that runs the check on slice branches
  xv wall hook                   what the hook runs
"""

import argparse
import hashlib
import json
import os
import re
import stat
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xvlib import (XV_DIR, XVError, die, emit, git, load_config, match_any,  # noqa: E402
                   read_doc, record_path, repo_root, sha256_file, slice_root, tracked_files, write_doc)

ASSERTION = re.compile(
    r"\bassert\w*\s*[\(\s]|\bexpect\s*\(|\.should\b|\bt\.(Error|Fatal)|\brefute\w*\b|\bassert_\w+|"
    r"\bself\.assert\w+\(|\bmust_\w+|\bverify\s*\(")


def count_assertions(text):
    return len(ASSERTION.findall(text))


def test_files(root, config):
    paths = (config.get("tests") or {}).get("paths") or []
    return [f for f in tracked_files(root) if match_any(f, paths) and not f.startswith(XV_DIR + "/")]


def snapshot(root, config):
    files, counts = {}, {}
    for f in test_files(root, config):
        full = os.path.join(root, f)
        if os.path.isfile(full):
            files[f] = sha256_file(full)
            try:
                counts[f] = count_assertions(open(full, encoding="utf-8", errors="replace").read())
            except OSError:
                counts[f] = None
    return files, counts


def wall_file(root, slice_id):
    return os.path.join(root, XV_DIR, "slices", f"{slice_id}.wall.json")


def hashes_at(root, ref, files):
    """{file: (hash, assertion count)} of each file as it is at `ref`, for the files that exist there."""
    out = {}
    for f in files:
        p = subprocess.run(["git", "show", f"{ref}:{f}"], cwd=root, capture_output=True)
        if p.returncode == 0:
            out[f] = (hashlib.sha256(p.stdout).hexdigest(), count_assertions(p.stdout.decode("utf-8", "replace")))
    return out


def baseline(root, slice_id, config=None, keep=None, skip=()):
    """Hash the test files again. `keep` ({"files", "assertions"} from an earlier baseline) holds the
    hashes of files the slice itself changed, so a rebase keeps what it moved, and what it deleted.
    `skip` names files the slice added after the earlier baseline, so they still show as added."""
    config = config or load_config(root)
    files, counts = snapshot(root, config)
    for f in skip:
        files.pop(f, None)
        counts.pop(f, None)
    for f, h in ((keep or {}).get("files") or {}).items():
        files[f], counts[f] = h, ((keep.get("assertions") or {}).get(f))
    head = git(["rev-parse", "HEAD"], root).strip()
    digest = hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()
    path = wall_file(root, slice_id)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump({"slice": slice_id, "commit": head, "files": files, "assertions": counts}, f,
                  indent=1, sort_keys=True)
    rpath = record_path(root, slice_id)
    data, body = read_doc(rpath)
    data["wall_baseline"] = {"commit": head, "count": len(files), "digest": digest[:16],
                             "file": os.path.relpath(path, root)}
    write_doc(rpath, data, body)
    return data["wall_baseline"]


def load_baseline(root, slice_id):
    path = wall_file(root, slice_id)
    if not os.path.exists(path):
        raise XVError(f"no wall baseline for {slice_id}; `xv wall baseline {slice_id}` runs after the red")
    with open(path) as f:
        return json.load(f)


def diff(root, slice_id, config=None):
    config = config or load_config(root)
    base = load_baseline(root, slice_id)
    files, counts = snapshot(root, config)
    old = base["files"]
    changed = sorted(f for f in old if f in files and files[f] != old[f])
    deleted = sorted(f for f in old if f not in files)
    added = sorted(f for f in files if f not in old)
    before = base.get("assertions") or {}
    detail = {f: {"assertions_before": before.get(f), "assertions_after": counts.get(f)}
              for f in changed + deleted}
    weaker = sorted(f for f in changed if (before.get(f) or 0) > (counts.get(f) or 0)) + deleted
    return {"slice": slice_id, "baseline": base["commit"], "changed": changed, "deleted": deleted,
            "added": added, "detail": detail, "fewer_assertions": weaker}


def recorded_files(data):
    return {f for m in data.get("moved_tests") or [] for f in (m.get("file"), m.get("from")) if f}


def check(root, slice_id, config=None):
    """The wall check for one slice in this checkout."""
    config = config or load_config(root)
    d = diff(root, slice_id, config)
    data, _ = read_doc(record_path(root, slice_id))
    recorded = recorded_files(data)
    moved = d["changed"] + d["deleted"]
    d["recorded"] = sorted(f for f in moved if f in recorded)
    d["unrecorded"] = sorted(f for f in moved if f not in recorded)
    if isinstance(data.get("build"), dict) and data.get("base"):
        # a build that only added tests to a file has moved nothing: keep a file only if a line at the base
        # went, or a line the build added went since the build's commit (the maker's or cleaner's change)
        since = data["build"].get("commit")
        d["unrecorded"] = [f for f in d["unrecorded"] if f in d["deleted"] or removed_lines(root, data["base"], f, None)
                           or (since and removed_lines(root, since, f, None))]
    pairings = pairings_since(root, d["baseline"], data)
    if pairings:
        # `xv pairing end` refuses a pairing's removed or changed line with no move: what is left is added tests
        d["unrecorded"] = [f for f in d["unrecorded"] if not changed_only_in_pairings(root, d["baseline"], pairings, f)]
    d["ok"] = not d["unrecorded"]
    return d


def pairings_since(root, baseline, data):
    """The slice's pairings that started at or after the wall baseline, in order."""
    out = []
    for p in data.get("pairings") or []:
        if isinstance(p, dict) and p.get("start_head") and subprocess.run(
                ["git", "merge-base", "--is-ancestor", baseline, p["start_head"]], cwd=root,
                capture_output=True).returncode == 0:
            out.append(p)
    return out


def changed_only_in_pairings(root, baseline, pairings, rel):
    """True when every change to `rel` since the baseline was made inside a pairing, and an open pairing has so far
    only added lines to it. A closed pairing's removed lines were checked against its moves when it ended."""
    spans, start = [], baseline
    for p in pairings:
        spans.append((start, p["start_head"]))
        start = p.get("end_head")  # none while the pairing is open
    if start:
        spans.append((start, None))
    for a, b in spans:
        if subprocess.run(["git", "diff", "--quiet", a, *([b] if b else []), "--", rel], cwd=root).returncode != 0:
            return False
    still_open = not pairings[-1].get("end_head")
    return not (still_open and removed_lines(root, pairings[-1]["start_head"], rel, None))


def check_or_note(root, slice_id, config=None):
    """The wall check, or a note saying why it could not run."""
    try:
        return check(root, slice_id, config)
    except XVError as e:
        return {"note": str(e)}


COMMENT = r"#.*|//.*|"
JS_IMPORT = r"import\b.*|(const|let|var)\s+\S+\s*=\s*require\(.*\);?"
# Import lines skipped per file type; a type with no entry skips only blank and comment lines.
IMPORT_MATCHERS = {
    ".py": r"import\s+\S.*|from\s+\S+\s+import\b.*",
    ".js": JS_IMPORT, ".jsx": JS_IMPORT, ".mjs": JS_IMPORT, ".cjs": JS_IMPORT,
    ".ts": JS_IMPORT, ".tsx": JS_IMPORT,
    ".rb": r"require(_relative)?\b.*",
    ".go": r"import\b.*",
}


def not_code(rel, line):
    """True when a removed diff line (with its leading -) is blank, a comment or an import in `rel`."""
    body = line[1:].strip()
    imports = IMPORT_MATCHERS.get(os.path.splitext(rel)[1])
    return bool(re.fullmatch(COMMENT, body) or (imports and re.fullmatch(imports, body)))


def removed_lines(root, base, rel, head="HEAD"):
    """The test code `rel` lost or changed since `base`: for a red file that existed at
    the base, only added tests are the red. A blank, comment or import line (matched per
    file type) is not a move. `head` None compares the working tree."""
    span = f"{base}...{head}" if head else base
    out = git(["diff", "--unified=0", "--no-renames", span, "--", rel], root)
    return [l for l in out.splitlines()
            if l.startswith("-") and not l.startswith("---") and not not_code(rel, l)]


def old_red_changed(root, base, files, recorded=(), paths=()):
    """The test files that existed at `base` (the red files, and every file under `paths`)
    and lost or changed old test code in the working tree, with no recorded move naming them."""
    in_base = set(git(["ls-tree", "-r", "--name-only", base], root).split())
    files = set(files) | {f for f in in_base if match_any(f, paths)}
    return sorted(f for f in files if f in in_base and f not in recorded and removed_lines(root, base, f, None))


def check_against_base(root, base, config=None):
    """The CI form. Test files that existed at `base` and changed must be either the
    test writer's red (changed before the wall baseline) or a recorded move."""
    config = config or load_config(root)
    paths = (config.get("tests") or {}).get("paths") or []
    changed = [line.split("\t") for line in
               git(["diff", "--name-status", "--no-renames", f"{base}...HEAD"], root).splitlines() if line]
    in_base = set(git(["ls-tree", "-r", "--name-only", base], root).split())
    tests_moved = sorted(f for st, f in changed if match_any(f, paths) and f in in_base and st in ("M", "D"))
    records = sorted(f for st, f in changed if re.match(r"^\.xv/slices/[^/]+\.md$", f)
                     and not os.path.basename(f).startswith("packet-") and st != "D")
    out = {"base": base, "slices": [], "tests_moved": tests_moved, "unrecorded": [], "ok": True}
    covered = set()
    for rel in records:
        sid = os.path.basename(rel)[:-3]
        data, _ = read_doc(os.path.join(root, rel))
        red = set((data.get("red") or {}).get("files") or [])
        recorded = recorded_files(data)
        res = {"slice": sid, "recorded": sorted(recorded)}
        if os.path.exists(wall_file(root, sid)):
            c = check(root, sid, config)
            res["unrecorded_since_baseline"] = c["unrecorded"]
            out["unrecorded"] += c["unrecorded"]
        covered |= {f for f in red if f not in in_base or not removed_lines(root, base, f)} | recorded
        # a test a pairing added to an old file is not a move; a line it changed or removed has one, or the pairing
        # did not end
        covered |= {f for pr in data.get("pairings") or [] if isinstance(pr, dict) and pr.get("ended_at")
                    for f in pr.get("not_blind") or [] if not removed_lines(root, base, f)}
        out["slices"].append(res)
    if records:
        out["unrecorded"] += [f for f in tests_moved if f not in covered]
    elif tests_moved and (config.get("wall") or {}).get("require_record", True):
        out["unrecorded"] += tests_moved
        out["note"] = "test files changed and no slice record is in this change"
    out["unrecorded"] = sorted(set(out["unrecorded"]))
    out["ok"] = not out["unrecorded"]
    return out


def red_gaps(scenario, red_texts, exists=None, has_flag=None):
    """Each flag and `xv` command written in backticks in the scenario that appears in none of the red files.
    A command is covered only when its words come together, in order, in a red file.
    `exists(words)` says a command is already an `xv` subcommand at the base, so it is not a gap;
    `has_flag(words, flag)` says that command already has the flag, so a flag written after it is not a gap."""
    gaps = []
    for span in re.findall(r"(?<!`)`([^`\n]+)`(?!`)", scenario):
        leading_command = re.search(r"(?<![\w-])xv((?:\s+[a-z][\w-]*)+)", span)
        for flag in re.findall(r"(?<![\w-])--[a-z][\w-]*", span):
            rx = re.compile(re.escape(flag) + r"(?![\w-])")
            at_base = leading_command and has_flag and has_flag(leading_command.group(1).split(), flag)
            if flag not in gaps and not any(rx.search(t) for t in red_texts) and not at_base:
                gaps.append(flag)
        for m in re.finditer(r"(?<![\w-])xv((?:\s+[a-z][\w-]*)+)", span):
            words = m.group(1).split()
            name = "xv " + " ".join(words)
            rx = re.compile(r"(?<![A-Za-z0-9])" + r"[^A-Za-z0-9]+".join(re.escape(w) for w in words)
                            + r"(?![A-Za-z0-9])")
            if name not in gaps and not any(rx.search(t) for t in red_texts) and not (exists and exists(words)):
                gaps.append(name)
    return gaps


HOOK = """#!/bin/sh
# xv-agents: the test wall on slice branches. Installed by `xv wall install-hook`.
command -v xv >/dev/null 2>&1 || { echo "xv-agents: xv is not on PATH; the wall did not run" >&2; exit 0; }
exec xv wall hook
"""


def install_hook(root):
    hooks = git(["rev-parse", "--path-format=absolute", "--git-path", "hooks"], root).strip()
    os.makedirs(hooks, exist_ok=True)
    path = os.path.join(hooks, "pre-commit")
    if os.path.exists(path) and "xv-agents" not in open(path).read():
        raise XVError(f"{path} exists and is not ours; add `xv wall hook` to it by hand")
    with open(path, "w") as f:
        f.write(HOOK)
    os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    top = os.path.realpath(root)
    real = os.path.realpath(hooks)
    if real.startswith(top + os.sep) and not real.startswith(os.path.join(top, ".git") + os.sep):
        folder = os.path.relpath(real, top)
        return (f"{path}\nThe hooks folder {folder} is inside the repo, so the hook becomes a tracked file there. "
                f"Commit it, or exclude it (for example in .git/info/exclude).")
    return path


def hook(root):
    """On a slice branch with a baseline, refuse a commit that moves a test without a record."""
    branch = git(["branch", "--show-current"], root).strip()
    if not branch.startswith("xv/"):
        return 0
    sid = branch[3:]
    try:
        path = record_path(root, sid)
    except XVError:
        return 0
    if not os.path.exists(wall_file(slice_root(path), sid)):
        return 0
    c = check(slice_root(path), sid)
    if c["ok"]:
        return 0
    print("xv-agents: the test wall refuses this commit. These test files changed with no record:", file=sys.stderr)
    for f in c["unrecorded"]:
        print(f"  {f}", file=sys.stderr)
    print(f"Record each move: xv record move {sid} --file <file> --assertion '<was; now>' --why '<the scenario forces it because>'",
          file=sys.stderr)
    return 1


def main(argv=None):
    p = argparse.ArgumentParser(prog="xv wall", description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("baseline", "diff"):
        s = sub.add_parser(name)
        s.add_argument("id")
        s.add_argument("--json", action="store_true")
    s = sub.add_parser("check")
    s.add_argument("id", nargs="?")
    s.add_argument("--base")
    s.add_argument("--json", action="store_true")
    sub.add_parser("install-hook")
    sub.add_parser("hook")
    a = p.parse_args(argv)
    try:
        root = repo_root()
        if a.cmd == "install-hook":
            print(install_hook(root))
            return
        if a.cmd == "hook":
            sys.exit(hook(root))
        if a.cmd == "check" and a.base:
            res = check_against_base(root, a.base)
        else:
            if not a.id:
                die("which slice? xv wall check <id>, or --base <ref> in CI", 2)
            sroot = slice_root(record_path(root, a.id))
            res = {"baseline": baseline, "diff": diff, "check": check}[a.cmd](sroot, a.id)
        if a.json or a.cmd != "check":
            emit(res, True)
        else:
            if res["ok"]:
                print(f"wall ok: {len(res.get('recorded', []))} recorded move(s), none unrecorded")
            else:
                print("wall: changed with no record: " + ", ".join(res["unrecorded"]), file=sys.stderr)
        if a.cmd == "check" and not res["ok"]:
            sys.exit(1)
    except XVError as e:
        die(str(e), 2)


if __name__ == "__main__":
    main()
