"""Steps, setup and tools leave the record right (slice 2026-11-29-steps-tools, #226 #230 #229 #223 #237 #234 #196
#227 and the amend, close and structure_command points). The numbers in the comments are the scenario's."""
import json
import os
import re
import stat
import sys
import unittest
from unittest import mock

from helpers import HOME, RepoCase, sh

import boundary
import xvlib

FAKE = os.path.join(HOME, "tests", "fake_agent.py")


def read(*parts):
    with open(os.path.join(HOME, *parts), encoding="utf-8") as f:
        return f.read()


class FakeAgentCase(RepoCase):
    """A repo whose every agent is the stand-in, with the slice s1 open and a budget set."""

    def setUp(self):
        super().setUp()
        self.config_text(lambda t: t[:t.index("agents:")] +
                         f'agents:\n  default: ["{sys.executable}", "{FAKE}", "{{prompt}}"]\n' +
                         t[t.index("seats:"):])
        self.wt = self.new_slice("s1", "Milk that runs out today shows as running out soon.")
        self.xv("record", "set", "s1", "budget", '{"usd": 1}', "--by", "pat", cwd=self.wt)
        sh(["git", "add", "-A"], self.wt)
        sh(["git", "commit", "-qm", "budget"], self.wt)
        # a home with nothing in it, so no transcript is read
        self.home = os.path.join(self.tmp, "home")
        os.makedirs(self.home)
        patch = mock.patch.dict(os.environ, {"HOME": self.home, "USERPROFILE": self.home})
        patch.start()
        self.addCleanup(patch.stop)

    def config_text(self, edit, where=None):
        cfg = os.path.join(where or self.repo, ".xv", "config.yml")
        text = open(cfg).read()
        open(cfg, "w").write(edit(text))
        sh(["git", "commit", "-qam", "config"], where or self.repo)

    def record(self):
        return json.loads(self.xv("record", "show", "s1", "--json", cwd=self.wt).stdout)

    def tracked(self):
        return sh(["git", "ls-tree", "-r", "--name-only", "HEAD"], self.wt).stdout.split()


# -- 1
class ReadOnlyStrayFileTest(FakeAgentCase):
    def stop_orders(self, stop):
        return [stop["order"]] + list(stop.get("also") or [])

    def test_a_stray_file_from_the_forecaster_stops_the_step_and_is_not_committed(self):
        with mock.patch.dict(os.environ, {"FAKE_STRAY_FILE": "stray_note.txt"}):
            p = self.xv("step", "forecaster", "s1", cwd=self.wt, check=False)
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        stop = self.record()["stops"][-1]
        self.assertEqual(stop["order"], "read_only_changed")
        self.assertIn("stray_note.txt", stop["question"])
        self.assertTrue(os.path.isfile(os.path.join(self.wt, "stray_note.txt")))
        self.assertNotIn("stray_note.txt", self.tracked())
        self.assertIn("?? stray_note.txt", sh(["git", "status", "--porcelain"], self.wt).stdout)

    def test_a_stray_file_from_the_inspector_stops_the_step_and_is_not_committed(self):
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        with mock.patch.dict(os.environ, {"FAKE_STRAY_FILE": "stray_note.txt"}):
            p = self.xv("step", "inspector", "s1", cwd=self.wt, check=False)
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        stops = [s for s in self.record()["stops"] if "read_only_changed" in self.stop_orders(s)]
        self.assertTrue(stops, self.record()["stops"])
        self.assertIn("stray_note.txt", json.dumps(stops[-1]))
        self.assertTrue(os.path.isfile(os.path.join(self.wt, "stray_note.txt")))
        self.assertNotIn("stray_note.txt", self.tracked())

    def test_a_forecaster_that_leaves_nothing_does_not_stop(self):
        p = self.xv("step", "forecaster", "s1", cwd=self.wt, check=False)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual([s for s in self.record()["stops"] if s["order"] == "read_only_changed"], [])


# -- 2
class PairingEndSuiteTest(FakeAgentCase):
    def setUp(self):
        super().setUp()
        # green only once the pairing has committed pair_marker.txt: the run before the pairing is red
        self.config_text(lambda t: re.sub(r'(?m)^  command: .*$',
                                          '  command: "test -f pair_marker.txt && echo AFTER-PAIRING-MARK"', t, 1),
                         self.wt)
        self.xv("run", "s1", cwd=self.wt, check=False)

    def test_pairing_end_runs_the_suite_and_writes_the_result_and_its_output(self):
        self.xv("pairing", "start", "s1", "--by", "pat", "--why", "the red is wrong and I want to fix it", cwd=self.wt)
        with open(os.path.join(self.wt, "pair_marker.txt"), "w") as f:
            f.write("x\n")
        sh(["git", "add", "-A"], self.wt)
        sh(["git", "commit", "-qm", "pairing (pat with claude): add the marker"], self.wt)
        self.xv("pairing", "end", "s1", "--next", "inspector", cwd=self.wt)
        data = self.record()
        self.assertEqual(data["suite"], "green")
        self.assertIn("AFTER-PAIRING-MARK", json.dumps(data))

    def test_a_suite_that_fails_after_the_pairing_is_written_as_red(self):
        self.xv("pairing", "start", "s1", "--by", "pat", "--why", "the red is wrong and I want to fix it", cwd=self.wt)
        self.xv("pairing", "end", "s1", "--next", "inspector", cwd=self.wt)  # no marker: the command fails
        self.assertEqual(self.record()["suite"], "red")


# -- 3, 4
class PacketExpectedMovesTest(FakeAgentCase):
    def packet(self, moves_line):
        path = os.path.join(self.wt, ".xv", "slices", "s1.packet.md")
        with open(path, "w") as f:
            f.write("---\nslice: s1\nshape_change: no\npitch_contradiction: no\n%sdoor: two-way\n---\n\n# Packet\n\n"
                    "## 1. Shape\n\n- None: one comparison in pantry/store.py:47.\n" % moves_line)
        return path

    def log(self):
        text = open(os.path.join(self.wt, ".xv", "slices", "s1.md")).read()
        return text.split("## Log", 1)[1]

    def front(self, path):
        return xvlib.split_front_matter(open(path).read())[0]

    def test_a_packet_with_no_expected_moves_gets_the_records_count(self):
        path = self.packet("")
        self.xv("record", "packet", "s1", path, cwd=self.wt)
        self.assertEqual(str(self.front(path).get("expected_moves")), "0")
        self.assertEqual([s for s in self.record()["stops"] if s["order"] == "expected_moves_wrong"], [])

    def test_a_packet_that_differs_is_corrected_and_the_log_says_so(self):
        path = self.packet("expected_moves: 5\n")
        self.xv("record", "packet", "s1", path, cwd=self.wt)
        self.assertEqual(str(self.front(path).get("expected_moves")), "0")
        self.assertIn("expected_moves", self.log())
        self.assertEqual([s for s in self.record()["stops"] if s["order"] == "expected_moves_wrong"], [])


# -- 5, 6
class WorktreesPathTest(FakeAgentCase):
    def test_a_path_with_a_tilde_is_expanded_to_the_home_folder(self):
        for config in ({"worktrees": "~/.cache/xv/worktrees/repo"},
                       {"worktrees": {"path": "~/.cache/xv/worktrees/repo"}}):
            got = xvlib.worktrees_dir(self.repo, config)
            self.assertEqual(got, os.path.join(self.home, ".cache", "xv", "worktrees", "repo"), config)

    def test_an_absolute_path_keeps_working(self):
        out = os.path.join(self.tmp, "elsewhere")
        self.assertEqual(xvlib.worktrees_dir(self.repo, {"worktrees": out}), out)

    def test_a_slice_is_made_in_a_worktree_outside_the_repo(self):
        self.config_text(lambda t: t.replace("worktrees: .xv/worktrees", "worktrees: ~/.cache/xv/worktrees/repo"))
        wt = self.new_slice("s2", "A second scenario.")
        want = os.path.join(self.home, ".cache", "xv", "worktrees", "repo", "s2")
        self.assertEqual(os.path.realpath(wt), os.path.realpath(want))
        self.assertTrue(os.path.isdir(os.path.join(want, ".xv", "slices")))

    def test_the_defaults_show_such_a_path_as_a_commented_example_with_its_reason(self):
        text = read("defaults", "config.yml")
        self.assertRegex(text, r"(?m)^#\s*worktrees:\s*~/\S*worktrees\S*")
        self.assertRegex(text, r"(?is)sync")
        self.assertRegex(text, r"(?is)test runner")


# -- 7
class PromotePostNoEntryTest(RepoCase):
    def test_posting_a_draft_with_no_local_entry_succeeds(self):
        bindir = os.path.join(self.tmp, "bin")
        os.makedirs(bindir)
        gh = os.path.join(bindir, "gh")
        with open(gh, "w") as f:
            f.write("#!/bin/sh\necho https://github.com/shared/repo/issues/41\n")
        os.chmod(gh, os.stat(gh).st_mode | stat.S_IXUSR)
        drafts = os.path.join(self.repo, ".xv", "promote", "drafts")
        os.makedirs(drafts)
        draft = os.path.join(drafts, "2026-11-29-a-rule.md")
        with open(draft, "w") as f:
            f.write("---\naction: new\nshared_repo: shared/repo\ntitle: A rule\nstatus: draft\n"
                    "drafted: 2026-11-29\n---\n\n## The rule\n\nName values for what they hold.\n")
        env = {"PATH": bindir + os.pathsep + os.environ["PATH"]}
        with mock.patch.dict(os.environ, env):
            p = self.xv("promote", "post", draft, "--approved-by", "pat", check=False)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertNotIn("Traceback", p.stderr)
        self.assertTrue(json.loads(p.stdout)["posted"])
        posted = os.path.join(self.repo, ".xv", "promote", "posted", "2026-11-29-a-rule.md")
        self.assertTrue(os.path.isfile(posted))
        self.assertIn("status: posted", open(posted).read())
        self.assertFalse(os.path.exists(draft))


# -- 8, 9
SCRIPT = ('#!/usr/bin/env python3\nQUERY = "SELECT id FROM widgets_table"\nROUTE = "/widgets/list"\n')


class PythonScriptBoundaryTest(RepoCase):
    def script(self, rel="pantry/bin/serve"):
        path = os.path.join(self.repo, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(SCRIPT)
        os.chmod(path, 0o755)
        return path

    def test_a_deleted_python_script_with_no_py_ending_is_touched(self):
        self.script()
        sh(["git", "add", "-A"], self.repo)
        sh(["git", "commit", "-qm", "a script"], self.repo)
        base = sh(["git", "rev-parse", "HEAD"], self.repo).stdout.strip()
        sh(["git", "rm", "-q", "pantry/bin/serve"], self.repo)
        sh(["git", "commit", "-qm", "delete it"], self.repo)
        res = boundary.change(self.repo, base)
        self.assertIn("pantry/bin", res["touched"])

    def test_a_deleted_py_file_is_touched_as_the_control(self):
        self.script("pantry/bin/serve.py")
        sh(["git", "add", "-A"], self.repo)
        sh(["git", "commit", "-qm", "a module"], self.repo)
        base = sh(["git", "rev-parse", "HEAD"], self.repo).stdout.strip()
        sh(["git", "rm", "-q", "pantry/bin/serve.py"], self.repo)
        sh(["git", "commit", "-qm", "delete it"], self.repo)
        self.assertIn("pantry/bin", boundary.change(self.repo, base)["touched"])

    def test_the_whole_repo_boundary_lists_tables_and_surfaces_of_a_script(self):
        self.script()
        res = boundary.whole(self.repo)
        self.assertIn("widgets_table", res["tables"])
        self.assertIn("/widgets/list", res["surfaces"])


# -- 10, 12
class BriefsTest(unittest.TestCase):
    def test_the_cleaner_brief_names_a_rule_by_the_exact_title_of_its_entry(self):
        text = read("skills", "cleaner", "SKILL.md")
        self.assertRegex(text, r"(?is)exact title.{0,160}\.xv/standards\.md.{0,60}\.xv/rules\.md")

    def test_the_watch_brief_may_not_line_says_it_runs_a_merge_a_person_decided(self):
        text = read("skills", "watch", "SKILL.md")
        may_not = text.split("## May not", 1)[1].split("\n## ", 1)[0]
        line = [x for x in may_not.splitlines() if x.startswith("- ") and "merge" in x.lower()][0]
        self.assertRegex(line, r"(?i)own judg?ment")
        self.assertRegex(line, r"(?i)person decided")
        self.assertRegex(line, r"(?i)\bword\b")

    def test_the_watch_brief_keeps_approval_unconditional_in_its_own_line(self):
        text = read("skills", "watch", "SKILL.md")
        may_not = text.split("## May not", 1)[1].split("\n## ", 1)[0]
        self.assertIn(
            "- Approve. Merge or push to the main line on its own judgment; it runs a merge or push a person "
            "decided, on that person's word.", may_not.splitlines())

    def test_rule_6_in_core_says_the_same(self):
        rule = [x for x in read("docs", "core.md").splitlines() if x.startswith("6. ")][0]
        self.assertRegex(rule, r"(?i)own judg?ment")
        self.assertRegex(rule, r"(?i)person decided")
        self.assertRegex(rule, r"(?i)\bword\b")


# -- 11
class RetroUnlistedTest(RepoCase):
    TITLE = "The suite runs with `python3 -m unittest discover -s tests -t .`; there is no pytest"

    def apply(self, sid, rule):
        self.xv("record", "new", sid, "--by", "pat", "--scenario", "A scenario.")
        path = os.path.join(self.tmp, f"{sid}.txt")
        report = {"agent": "cleaner", "status": "done", "summary": "tidied", "commit": None,
                  "applied": [{"rule": rule, "where": "pantry/store.py:2"}]}
        with open(path, "w") as f:
            f.write("```xv-report\n" + json.dumps(report) + "\n```\n")
        self.xv("record", "report", sid, "cleaner", path)

    def test_a_rule_over_seven_slices_is_one_row_and_unmatched_names_are_one_unlisted_row(self):
        for i in range(7):
            self.apply(f"s{i}", self.TITLE)
        self.apply("t1", "a rule nobody wrote down")
        self.apply("t2", ".xv/standards.md: another invented rule")
        rows = json.loads(self.xv("retro", "counts", "--json").stdout)["rules"]
        by = {r["rule"]: r for r in rows}
        self.assertEqual(by[self.TITLE]["fired"], 7, rows)
        self.assertEqual([r for r in rows if r["rule"] == "unlisted"], [by["unlisted"]], rows)
        self.assertEqual(by["unlisted"]["fired"], 2)
        self.assertNotIn("a rule nobody wrote down", by)
        self.assertNotIn("another invented rule", by)
        self.assertEqual(len(rows), 2, rows)


# -- 13, 14
class AmendReopensTest(FakeAgentCase):
    def spend(self, tokens):
        self.xv("record", "add", "s1", "spend", json.dumps(
            {"step": "maker", "harness": "claude", "model": "sonnet", "tokens_in": tokens, "tokens_out": 0,
             "tokens": tokens, "usd": 0.5, "wall_s": 30}), cwd=self.wt)

    def rows(self):
        text = open(os.path.join(self.wt, ".xv", "estimation.md")).read()
        return [x for x in text.splitlines() if x.startswith("| s1 ")]

    def close(self, why):
        sh([sys.executable, os.path.join(HOME, "bin", "xv"), "close", "s1", "--why", why], self.wt)

    def amend(self):
        sc = os.path.join(self.tmp, "amend.txt")
        with open(sc, "w") as f:
            f.write("11. A second thing is true too.\n")
        self.xv("slice", "amend", "s1", "--by", "pat", "--scenario-file", sc, cwd=self.wt)

    def setUp(self):
        super().setUp()
        self.spend(1200)
        self.close("as forecast")
        self.assertEqual(self.record()["status"], "closed")

    def test_amend_on_a_closed_slice_opens_it_and_the_log_says_so(self):
        self.amend()
        data = self.record()
        self.assertEqual(data["status"], "open")
        body = open(os.path.join(self.wt, ".xv", "slices", "s1.md")).read().split("## Log", 1)[1]
        self.assertRegex(body, r"(?i)reopen")
        # and the commands work again: this one does not refuse for a closed slice
        p = self.xv("step", "forecaster", "s1", cwd=self.wt, check=False)
        self.assertNotRegex(p.stdout + p.stderr, r"(?i)closed")

    def test_a_second_close_adds_rows_after_amendment_and_keeps_the_first(self):
        first = self.rows()
        self.assertTrue(first)
        self.amend()
        self.spend(700)
        self.close("the amendment took longer")
        rows = self.rows()
        self.assertEqual(rows[:len(first)], first)
        added = rows[len(first):]
        self.assertTrue(added, rows)
        self.assertTrue(all(r.rstrip().rstrip("|").rstrip().split(" | ")[-1].startswith("after amendment")
                            for r in added), added)
        self.assertEqual(self.record()["status"], "closed")

    def test_the_after_amendment_rows_leave_out_the_first_closes_own_forecaster_run(self):
        # the setUp close took --why, so it ran no forecaster; this slice closes with one, as a real close does
        self.amend()
        self.spend(300)
        sh([sys.executable, os.path.join(HOME, "bin", "xv"), "close", "s1"], self.wt)
        self.assertEqual(self.record()["spend"][-1]["step"], "close")
        before = len(self.rows())
        self.amend()
        self.spend(700)
        self.close("the second amendment")
        added = self.rows()[before:]
        self.assertEqual([r.split(" | ")[5].strip() for r in added], ["700"], added)


# -- 15, 16
class StructureCommandTest(FakeAgentCase):
    def set_structure(self, command):
        self.config_text(lambda t: t.replace('  paths: ["tests/**"]\n',
                                             '  paths: ["tests/**"]\n  structure_command: "%s"\n' % command, 1),
                         self.wt)

    def writer(self):
        return self.xv("step", "test-writer", "s1", cwd=self.wt, check=False)

    def setUp(self):
        super().setUp()
        self.xv("step", "forecaster", "s1", cwd=self.wt)

    def test_a_failing_structure_command_sends_the_slice_back_with_its_output_and_no_stop(self):
        self.set_structure("echo STRUCT-OUT-MARK; exit 1")
        p = self.writer()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        data = self.record()
        self.assertEqual(data["next"], "test-writer")
        self.assertEqual([s for s in data["stops"] if s.get("answer") is None], [])
        self.assertIn("STRUCT-OUT-MARK", json.dumps(data))
        prompt = self.xv("prompt", "test-writer", "s1", cwd=self.wt, check=False)
        self.assertIn("STRUCT-OUT-MARK", json.dumps(data) + prompt.stdout)

    def test_the_same_failure_on_the_next_pass_stops_for_the_originator(self):
        self.set_structure("echo STRUCT-OUT-MARK; exit 1")
        self.assertEqual(self.writer().returncode, 0)
        p = self.writer()
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        stop = self.record()["stops"][-1]
        self.assertIsNone(stop["answer"])
        self.assertEqual(stop["seat"], "originator")

    def test_a_passing_structure_command_goes_on_to_the_maker(self):
        self.set_structure("echo fine; exit 0")
        p = self.writer()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        data = self.record()
        self.assertEqual(data["next"], "maker")
        self.assertEqual([s for s in data["stops"] if s.get("answer") is None], [])

    def test_with_no_structure_command_the_step_goes_on_as_before(self):
        p = self.writer()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(self.record()["next"], "maker")

    def test_the_defaults_show_structure_command_as_a_commented_example(self):
        self.assertRegex(read("defaults", "config.yml"), r"(?m)^\s*#\s*structure_command:")


# -- 18
class AfterAmendmentRowsInTheGuideReadingTest(unittest.TestCase):
    def test_the_forecaster_brief_adds_after_amendment_rows_in_the_step_that_picks_rows(self):
        text = read("skills", "forecaster", "SKILL.md")
        forecast = text.split("## Forecast", 1)[1].split("\n## ", 1)[0]
        step = [x for x in forecast.splitlines() if re.match(r"\d+\. ", x) and "most like this slice" in x]
        self.assertEqual(len(step), 1, forecast)
        self.assertRegex(step[0], r"(?i)after amendment")
        self.assertRegex(step[0], r"(?i)\badd")
        self.assertRegex(step[0], r"(?i)same (harness and model|key)")


# The first green run: nothing here is a user flow; read the CHANGELOG line (point 17) and the brief lines
# (points 10, 12) by eye, and watch one real `xv step test-writer` with `tests.structure_command` set.

if __name__ == "__main__":
    unittest.main()
