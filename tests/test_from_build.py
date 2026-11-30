import json
import os
import re
import subprocess
import sys
import unittest
from unittest import mock

from helpers import HOME, RepoCase, sh

import record

FAKE = os.path.join(HOME, "tests", "fake_agent.py")
SCENARIO = "The household sees milk that expires today in the expiring list."
BUILD = "explore-milk"
MARKER = "pantry/explored.py"


def read(*parts):
    with open(os.path.join(HOME, *parts), encoding="utf-8") as f:
        return f.read()


class FromBuildBase(RepoCase):
    """Helpers for slices opened from a build; it holds no test."""

    def setUp(self):
        super().setUp()
        cfg = os.path.join(self.repo, ".xv", "config.yml")
        text = open(cfg).read()
        start, end = text.index("agents:"), text.index("seats:")
        text = text[:start] + f'agents:\n  default: ["{sys.executable}", "{FAKE}", "{{prompt}}"]\n' + text[end:]
        open(cfg, "w").write(text)
        sh(["git", "commit", "-qam", "fake agents"], self.repo)
        self.main = sh(["git", "rev-parse", "HEAD"], self.repo).stdout.strip()
        self.prompts = os.path.join(self.tmp, "prompts.log")
        self.cwds = os.path.join(self.tmp, "cwds.log")

    def make_build(self, fixed, files=None):
        """An exploration built on a branch of its own: a marker file, the fix when `fixed`, and any `files`."""
        sh(["git", "checkout", "-q", "-b", BUILD], self.repo)
        with open(os.path.join(self.repo, MARKER), "w") as f:
            f.write("EXPLORED = True\n")
        for rel, text in (files or {}).items():
            with open(os.path.join(self.repo, rel), "w") as f:
                f.write(text)
        if fixed:
            p = os.path.join(self.repo, "pantry", "store.py")
            text = open(p).read().replace("today < i.expires_on <= last", "today <= i.expires_on <= last")
            open(p, "w").write(text)
        sh(["git", "add", "-A"], self.repo)
        sh(["git", "commit", "-qm", "an exploration"], self.repo)
        self.build = sh(["git", "rev-parse", "HEAD"], self.repo).stdout.strip()
        sh(["git", "checkout", "-q", "main"], self.repo)

    def open_slice(self, *flags, check=True):
        p = self.xv("slice", "new", "s1", "--by", "pat", "--scenario", SCENARIO, *flags, check=check)
        if p.returncode == 0:
            self.wt = p.stdout.strip().splitlines()[-1]
            self.xv("record", "set", "s1", "budget", '{"usd": 1}', "--by", "pat", cwd=self.wt)
        return p

    def record(self):
        return json.loads(self.xv("record", "show", "s1", "--json", cwd=self.wt).stdout)

    def env(self, **more):
        e = {"FAKE_PROMPT_LOG": self.prompts, "FAKE_CWD_LOG": self.cwds,
             "FAKE_CWD_PROBE": f"{MARKER} tests/test_red.py"}
        e.update(more)
        return e

    def step(self, agent, **more):
        with mock.patch.dict(os.environ, self.env(**more)):
            return self.xv("step", agent, "s1", cwd=self.wt, check=False)

    def writer_step(self, **more):
        self.step("forecaster")
        return self.step("test-writer", **more)

    def prompt_of(self, title):
        if not os.path.exists(self.prompts):
            return ""
        found = [p for p in open(self.prompts).read().split("\n=====\n") if p.startswith(title)]
        return found[-1] if found else ""

    def ran(self, title):
        if not os.path.exists(self.cwds):
            return None
        rows = [json.loads(line) for line in open(self.cwds) if line.strip()]
        rows = [r for r in rows if r["title"].startswith(title)]
        return rows[-1] if rows else None

    def is_ancestor(self, older, newer, cwd=None):
        return sh(["git", "merge-base", "--is-ancestor", older, newer], cwd or self.repo, check=False).returncode == 0

    def open_stops(self):
        return [s for s in self.record()["stops"] if s.get("answer") is None]

    def amend(self, text="The household also sees milk that expires tomorrow."):
        f = os.path.join(self.tmp, "amend.md")
        with open(f, "w") as fh:
            fh.write(text)
        self.xv("slice", "amend", "s1", "--by", "pat", "--scenario-file", f, cwd=self.wt)

    def copies(self, log):
        """The record copies each test writer run could read, in order."""
        if not os.path.exists(log):
            return []
        rows = [json.loads(line) for line in open(log) if line.strip()]
        return [r["record"] for r in rows if r["title"].startswith("# The test writer")]

    def commits_at_the_build(self, text):
        """Every commit named in `text` that has the build in it."""
        found = []
        for h in sorted(set(re.findall(r"\b[0-9a-f]{7,40}\b", text))):
            p = sh(["git", "rev-parse", "--verify", "-q", f"{h}^{{commit}}"], self.repo, check=False)
            if p.returncode == 0 and self.is_ancestor(self.build, p.stdout.strip()):
                found.append(h)
        return found

    def commits_off_the_base(self, text):
        """Every commit named in `text` that is not an ancestor of the base."""
        found = []
        for h in sorted(set(re.findall(r"\b[0-9a-f]{7,40}\b", text))):
            p = sh(["git", "rev-parse", "--verify", "-q", f"{h}^{{commit}}"], self.repo, check=False)
            if p.returncode == 0 and not self.is_ancestor(p.stdout.strip(), self.main):
                found.append(h)
        return found

    def scratch_worktrees(self):
        rows = sh(["git", "worktree", "list", "--porcelain"], self.repo).stdout.splitlines()
        kept = {os.path.realpath(self.repo), os.path.realpath(self.wt)}
        return [r[len("worktree "):] for r in rows
                if r.startswith("worktree ") and os.path.realpath(r[len("worktree "):]) not in kept]


class ProjectLayerFromBuildTest(FromBuildBase):
    """Decision 78: the files people own change only through people, so the build's edits to `.xv/` are dropped."""

    def setUp(self):
        super().setUp()
        self.make_build(False, files={".xv/picture.md": "the build's own picture\n",
                                      ".xv/added-by-build.md": "a rule the build added\n"})
        self.picture = sh(["git", "show", f"{self.main}:.xv/picture.md"], self.repo).stdout

    def test_the_slice_s_own_record_is_kept(self):
        self.open_slice("--from", BUILD)
        self.assertEqual(self.record()["id"], "s1")
        self.assertTrue(os.path.exists(os.path.join(self.wt, ".xv", "slices", "s1.md")))


class SliceNewFromTest(FromBuildBase):
    # 1. `xv slice new --from <ref>`
    def test_the_slice_branch_starts_at_the_build(self):
        self.make_build(fixed=False)
        self.open_slice("--from", BUILD)
        self.assertTrue(self.is_ancestor(self.build, "HEAD", cwd=self.wt),
                        "the slice branch does not start at the build")
        self.assertTrue(os.path.exists(os.path.join(self.wt, MARKER)))

    def test_base_is_the_branch_it_will_merge_into_not_the_build(self):
        self.make_build(fixed=False)
        self.open_slice("--from", BUILD)
        base = self.record()["base"]
        self.assertTrue(base, "the record has no base")
        self.assertEqual(sh(["git", "rev-parse", f"{base}^{{commit}}"], self.repo).stdout.strip(), self.main)

    def test_the_record_says_the_build_is_an_exploration_and_names_the_ref(self):
        self.make_build(fixed=False)
        self.open_slice("--from", BUILD)
        build = json.dumps(self.record().get("build"))
        self.assertIn("exploration", build)
        self.assertIn(BUILD, build)

    def test_a_slice_with_no_from_has_build_none(self):
        self.open_slice()
        self.assertEqual(self.record().get("build"), "none")

    def test_a_from_ref_that_does_not_exist_is_refused(self):
        p = self.open_slice("--from", "no-such-branch", check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertNotIn("unrecognized arguments", p.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.repo, ".xv", "worktrees", "s1")))

    def test_an_empty_from_is_refused(self):
        p = self.open_slice("--from", "", check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertNotIn("unrecognized arguments", p.stderr)

    def test_from_with_no_ref_is_refused(self):
        p = self.open_slice("--from", check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertNotIn("unrecognized arguments", p.stderr)

    # 11. `--share-build` without `--from` is refused, and opens no slice
    def test_share_build_without_from_is_refused_and_opens_no_slice(self):
        self.make_build(fixed=False)
        p = self.open_slice("--share-build", check=False)
        self.assertNotEqual(p.returncode, 0, "xv slice new took --share-build without --from")
        out = p.stdout + p.stderr
        self.assertNotIn("unrecognized arguments", out)
        self.assertRegex(out, r"--share-build[^\n]{0,80}needs[^\n]{0,40}--from")
        self.assertFalse(os.path.exists(os.path.join(self.repo, ".xv", "worktrees", "s1")),
                         "a worktree was opened for the slice")
        self.assertFalse(os.path.exists(os.path.join(self.repo, ".xv", "slices", "s1.md")),
                         "a slice record was written")
        branch = sh(["git", "rev-parse", "--verify", "-q", "refs/heads/xv/s1"], self.repo, check=False)
        self.assertNotEqual(branch.returncode, 0, "a slice branch was made")


class BuildNotSharedTest(FromBuildBase):
    # 4. by default the test writer never sees the build
    def setUp(self):
        super().setUp()
        self.make_build(fixed=False)
        self.open_slice("--from", BUILD)

    def test_the_record_says_build_shared_no(self):
        self.assertEqual(self.record().get("build_shared"), "no")

    def test_the_test_writer_runs_in_a_worktree_at_base(self):
        self.writer_step()
        ran = self.ran("# The test writer")
        self.assertIsNotNone(ran, "the test writer did not run")
        self.assertFalse(ran["exists"][MARKER], "the test writer's checkout has the build in it")
        self.assertTrue(self.is_ancestor(self.main, ran["head"]))
        self.assertFalse(self.is_ancestor(self.build, ran["head"]))

    def test_the_test_writers_prompt_names_no_build_branch_or_diff(self):
        self.writer_step()
        prompt = self.prompt_of("# The test writer")
        self.assertTrue(prompt, "the test writer did not run")
        self.assertNotIn(BUILD, prompt)
        self.assertNotIn(self.build[:7], prompt)


class BuildSharedTest(FromBuildBase):
    # 5. `xv slice new --from <ref> --share-build`
    def setUp(self):
        super().setUp()
        self.make_build(fixed=False)
        self.open_slice("--from", BUILD, "--share-build")

    def test_the_record_says_build_shared_yes(self):
        self.assertEqual(self.record().get("build_shared"), "yes")

    def test_the_test_writers_prompt_names_the_build_as_a_reference_only(self):
        self.writer_step()
        prompt = self.prompt_of("# The test writer")
        self.assertTrue(prompt, "the test writer did not run")
        self.assertIn(BUILD, prompt)
        self.assertRegex(prompt, r"(?i)reference only")
        self.assertRegex(prompt, r"(?is)what the scenario says")
        self.assertRegex(prompt, r"(?is)not assume[^.]{0,80}look like the build")


class RedOnTheBuildTest(FromBuildBase):
    # 6. the red must fail on the base, as now
    def test_a_red_that_passes_on_the_base_stops_even_when_the_build_has_the_fix(self):
        self.make_build(fixed=True)
        self.open_slice("--from", BUILD)
        p = self.writer_step(FAKE_RED_COMMAND="python3 -m unittest tests.test_store")
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(json.loads(p.stdout)["stop"]["order"], "scenario_not_red")
        self.assertNotEqual(self.record()["next"], "cleaner")

    # 7. a red test that fails on the build goes to the maker as a miss, with no stop
    def test_a_red_that_fails_on_the_build_goes_to_the_maker_with_no_stop(self):
        self.make_build(fixed=False)
        self.open_slice("--from", BUILD)
        p = self.writer_step()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIsNone(json.loads(p.stdout).get("stop"))
        self.assertEqual(self.open_stops(), [])
        rec = self.record()
        self.assertIs(rec["checks"]["test-writer"].get("red_fails"), True)
        self.assertEqual(rec["next"], "maker")

    def test_the_maker_is_told_which_red_test_missed_on_the_build(self):
        self.make_build(fixed=False)
        self.open_slice("--from", BUILD)
        self.writer_step()
        maker = self.xv("prompt", "maker", "s1", cwd=self.wt).stdout
        self.assertIn("test_milk_today", maker)

    def test_the_maker_starts_from_the_build_with_the_red_in_it(self):
        self.make_build(fixed=False)
        self.open_slice("--from", BUILD)
        self.writer_step()
        self.assertTrue(os.path.exists(os.path.join(self.wt, "tests", "test_red.py")),
                        "the red is not on the slice branch")
        p = self.step("maker")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        ran = self.ran("# The maker")
        self.assertIsNotNone(ran, "the maker did not run")
        self.assertTrue(ran["exists"][MARKER], "the maker's checkout does not have the build")
        self.assertTrue(ran["exists"]["tests/test_red.py"], "the maker's checkout does not have the red")
        self.assertTrue(self.is_ancestor(self.build, ran["head"]))

    # 8. every red test passes on the build: skip the maker, go to the cleaner
    def test_a_red_that_passes_on_the_build_skips_the_maker(self):
        self.make_build(fixed=True)
        self.open_slice("--from", BUILD)
        p = self.writer_step()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        rec = self.record()
        self.assertIs(rec["checks"]["test-writer"].get("red_fails"), True, "the red did not fail on the base")
        self.assertEqual(rec["next"], "cleaner")

    def test_a_run_from_a_build_that_passes_the_red_never_runs_the_maker(self):
        self.make_build(fixed=True)
        self.open_slice("--from", BUILD)
        with mock.patch.dict(os.environ, self.env()):
            self.xv("run", "s1", cwd=self.wt, check=False)
        steps = [s.get("step") for s in self.record()["spend"]]
        self.assertNotIn("maker", steps)
        self.assertIn("cleaner", steps)

    # 9. the decision is in scripts/orders.py
    def test_orders_decides_where_the_slice_goes_after_the_test_writer_step(self):
        self.make_build(fixed=True)
        self.open_slice("--from", BUILD)
        self.writer_step()
        p = self.xv("orders", "s1", "--after", "test-writer", cwd=self.wt, check=False)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(json.loads(p.stdout).get("next"), "cleaner")

    def test_orders_sends_a_red_that_fails_on_the_build_to_the_maker(self):
        self.make_build(fixed=False)
        self.open_slice("--from", BUILD)
        self.writer_step()
        p = self.xv("orders", "s1", "--after", "test-writer", cwd=self.wt, check=False)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        v = json.loads(p.stdout)
        self.assertIsNone(v.get("stop"))
        self.assertIn(v.get("next"), ("maker", None))

    def test_a_slice_with_no_build_goes_to_the_maker_as_now(self):
        self.open_slice()
        p = self.writer_step()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(self.record()["next"], "maker")


class SecondTestWriterPassTest(FromBuildBase):
    # 12. a second test-writer pass starts at the base with the earlier red, and lands without a conflict
    def setUp(self):
        super().setUp()
        self.make_build(fixed=False)
        self.open_slice("--from", BUILD)
        p = self.writer_step()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.amend()

    def test_the_second_pass_starts_at_the_base_with_the_earlier_red_in_it(self):
        self.step("test-writer", FAKE_RED_TEXT="SECOND-PASS")
        ran = self.ran("# The test writer")
        self.assertIsNotNone(ran, "the test writer did not run")
        self.assertFalse(ran["exists"][MARKER], "the second pass's checkout has the build in it")
        self.assertTrue(ran["exists"]["tests/test_red.py"], "the second pass's checkout does not have the earlier red")
        self.assertFalse(self.is_ancestor(self.build, ran["head"]))

    def test_the_second_pass_lands_on_the_slice_branch_without_a_conflict(self):
        p = self.step("test-writer", FAKE_RED_TEXT="SECOND-PASS")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertNotIn("red_conflicts_with_build", [s["order"] for s in self.record()["stops"]])
        self.assertIn("SECOND-PASS", open(os.path.join(self.wt, "tests", "test_red.py")).read(),
                      "the second pass's red is not on the slice branch")
        self.assertTrue(os.path.exists(os.path.join(self.wt, MARKER)), "the slice branch lost the build")


class SecondPassAfterTheMakerTest(FromBuildBase):
    # 12. a second test-writer pass after the maker starts at the base with the earlier red, not the maker's fix
    MAKER_FIX = "today <= i.expires_on <= last"
    PROBE = f"{MARKER} tests/test_red.py pantry/store.py"

    def open_and_make(self, build_files=None):
        self.make_build(fixed=False, files=build_files)
        self.open_slice("--from", BUILD)
        p = self.writer_step()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        p = self.step("maker")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn(self.MAKER_FIX, open(os.path.join(self.wt, "pantry", "store.py")).read(),
                      "the maker did not make its fix")
        self.amend()
        if os.path.exists(self.cwds):  # only the second pass's checkout is read
            os.remove(self.cwds)

    def build_edits_the_makers_file(self):
        """The build changes pantry/store.py two lines above the line the maker fixes."""
        old = open(os.path.join(self.repo, "pantry", "store.py")).read()
        new = old.replace('"""Items that run out within', '"""Items (explored) that run out within')
        self.assertNotEqual(old, new)
        return {"pantry/store.py": new}

    def test_a_second_pass_after_the_maker_has_the_earlier_red_and_not_the_makers_fix(self):
        self.open_and_make()
        self.step("test-writer", FAKE_RED_TEXT="SECOND-PASS", FAKE_CWD_PROBE=self.PROBE)
        ran = self.ran("# The test writer")
        self.assertIsNotNone(ran, "the test writer did not run")
        self.assertFalse(ran["exists"][MARKER], "the second pass's checkout has the build in it")
        self.assertTrue(ran["exists"]["tests/test_red.py"], "the second pass's checkout does not have the earlier red")
        self.assertNotIn(self.MAKER_FIX, ran["texts"]["pantry/store.py"],
                         "the second pass's checkout has the maker's fix in it")

    def test_a_second_pass_after_the_maker_still_fails_the_red_on_the_base(self):
        self.open_and_make()
        self.step("test-writer", FAKE_RED_TEXT="SECOND-PASS")
        rec = self.record()
        self.assertNotIn("scenario_not_red", [s["order"] for s in rec["stops"]],
                         "the red passed on the base: the base run held the maker's fix")
        self.assertIs(rec["checks"]["test-writer"].get("red_fails"), True, "the red did not fail on the base")

    def test_a_second_pass_after_a_maker_that_edits_a_file_the_build_changed_starts_at_the_base(self):
        self.open_and_make(self.build_edits_the_makers_file())
        self.step("test-writer", FAKE_RED_TEXT="SECOND-PASS", FAKE_CWD_PROBE=self.PROBE)
        ran = self.ran("# The test writer")
        self.assertIsNotNone(ran, "the second test-writer pass did not start")
        self.assertFalse(ran["exists"][MARKER], "the second pass's checkout has the build in it")
        self.assertTrue(ran["exists"]["tests/test_red.py"], "the second pass's checkout does not have the earlier red")
        self.assertNotIn(self.MAKER_FIX, ran["texts"]["pantry/store.py"],
                         "the second pass's checkout has the maker's fix in it")

    def test_a_second_pass_after_a_maker_that_edits_a_file_the_build_changed_lands_without_a_conflict(self):
        self.open_and_make(self.build_edits_the_makers_file())
        p = self.step("test-writer", FAKE_RED_TEXT="SECOND-PASS")
        self.assertNotEqual(p.returncode, 1, "the step crashed: " + p.stdout + p.stderr)
        self.assertNotIn("Traceback", p.stderr)
        self.assertNotIn("red_conflicts_with_build", [s["order"] for s in self.record()["stops"]])
        self.assertIn("SECOND-PASS", open(os.path.join(self.wt, "tests", "test_red.py")).read(),
                      "the second pass's red is not on the slice branch")
        self.assertIn(self.MAKER_FIX, open(os.path.join(self.wt, "pantry", "store.py")).read(),
                      "the slice branch lost the maker's fix")
        self.assertTrue(os.path.exists(os.path.join(self.wt, MARKER)), "the slice branch lost the build")

    def test_a_second_pass_after_the_maker_leaves_no_checkout_behind(self):
        self.open_and_make(self.build_edits_the_makers_file())
        self.step("test-writer", FAKE_RED_TEXT="SECOND-PASS")
        self.assertEqual(self.scratch_worktrees(), [], "the test writer's checkout was left behind")


class RedOnItsOwnRefTest(FromBuildBase):
    # 12, as Sean settled it: the red at the base lives on its own ref, each later pass starts from that
    # ref's tip, and nothing is replayed from the slice branch onto the base
    BUILD_LINE = "        found = self.store.expiring(3, date(2026, 10, 21))\n"
    FIRST_RED = "test_milk_today_in_the_store"
    PROBE = f"{MARKER} tests/test_red.py tests/test_store.py"

    def build_edits_near_the_red(self):
        """The build changes tests/test_store.py two lines above the place the red writes its new test."""
        old = open(os.path.join(self.repo, "tests", "test_store.py")).read()
        self.assertEqual(old.count(self.BUILD_LINE), 1)
        return {"tests/test_store.py": old.replace(self.BUILD_LINE, self.BUILD_LINE[:-1] + "  # explored\n")}

    def first_pass(self, build_files=None):
        """A first pass whose red adds a test to tests/test_store.py; then the slice is amended."""
        self.make_build(fixed=False, files=build_files)
        self.open_slice("--from", BUILD)
        p = self.writer_step(FAKE_RED_ADDS_TO_OLD="1")
        if build_files and self.open_stops():  # 13: the build's change to a test file stops once; the person accepts it
            self.assertEqual([s["order"] for s in self.open_stops()], ["unrecorded_move"], p.stdout + p.stderr)
            self.xv("record", "answer", "s1", "--by", "pat", "--answer", "the build's change is accepted",
                    "--next", "maker", cwd=self.wt)
        else:
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn(self.FIRST_RED, open(os.path.join(self.wt, "tests", "test_store.py")).read(),
                      "the first red did not land on the slice branch")
        self.amend()
        if os.path.exists(self.cwds):  # only the second pass's checkout is read
            os.remove(self.cwds)

    def red_refs(self):
        """Each ref, other than the test's own branches, whose tip is the base with the red and without the build."""
        found = {}
        for row in sh(["git", "for-each-ref", "--format=%(refname) %(objectname)"], self.repo).stdout.splitlines():
            name, sha = row.split()
            if name in ("refs/heads/main", f"refs/heads/{BUILD}", "refs/heads/xv/s1"):
                continue
            if not self.is_ancestor(self.main, sha) or self.is_ancestor(self.build, sha):
                continue
            if sh(["git", "cat-file", "-e", f"{sha}:tests/test_red.py"], self.repo, check=False).returncode == 0:
                found[name] = sha
        return found

    def at(self, sha, rel):
        return sh(["git", "show", f"{sha}:{rel}"], self.repo).stdout

    def test_the_first_pass_keeps_its_red_on_a_ref_at_the_base(self):
        self.first_pass()
        refs = self.red_refs()
        self.assertTrue(refs, "no ref holds the red at the base, without the build")
        for name, sha in refs.items():
            self.assertIn(self.FIRST_RED, self.at(sha, "tests/test_store.py"), f"{name} does not hold the first red")

    def test_a_second_pass_starts_from_the_tip_of_the_red_ref(self):
        self.first_pass()
        tips = set(self.red_refs().values())
        self.assertTrue(tips, "no ref holds the red at the base, without the build")
        self.step("test-writer", FAKE_RED_TEXT="SECOND-PASS", FAKE_CWD_PROBE=self.PROBE)
        ran = self.ran("# The test writer")
        self.assertIsNotNone(ran, "the second test-writer pass did not start")
        self.assertIn(ran["head"], tips, "the second pass's checkout is not at the tip of the red's ref")

    def test_the_red_ref_moves_to_the_second_pass_red(self):
        self.first_pass()
        before = set(self.red_refs().values())
        self.step("test-writer", FAKE_RED_TEXT="SECOND-PASS")
        after = self.red_refs()
        moved = [sha for sha in after.values() if sha not in before
                 and "SECOND-PASS" in self.at(sha, "tests/test_red.py")
                 and self.FIRST_RED in self.at(sha, "tests/test_store.py")
                 and any(self.is_ancestor(old, sha) for old in before)]
        self.assertTrue(moved, "no red ref moved on to the second pass's red, from the first pass's tip")

    def test_a_second_pass_starts_at_the_base_when_the_red_edits_a_file_the_build_changed(self):
        self.first_pass(self.build_edits_near_the_red())
        self.step("test-writer", FAKE_RED_TEXT="SECOND-PASS", FAKE_CWD_PROBE=self.PROBE)
        ran = self.ran("# The test writer")
        self.assertIsNotNone(ran, "the second test-writer pass did not start")
        self.assertFalse(ran["exists"][MARKER], "the second pass's checkout has the build in it")
        store = ran["texts"]["tests/test_store.py"]
        self.assertIn(self.FIRST_RED, store, "the second pass's checkout does not have the earlier red")
        self.assertNotIn("# explored", store, "the second pass's checkout has the build's change to the test file")

    def test_a_second_pass_lands_without_a_conflict_when_the_red_edits_a_file_the_build_changed(self):
        self.first_pass(self.build_edits_near_the_red())
        p = self.step("test-writer", FAKE_RED_TEXT="SECOND-PASS")
        self.assertNotEqual(p.returncode, 1, "the step crashed: " + p.stdout + p.stderr)
        self.assertNotIn("Traceback", p.stderr)
        self.assertNotIn("red_conflicts_with_build", [s["order"] for s in self.record()["stops"]])
        self.assertIn("SECOND-PASS", open(os.path.join(self.wt, "tests", "test_red.py")).read(),
                      "the second pass's red is not on the slice branch")
        store = open(os.path.join(self.wt, "tests", "test_store.py")).read()
        self.assertIn(self.FIRST_RED, store, "the slice branch lost the first red")
        self.assertIn("# explored", store, "the slice branch lost the build's change to the test file")
        self.assertTrue(os.path.exists(os.path.join(self.wt, MARKER)), "the slice branch lost the build")

    def test_a_second_pass_leaves_no_checkout_behind_when_the_red_edits_a_file_the_build_changed(self):
        self.first_pass(self.build_edits_near_the_red())
        self.step("test-writer", FAKE_RED_TEXT="SECOND-PASS")
        self.assertEqual(self.scratch_worktrees(), [], "the test writer's checkout was left behind")


class RedRefRebaseTest(FromBuildBase):
    # 12, as Sean settled it: xv slice rebase moves the red ref onto the new base, and stops if it cannot
    FIRST_RED = RedOnItsOwnRefTest.FIRST_RED
    PROBE = f"{MARKER} tests/test_red.py tests/test_store.py docs.txt"
    at = RedOnItsOwnRefTest.at

    def red_refs_at(self, base):
        """Each ref, other than the branches, whose tip is `base` with the red and without the build."""
        found = {}
        for row in sh(["git", "for-each-ref", "--format=%(refname) %(objectname)"], self.repo).stdout.splitlines():
            name, sha = row.split()
            if name.startswith("refs/heads/"):
                continue
            if not self.is_ancestor(base, sha) or self.is_ancestor(self.build, sha):
                continue
            if sh(["git", "cat-file", "-e", f"{sha}:tests/test_red.py"], self.repo, check=False).returncode == 0:
                found[name] = sha
        return found

    def on_main(self, rel, text):
        with open(os.path.join(self.repo, rel), "w") as f:
            f.write(text)
        sh(["git", "add", rel], self.repo)
        sh(["git", "commit", "-qm", "main moves on"], self.repo)
        return sh(["git", "rev-parse", "HEAD"], self.repo).stdout.strip()

    def first_pass_then_main_moves(self, rel="docs.txt", text="news on main\n"):
        """A first pass from the build whose red adds a test to tests/test_store.py, and then main moves on."""
        self.make_build(fixed=False)
        self.open_slice("--from", BUILD)
        p = self.writer_step(FAKE_RED_ADDS_TO_OLD="1")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn(self.FIRST_RED, open(os.path.join(self.wt, "tests", "test_store.py")).read(),
                      "the first red did not land on the slice branch")
        sh(["git", "add", "-A"], self.wt)
        sh(["git", "commit", "-qm", "leftovers", "--allow-empty"], self.wt)
        self.held = self.red_refs_at(self.main)
        self.assertTrue(self.held, "no ref holds the red at the base, without the build")
        self.new = self.on_main(rel, text)

    def rebase(self, *args):
        with mock.patch.dict(os.environ, self.env(FAKE_REBASE_MODE="clean")):
            return self.xv("slice", "rebase", "s1", *args, cwd=self.wt, check=False)

    def in_progress(self):
        return os.path.isdir(sh(["git", "rev-parse", "--path-format=absolute", "--git-path", "rebase-merge"],
                                self.wt).stdout.strip())

    def test_a_clean_rebase_moves_the_red_ref_onto_the_new_base(self):
        self.first_pass_then_main_moves()
        p = self.rebase()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(self.record()["base"], self.new, "the rebase did not move the slice's base")
        moved = self.red_refs_at(self.new)
        for name in self.held:
            self.assertIn(name, moved, f"{name} was not moved onto the new base, with the red and without the build")
            self.assertIn(self.FIRST_RED, self.at(moved[name], "tests/test_store.py"), f"{name} lost the first red")
            self.assertIn("news on main", self.at(moved[name], "docs.txt"), f"{name} is not on the new base")

    def test_a_pass_after_the_rebase_starts_at_the_new_base_with_the_earlier_red_in_it(self):
        self.first_pass_then_main_moves()
        p = self.rebase()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.amend()
        if os.path.exists(self.cwds):  # only the pass after the rebase is read
            os.remove(self.cwds)
        self.step("test-writer", FAKE_RED_TEXT="SECOND-PASS", FAKE_CWD_PROBE=self.PROBE)
        ran = self.ran("# The test writer")
        self.assertIsNotNone(ran, "the test-writer pass after the rebase did not start")
        self.assertFalse(ran["exists"][MARKER], "the pass after the rebase has the build in it")
        self.assertTrue(ran["exists"]["docs.txt"], "the pass after the rebase is not at the new base")
        self.assertTrue(ran["exists"]["tests/test_red.py"], "the pass after the rebase started without the earlier red")
        self.assertIn(self.FIRST_RED, ran["texts"]["tests/test_store.py"],
                      "the pass after the rebase started without the earlier red")

    def test_a_pass_after_the_rebase_lands_on_the_slice_branch_without_a_conflict(self):
        self.first_pass_then_main_moves()
        p = self.rebase()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.amend()
        p = self.step("test-writer", FAKE_RED_TEXT="SECOND-PASS")
        self.assertNotEqual(p.returncode, 1, "the step crashed: " + p.stdout + p.stderr)
        self.assertNotIn("red_conflicts_with_build", [s["order"] for s in self.record()["stops"]])
        self.assertIn("SECOND-PASS", open(os.path.join(self.wt, "tests", "test_red.py")).read(),
                      "the pass after the rebase did not land its red on the slice branch")
        moved = self.red_refs_at(self.new)
        self.assertTrue([sha for sha in moved.values() if "SECOND-PASS" in self.at(sha, "tests/test_red.py")
                         and self.FIRST_RED in self.at(sha, "tests/test_store.py")],
                        "no red ref on the new base moved on to the red of the pass after the rebase")

    def test_a_rebase_that_cannot_move_the_red_ref_stops_and_names_it(self):
        # main adds its own tests/test_red.py, so the red at the base cannot be moved onto it without a person
        main_red = "import unittest\n\nMAIN_RED = True\n"
        self.first_pass_then_main_moves("tests/test_red.py", main_red)
        stops = []
        p = self.rebase()
        if p.returncode == 10:
            stops.append(json.loads(p.stdout)["stop"])
        if self.in_progress():  # the slice branch's own conflict in tests/test_red.py; the person resolves it
            mine = sh(["git", "show", f"{list(self.held.values())[0]}:tests/test_red.py"], self.repo).stdout
            with open(os.path.join(self.wt, "tests", "test_red.py"), "w") as f:
                f.write(mine + "\nMAIN_RED = True\n")
            sh(["git", "add", "tests/test_red.py"], self.wt)
            p = self.rebase("--continue")
            if p.returncode == 10:
                stops.append(json.loads(p.stdout)["stop"])
        self.assertNotEqual(p.returncode, 1, "the rebase crashed: " + p.stdout + p.stderr)
        named = [s for s in stops for name in self.held
                 if name in s["question"] or name[len("refs/"):] in s["question"]]
        self.assertTrue(named, "the rebase did not stop for the red ref it could not move: "
                        + json.dumps([s.get("question") for s in stops]) + p.stdout + p.stderr)
        for s in named:
            self.assertEqual(s["seat"], "originator")
            self.assertIn(f'"{s["order"]}"', read("scripts", "orders.py"), "the stop is not decided in scripts/orders.py")
        for name, sha in self.held.items():
            now = sh(["git", "rev-parse", "--verify", "-q", name], self.repo, check=False).stdout.strip()
            self.assertTrue(now, f"the rebase dropped {name}")
            self.assertIn(self.FIRST_RED, self.at(now, "tests/test_store.py"), f"{name} lost the first red")


class BuildConflictTest(FromBuildBase):
    # 13. a red that conflicts with the build stops with red_conflicts_with_build
    def test_a_red_that_conflicts_with_the_build_stops(self):
        self.make_build(fixed=False, files={"tests/test_red.py": "# the build's own test file\nBUILD_TEST = True\n"})
        self.open_slice("--from", BUILD)
        p = self.writer_step()
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(json.loads(p.stdout)["stop"]["order"], "red_conflicts_with_build")
        self.assertEqual([s["order"] for s in self.open_stops()], ["red_conflicts_with_build"])
        self.assertEqual(sh(["git", "status", "--porcelain", "--untracked-files=no"], self.wt).stdout.strip(), "",
                         "the slice worktree is left mid cherry-pick")

    # #147 point 2: the red of a conflict stop is still on its ref, and the stop says so
    def test_the_conflict_stop_says_the_red_is_kept_on_its_ref_and_a_later_pass_starts_from_it(self):
        self.make_build(fixed=False, files={"tests/test_red.py": "# the build's own test file\nBUILD_TEST = True\n"})
        self.open_slice("--from", BUILD)
        p = self.writer_step()
        stop = json.loads(p.stdout)["stop"]
        self.assertIn("refs/xv/s1/red", stop["question"])
        held = sh(["git", "rev-parse", "--verify", "refs/xv/s1/red"], self.repo).stdout.strip()
        self.assertIn("test_milk_today", sh(["git", "show", f"{held}:tests/test_red.py"], self.repo).stdout)
        self.xv("record", "answer", "s1", "--by", "pat", "--answer", "landed by hand", "--next", "test-writer",
                "--settled", "the red is landed by hand under its own subject", cwd=self.wt)
        self.step("test-writer", FAKE_RED_TEXT="SECOND-PASS", FAKE_CWD_PROBE="tests/test_red.py")
        ran = self.ran("# The test writer")
        self.assertEqual(ran["head"], held, "the later pass did not start from the red's ref")

    # 13. a test file the build changed stops once, as a change with no record
    def test_a_test_file_the_build_changed_stops_once_as_a_change_with_no_record(self):
        old = open(os.path.join(self.repo, "tests", "test_store.py")).read()
        self.make_build(fixed=False, files={"tests/test_store.py": old.replace('["yogurt"]', '["yogurt"] or []')})
        self.open_slice("--from", BUILD)
        self.step("forecaster")
        for agent, after in (("test-writer", "maker"), ("maker", "cleaner"), ("cleaner", "inspector")):
            self.step(agent)
            if self.open_stops():  # the person accepts the build's change and the slice goes on
                self.xv("record", "answer", "s1", "--by", "pat", "--answer", "the build's change is accepted",
                        "--next", after, cwd=self.wt)
        named =[s for s in self.record()["stops"] if "tests/test_store.py" in s["question"]]
        self.assertEqual([s["order"] for s in named], ["unrecorded_move"],
                         "the build's change to tests/test_store.py did not stop exactly once as a change with no record")

    # 13. the same holds when the maker and the cleaner run in the session: `xv record report` + `xv orders`
    def test_a_test_file_the_build_changed_stops_once_when_the_maker_and_the_cleaner_run_in_the_session(self):
        cfg = os.path.join(self.repo, ".xv", "config.yml")
        text = open(cfg).read().replace("agents:\n", "agents:\n  maker: session\n  cleaner: session\n", 1)
        open(cfg, "w").write(text)
        sh(["git", "commit", "-qam", "maker and cleaner in the session"], self.repo)
        old = open(os.path.join(self.repo, "tests", "test_store.py")).read()
        self.make_build(fixed=False, files={"tests/test_store.py": old.replace('["yogurt"]', '["yogurt"] or []')})
        self.open_slice("--from", BUILD)
        self.writer_step()
        fired = []
        for agent, after in (("maker", "cleaner"), ("cleaner", "inspector")):
            self.step(agent)  # stops for the session, which does the work itself
            path = os.path.join(self.wt, f"{agent}-report.json")
            with open(path, "w") as f:
                f.write("```xv-report\n" + json.dumps({"agent": agent, "status": "green", "summary": "done",
                                                      "moved_tests": []}) + "\n```\n")
            self.xv("record", "report", "s1", agent, path, cwd=self.wt)
            p = self.xv("orders", "s1", "--after", agent, cwd=self.wt, check=False)
            fired += [f for f in json.loads(p.stdout)["fired"]
                      if f["order"] == "unrecorded_move" and "tests/test_store.py" in f["question"]]
            if fired and agent == "maker":  # the person accepts the build's change and the slice goes on
                self.xv("record", "stop", "s1", "--order", "unrecorded_move", "--seat", "originator",
                        "--question", "tests/test_store.py changed with no record", "--step", agent, cwd=self.wt)
                self.xv("record", "answer", "s1", "--by", "pat", "--answer", "the build's change is accepted",
                        "--next", after, cwd=self.wt)
        self.assertEqual(len(fired), 1,
                         "the build's change to tests/test_store.py did not stop exactly once on the session path")


class BuildAddedTestsTest(FromBuildBase):
    # #172: a build that only adds tests to a test file has moved nothing; one that changes or removes a line has
    ADDED = "    def test_added_by_the_build(self):\n        self.assertTrue(True)\n"
    TAIL = '\n\n\nif __name__ == "__main__":'

    def build_adds(self):
        old = open(os.path.join(self.repo, "tests", "test_store.py")).read()
        self.assertEqual(old.count(self.TAIL), 1)
        return old.replace(self.TAIL, "\n\n" + self.ADDED + self.TAIL)

    def build_adds_and_removes_a_line(self):
        line = '        self.assertEqual([i.name for i in found], ["yogurt"])\n'
        text = self.build_adds()
        self.assertEqual(text.count(line), 1)
        return text.replace(line, "")

    def run_through(self, **env):
        """The steps up to the inspector; a stop for the build's change is answered like a person would."""
        self.open_slice("--from", BUILD)
        self.step("forecaster")
        for agent, after in (("test-writer", "maker"), ("maker", "cleaner"), ("cleaner", "inspector")):
            self.step(agent, **env)
            if self.open_stops():
                self.xv("record", "answer", "s1", "--by", "pat", "--answer", "the build's change is accepted",
                        "--next", after, cwd=self.wt)
        named = [s for s in self.record()["stops"] if "tests/test_store.py" in s["question"]]
        p = self.xv("wall", "check", "s1", "--json", cwd=self.wt, check=False)
        return named, json.loads(p.stdout)

    def test_a_test_file_the_build_only_added_tests_to_is_not_an_unrecorded_move(self):
        self.make_build(fixed=False, files={"tests/test_store.py": self.build_adds()})
        named, wall = self.run_through()
        self.assertEqual([s["order"] for s in named], [], "unrecorded_move fired for a file the build only added to")
        self.assertNotIn("tests/test_store.py", wall["unrecorded"])

    def test_a_test_file_the_build_changed_a_line_of_still_stops_with_unrecorded_move(self):
        text = self.build_adds().replace('["yogurt"]', '["yogurt"] or []')
        self.make_build(fixed=False, files={"tests/test_store.py": text})
        named, wall = self.run_through()
        self.assertEqual([s["order"] for s in named], ["unrecorded_move"])

    def test_a_test_file_the_build_removed_a_line_from_still_stops_with_unrecorded_move(self):
        self.make_build(fixed=False, files={"tests/test_store.py": self.build_adds_and_removes_a_line()})
        named, wall = self.run_through()
        self.assertEqual([s["order"] for s in named], ["unrecorded_move"])

    # amendment 10: the exemption covers only what the build did; a later change by the maker or cleaner stops
    def assert_later_change_stops(self, **env):
        self.make_build(fixed=False, files={"tests/test_store.py": self.build_adds()})
        named, wall = self.run_through(**env)
        self.assertEqual([s["order"] for s in named], ["unrecorded_move"],
                         "a change to what the build added went through as the build's own")

    def test_a_test_the_build_added_and_the_maker_changed_stops_with_unrecorded_move(self):
        self.assert_later_change_stops(FAKE_MAKER_EDITS_BUILD_ADDED="change")

    def test_a_test_the_build_added_and_the_maker_removed_stops_with_unrecorded_move(self):
        self.assert_later_change_stops(FAKE_MAKER_EDITS_BUILD_ADDED="remove")

    def test_a_test_the_build_added_and_the_cleaner_changed_stops_with_unrecorded_move(self):
        self.assert_later_change_stops(FAKE_CLEANER_EDITS_BUILD_ADDED="change")

    def test_a_test_the_build_added_and_the_cleaner_removed_stops_with_unrecorded_move(self):
        self.assert_later_change_stops(FAKE_CLEANER_EDITS_BUILD_ADDED="remove")

    def test_the_wall_names_a_file_whose_build_added_test_the_maker_changed(self):
        self.make_build(fixed=False, files={"tests/test_store.py": self.build_adds()})
        named, wall = self.run_through(FAKE_MAKER_EDITS_BUILD_ADDED="change")
        self.assertIn("tests/test_store.py", wall["unrecorded"])


class BuildMovesNamedApartTest(FromBuildBase):
    # #210: in a slice from a build, the test writer's stop names the build's changes to old tests apart from its own
    # A slice from a build is opened with `xv slice new --from <ref>`; the stop is `unrecorded_move`; a recorded move
    # comes from `xv record move`. The line in `CHANGELOG.md` is not tested here (slice-only wording).
    STORE = "tests/test_store.py"
    API = "tests/test_api.py"
    STORE_EDIT = ['["beans", "rice"]', '["beans", "rice"] or []']  # the build's change to the store tests
    STORE_EDIT_WRITER = ["(3, date(2026, 10, 23))", "(3, date(2026, 10, 24))"]  # the writer's, on another line
    API_EDIT = ['"qty": 6', '"qty": 7']

    def old(self, rel):
        with open(os.path.join(self.repo, rel)) as f:
            return f.read()

    def build_changes_store(self):
        self.make_build(fixed=False, files={self.STORE: self.old(self.STORE).replace(*self.STORE_EDIT)})

    def replace_env(self, edits):
        return {"FAKE_WRITER_REPLACE": json.dumps(edits)}

    def writer_stop(self, **env):
        self.open_slice("--from", BUILD)
        self.step("forecaster")
        p = self.step("test-writer", **env)
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        stop = json.loads(p.stdout)["stop"]
        self.assertEqual(stop["order"], "unrecorded_move")
        self.assertEqual(stop["seat"], "originator")
        return stop["question"]

    def labels(self, question, rel):
        """Who the question says changed `rel`: for each place it names the file, the nearest of 'build' and
        'test writer' before it (a 'not the test writer' aside is not a label)."""
        q = re.sub(r"\bnot (by )?the test writer", "", question, flags=re.I).lower()
        found = []
        for m in re.finditer(re.escape(rel), q):
            before = q[:m.start()]
            b, w = before.rfind("build"), before.rfind("test writer")
            found.append(None if max(b, w) < 0 else ("build" if b > w else "test writer"))
        return found

    def test_a_file_only_the_build_changed_is_named_as_the_builds(self):
        self.build_changes_store()
        q = self.writer_stop()
        self.assertEqual(self.labels(q, self.STORE), ["build"], q)

    def test_the_stop_for_the_builds_change_does_not_say_the_test_writer_changed_it(self):
        self.build_changes_store()
        q = self.writer_stop()
        self.assertNotIn("The test writer changed or removed", q)

    def test_the_writers_own_change_is_listed_apart_from_the_builds(self):
        self.build_changes_store()
        q = self.writer_stop(**self.replace_env({self.API: self.API_EDIT}))
        self.assertEqual(self.labels(q, self.STORE), ["build"], q)
        self.assertEqual(self.labels(q, self.API), ["test writer"], q)

    def test_a_file_both_the_build_and_the_writer_changed_is_in_both_lists(self):
        self.build_changes_store()
        q = self.writer_stop(**self.replace_env({self.STORE: self.STORE_EDIT_WRITER}))
        self.assertEqual(sorted(self.labels(q, self.STORE)), ["build", "test writer"], q)

    def record_move(self, rel):
        self.xv("record", "move", "s1", "--file", rel, "--assertion", "test_x [was: a; now: b]",
                "--why", "the scenario forces it", cwd=self.wt)

    def test_a_file_with_a_recorded_move_is_not_in_the_stop_whoever_changed_it(self):
        self.build_changes_store()
        self.open_slice("--from", BUILD)
        self.record_move(self.STORE)
        self.record_move(self.API)
        self.step("forecaster")
        p = self.step("test-writer", **self.replace_env({self.API: self.API_EDIT}))
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(self.open_stops(), [])

    def test_a_recorded_build_file_is_left_out_and_the_unrecorded_one_still_stops(self):
        self.make_build(fixed=False, files={self.STORE: self.old(self.STORE).replace(*self.STORE_EDIT),
                                            self.API: self.old(self.API).replace(*self.API_EDIT)})
        self.open_slice("--from", BUILD)
        self.record_move(self.STORE)
        self.step("forecaster")
        p = self.step("test-writer")
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        q = json.loads(p.stdout)["stop"]["question"]
        self.assertNotIn(self.STORE, q)
        self.assertEqual(self.labels(q, self.API), ["build"], q)

    def test_a_build_that_changed_no_old_test_does_not_stop_the_test_writer(self):
        self.make_build(fixed=False)
        self.open_slice("--from", BUILD)
        self.step("forecaster")
        p = self.step("test-writer")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(self.open_stops(), [])

    def test_with_no_build_the_writers_change_stops_as_the_test_writers(self):
        self.open_slice()
        self.step("forecaster")
        p = self.step("test-writer", **self.replace_env({self.API: self.API_EDIT}))
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        q = json.loads(p.stdout)["stop"]["question"]
        self.assertEqual(self.labels(q, self.API), ["test writer"], q)
        self.assertIn("The test writer changed or removed old tests", q)


class RecordCopyTest(FromBuildBase):
    # 14. when the build is not shared, the test writer's record copy names no branch or commit at the build
    def setUp(self):
        super().setUp()
        self.make_build(fixed=False)
        self.open_slice("--from", BUILD)
        self.log = os.path.join(self.tmp, "records.log")

    def assert_names_no_build(self, copy):
        self.assertIsNotNone(copy, "the test writer's checkout has no copy of the record")
        self.assertNotIn(BUILD, copy)
        self.assertNotRegex(copy, r"(?<![\w.])xv/s1\b", "the copy names the slice branch, which is at the build")
        self.assertEqual(self.commits_at_the_build(copy), [], "the copy names a commit at the build")

    def test_the_first_pass_copy_names_no_branch_or_commit_at_the_build(self):
        self.writer_step(FAKE_RECORD_LOG=self.log)
        copies = self.copies(self.log)
        self.assertEqual(len(copies), 1, "the test writer did not run")
        self.assert_names_no_build(copies[0])

    def test_a_second_pass_copy_names_no_branch_or_commit_at_the_build(self):
        self.writer_step(FAKE_RECORD_LOG=self.log)
        self.amend()
        self.step("test-writer", FAKE_RECORD_LOG=self.log)
        copies = self.copies(self.log)
        self.assertEqual(len(copies), 2, "the second test-writer pass did not run")
        self.assert_names_no_build(copies[1])

    def test_a_second_pass_copy_after_the_maker_names_no_branch_or_commit_at_the_build(self):
        self.writer_step(FAKE_RECORD_LOG=self.log)
        p = self.step("maker")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.amend()
        self.step("test-writer", FAKE_RECORD_LOG=self.log)
        copies = self.copies(self.log)
        self.assertEqual(len(copies), 2, "the second test-writer pass did not run")
        self.assert_names_no_build(copies[1])

    # 14, as Sean settled it: the unshared copy keeps no commit that is not an ancestor of base, for any field
    def test_a_second_pass_copy_after_a_cleaner_that_committed_names_no_commit_off_the_base(self):
        self.writer_step(FAKE_RECORD_LOG=self.log)
        p = self.step("maker")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.step("cleaner", FAKE_CLEANER_COMMITS="1")
        self.assertTrue(self.record().get("cleaner_commit"), "the cleaner's commit is not in the record")
        self.amend()
        self.step("test-writer", FAKE_RECORD_LOG=self.log)
        copies = self.copies(self.log)
        self.assertEqual(len(copies), 2, "the second test-writer pass did not run")
        self.assertEqual(self.commits_off_the_base(copies[1]), [], "the copy names a commit that is not on the base")

    def test_no_copy_names_a_commit_off_the_base_in_any_field(self):
        head = sh(["git", "rev-parse", "HEAD"], self.wt).stdout.strip()
        self.xv("record", "set", "s1", "explored_at", head, "--by", "pat", cwd=self.wt)
        self.xv("record", "set", "s1", "notes", json.dumps({"seen": [self.build[:12]]}), "--by", "pat", cwd=self.wt)
        self.writer_step(FAKE_RECORD_LOG=self.log)
        self.amend()
        self.step("test-writer", FAKE_RECORD_LOG=self.log)
        copies = self.copies(self.log)
        self.assertEqual(len(copies), 2, "the second test-writer pass did not run")
        for n, copy in enumerate(copies, 1):
            self.assertIsNotNone(copy, f"pass {n}'s checkout has no copy of the record")
            self.assertEqual(self.commits_off_the_base(copy), [], f"pass {n}'s copy names a commit that is not on the base")


class SessionTestWriterTest(FromBuildBase):
    # 15. with agents.test-writer: session, xv step test-writer makes the checkout at the base and names it
    def setUp(self):
        super().setUp()
        cfg = os.path.join(self.repo, ".xv", "config.yml")
        text = open(cfg).read().replace("agents:\n", "agents:\n  test-writer: session\n", 1)
        open(cfg, "w").write(text)
        sh(["git", "commit", "-qam", "test writer in the session"], self.repo)
        self.make_build(fixed=False)
        self.open_slice("--from", BUILD)

    def test_the_step_makes_the_checkout_at_the_base_and_names_it(self):
        p = self.writer_step()
        self.assertNotEqual(p.returncode, 0, "the test-writer step did not stop for the session")
        out = p.stdout + p.stderr
        seen = {os.path.realpath(self.repo), os.path.realpath(self.wt)}
        named = []
        for path in re.findall(r"/[^\s`'\"()]+", out):
            path = path.rstrip(".,:;")
            if os.path.isdir(path) and os.path.realpath(path) not in seen and \
                    sh(["git", "rev-parse", "--is-inside-work-tree"], path, check=False).returncode == 0:
                named.append(path)
        self.assertTrue(named, "the stop names no checkout outside the slice worktree: " + out)
        checkout = named[0]
        head = sh(["git", "rev-parse", "HEAD"], checkout).stdout.strip()
        self.assertTrue(self.is_ancestor(self.main, head), "the named checkout is not at the base")
        self.assertFalse(self.is_ancestor(self.build, head), "the named checkout is at the build")
        self.assertFalse(os.path.exists(os.path.join(checkout, MARKER)), "the named checkout has the build in it")


class SessionTestWriterReportTest(FromBuildBase):
    # #147 point 1: `xv record report <id> test-writer -` lands the red written in the session's checkout and drops it
    RED_TEST = ("import unittest\n\n\nclass Red(unittest.TestCase):\n    def test_milk_today(self):\n"
                "        self.assertEqual(1, 2)\n")
    REPORT = {"agent": "test-writer", "status": "red", "summary": "red",
              "red": {"files": ["tests/test_red.py"], "command": "python3 -m unittest tests.test_red",
                      "failure": "1 != 2", "watch_before_merge": None},
              "covered": [{"outcome":"milk today", "test": "test_milk_today"}], "not_covered": []}

    def setUp(self):
        super().setUp()
        cfg = os.path.join(self.repo, ".xv", "config.yml")
        text = open(cfg).read().replace("agents:\n", "agents:\n  test-writer: session\n", 1)
        open(cfg, "w").write(text)
        sh(["git", "commit", "-qam", "test writer in the session"], self.repo)
        self.make_build(fixed=False)
        self.open_slice("--from", BUILD)

    def checkout_named(self, p):
        for path in re.findall(r"/[^\s`'\"()]+", p.stdout + p.stderr):
            path = path.rstrip(".,:;")
            if os.path.isdir(path) and os.path.realpath(path) not in {os.path.realpath(self.repo), os.path.realpath(self.wt)}:
                return path
        self.fail("the stop names no checkout: " + p.stdout + p.stderr)

    def write_the_red_and_report(self, checkout, test=None, report=None):
        os.makedirs(os.path.join(checkout, "tests"), exist_ok=True)
        with open(os.path.join(checkout, "tests", "test_red.py"), "w") as f:
            f.write(test or self.RED_TEST)
        path = os.path.join(self.tmp, "test-writer-report.txt")
        with open(path, "w") as f:
            f.write("```xv-report\n" + json.dumps(report or self.REPORT) + "\n```\n")
        return self.xv("record", "report", "s1", "test-writer", path, cwd=self.wt, check=False)

    def red_refs_of_the_slice(self):
        return sh(["git", "for-each-ref", "--format=%(refname)", "refs/xv/s1/"], self.repo).stdout.split()

    def test_the_report_lands_the_red_on_the_slice_branch(self):
        checkout = self.checkout_named(self.writer_step())
        p = self.write_the_red_and_report(checkout)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("assertEqual(1, 2)", open(os.path.join(self.wt, "tests", "test_red.py")).read())
        self.assertEqual(sh(["git", "log", "-1", "--format=%s", "--", "tests/test_red.py"], self.wt).stdout.strip(), "xv(s1): red")
        self.assertTrue(self.is_ancestor(self.build, "HEAD", cwd=self.wt))

    def test_the_report_keeps_the_red_on_its_ref_at_the_base(self):
        checkout = self.checkout_named(self.writer_step())
        self.write_the_red_and_report(checkout)
        self.assertEqual(self.red_refs_of_the_slice(), ["refs/xv/s1/red", "refs/xv/s1/red-landed"])

    JOINED = dict(REPORT, red=dict(REPORT["red"], command="python3 -m unittest tests.test_red; true"))

    def test_a_red_joined_with_a_semicolon_is_not_kept_and_the_stop_fires(self):
        checkout = self.checkout_named(self.writer_step())
        p = self.write_the_red_and_report(checkout, report=self.JOINED)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertFalse((self.record().get("red") or {}).get("command"))
        self.assertIn("unittest tests.test_red; true", self.record()["checks"]["test-writer"]["red_joined_unsafely"])
        o = self.xv("orders", "s1", "--after", "test-writer", cwd=self.wt, check=False)
        self.assertIn("red_command_joined", o.stdout + o.stderr)

    def test_a_red_joined_unsafely_restores_the_earlier_red(self):
        checkout = self.checkout_named(self.writer_step())
        self.write_the_red_and_report(checkout)
        earlier = self.record()["red"]["command"]
        checkout = self.checkout_named(self.step("test-writer"))
        self.write_the_red_and_report(checkout, report=self.JOINED)
        self.assertEqual(self.record()["red"]["command"], earlier)
        self.assertTrue(self.record()["checks"]["test-writer"]["red_joined_unsafely"])

    def test_the_report_runs_the_red_on_the_base_and_on_the_build_and_records_the_checks(self):
        checkout = self.checkout_named(self.writer_step())
        self.write_the_red_and_report(checkout)
        checks = self.record()["checks"]["test-writer"]
        self.assertIs(checks["red_fails"], True)
        self.assertEqual(checks["red_on_build"]["passes"], False)

    def test_a_not_covered_outcome_that_went_through_on_a_listed_file_leaves_one_watch_log_line(self):
        checkout = self.checkout_named(self.writer_step())
        report = dict(self.REPORT, not_covered=[{"outcome": "a line in the changelog", "why": "a one-time wording line",
                                                 "checks": ["CHANGELOG.md"]}])
        p = self.write_the_red_and_report(checkout, report=report)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        shown = self.xv("record", "show", "s1", cwd=self.wt).stdout.splitlines()
        lines = [l for l in shown if l.startswith("- 20") and " watch: " in l and "a line in the changelog" in l]
        self.assertEqual(len(lines), 1, shown)
        self.assertIn("CHANGELOG.md", lines[0])

    def test_the_report_drops_the_checkout(self):
        checkout = self.checkout_named(self.writer_step())
        self.write_the_red_and_report(checkout)
        self.assertFalse(os.path.exists(checkout), "the checkout is still there after the report")
        self.assertNotIn(checkout, sh(["git", "worktree", "list", "--porcelain"], self.repo).stdout)

    def test_the_report_takes_the_wall_baseline_at_the_base(self):
        checkout = self.checkout_named(self.writer_step())
        self.write_the_red_and_report(checkout)
        self.assertIn("wall_baseline", self.record())
        self.assertTrue(os.path.exists(os.path.join(self.wt, ".xv", "slices", "s1.wall.json")))

    def test_a_second_step_drops_the_checkout_nobody_reported_on(self):
        first = self.checkout_named(self.writer_step())
        second = self.checkout_named(self.step("test-writer"))
        self.assertNotEqual(first, second)
        self.assertFalse(os.path.exists(first), "the first checkout is still there after a second step")
        self.assertTrue(os.path.exists(second))
        self.xv("close", "s1", "--why", "x", cwd=self.wt, check=False)  # drops the one left


class SessionTestWriterConflictTest(FromBuildBase):
    # #147 point 1: a red that does not apply to the build is reported for orders, and the checkout is dropped
    checkout_named = SessionTestWriterReportTest.checkout_named
    write_the_red_and_report = SessionTestWriterReportTest.write_the_red_and_report
    RED_TEST = SessionTestWriterReportTest.RED_TEST
    REPORT = SessionTestWriterReportTest.REPORT

    def setUp(self):
        super().setUp()
        cfg = os.path.join(self.repo, ".xv", "config.yml")
        text = open(cfg).read().replace("agents:\n", "agents:\n  test-writer: session\n", 1)
        open(cfg, "w").write(text)
        sh(["git", "commit", "-qam", "test writer in the session"], self.repo)
        self.make_build(fixed=False, files={"tests/test_red.py": "# the build's own test file\nBUILD_TEST = True\n"})
        self.open_slice("--from", BUILD)

    def test_a_red_that_conflicts_with_the_build_is_reported_for_orders(self):
        checkout = self.checkout_named(self.writer_step())
        self.write_the_red_and_report(checkout)
        out = self.xv("orders", "s1", "--after", "test-writer", cwd=self.wt, check=False).stdout
        self.assertIn("red_conflicts_with_build", [f["order"] for f in json.loads(out)["fired"]])
        self.assertFalse(os.path.exists(checkout))
        dirty = [l for l in sh(["git", "status", "--porcelain", "--untracked-files=no"], self.wt).stdout.splitlines()
                 if ".xv/" not in l]
        self.assertEqual(dirty, [], "the slice worktree is left mid cherry-pick")


class CloseRedRefTest(FromBuildBase):
    # #147 comment 1: `xv close` deletes the slice's red ref
    def test_close_deletes_the_red_ref(self):
        self.make_build(fixed=False)
        self.open_slice("--from", BUILD)
        p = self.writer_step()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        refs = sh(["git", "for-each-ref", "--format=%(refname)", "refs/xv/s1/"], self.repo).stdout.split()
        self.assertEqual(refs, ["refs/xv/s1/red", "refs/xv/s1/red-landed"], "the test-writer step kept no red ref")
        self.xv("close", "s1", "--why", "as forecast", cwd=self.wt)
        left = sh(["git", "for-each-ref", "--format=%(refname)", "refs/xv/s1/"], self.repo).stdout.split()
        self.assertEqual(left, [], "close left the red ref")

    def test_close_leaves_another_slices_red_ref(self):
        self.make_build(fixed=False)
        self.open_slice("--from", BUILD)
        self.writer_step()
        sh(["git", "update-ref", "refs/xv/other/red", self.main], self.repo)
        self.xv("close", "s1", "--why", "as forecast", cwd=self.wt)
        self.assertTrue(sh(["git", "rev-parse", "--verify", "-q", "refs/xv/other/red"], self.repo).stdout.strip())

    def test_a_new_slice_with_the_same_id_does_not_start_from_the_closed_slices_red(self):
        self.make_build(fixed=False)
        self.open_slice("--from", BUILD)
        self.writer_step()
        self.xv("close", "s1", "--why", "as forecast", cwd=self.wt)
        sh(["git", "worktree", "remove", "--force", self.wt], self.repo)
        sh(["git", "branch", "-D", "xv/s1"], self.repo)
        self.open_slice("--from", BUILD)
        self.step("forecaster")
        self.step("test-writer", FAKE_CWD_PROBE=f"tests/test_red.py {MARKER}")
        ran = self.ran("# The test writer")
        self.assertEqual(ran["head"], self.main, "the new slice's first pass did not start at the base")


class BuildRefDeletedTest(FromBuildBase):
    # #147 comment 2: a build ref deleted after the slice opens does not break `xv record report`
    def test_the_record_keeps_the_commit_the_build_was_at(self):
        self.make_build(fixed=False)
        self.open_slice("--from", BUILD)
        self.assertEqual(self.record()["build"]["commit"], self.build)

    def maker_report(self):
        path = os.path.join(self.tmp, "maker-report.txt")
        with open(path, "w") as f:
            f.write("```xv-report\n" + json.dumps({"agent": "maker", "status": "green", "summary": "done",
                                                  "moved_tests": []}) + "\n```\n")
        return self.xv("record", "report", "s1", "maker", path, cwd=self.wt, check=False)

    def build_changes_a_test_file(self):
        old = open(os.path.join(self.repo, "tests", "test_store.py")).read()
        self.make_build(fixed=False, files={"tests/test_store.py": old.replace('["yogurt"]', '["yogurt"] or []')})

    def test_a_report_after_the_build_branch_is_deleted_saves_the_wall_check(self):
        self.build_changes_a_test_file()
        self.open_slice("--from", BUILD)
        self.writer_step()
        sh(["git", "branch", "-D", BUILD], self.repo)
        p = self.maker_report()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("wall", self.record()["checks"]["maker"])

    def test_the_stored_commit_still_tells_the_builds_own_change_from_the_slices_after_the_branch_is_deleted(self):
        self.build_changes_a_test_file()
        self.open_slice("--from", BUILD)
        self.writer_step()
        self.xv("record", "stop", "s1", "--order", "unrecorded_move", "--seat", "originator",
                "--question", "tests/test_store.py changed with no record", "--step", "maker", cwd=self.wt)
        self.xv("record", "answer", "s1", "--by", "pat", "--answer", "the build's change is accepted",
                "--next", "maker", "--settled", "the build's change to the test file is accepted", cwd=self.wt)
        sh(["git", "branch", "-D", BUILD], self.repo)
        self.maker_report()
        self.assertEqual(self.record()["checks"]["maker"]["wall"]["unrecorded"], [])

    def test_a_record_with_no_stored_commit_and_no_branch_keeps_the_file_unrecorded_and_says_why(self):
        self.build_changes_a_test_file()
        self.open_slice("--from", BUILD)
        self.writer_step()
        path, data, body = record.load(self.wt, "s1")
        data["build"].pop("commit")  # a record from before the commit was kept
        record.save(path, data, body)
        sh(["git", "branch", "-D", BUILD], self.repo)
        p = self.maker_report()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        wall = self.record()["checks"]["maker"]["wall"]
        self.assertIn("tests/test_store.py", wall["unrecorded"])
        self.assertIn("no longer resolves", wall["note"])


class BuildXvEditsDroppedTest(FromBuildBase):
    # kept-pick 3. a build's edits to .xv/ are dropped for `xv slice new --from`, and the log names each
    RULES_BUILD = "# rules as the build left them\n"

    def log_of(self):
        text = open(os.path.join(self.wt, ".xv", "slices", "s1.md")).read()
        return text.split("## Log", 1)[1]

    def test_the_builds_edits_to_xv_are_dropped_and_the_log_names_each_with_the_build_commit(self):
        self.make_build(fixed=False, files={".xv/rules.md": self.RULES_BUILD, ".xv/notes.md": "new in .xv\n"})
        base_rules = open(os.path.join(self.repo, ".xv", "rules.md")).read()
        self.open_slice("--from", BUILD)
        self.assertEqual(open(os.path.join(self.wt, ".xv", "rules.md")).read(), base_rules,
                         "the build's edit to .xv/rules.md is in the slice")
        self.assertFalse(os.path.exists(os.path.join(self.wt, ".xv", "notes.md")), "a file the build added to .xv/ stayed")
        self.assertTrue(os.path.exists(os.path.join(self.wt, MARKER)), "the build's other files are dropped too")
        log = self.log_of()
        for rel in (".xv/rules.md", ".xv/notes.md"):
            line = next((l for l in log.splitlines() if rel in l), None)
            self.assertIsNotNone(line, f"the log does not name {rel}")
            held = [h for h in re.findall(r"\b[0-9a-f]{7,40}\b", line)
                    if sh(["git", "show", f"{h}:{rel}"], self.repo, check=False).returncode == 0
                    and self.is_ancestor(self.build, h)]
            self.assertTrue(held, f"the line for {rel} names no build commit that holds its copy: {line}")

    def test_a_file_that_differs_only_because_the_base_moved_on_takes_the_bases_copy_and_is_not_named(self):
        self.make_build(fixed=False)
        newer = "# a learning added on main after the build was cut\n"
        with open(os.path.join(self.repo, ".xv", "rules.md"), "a") as f:
            f.write(newer)
        sh(["git", "commit", "-qam", "main moved on"], self.repo)
        self.open_slice("--from", BUILD)
        self.assertIn(newer, open(os.path.join(self.wt, ".xv", "rules.md")).read(),
                      "the file did not take the base's copy")
        self.assertNotIn(".xv/rules.md", self.log_of())

    def test_a_build_that_leaves_xv_alone_names_no_dropped_file(self):
        self.make_build(fixed=False)
        self.open_slice("--from", BUILD)
        self.assertNotIn(".xv/", "\n".join(l for l in self.log_of().splitlines() if "drop" in l.lower()))


class CloseKeepsTheFromRefTest(FromBuildBase):
    # kept-pick 5. `xv close` never deletes a `--from` ref
    def test_close_leaves_the_from_ref_though_its_commit_is_in_the_slice_branch(self):
        self.make_build(fixed=True)
        self.open_slice("--from", BUILD)
        self.writer_step()
        self.xv("close", "s1", "--why", "as forecast", cwd=self.wt)
        self.assertTrue(sh(["git", "rev-parse", "--verify", "-q", BUILD], self.repo).stdout.strip(),
                        "close deleted the --from ref")


class SliceSkillTest(unittest.TestCase):
    # 2. the scenario is written from what runs
    def test_the_skill_writes_the_scenario_from_what_runs_when_there_is_a_build(self):
        text = read("skills", "xv-slice", "SKILL.md")
        self.assertIn("--from", text)
        self.assertRegex(text, r"(?is)build is running.{0,400}what runs|what runs.{0,400}build is running")

    def test_the_skill_does_not_ask_about_a_build_otherwise(self):
        self.assertRegex(read("skills", "xv-slice", "SKILL.md"),
                         r"(?is)(?:not|never) ask (?:about|for|whether|if)[^.]{0,40}build")

    # 3. the offer of two ways to build to find out
    def offer(self):
        text = read("skills", "xv-slice", "SKILL.md")
        for para in text.split("\n\n"):
            if re.search(r"(?i)build to find out", para) and re.search(r"(?i)prototype", para):
                return para
        raise AssertionError("no paragraph of the xv-slice skill offers a prototype slice and an exploration")

    def test_the_offer_names_when_the_scenario_will_not_settle(self):
        para = self.offer().lower()
        self.assertRegex(para, r"not clear")
        self.assertRegex(para, r"round")
        self.assertRegex(para, r"wonder")

    def test_an_exploration_opens_no_slice_and_builds_with_an_agent(self):
        para = self.offer()
        self.assertRegex(para, r"(?i)opens? no slice|no slice is opened|does not open a slice")
        self.assertRegex(para, r"(?i)with an agent")

    def test_the_slice_opens_from_what_runs_with_from(self):
        para = self.offer()
        self.assertIn("xv slice new --from <ref>", para)
        self.assertRegex(para, r"(?i)what runs")

    def test_the_watch_may_make_the_offer_at_a_stop_after_the_test_writer_step(self):
        text = read("skills", "watch", "SKILL.md")
        self.assertRegex(text, r"(?is)build to find out.{0,600}after the test-writer step|after the test-writer step.{0,600}build to find out")
        self.assertRegex(text, r"(?is)build to find out.{0,600}before the maker|before the maker.{0,600}build to find out")


RED_TEXT = ("import unittest\nfrom datetime import date\nfrom pantry.store import Store\n\n\n"
            "class Red(unittest.TestCase):\n    def test_milk_today(self):\n        s = Store()\n"
            "        s.add('milk', 1, date(2026, 10, 21))\n"
            "        self.assertEqual([i.name for i in s.expiring(3, date(2026, 10, 21))], ['milk'])\n")
RED_COMMAND = "python3 -m unittest tests.test_red"
JOINED = ["python3 -m unittest tests.test_red; echo done", "python3 -m unittest tests.test_red || true",
          "python3 -m unittest tests.test_red | cat", "python3 -m unittest tests.test_red & wait",
          "python3 -m unittest tests.test_red\npython3 -m unittest tests.test_red"]


class SessionBase(FromBuildBase):
    """The test writer in the person's session: `xv record report s1 test-writer` and `xv orders` do the step's work."""

    with_build = True

    def setUp(self):
        super().setUp()
        cfg = os.path.join(self.repo, ".xv", "config.yml")
        text = open(cfg).read().replace("agents:\n", "agents:\n  test-writer: session\n", 1)
        open(cfg, "w").write(text)
        sh(["git", "commit", "-qam", "test writer in the session"], self.repo)
        self.slice_base = sh(["git", "rev-parse", "HEAD"], self.repo).stdout.strip()
        if self.with_build:
            self.make_build(fixed=False)
            self.open_slice("--from", BUILD)
        else:
            self.open_slice()
        self.step("forecaster")

    def checkout(self):
        """Run `xv step test-writer` and return the checkout it names; the slice worktree when it names none."""
        p = self.step("test-writer")
        self.assertNotEqual(p.returncode, 0, "the test-writer step did not stop for the session")
        seen = {os.path.realpath(self.repo), os.path.realpath(self.wt)}
        for path in re.findall(r"/[^\s`'\"()]+", p.stdout + p.stderr):
            path = path.rstrip(".,:;")
            if os.path.isdir(path) and os.path.realpath(path) not in seen and \
                    sh(["git", "rev-parse", "--is-inside-work-tree"], path, check=False).returncode == 0:
                return path
        return self.wt

    def send(self, where, command=RED_COMMAND, write=True, **extra):
        """Write the red in `where`, and give the report on stdin as `xv record report s1 test-writer -` does."""
        if write:
            with open(os.path.join(where, "tests", "test_red.py"), "w") as f:
                f.write(RED_TEXT)
        report = {"agent": "test-writer", "status": "red", "summary": "red",
                  "red": {"files": ["tests/test_red.py"], "command": command, "failure": "Lists differ",
                          "watch_before_merge": None},
                  "covered": [{"outcome":"milk today", "test": "test_milk_today"}], "not_covered": []}
        report.update(extra)
        text = "```xv-report\n" + json.dumps(report) + "\n```\n"
        return self.xv_stdin(text)

    def xv_stdin(self, text):
        return subprocess.run([sys.executable, os.path.join(HOME, "bin", "xv"), "record", "report", "s1", "test-writer", "-"],
                              cwd=self.wt, input=text, capture_output=True, text=True)

    def orders_after(self, agent="test-writer"):
        p = self.xv("orders", "s1", "--after", agent, cwd=self.wt, check=False)
        return json.loads(p.stdout)

    def fired(self, agent="test-writer"):
        return [f["order"] for f in self.orders_after(agent)["fired"]]

    def head_file(self, rel):
        p = sh(["git", "show", f"HEAD:{rel}"], self.wt, check=False)
        return p.stdout if p.returncode == 0 else None


class SessionLandsTheRedTest(SessionBase):
    # 1. a slice from a build, in session mode: `xv record report <id> test-writer -` does the step's landing
    def test_the_report_lands_the_red_on_the_slice_branch(self):
        where = self.checkout()
        self.assertNotEqual(os.path.realpath(where), os.path.realpath(self.wt), "the step named no checkout")
        p = self.send(where)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("def test_milk_today", self.head_file("tests/test_red.py") or "",
                      "the red is not committed on the slice branch")

    def test_the_report_runs_the_red_at_the_base_and_on_the_build(self):
        self.send(self.checkout())
        writer = self.record()["checks"].get("test-writer") or {}
        self.assertIs(writer.get("red_fails"), True, f"the red was not run at the base: {writer}")
        self.assertEqual((writer.get("red_on_build") or {}).get("passes"), False,
                         f"the red was not run on the build: {writer}")

    def test_the_report_takes_the_wall_baseline_at_the_base(self):
        self.send(self.checkout())
        baseline = self.record().get("wall_baseline")
        self.assertTrue(baseline, "no wall baseline was taken")
        self.assertEqual(baseline["commit"], self.slice_base, "the wall baseline was not taken at the base")

    def test_the_report_keeps_the_red_on_its_ref_and_orders_find_no_stop_for_a_good_red(self):
        self.send(self.checkout())
        self.assertEqual(sh(["git", "rev-parse", "--verify", "-q", "refs/xv/s1/red^{commit}"], self.repo,
                            check=False).returncode, 0, "no red ref")
        out = self.orders_after()
        self.assertIsNone(out["stop"], out)

    def test_orders_after_the_report_give_the_same_stop_as_the_cli_path_for_a_point_left_uncovered(self):
        self.send(self.checkout(), not_covered=[{"outcome":"milk tomorrow", "why": "no seam"}])
        self.assertIn("red_misses_scenario", self.fired(),
                      "the saved test-writer checks did not reach `xv orders --after test-writer`")

    def test_the_checkout_is_dropped_by_the_next_test_writer_step(self):
        first = self.checkout()
        self.assertTrue(os.path.isdir(first))
        self.send(first)
        second = self.checkout()
        self.assertFalse(os.path.exists(first), "the first test-writer checkout is still there after the next step")
        self.assertNotEqual(first, second)

    def test_the_checkout_is_dropped_by_close(self):
        first = self.checkout()
        self.send(first)
        self.assertIsNone(self.orders_after()["stop"])
        self.xv("close", "s1", "--why", "as forecast", cwd=self.wt)
        self.assertFalse(os.path.exists(first), "the test-writer checkout is still there after close")


class SessionJoinedRedTest(SessionBase):
    # 5. a red joined with ;, ||, |, & or a newline is not kept in session mode
    def check_refused(self, where_for):
        self.send(where_for())
        self.assertEqual(self.record()["red"]["command"], RED_COMMAND)
        for command in JOINED:
            with self.subTest(command=command):
                self.send(where_for(), command=command)
                self.assertEqual(self.record()["red"]["command"], RED_COMMAND, "a joined red command was kept")
                self.assertIn("red_command_joined", self.fired())

    def test_with_a_build_the_earlier_red_stays_and_test_writer_stopped_fires(self):
        first = self.checkout()
        self.send(first)
        self.check_refused(lambda: self.checkout())


class SessionJoinedRedNoBuildTest(SessionBase):
    with_build = False

    def test_with_no_build_the_earlier_red_stays_and_test_writer_stopped_fires(self):
        self.send(self.wt)
        self.assertEqual(self.record()["red"]["command"], RED_COMMAND)
        for command in JOINED:
            with self.subTest(command=command):
                self.send(self.wt, command=command, write=False)
                self.assertEqual(self.record()["red"]["command"], RED_COMMAND, "a joined red command was kept")
                self.assertIn("red_command_joined", self.fired())


class RedRefOnConflictTest(FromBuildBase):
    CLASH = {"tests/test_red.py": "# the build's own test file\nBUILD_TEST = True\n"}
    REF = "refs/xv/s1/red"

    def conflicted(self):
        self.make_build(fixed=False, files=self.CLASH)
        self.open_slice("--from", BUILD)
        return self.writer_step()

    def ref_tip(self):
        p = sh(["git", "rev-parse", "--verify", "-q", self.REF + "^{commit}"], self.repo, check=False)
        return p.stdout.strip() if p.returncode == 0 else None

    # 2. a red that conflicts with the build stays on its ref
    def test_a_red_that_conflicts_with_the_build_stays_on_the_red_ref(self):
        self.conflicted()
        tip = self.ref_tip()
        self.assertTrue(tip, "the conflicting red is not on refs/xv/s1/red")
        self.assertIn("def test_milk_today", sh(["git", "show", f"{tip}:tests/test_red.py"], self.repo).stdout)
        self.assertFalse(self.is_ancestor(self.build, tip), "the red ref holds the build")

    def test_the_question_says_the_red_is_on_the_ref(self):
        p = self.conflicted()
        stop = json.loads(p.stdout)["stop"]
        self.assertEqual(stop["order"], "red_conflicts_with_build")
        self.assertIn(self.REF, stop["question"])

    def test_the_next_test_writer_pass_starts_from_that_red(self):
        self.conflicted()
        tip = self.ref_tip()
        self.xv("record", "answer", "s1", "--by", "pat", "--answer", "run it again", "--next", "test-writer",
                "--settled", "the red stays on its ref; the next pass starts from it", cwd=self.wt)
        os.remove(self.cwds)
        self.step("test-writer", FAKE_CWD_PROBE="tests/test_red.py")
        ran = self.ran("# The test writer")
        self.assertIsNotNone(ran, "the next test-writer pass did not start")
        self.assertEqual(ran["head"], tip, "the next pass did not start from the red on the ref")


class CloseDropsTheRedRefTest(FromBuildBase):
    # 3. `xv close` deletes refs/xv/<id>/red
    def test_close_deletes_the_red_ref(self):
        self.make_build(fixed=False)
        self.open_slice("--from", BUILD)
        self.writer_step()
        held = lambda: sh(["git", "rev-parse", "--verify", "-q", "refs/xv/s1/red^{commit}"], self.repo,
                          check=False).returncode == 0
        self.assertTrue(held(), "the test-writer step kept no red ref")
        self.xv("close", "s1", "--why", "as forecast", cwd=self.wt)
        self.assertFalse(held(), "refs/xv/s1/red is still there after close")


class BuildCommitTest(FromBuildBase):
    def build_with_a_test_file(self):
        old = open(os.path.join(self.repo, "tests", "test_store.py")).read()
        self.make_build(fixed=False, files={"tests/test_store.py": old.replace('["yogurt"]', '["yogurt"] or []')})
        self.open_slice("--from", BUILD)
        self.step("forecaster")
        self.step("test-writer")
        if self.open_stops():  # the person accepts the build's change
            self.xv("record", "answer", "s1", "--by", "pat", "--answer", "the build's change is accepted",
                    "--next", "maker", cwd=self.wt)

    def maker_report(self):
        path = os.path.join(self.tmp, "maker.txt")
        with open(path, "w") as f:
            f.write("```xv-report\n" + json.dumps({"agent": "maker", "status": "green", "summary": "done",
                                                  "moved_tests": []}) + "\n```\n")
        return self.xv("record", "report", "s1", "maker", path, cwd=self.wt, check=False)

    def unrecorded(self):
        return (self.record()["checks"].get("maker", {}).get("wall") or {}).get("unrecorded") or []

    # 4. `xv slice new --from` keeps the build's commit
    def test_the_record_keeps_the_commit_of_the_build(self):
        self.make_build(fixed=False)
        self.open_slice("--from", BUILD)
        self.assertEqual(self.record()["build"].get("commit"), self.build)

    def test_a_deleted_build_ref_does_not_crash_the_report_and_the_accepted_file_stays_accepted(self):
        self.build_with_a_test_file()
        sh(["git", "branch", "-D", BUILD], self.repo)
        p = self.maker_report()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertNotIn("tests/test_store.py", self.unrecorded())

    def test_with_no_build_commit_at_all_the_builds_test_file_stays_unrecorded_and_stops(self):
        self.build_with_a_test_file()
        self.xv("record", "set", "s1", "build", json.dumps({"kind": "exploration", "ref": BUILD}),
                "--by", "pat", cwd=self.wt)
        sh(["git", "branch", "-D", BUILD], self.repo)
        p = self.maker_report()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("tests/test_store.py", self.unrecorded())
        fired = [f["order"] for f in json.loads(self.xv("orders", "s1", "--after", "maker", cwd=self.wt,
                                                        check=False).stdout)["fired"]]
        self.assertIn("unrecorded_move", fired)


if __name__ == "__main__":
    unittest.main()


# What a person should watch on the first green run: build something with an agent on
# a branch, then run `xv slice new <id> --from <branch>` and `xv run <id>`. See the
# test writer write its red in a checkout without the build, see the red fail on the
# base, and see where the slice goes: to the cleaner with no maker when the build already
# passes, or to the maker, starting from the build, with the failing tests named as misses.
# Then let main move on and run `xv slice rebase <id>`: see the red's own ref
# (`git for-each-ref refs/xv`) move onto the new base with the red in it and no build, and
# see the next test-writer pass start from it. Give main a test file that clashes with the
# red and see the rebase stop and name that ref, rather than leave it on the old base.


class SessionTestWriterNoBuildJoinedTest(RepoCase):
    """A slice not from a build: a joined red is kept out and `xv record report` sets red_joined itself."""

    def report(self, command):
        r = {"agent": "test-writer", "status": "red", "summary": "red",
             "red": {"files": ["tests/test_red.py"], "command": command, "failure": "x", "watch_before_merge": None},
             "covered": [], "not_covered": []}
        path = os.path.join(self.tmp, "report.txt")
        with open(path, "w") as f:
            f.write("```xv-report\n" + json.dumps(r) + "\n```\n")
        return path

    def setUp(self):
        super().setUp()
        self.wt = self.new_slice()
        self.xv("record", "set", "s1", "budget", '{"usd": 1}', "--by", "pat", cwd=self.wt)

    def record(self):
        return json.loads(self.xv("record", "show", "s1", "--json", cwd=self.wt).stdout)

    def test_a_joined_red_sets_red_joined_and_the_stop_fires(self):
        self.xv("record", "report", "s1", "test-writer", self.report("python3 -m unittest a; true"), cwd=self.wt)
        data = self.record()
        self.assertFalse((data.get("red") or {}).get("command"))
        self.assertIn("unittest a; true", data["checks"]["test-writer"]["red_joined_unsafely"])
        o = self.xv("orders", "s1", "--after", "test-writer", cwd=self.wt, check=False)
        self.assertIn("red_command_joined", o.stdout + o.stderr)

    def test_a_red_joined_with_and_and_is_kept_and_sets_no_red_joined(self):
        self.xv("record", "report", "s1", "test-writer", self.report("python3 -m unittest a && python3 -m unittest b"), cwd=self.wt)
        data = self.record()
        self.assertFalse(((data.get("checks") or {}).get("test-writer") or {}).get("red_joined_unsafely"))


class LateRedLandsTest(FromBuildBase):
    """#182 outcome 1: a red whose cherry-pick aborted on an earlier pass lands on a later pass, new commit or not."""
    CLASH = {"tests/test_red.py": "# the build's own test file\nBUILD_TEST = True\n"}

    def aborted_first_pass(self):
        """A first pass whose red conflicts with the build, so its cherry-pick aborts and the red stays on its ref."""
        self.make_build(fixed=False, files=self.CLASH)
        self.open_slice("--from", BUILD)
        p = self.writer_step()
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)

    def answer(self):
        self.xv("record", "answer", "s1", "--by", "pat", "--answer", "run it again", "--next", "test-writer",
                "--settled", "the red stays on its ref; the next pass starts from it", cwd=self.wt)

    def clear_the_clash(self):
        """The slice branch drops the build's own test file, so the earlier red now applies."""
        sh(["git", "rm", "-q", "tests/test_red.py"], self.wt)
        sh(["git", "commit", "-q", "--no-verify", "-m", "drop the build's test file"], self.wt)

    def test_a_pass_that_makes_no_new_commit_lands_the_red_the_aborted_pass_left(self):
        self.aborted_first_pass()
        self.clear_the_clash()
        self.answer()
        self.step("test-writer")
        self.assertNotIn("red_conflicts_with_build", [s["order"] for s in self.open_stops()])
        landed = os.path.join(self.wt, "tests", "test_red.py")
        self.assertTrue(os.path.exists(landed), "the red on the ref did not land on the slice branch")
        self.assertIn("def test_milk_today", open(landed).read())
        self.assertTrue(os.path.exists(os.path.join(self.wt, MARKER)), "the slice branch lost the build")

    def test_a_pass_that_makes_a_new_commit_lands_the_earlier_commit_too(self):
        self.aborted_first_pass()
        self.clear_the_clash()
        self.answer()
        self.step("test-writer", FAKE_RED_TEXT="SECOND-PASS")
        self.assertNotIn("red_conflicts_with_build", [s["order"] for s in self.open_stops()])
        path = os.path.join(self.wt, "tests", "test_red.py")
        landed = open(path).read() if os.path.exists(path) else ""
        self.assertIn("def test_milk_today", landed, "the earlier pass's red did not land")
        self.assertIn("SECOND-PASS", landed, "the new pass's red did not land")

    def test_a_conflict_still_stops_on_a_pass_that_makes_no_new_commit(self):
        self.aborted_first_pass()
        self.answer()  # the build's test file is still there
        p = self.step("test-writer")
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertIn("red_conflicts_with_build", [s["order"] for s in self.open_stops()])
        self.assertEqual(sh(["git", "status", "--porcelain", "--untracked-files=no"], self.wt).stdout.strip(), "",
                         "the slice worktree is left mid cherry-pick")


class TwoPassSetup(FromBuildBase):
    """The two passes of #232 outcome 5; it holds no test, so a subclass re-runs none."""
    CLASH = {"tests/test_red.py": "# the build's own test file\nBUILD_TEST = True\n"}
    MOVED = "tests/test_red_second.py"

    def two_passes(self):
        self.make_build(fixed=False, files=self.CLASH)
        self.open_slice("--from", BUILD)
        p = self.writer_step()
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(json.loads(p.stdout)["stop"]["order"], "red_conflicts_with_build")
        self.xv("record", "answer", "s1", "--by", "pat", "--answer", "run it again", "--next", "test-writer",
                "--settled", "the red stays on its ref; the next pass starts from it", cwd=self.wt)
        return self.step("test-writer", FAKE_RED_MOVE_TO=self.MOVED, FAKE_RED_FILES=json.dumps([self.MOVED]),
                         FAKE_RED_COMMAND="python3 -m unittest tests.test_red_second")


class TwoPassRedRefLandsAsOneChangeTest(TwoPassSetup):
    """#232 outcome 5: the first pass's red conflicts with the build and the second pass undoes that edit; the red ref
    lands as one change from the base, not one commit at a time."""

    def test_the_second_pass_does_not_stop_with_red_conflicts_with_build(self):
        p = self.two_passes()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertNotIn("red_conflicts_with_build", [s["order"] for s in self.open_stops()])
        self.assertEqual(self.open_stops(), [])

    def test_the_red_lands_on_the_slice_branch_with_the_build_kept(self):
        self.two_passes()
        landed = os.path.join(self.wt, self.MOVED)
        self.assertTrue(os.path.exists(landed), "the red did not land on the slice branch")
        self.assertIn("def test_milk_today", open(landed).read())
        self.assertTrue(os.path.exists(os.path.join(self.wt, MARKER)), "the slice branch lost the build")
        self.assertEqual(open(os.path.join(self.wt, "tests", "test_red.py")).read(), self.CLASH["tests/test_red.py"])
        self.assertEqual(sh(["git", "status", "--porcelain", "--untracked-files=no"], self.wt).stdout.strip(), "",
                         "the slice worktree is left mid cherry-pick")

    def test_the_slice_goes_on_to_the_maker(self):
        self.two_passes()
        self.assertEqual(self.record()["next"], "maker")


class ThirdPassAfterOneChangeLandingTest(TwoPassSetup):
    """11. (#232) A later pass on a red ref that landed as one change lands too, and leaves uncommitted work alone."""
    SCRATCH = "pantry/store.py"
    NOTE = "\n# the maker's uncommitted work\n"

    def third_pass(self):
        p = self.two_passes()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        path = os.path.join(self.wt, self.SCRATCH)
        with open(path, "a") as f:
            f.write(self.NOTE)
        self.before = open(path).read()
        return self.step("test-writer", FAKE_RED_MOVE_TO=self.MOVED, FAKE_RED_FILES=json.dumps([self.MOVED]),
                         FAKE_RED_SECOND_TEST="1", FAKE_RED_COMMAND="python3 -m unittest tests.test_red_second")

    def test_the_third_pass_ends_with_no_open_stop(self):
        p = self.third_pass()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(self.open_stops(), [])

    def test_the_third_passes_test_is_on_the_slice_branch(self):
        self.third_pass()
        self.assertIn("def test_milk_tomorrow", open(os.path.join(self.wt, self.MOVED)).read())

    def test_the_uncommitted_file_is_unchanged(self):
        self.third_pass()
        self.assertEqual(open(os.path.join(self.wt, self.SCRATCH)).read(), self.before)
        self.assertIn(self.NOTE, self.before)


class LaterCommitConflictsSetup(FromBuildBase):
    """#232 outcomes 13 and 14: a red ref whose first commit lands and whose later commits conflict with the build. It
    holds no test, so a subclass re-runs none."""
    CLASH = {"tests/test_red.py": "# the build's own test file\nBUILD_TEST = True\n",
             "tests/test_red_b.py": "# the build's second test file\nBUILD_TEST_B = True\n"}
    FIRST = "tests/test_red_first.py"
    SECOND = "tests/test_red_b.py"
    SCRATCH = "pantry/store.py"
    NOTE = "\n# the maker's uncommitted work\n"

    def first_pass_lands(self):
        self.make_build(fixed=False, files=self.CLASH)
        self.open_slice("--from", BUILD)
        p = self.writer_step(FAKE_RED_MOVE_TO=self.FIRST, FAKE_RED_FILES=json.dumps([self.FIRST]),
                             FAKE_RED_COMMAND="python3 -m unittest tests.test_red_first")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(self.open_stops(), [])
        self.assertTrue(os.path.exists(os.path.join(self.wt, self.FIRST)), "the first pass's red did not land")
        self.amend()

    def leave_uncommitted_work(self):
        path = os.path.join(self.wt, self.SCRATCH)
        with open(path, "a") as f:
            f.write(self.NOTE)
        self.before = open(path).read()

    def conflicting_pass(self, **more):
        """A pass whose red the build's test files clash with: it stops with `red_conflicts_with_build`."""
        p = self.step("test-writer", **more)
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertIn("red_conflicts_with_build", [s["order"] for s in self.open_stops()])

    def clear(self, rel):
        """A person takes the build's file at `rel` off the slice branch, which clears its conflict."""
        sh(["git", "rm", "-q", rel], self.wt)
        sh(["git", "commit", "-q", "--no-verify", "-m", f"drop the build's {rel}"], self.wt)

    def run_again(self):
        self.xv("record", "answer", "s1", "--by", "pat", "--answer", "run it again", "--next", "test-writer",
                "--settled", "the red stays on its ref; the next pass starts from it", cwd=self.wt)


class PassThatClearsALaterConflictLandsTest(LaterCommitConflictsSetup):
    """13. After a pass landed some red commits and stopped on a later one, the pass that clears the conflict lands."""

    def clearing_pass(self):
        self.first_pass_lands()
        self.conflicting_pass()  # adds tests/test_red.py, which the build has
        self.clear("tests/test_red.py")
        self.run_again()
        # moves tests/test_red.py to the build's tests/test_red_b.py: the earlier commit lands, this one conflicts
        self.conflicting_pass(**self.moved_red())
        self.assertTrue(os.path.exists(os.path.join(self.wt, "tests", "test_red.py")),
                        "the earlier commit did not land before the conflict")
        self.clear(self.SECOND)
        self.run_again()
        return self.step("test-writer", **self.moved_red())

    def moved_red(self):
        return dict(FAKE_RED_MOVE_TO=self.SECOND, FAKE_RED_FILES=json.dumps([self.SECOND]),
                    FAKE_RED_COMMAND="python3 -m unittest tests.test_red_b")

    def test_the_clearing_pass_ends_with_no_open_stop(self):
        p = self.clearing_pass()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(self.open_stops(), [])

    def test_the_slice_branch_has_the_red_refs_files(self):
        self.clearing_pass()
        self.assertTrue(os.path.exists(os.path.join(self.wt, self.FIRST)), "the first pass's red is gone")
        second = os.path.join(self.wt, self.SECOND)
        self.assertTrue(os.path.exists(second), "the later pass's red did not land")
        self.assertIn("def test_milk_today", open(second).read())
        self.assertFalse(os.path.exists(os.path.join(self.wt, "tests", "test_red.py")),
                         "the red ref moved tests/test_red.py away, and the slice branch still has it")


class AFailedLandingKeepsUncommittedWorkTest(LaterCommitConflictsSetup):
    """14. A landing that does not apply is undone without discarding uncommitted work in the slice worktree."""

    def test_the_uncommitted_file_is_unchanged_after_a_landing_that_does_not_apply(self):
        self.first_pass_lands()
        self.conflicting_pass()
        self.run_again()
        self.leave_uncommitted_work()
        # two commits wait to land and the net change still clashes with the build: the one-change landing fails
        self.conflicting_pass(FAKE_RED_TEXT="SECOND-PASS")
        self.assertEqual(open(os.path.join(self.wt, self.SCRATCH)).read(), self.before)
        self.assertIn(self.NOTE, self.before)


class LandedRedStaysOnceTest(FromBuildBase):
    """#182 outcome 1: a red commit already on the slice branch is not landed again."""

    def setUp(self):
        super().setUp()
        self.make_build(fixed=False)
        self.open_slice("--from", BUILD)
        p = self.writer_step()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.amend()

    def red_commits(self):
        """The commits on the slice branch that touch the red file."""
        return sh(["git", "log", "--format=%h", "--", "tests/test_red.py"], self.wt).stdout.split()

    def test_a_pass_with_no_new_commit_lands_nothing_twice(self):
        self.assertEqual(len(self.red_commits()), 1)
        self.step("test-writer")
        self.assertEqual(len(self.red_commits()), 1)

    def test_a_pass_with_a_new_commit_lands_only_the_new_commit(self):
        self.assertEqual(len(self.red_commits()), 1)
        self.step("test-writer", FAKE_RED_TEXT="SECOND-PASS")
        self.assertEqual(len(self.red_commits()), 2)


class ChecksReadTheRedRefTest(FromBuildBase):
    """#182 outcome 2: the coverage check and the flags checks read each red file as the red ref has it."""
    CLASH = {"tests/test_red.py": "# the build's own test file\nBUILD_TEST = True\n"}

    def conflicted(self, **more):
        self.make_build(fixed=False, files=self.CLASH)
        self.open_slice("--from", BUILD)
        self.amend("The household runs `xv record show --frobnicate` and sees the milk.")
        p = self.writer_step(**more)
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        return self.record()["checks"]["test-writer"]

    def test_the_coverage_check_finds_the_test_in_the_red_not_the_builds_file_at_that_path(self):
        checks = self.conflicted()
        self.assertEqual(checks["unreadable"], [], "the coverage check read the build's file at the red's path")

    def test_the_flags_check_finds_the_flag_in_the_red_not_the_builds_file_at_that_path(self):
        checks = self.conflicted(FAKE_RED_TEXT="xv record show --frobnicate")
        self.assertEqual(checks["red_gaps"], [], "the flags check read the build's file at the red's path")


class CoverageAcrossRedsTest(FromBuildBase):
    """#182 outcome 3: the coverage check finds a test in any red the slice has had."""

    def setUp(self):
        super().setUp()
        self.make_build(fixed=False)
        self.open_slice("--from", BUILD)
        p = self.writer_step()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.amend()

    def test_a_test_in_an_earlier_pass_red_file_is_found(self):
        # this pass reports only tests/test_store.py as its red; `test_milk_today` is in the first pass's red
        self.step("test-writer", FAKE_RED_FILES=json.dumps(["tests/test_store.py"]))
        self.assertEqual(self.record()["checks"]["test-writer"]["unreadable"], [])

    def test_a_test_in_no_red_the_slice_has_had_is_still_not_found(self):
        extra = json.dumps({"covered": [{"outcome": "milk today", "test": "test_in_no_red_at_all"}]})
        self.step("test-writer", FAKE_RED_FILES=json.dumps(["tests/test_store.py"]), FAKE_REPORT_EXTRA=extra)
        unreadable = self.record()["checks"]["test-writer"]["unreadable"]
        self.assertTrue([u for u in unreadable if "test_in_no_red_at_all" in u], unreadable)


# What a person should watch on the first green: a slice opened with `--from` whose first test-writer pass hit a
# conflict; clear the conflict, run the test-writer step again, and see the red land on the slice branch with no new
# commit from the agent.
