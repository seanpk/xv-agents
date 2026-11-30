import json
import os
import re
import shutil
import sys
import unittest

from helpers import HOME, RepoCase, sh

FAKE = os.path.join(HOME, "tests", "fake_agent.py")
MISSING = object()  # a report field left out, not set to a value


class FailingTestsTest(unittest.TestCase):
    def test_names_from_unittest_pytest_and_go(self):
        from run import failing_tests
        out = ("FAIL: test_milk (tests.test_red.Red.test_milk)\nERROR: test_api (tests.t.A.test_api)\n"
               "FAILED tests/test_x.py::test_y - assert 1 == 2\n--- FAIL: TestZ (0.00s)\n")
        self.assertEqual(failing_tests(out), ["TestZ", "test_api (tests.t.A.test_api)",
                                              "test_milk (tests.test_red.Red.test_milk)", "tests/test_x.py::test_y"])

    def test_names_from_rspec_and_jasmine(self):
        from run import failing_tests
        rspec = "rspec ./spec/models/project_spec.rb:42 # Project does a thing\n"
        jasmine = ("Failures:\n1) Clipboard pastes a copied item\n  Message:\n    Expected 1 to be 2.\n"
                   "2) Clipboard clears\n  Message:\n    boom\n\n1) not a failure\n2 specs, 2 failures\n")
        self.assertEqual(failing_tests(rspec), ["./spec/models/project_spec.rb:42"])
        self.assertEqual(failing_tests(jasmine), ["Clipboard clears", "Clipboard pastes a copied item"])

    def test_names_from_vitest_minitest_mocha_cargo_and_playwright(self):
        from run import failing_tests
        vitest = (" ❯ src/clip.test.ts (2 tests | 1 failed) 6ms\n   × Clipboard > pastes a copied item 3ms\n"
                  "   ✓ Clipboard > copies 1ms\n\n⎯⎯ Failed Tests 1 ⎯⎯\n\n"
                  " FAIL  src/clip.test.ts > Clipboard > pastes a copied item\nAssertionError: expected 1 to be 2\n")
        minitest = ("Failure:\nProjectTest#test_does_a_thing [test/models/project_test.rb:42]:\nExpected false\n\n"
                    "  1) Error:\nApi::ItemsTest#test_lists:\nNameError: boom\n")
        mocha = ("  Array\n    #indexOf()\n      1) should return -1\n      ✔ finds 0\n\n  1 passing (5ms)\n"
                 "  1 failing\n\n  1) Array\n       #indexOf()\n         should return -1:\n"
                 "     AssertionError: expected 0 to equal -1\n")
        cargo = "test store::tests::adds ... ok\ntest store::tests::uses ... FAILED\n"
        playwright = ("  1) [chromium] › tests/pantry.spec.ts:3:5 › pantry › shows today ─────────────────\n\n"
                      "    Error: expect(received).toBe(expected)\n")
        self.assertEqual(failing_tests(vitest), ["Clipboard > pastes a copied item"])
        self.assertEqual(failing_tests(minitest), ["Api::ItemsTest#test_lists", "ProjectTest#test_does_a_thing"])
        self.assertEqual(failing_tests(mocha), ["Array #indexOf() should return -1"])
        self.assertEqual(failing_tests(cargo), ["store::tests::uses"])
        self.assertEqual(failing_tests(playwright), ["[chromium] › tests/pantry.spec.ts:3:5 › pantry › shows today"])

    def test_names_found_after_a_long_preamble(self):
        from run import failing_tests, shell
        script = "print('.' * 20000); print('rspec ./spec/a_spec.rb:1 # A'); print('1) B fails'); print('  Message:')"
        code, out = shell(f"{sys.executable} -c \"{script}\"", HOME)
        self.assertEqual(failing_tests(out), ["./spec/a_spec.rb:1", "B fails"])


class RedCannotRunSamplesTest(unittest.TestCase):
    """A red that cannot run (#141): the runner's own words for "I could not load or find tests" stop it wherever they
    appear; a generic error name stops it only when no real test failed. The samples are real output from each runner
    (tests/data/cannot-run/<runner>-*.txt), long stack frames trimmed."""

    DATA = os.path.join(HOME, "tests", "data", "cannot-run")

    def sample(self, name):
        with open(os.path.join(self.DATA, name + ".txt")) as f:
            return f.read()

    def runners(self):
        import run
        named = re.search(r"from (.+?) output", run.failing_tests.__doc__, re.S).group(1)
        return [n.lower() for n in re.split(r",\s*|\s+or\s+", " ".join(named.split())) if n]

    def samples_of(self, runner):
        return sorted(f[:-4] for f in os.listdir(self.DATA) if f.startswith(runner + "-") and f.endswith(".txt")
                      and "good-red" not in f)

    def test_every_runner_failing_tests_parses_has_a_cannot_run_sample(self):
        import run
        runners = self.runners()
        self.assertEqual(len(runners), 11, runners)
        self.assertEqual(sorted(run.RUNNER_WORDS), sorted(runners), "every runner has its own words, and no others")
        for runner in runners:
            with self.subTest(runner=runner):
                names = self.samples_of(runner)
                self.assertTrue(names, f"{runner} has no cannot-run sample in tests/data/cannot-run")
                for name in names:
                    self.assertTrue(run.red_cannot_run(1, self.sample(name)), name)

    def test_every_runner_has_a_sample_its_own_words_catch(self):
        import run
        for runner in self.runners():
            with self.subTest(runner=runner):
                words = re.compile("|".join(run.RUNNER_WORDS[runner]), re.I)
                self.assertTrue(any(words.search(self.sample(n)) for n in self.samples_of(runner)))

    def test_a_runners_own_words_stop_it_even_when_other_tests_fail_for_real(self):
        from run import failing_tests, red_cannot_run
        out = self.sample("unittest-load")
        self.assertIn("test_x (test_ok.A.test_x)", failing_tests(out))
        self.assertTrue(red_cannot_run(1, out))
        out = self.sample("go-load")
        self.assertEqual(failing_tests(out), ["TestAdds"])
        self.assertTrue(red_cannot_run(1, out))

    def test_a_generic_error_name_stops_a_red_only_when_no_real_test_failed(self):
        from run import failing_tests, red_cannot_run
        out = self.sample("jasmine-load")
        self.assertEqual(failing_tests(out), [])
        self.assertTrue(red_cannot_run(1, out))
        self.assertIn("Cannot find module", red_cannot_run(1, "Error: Cannot find module './x'\n"))
        self.assertFalse(red_cannot_run(1, "FAIL: test_a (t.A.test_a)\nImportError: boom\nRan 1 test\n"))

    def test_a_no_such_file_from_a_real_failing_test_is_a_failing_red(self):
        from run import failing_tests, red_cannot_run
        for name, real in (("unittest-good-red", "test_asserts (test_gr.A.test_asserts)"),
                           ("pytest-good-red", "test_gr.py::A::test_asserts")):
            with self.subTest(name=name):
                out = self.sample(name)
                self.assertIn("No such file or directory", out)
                self.assertIn(real, " ".join(failing_tests(out)))
                self.assertIsNone(red_cannot_run(1, out))

    def test_exit_126_and_127_cannot_run(self):
        from run import red_cannot_run
        for code in (126, 127):
            self.assertIn(str(code), red_cannot_run(code, "sh: 1: nosuch: not found\n"))
        self.assertIsNone(red_cannot_run(0, "No tests found"))
        self.assertIsNone(red_cannot_run(None, "No tests found"))


class RunSuiteTest(RepoCase):
    def test_the_command_sees_the_slice_base_and_id(self):
        from run import run_suite, LAYER_SKIP
        config = {"tests": {"command": 'test "$XV_BASE" = abc123 && test "$XV_SLICE" = s9'}}
        self.assertEqual(run_suite(self.repo, config, "abc123", "s9")[0], "green")
        self.assertEqual(run_suite(self.repo, config)[0], "red")
        self.assertIn(".git", LAYER_SKIP)

    def test_the_watch_passes_them_from_the_record(self):
        wt = self.new_slice("s1")
        base = json.loads(self.xv("record", "show", "s1", "--json", cwd=wt).stdout)["base"]
        self.assertTrue(base)
        from run import run_suite
        config = {"tests": {"command": "echo $XV_BASE $XV_SLICE"}}
        self.assertIn(f"{base} s1", run_suite(wt, config, base, "s1")[1])


class NestedRepoTest(RepoCase):
    def test_a_trial_that_is_its_own_repo_is_not_copied_into_the_worktree(self):
        sh(["git", "rm", "-rq", "--cached", ".xv"], self.repo)
        sh(["git", "commit", "-qm", "trial"], self.repo)
        with open(os.path.join(self.repo, ".git", "info", "exclude"), "a") as f:
            f.write("/.xv/\n")
        sh(["git", "init", "-q"], os.path.join(self.repo, ".xv"))
        wt = self.new_slice("s1")
        self.assertTrue(os.path.exists(os.path.join(wt, ".xv", "config.yml")))
        self.assertFalse(os.path.exists(os.path.join(wt, ".xv", ".git")))


class WatchLoopSetup(RepoCase):
    """The setup the watch-loop tests share; it holds no tests, so a subclass re-runs none."""

    def setUp(self):
        super().setUp()
        cfg = os.path.join(self.repo, ".xv", "config.yml")
        text = open(cfg).read()
        start = text.index("agents:")
        end = text.index("seats:")
        text = text[:start] + f'agents:\n  default: ["{sys.executable}", "{FAKE}", "{{prompt}}"]\n' + text[end:]
        open(cfg, "w").write(text)
        sh(["git", "commit", "-qam", "fake agents"], self.repo)
        self.wt = self.new_slice("s1", "Milk that runs out today shows as running out soon.")
        self.xv("record", "set", "s1", "budget", '{"usd": 1}', "--by", "pat", cwd=self.wt)

    def record(self):
        return json.loads(self.xv("record", "show", "s1", "--json", cwd=self.wt).stdout)


class WatchLoopTest(WatchLoopSetup):
    """The whole loop with a stand-in agent: the plumbing, not the briefs."""

    def test_run_goes_from_the_forecast_to_the_merge_stop(self):
        p = self.xv("run", "s1", cwd=self.wt, check=False)
        self.assertEqual(p.returncode, 10, p.stderr)
        verdict = json.loads(p.stdout)
        self.assertEqual(verdict["stop"]["order"], "ready_to_merge")
        data = self.record()
        self.assertEqual(data["wall_baseline"]["count"], 4)  # three test modules and __init__
        self.assertTrue(data["checks"]["test-writer"]["red_fails"])
        self.assertEqual(data["suite"], "green")
        self.assertEqual((data["shape_change"], data["pitch_contradiction"]), ("no", "no"))
        self.assertEqual([s["step"] for s in data["spend"]], ["forecaster", "test-writer", "maker", "cleaner", "inspector"])
        self.assertEqual(data["status"], "ready")
        self.assertEqual(sh(["git", "rev-list", "--count", "main"], self.repo).stdout.strip(), "2")

    def writer_with_red(self, command):
        os.environ["FAKE_RED_COMMAND"] = command
        try:
            self.xv("step", "forecaster", "s1", cwd=self.wt)
            return self.xv("step", "test-writer", "s1", cwd=self.wt, check=False)
        finally:
            del os.environ["FAKE_RED_COMMAND"]

    def test_a_red_joined_with_semicolons_is_refused_and_names_the_command(self):
        command = "false ; false ; true"
        p = self.writer_with_red(command)
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        stop = json.loads(p.stdout)["stop"]
        self.assertEqual(stop["order"], "red_command_joined")
        self.assertEqual(stop["seat"], "originator")
        self.assertIn(command, stop["question"])
        self.assertIn("&&", stop["question"])
        self.assertIsNot(self.record()["checks"]["test-writer"].get("red_fails"), True)

    def test_an_old_assertion_changed_in_a_red_file_stops_before_the_maker(self):
        os.environ["FAKE_SCENARIO_EDITS_OLD"] = "1"
        try:
            p = self.writer_with_red("false")
        finally:
            del os.environ["FAKE_SCENARIO_EDITS_OLD"]
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        stop = json.loads(p.stdout)["stop"]
        self.assertEqual(stop["seat"], "originator")
        self.assertIn("tests/test_store.py", stop["question"])
        self.assertNotIn("maker", [s["step"] for s in self.record()["spend"]])

    def test_an_old_assertion_changed_in_a_file_outside_the_red_stops_before_the_maker(self):
        os.environ["FAKE_SCENARIO_EDITS_OLD_OUTSIDE_RED"] = "1"
        try:
            p = self.writer_with_red("false")
        finally:
            del os.environ["FAKE_SCENARIO_EDITS_OLD_OUTSIDE_RED"]
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        stop = json.loads(p.stdout)["stop"]
        self.assertEqual(stop["order"], "unrecorded_move")
        self.assertEqual(stop["seat"], "originator")
        self.assertIn("tests/test_store.py", stop["question"])
        self.assertNotIn("maker", [s["step"] for s in self.record()["spend"]])

    def test_a_test_writer_step_whose_old_red_check_cannot_run_stops_before_the_maker(self):
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        self.xv("record", "set", "s1", "base", "", cwd=self.wt)
        p = self.xv("step", "test-writer", "s1", cwd=self.wt, check=False)
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        stop = json.loads(p.stdout)["stop"]
        self.assertEqual(stop["seat"], "originator")
        self.assertIn("base", stop["question"])
        self.assertNotIn("maker", [s["step"] for s in self.record()["spend"]])

    def test_a_red_that_cannot_run_is_not_a_failing_red_and_stops_the_test_writer_step(self):
        p = self.writer_with_red("python3 -c 'import xv_no_such_module'")
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        stop = json.loads(p.stdout)["stop"]
        self.assertEqual(stop["order"], "red_cannot_run")
        self.assertEqual(stop["seat"], "originator")
        self.assertIn("xv_no_such_module", stop["question"])
        self.assertIn("cannot run", stop["question"])
        data = self.record()
        self.assertIsNot(data["checks"]["test-writer"].get("red_fails"), True)
        self.assertEqual(data["next"], "test-writer")
        self.assertNotIn("maker", [s["step"] for s in data["spend"]])

    def test_a_red_that_runs_its_tests_and_some_fail_is_still_a_failing_red(self):
        p = self.writer_with_red("echo 'FAIL: test_x (t.A.test_x)' && echo 'Ran 1 test' && false")
        self.assertNotIn("red_command_joined", p.stdout)
        self.assertNotIn("red_cannot_run", p.stdout)
        self.assertIs(self.record()["checks"]["test-writer"]["red_fails"], True)

    def test_a_red_joined_with_or_is_refused(self):
        p = self.writer_with_red("false || true")
        self.assertEqual(json.loads(p.stdout)["stop"]["order"], "red_command_joined")

    def test_a_red_joined_with_and_is_not_refused_and_fails_when_the_first_runner_fails(self):
        p = self.writer_with_red("false && true")
        self.assertNotIn("red_command_joined", p.stdout)
        self.assertIs(self.record()["checks"]["test-writer"]["red_fails"], True)

    def test_a_refused_red_is_not_kept_as_the_slice_red(self):
        before = self.record().get("red")
        p = self.writer_with_red("false ; false ; true")
        self.assertEqual(json.loads(p.stdout)["stop"]["order"], "red_command_joined")
        self.assertEqual(self.record().get("red"), before)

    def test_after_a_refused_red_the_next_step_is_the_test_writer_not_the_maker(self):
        p = self.writer_with_red("false ; false ; true")
        stop = json.loads(p.stdout)["stop"]
        self.assertEqual(stop["order"], "red_command_joined")
        self.assertIn("test writer", stop["question"])
        self.assertIn("rewrite", stop["question"])
        data = self.record()
        self.assertEqual(data["next"], "test-writer")
        self.assertNotIn("maker", [s["step"] for s in data["spend"]])

    def test_a_red_joined_with_and_goes_on_to_the_maker(self):
        self.writer_with_red("false && true")
        self.assertEqual(self.record()["next"], "maker")

    def amend(self, text):
        path = os.path.join(self.tmp, "amendment.md")
        with open(path, "w") as f:
            f.write(text)
        self.xv("slice", "amend", "s1", "--scenario-file", path, "--by", "pat", cwd=self.wt)

    def writer_with_env(self, **env):
        from unittest import mock
        with mock.patch.dict(os.environ, env):
            self.xv("step", "forecaster", "s1", cwd=self.wt)
            return self.xv("step", "test-writer", "s1", cwd=self.wt, check=False)

    def assert_stopped_before_the_maker(self, p, *named):
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        stop = json.loads(p.stdout)["stop"]
        self.assertEqual(stop["seat"], "originator")
        for n in named:
            self.assertIn(n, stop["question"])
        self.assertNotIn("maker", [s["step"] for s in self.record()["spend"]])

    def test_a_flag_in_backticks_that_no_red_file_has_stops_before_the_maker(self):
        self.amend("The list takes `--since <date>`.")
        self.assert_stopped_before_the_maker(self.writer_with_env(), "--since")

    def test_a_flag_in_an_amendment_counts(self):
        self.amend("Also `--until <date>`.")
        self.assert_stopped_before_the_maker(self.writer_with_env(), "--until")

    def test_an_xv_command_in_backticks_that_no_red_file_has_stops_before_the_maker(self):
        self.amend("A person runs `xv ghost <id>`.")
        self.assert_stopped_before_the_maker(self.writer_with_env(), "xv ghost")

    def test_a_flag_a_red_file_has_goes_on_to_the_maker(self):
        self.amend("The list takes `--since <date>`.")
        p = self.writer_with_env(FAKE_RED_TEXT="xv list --since 2026-10-01")
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(self.record()["next"], "maker")

    def test_a_flag_in_plain_words_does_not_stop(self):
        self.amend("The list takes a --since flag, written without backticks.")
        p = self.writer_with_env()
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(self.record()["next"], "maker")

    def test_an_item_the_report_says_it_did_not_cover_stops_before_the_maker(self):
        p = self.writer_with_env(FAKE_NOT_COVERED='[{"outcome":"the grocer share", "why": "no seam to start the app"}]')
        self.assert_stopped_before_the_maker(p, "the grocer share", "no seam to start the app")

    def test_a_report_with_nothing_left_uncovered_goes_on_to_the_maker(self):
        p = self.writer_with_env(FAKE_NOT_COVERED="[]")
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(self.record()["next"], "maker")

    def test_a_record_with_no_scenario_heading_stops_before_the_maker(self):
        path = os.path.join(self.wt, ".xv", "slices", "s1.md")
        with open(path) as f:
            text = f.read()
        self.assertIn("## Scenario", text)
        with open(path, "w") as f:
            f.write(text.replace("## Scenario", "## Story"))
        self.assert_stopped_before_the_maker(self.writer_with_env(), "Scenario")

    def test_a_report_with_no_not_covered_stops_before_the_maker(self):
        p = self.writer_with_env(FAKE_REPORT_DROP="not_covered")
        self.assert_stopped_before_the_maker(p, "not_covered")

    def test_a_not_covered_that_is_not_a_list_stops_before_the_maker(self):
        p = self.writer_with_env(FAKE_REPORT_EXTRA='{"not_covered": "nothing"}')
        self.assert_stopped_before_the_maker(p, "not_covered")

    def test_a_report_with_no_covers_stops_before_the_maker(self):
        p = self.writer_with_env(FAKE_REPORT_DROP="covered")
        self.assert_stopped_before_the_maker(p, "`covered`")

    def test_a_covers_that_is_not_a_list_stops_before_the_maker(self):
        p = self.writer_with_env(FAKE_REPORT_EXTRA='{"covered": "everything"}')
        self.assert_stopped_before_the_maker(p, "`covered`")

    def test_a_covers_item_that_names_no_test_stops_before_the_maker(self):
        p = self.writer_with_env(FAKE_REPORT_EXTRA='{"covered": [{"outcome":"milk today"}]}')
        self.assert_stopped_before_the_maker(p, "`covered`")

    def test_an_empty_covers_stops_before_the_maker(self):
        p = self.writer_with_env(FAKE_REPORT_EXTRA='{"covered": []}')
        self.assert_stopped_before_the_maker(p, "`covered`")

    def test_a_covers_item_whose_test_is_in_no_red_file_stops_before_the_maker(self):
        p = self.writer_with_env(FAKE_REPORT_EXTRA='{"covered": [{"outcome":"milk today", "test": "test_a_ghost"}]}')
        self.assert_stopped_before_the_maker(p, "test_a_ghost")

    def test_one_covers_item_with_a_missing_test_among_found_ones_stops_before_the_maker(self):
        p = self.writer_with_env(FAKE_REPORT_EXTRA='{"covered": [{"outcome":"milk today", "test": "test_milk_today"},'
                                                     ' {"outcome":"cheese", "test": "test_cheese_ghost"}]}')
        self.assert_stopped_before_the_maker(p, "test_cheese_ghost")

    def test_a_covers_test_that_is_only_part_of_a_longer_test_name_stops_before_the_maker(self):
        p = self.writer_with_env(FAKE_REPORT_EXTRA='{"covered": [{"outcome":"milk today", "test": "test_milk"}]}')
        self.assert_stopped_before_the_maker(p, "test_milk")

    def test_a_covers_test_found_in_a_red_file_goes_on_to_the_maker(self):
        p = self.writer_with_env(FAKE_REPORT_EXTRA='{"covered": [{"outcome":"milk today", "test": "test_milk_today"}]}')
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(self.record()["next"], "maker")

    def covers_test(self, test, **env):
        extra = json.dumps({"covered": [{"outcome":"milk today", "test": test}]})
        return self.writer_with_env(FAKE_REPORT_EXTRA=extra, **env)

    def assert_goes_on(self, p):
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(self.record()["next"], "maker")

    def test_a_covers_test_that_is_a_list_of_names_all_in_red_files_goes_on_to_the_maker(self):
        extra = json.dumps({"covered": [{"outcome":"milk today", "test": ["test_milk_today", "test_cheese"]}]})
        p = self.writer_with_env(FAKE_REPORT_EXTRA=extra, FAKE_RED_TEXT="def test_cheese(self): pass")
        self.assert_goes_on(p)

    def test_a_covers_list_with_a_name_in_no_red_file_stops_before_the_maker(self):
        extra = json.dumps({"covered": [{"outcome":"milk today", "test": ["test_milk_today", "test_cheese_ghost"]}]})
        self.assert_stopped_before_the_maker(self.writer_with_env(FAKE_REPORT_EXTRA=extra), "test_cheese_ghost")

    def test_a_covers_list_with_a_name_that_is_part_of_a_longer_name_stops_before_the_maker(self):
        extra = json.dumps({"covered": [{"outcome":"milk today", "test": ["test_milk_today", "test_milk"]}]})
        self.assert_stopped_before_the_maker(self.writer_with_env(FAKE_REPORT_EXTRA=extra), "test_milk")

    def test_an_empty_covers_list_stops_before_the_maker(self):
        self.assert_stopped_before_the_maker(self.covers_test([]), "`covered`")

    def test_a_covers_test_that_joins_names_with_a_comma_goes_on_to_the_maker(self):
        p = self.covers_test("test_milk_today, test_cheese", FAKE_RED_TEXT="def test_cheese(self): pass")
        self.assert_goes_on(p)

    def test_a_covers_test_that_joins_names_with_a_semicolon_goes_on_to_the_maker(self):
        p = self.covers_test("test_milk_today; test_cheese", FAKE_RED_TEXT="def test_cheese(self): pass")
        self.assert_goes_on(p)

    def test_a_joined_covers_test_with_a_name_in_no_red_file_stops_before_the_maker(self):
        p = self.covers_test("test_milk_today, test_cheese_ghost")
        self.assert_stopped_before_the_maker(p, "test_cheese_ghost")

    def test_a_covers_name_written_class_dot_test_goes_on_when_the_class_and_test_are_in_a_red_file(self):
        self.assert_goes_on(self.covers_test("Red.test_milk_today"))

    def test_a_covers_name_written_with_the_wrong_class_stops_before_the_maker(self):
        self.assert_stopped_before_the_maker(self.covers_test("Ghost.test_milk_today"), "Ghost.test_milk_today")

    def test_a_covers_name_written_file_colons_test_goes_on_when_the_file_is_a_red_file_with_the_test(self):
        self.assert_goes_on(self.covers_test("tests/test_red.py::test_milk_today"))

    def test_a_covers_name_written_with_a_file_that_is_not_a_red_file_stops_before_the_maker(self):
        p = self.covers_test("tests/test_store.py::test_milk_today")
        self.assert_stopped_before_the_maker(p, "tests/test_store.py::test_milk_today")

    def test_a_covers_name_written_with_the_right_file_and_a_test_it_lacks_stops_before_the_maker(self):
        p = self.covers_test("tests/test_red.py::test_cheese_ghost")
        self.assert_stopped_before_the_maker(p, "test_cheese_ghost")

    def test_a_covers_list_with_a_number_among_the_names_stops_before_the_maker(self):
        extra = json.dumps({"covered": [{"outcome":"milk today", "test": ["test_milk_today", 7]}]})
        self.assert_stopped_before_the_maker(self.writer_with_env(FAKE_REPORT_EXTRA=extra), "`covered`")

    def test_a_covers_list_with_an_empty_string_among_the_names_stops_before_the_maker(self):
        extra = json.dumps({"covered": [{"outcome":"milk today", "test": ["test_milk_today", ""]}]})
        self.assert_stopped_before_the_maker(self.writer_with_env(FAKE_REPORT_EXTRA=extra), "`covered`")

    def test_a_covers_list_with_a_null_among_the_names_stops_before_the_maker(self):
        extra = json.dumps({"covered": [{"outcome":"milk today", "test": ["test_milk_today", None]}]})
        self.assert_stopped_before_the_maker(self.writer_with_env(FAKE_REPORT_EXTRA=extra), "`covered`")

    def test_a_covers_name_with_a_red_module_in_front_goes_on_to_the_maker(self):
        self.assert_goes_on(self.covers_test("tests.test_red.Red.test_milk_today"))

    def test_a_covers_name_with_a_module_that_is_not_a_red_file_stops_before_the_maker(self):
        p = self.covers_test("tests.test_store.Red.test_milk_today")
        self.assert_stopped_before_the_maker(p, "tests.test_store.Red.test_milk_today")

    def test_a_covers_name_with_a_red_module_but_the_wrong_class_stops_before_the_maker(self):
        p = self.covers_test("tests.test_red.Ghost.test_milk_today")
        self.assert_stopped_before_the_maker(p, "tests.test_red.Ghost.test_milk_today")

    def test_a_covers_name_with_a_red_module_and_class_but_a_test_it_lacks_stops_before_the_maker(self):
        p = self.covers_test("tests.test_red.Red.test_cheese_ghost")
        self.assert_stopped_before_the_maker(p, "test_cheese_ghost")

    def test_a_covers_name_with_an_empty_test_part_after_colons_stops_before_the_maker(self):
        p = self.covers_test("tests/test_red.py::")
        self.assert_stopped_before_the_maker(p, "tests/test_red.py::")

    def test_a_covers_name_with_an_empty_test_part_after_a_dot_stops_before_the_maker(self):
        self.assert_stopped_before_the_maker(self.covers_test("Red."), "Red.")

    def test_a_covers_name_with_a_red_module_and_class_but_an_empty_test_part_stops_before_the_maker(self):
        p = self.covers_test("tests.test_red.Red.")
        self.assert_stopped_before_the_maker(p, "tests.test_red.Red.")

    def test_a_covers_list_with_a_name_whose_test_part_is_empty_stops_before_the_maker(self):
        extra = json.dumps({"covered": [{"outcome":"milk today", "test": ["test_milk_today", "Red."]}]})
        self.assert_stopped_before_the_maker(self.writer_with_env(FAKE_REPORT_EXTRA=extra), "Red.")

    def test_a_command_whose_words_are_apart_in_the_red_stops_before_the_maker(self):
        self.amend("A person runs `xv slice ghost`.")
        p = self.writer_with_env(FAKE_RED_TEXT="slice a list of other things, then ghost")
        self.assert_stopped_before_the_maker(p, "xv slice ghost")

    def test_a_command_whose_words_are_out_of_order_in_the_red_stops_before_the_maker(self):
        self.amend("A person runs `xv slice ghost`.")
        p = self.writer_with_env(FAKE_RED_TEXT="ghost slice")
        self.assert_stopped_before_the_maker(p, "xv slice ghost")

    def test_a_command_whose_words_are_together_in_order_in_the_red_goes_on_to_the_maker(self):
        self.amend("A person runs `xv slice ghost`.")
        p = self.writer_with_env(FAKE_RED_TEXT="self.xv('slice', 'ghost', 's1')")
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(self.record()["next"], "maker")

    def assert_refused(self, command):
        p = self.writer_with_red(command)
        stop = json.loads(p.stdout)["stop"]
        self.assertEqual(stop["order"], "red_command_joined")
        self.assertIn("&&", stop["question"])
        self.assertIsNot(self.record()["checks"]["test-writer"].get("red_fails"), True)

    def test_a_red_joined_with_a_newline_is_refused(self):
        self.assert_refused("false\ntrue")

    def test_a_red_joined_with_a_pipe_is_refused(self):
        self.assert_refused("false | true")

    def test_a_red_joined_with_a_single_ampersand_is_refused(self):
        self.assert_refused("false & true")

    def test_a_newline_inside_quotes_is_not_a_join(self):
        p = self.writer_with_red("python3 -c 'import sys\nsys.exit(1)'")
        self.assertNotIn("red_command_joined", p.stdout)
        self.assertIs(self.record()["checks"]["test-writer"]["red_fails"], True)

    def test_a_pipe_inside_quotes_is_not_a_join(self):
        p = self.writer_with_red("python3 -c 'import sys; a = 1 | 0; sys.exit(1)'")
        self.assertNotIn("red_command_joined", p.stdout)
        self.assertIs(self.record()["checks"]["test-writer"]["red_fails"], True)

    def test_a_semicolon_inside_quotes_is_not_a_join(self):
        p = self.writer_with_red("python3 -c 'import sys; sys.exit(1)'")
        self.assertNotIn("red_command_joined", p.stdout)
        self.assertIs(self.record()["checks"]["test-writer"]["red_fails"], True)

    P1 = "1. A household sees milk running out soon."
    P2 = "2. A household sees nothing for bread that is fresh."

    def record_text(self):
        with open(os.path.join(self.wt, ".xv", "slices", "s1.md")) as f:
            return f.read()

    def open_stops(self):
        return [s for s in self.record()["stops"] if s.get("answer") is None]

    def writer_covering(self, covered=(), not_covered=()):
        """Run the test-writer step once, with a report that covers only the given points."""
        from unittest import mock
        extra = {"covered": [{"outcome":c, "test": "test_milk_today"} for c in covered],
                 "not_covered": [{"outcome":n, "why": "no seam to start the app"} for n in not_covered]}
        with mock.patch.dict(os.environ, {"FAKE_REPORT_EXTRA": json.dumps(extra)}):
            return self.xv("step", "test-writer", "s1", cwd=self.wt, check=False)

    def test_a_numbered_point_in_neither_covers_nor_not_covered_goes_back_without_a_stop(self):
        self.amend(f"{self.P1}\n{self.P2}")
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        p = self.writer_covering(covered=[self.P1])
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(self.open_stops(), [])
        self.assertEqual(self.record()["next"], "test-writer")
        self.assertNotIn("maker", [s["step"] for s in self.record()["spend"]])
        watch_lines = [ln for ln in self.record_text().splitlines() if " watch: " in ln and self.P2 in ln]
        self.assertTrue(watch_lines, "the watch records the send-back with the missed point")

    def test_the_next_test_writer_gets_the_missed_point_through_xv_prompt(self):
        self.amend(f"{self.P1}\n{self.P2}")
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        self.writer_covering(covered=[self.P1])
        prompt = self.xv("prompt", "test-writer", "s1", cwd=self.wt).stdout
        self.assertIn(self.P2, prompt)

    def test_a_numbered_point_in_not_covered_still_stops_for_the_person(self):
        self.amend(f"{self.P1}\n{self.P2}")
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        p = self.writer_covering(covered=[self.P1], not_covered=[self.P2])
        self.assert_stopped_before_the_maker(p, "no seam to start the app")

    def test_every_numbered_point_in_covers_goes_on_to_the_maker(self):
        self.amend(f"{self.P1}\n{self.P2}")
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        p = self.writer_covering(covered=[self.P1, self.P2])
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(self.record()["next"], "maker")

    def in_the_scenario(self, text):
        """Put numbered points in the scenario itself, not in an amendment."""
        path = os.path.join(self.wt, ".xv", "slices", "s1.md")
        with open(path) as f:
            body = f.read()
        with open(path, "w") as f:
            f.write(body.replace("## Scenario\n", "## Scenario\n\n" + text + "\n", 1))

    def covered_by_number(self, scenario, items):
        self.in_the_scenario(scenario)
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        return self.writer_covering(covered=items)

    P3 = "3. A household sees the pantry list in order."

    def test_a_number_now_covers_a_point_an_amendment_adds(self):
        self.in_the_scenario(f"{self.P1}\n{self.P2}")
        self.amend(self.P3)
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        p = self.writer_covering(covered=["1", "2", "3"])  # #182: a number now covers an amendment's outcome too
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(self.record()["next"], "maker")

    def test_a_number_and_text_item_now_covers_an_amendments_point_too(self):
        self.in_the_scenario(f"{self.P1}\n{self.P2}")
        self.amend(self.P3)
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        self.writer_covering(covered=["1", "2", "3. Pantry list order"])  # #182: the number covers it
        self.assertEqual(self.record()["next"], "maker")

    def test_an_amendments_point_is_still_covered_by_its_own_words(self):
        self.in_the_scenario(f"{self.P1}\n{self.P2}")
        self.amend(self.P3)
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        p = self.writer_covering(covered=["1", "2", self.P3])
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(self.record()["next"], "maker")

    def test_a_number_does_not_cover_an_amendments_point_that_shares_the_scenarios_number(self):
        self.in_the_scenario(f"{self.P1}\n{self.P2}")
        self.amend("2. A household sees a restock hint.")
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        self.writer_covering(covered=["1", "2"])
        self.assertEqual(self.record()["next"], "test-writer")

    def test_a_repeated_number_covers_only_the_first_outcome_with_that_number(self):
        self.in_the_scenario(self.P1)
        self.amend("1. A household sees a restock hint.")
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        self.writer_covering(covered=["1"])
        self.assertEqual(self.record()["next"], "test-writer")
        self.assertTrue([l for l in self.record_text().splitlines() if " watch: " in l and "A household sees a restock hint." in l])

    def test_a_covers_item_that_is_a_points_number_covers_it(self):
        p = self.covered_by_number(f"{self.P1}\n{self.P2}", ["1", "2"])
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(self.record()["next"], "maker")

    def test_a_covers_item_that_starts_with_the_number_covers_the_point(self):
        p = self.covered_by_number(f"{self.P1}\n{self.P2}", ["1. Whether a miss repeats", "2. Fresh bread"])
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(self.record()["next"], "maker")

    def test_a_number_covers_only_its_own_point(self):
        self.covered_by_number(f"{self.P1}\n{self.P2}", ["1"])
        self.assertEqual(self.record()["next"], "test-writer")
        self.assertTrue([l for l in self.record_text().splitlines() if " watch: " in l and self.P2 in l])

    def test_the_number_one_does_not_cover_point_ten(self):
        ten = "10. A household sees the pantry list in order."
        self.covered_by_number(f"{self.P1}\n{ten}", ["1"])
        self.assertEqual(self.record()["next"], "test-writer")
        self.assertTrue([l for l in self.record_text().splitlines() if " watch: " in l and ten in l])

    def test_an_amendments_outcome_named_by_number_in_not_covered_still_stops_for_the_person(self):
        self.in_the_scenario(f"{self.P1}\n{self.P2}")
        self.amend(self.P3)
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        p = self.writer_covering(covered=["1", "2"], not_covered=["3"])
        self.assert_stopped_before_the_maker(p, "no seam to start the app")

    def test_an_amendments_outcome_the_report_leaves_out_still_goes_back(self):
        self.in_the_scenario(f"{self.P1}\n{self.P2}")
        self.amend(self.P3)
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        self.writer_covering(covered=["1", "2"])
        self.assertEqual(self.record()["next"], "test-writer")
        self.assertTrue([l for l in self.record_text().splitlines() if " watch: " in l and self.P3 in l])

    def test_the_number_one_does_not_cover_an_amendments_outcome_ten(self):
        ten = "10. A household sees the pantry list in order."
        self.in_the_scenario(self.P1)
        self.amend(ten)
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        self.writer_covering(covered=["1"])
        self.assertEqual(self.record()["next"], "test-writer")

    def test_a_number_item_in_not_covered_still_stops_for_the_person(self):
        self.in_the_scenario(f"{self.P1}\n{self.P2}")
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        p = self.writer_covering(covered=["1"], not_covered=["2"])
        self.assert_stopped_before_the_maker(p, "no seam to start the app")

    def test_the_same_missed_point_on_the_next_pass_goes_back_again(self):
        self.amend(f"{self.P1}\n{self.P2}")
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        self.writer_covering(covered=[self.P1])
        p = self.writer_covering(covered=[self.P1])
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(self.open_stops(), [])
        self.assertEqual(self.record()["next"], "test-writer")

    def test_the_third_miss_in_a_row_of_the_same_point_stops_for_the_person(self):
        self.amend(f"{self.P1}\n{self.P2}")
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        for _ in range(2):
            self.writer_covering(covered=[self.P1])
        p = self.writer_covering(covered=[self.P1])
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        stop = json.loads(p.stdout)["stop"]
        self.assertEqual((stop["order"], stop["seat"]), ("report_misses_outcome", "originator"))
        self.assertEqual(len(self.open_stops()), 1)

    def test_a_point_sent_back_twice_then_covered_then_missed_again_goes_back(self):
        self.amend(f"{self.P1}\n{self.P2}")
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        for _ in range(2):
            self.writer_covering(covered=[self.P1])
        self.writer_covering(covered=[self.P1, self.P2])
        p = self.writer_covering(covered=[self.P1])
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(self.open_stops(), [])
        self.assertEqual(self.record()["next"], "test-writer")

    def test_send_backs_from_before_an_amendment_do_not_count_toward_the_stop(self):
        self.amend(f"{self.P1}\n{self.P2}")
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        for _ in range(2):
            self.writer_covering(covered=[self.P1])
        self.amend("3. A household sees the pantry list in order.")
        p = self.writer_covering(covered=[self.P1])
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(self.open_stops(), [])
        self.assertEqual(self.record()["next"], "test-writer")

    def test_send_backs_from_before_a_persons_answer_do_not_count_toward_the_stop(self):
        self.amend(f"{self.P1}\n{self.P2}")
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        for _ in range(3):
            self.writer_covering(covered=[self.P1])
        self.xv("record", "answer", "s1", "--by", "pat", "--answer", "again", "--next", "test-writer",
                "--settled", "Pat wants every point covered.", cwd=self.wt)
        p = self.writer_covering(covered=[self.P1])
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(self.open_stops(), [])
        self.assertEqual(self.record()["next"], "test-writer")

    PM = "1. The `doc` kind refuses a file under `.xv/` and any file named `SKILL.md`."

    def test_an_item_without_the_backticks_covers_the_point_that_has_them(self):
        self.amend(self.PM)
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        p = self.writer_covering(covered=["1. The doc kind refuses a file under .xv/ and any file named SKILL.md."])
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(self.record()["next"], "maker")

    def test_an_item_without_stars_and_underscores_covers_the_point_that_has_them(self):
        self.amend("1. A **household** sees milk in the _restock_ list.")
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        p = self.writer_covering(covered=["1. A household sees milk in the restock list."])
        self.assertEqual(self.record()["next"], "maker", p.stdout + p.stderr)

    def test_the_marks_come_off_the_item_too(self):
        self.amend("1. A household sees milk in the restock list.")
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        p = self.writer_covering(covered=["1. A `household` sees **milk** in the _restock_ list."])
        self.assertEqual(self.record()["next"], "maker", p.stdout + p.stderr)

    def test_an_item_that_starts_with_the_amendments_number_covers_it_whatever_words_follow(self):
        self.amend(self.PM)
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        self.writer_covering(covered=["1. The doc kind accepts a file under .xv/ and any file named SKILL.md."])
        self.assertEqual(self.record()["next"], "maker")

    def test_the_send_back_hands_over_the_point_as_an_item_the_check_accepts(self):
        self.amend(f"{self.PM}\n{self.P2}")
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        self.writer_covering(covered=[self.P2])
        prompt = self.xv("prompt", "test-writer", "s1", cwd=self.wt).stdout
        self.assertIn(self.PM, prompt)

    def test_the_send_back_says_every_point_goes_in_covers_or_not_covered_each_pass(self):
        self.amend(f"{self.P1}\n{self.P2}")
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        self.writer_covering(covered=[self.P1])
        said = " ".join(self.xv("prompt", "test-writer", "s1", cwd=self.wt).stdout.lower().split())
        self.assertIn("every outcome", said)
        self.assertIn("each pass", said)
        self.assertIn("amendments", said)
        self.assertIn("not_covered", said)

    def inspector_with_miss(self, miss="Point 1 is not met: the list still leaves out milk that runs out today.",
                           **env):
        from unittest import mock
        with mock.patch.dict(os.environ, dict(env, FAKE_SCENARIO_MISS=miss)):
            return self.xv("step", "inspector", "s1", cwd=self.wt, check=False)

    def to_the_inspector(self):
        for agent in ("forecaster", "test-writer", "maker", "cleaner"):
            self.xv("step", agent, "s1", cwd=self.wt)

    def test_a_change_misses_scenario_in_the_packet_sends_the_slice_to_the_maker_without_a_stop(self):
        self.to_the_inspector()
        p = self.inspector_with_miss()
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)
        data = self.record()
        self.assertEqual(data["change_misses_scenario"], "yes")
        self.assertEqual(self.open_stops(), [])
        self.assertEqual(data["next"], "maker")
        self.assertIn("milk that runs out today",
                      "\n".join(ln for ln in self.record_text().splitlines() if " watch: " in ln))

    def test_the_maker_gets_the_miss_through_xv_prompt(self):
        self.to_the_inspector()
        self.inspector_with_miss()
        self.assertIn("milk that runs out today", self.xv("prompt", "maker", "s1", cwd=self.wt).stdout)

    def test_a_change_misses_scenario_beside_a_shape_change_still_stops_for_two_people(self):
        self.to_the_inspector()
        p = self.inspector_with_miss(FAKE_SHAPE_CHANGE="yes")
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(json.loads(p.stdout)["stop"]["order"], "shape_or_pitch")

    def test_the_same_change_misses_scenario_on_the_next_inspector_pass_stops_for_the_person(self):
        self.to_the_inspector()
        self.inspector_with_miss()
        for agent in ("maker", "cleaner"):
            self.xv("step", agent, "s1", cwd=self.wt)
        p = self.inspector_with_miss()
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(json.loads(p.stdout)["stop"]["seat"], "originator")
        self.assertNotEqual(json.loads(p.stdout)["stop"]["order"], "ready_to_merge")

    def test_a_miss_marked_amend_yes_is_not_sent_back_and_stops_for_the_person(self):
        self.to_the_inspector()
        p = self.inspector_with_miss("2: the scenario itself is wrong here, to: maker, amend: yes")
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        stop = json.loads(p.stdout)["stop"]
        self.assertEqual(stop["seat"], "originator")
        self.assertNotEqual(stop["order"], "ready_to_merge")
        self.assertEqual(len(self.open_stops()), 1)

    def test_xv_decisions_counts_a_inspector_send_back_as_a_change_misses_scenario_row(self):
        self.to_the_inspector()
        self.inspector_with_miss("2: milk that runs out today is left out, to: maker")
        out = self.xv("decisions", cwd=self.wt).stdout
        self.assertTrue([ln for ln in out.splitlines() if "change_misses_scenario" in ln], out)

    def test_xv_decisions_counts_a_test_writer_send_back_as_a_report_misses_outcome_row(self):
        self.amend(f"{self.P1}\n{self.P2}")
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        self.writer_covering(covered=[self.P1])
        out = self.xv("decisions", cwd=self.wt).stdout
        self.assertTrue([ln for ln in out.splitlines() if "report_misses_outcome" in ln], out)

    def test_a_packet_with_no_miss_still_ends_in_the_merge_stop(self):
        self.to_the_inspector()
        p = self.xv("step", "inspector", "s1", cwd=self.wt, check=False)
        self.assertEqual(json.loads(p.stdout)["stop"]["order"], "ready_to_merge")
        self.assertEqual(self.record()["change_misses_scenario"], "no")

    def test_a_stop_waits_for_an_answer_and_close_needs_the_merge_answered(self):
        self.xv("run", "s1", cwd=self.wt, check=False)
        p = self.xv("close", "s1", cwd=self.wt, check=False)
        self.assertIn("the merge is the person's", p.stderr)
        self.xv("record", "answer", "s1", "--by", "pat", "--answer", "merge", cwd=self.wt)
        self.xv("close", "s1", cwd=self.wt)
        data = self.record()
        self.assertEqual(data["status"], "closed")
        guide = open(os.path.join(self.wt, ".xv", "estimation.md")).read()
        self.assertIn("| s1 |", guide)

    def maker_with(self, env):
        os.environ[env] = "1"
        try:
            for agent in ("forecaster", "test-writer"):
                self.xv("step", agent, "s1", cwd=self.wt)
            return self.xv("step", "maker", "s1", cwd=self.wt, check=False)
        finally:
            del os.environ[env]

    def test_a_move_in_the_makers_report_passes_the_wall(self):
        p = self.maker_with("FAKE_MAKER_MOVES")
        self.assertEqual(p.returncode, 0, p.stdout)
        self.assertEqual(self.record()["moved_tests"][0]["file"], "tests/test_store.py")

    def test_a_maker_that_edits_the_config_stops_the_slice(self):
        p = self.maker_with("FAKE_MAKER_EDITS_CONFIG")
        self.assertEqual(json.loads(p.stdout)["stop"]["order"], "protected_changed")

    def test_an_unrecorded_move_by_the_maker_stops_the_slice(self):
        os.environ["FAKE_MAKER_CHEATS"] = "1"
        try:
            for agent in ("forecaster", "test-writer"):
                self.xv("step", agent, "s1", cwd=self.wt)
            p = self.xv("step", "maker", "s1", cwd=self.wt, check=False)
        finally:
            del os.environ["FAKE_MAKER_CHEATS"]
        self.assertEqual(p.returncode, 10)
        self.assertEqual(json.loads(p.stdout)["stop"]["order"], "unrecorded_move")
        p = self.xv("step", "cleaner", "s1", cwd=self.wt, check=False)
        self.assertIn("an earlier stop is unanswered", p.stdout)

    def test_a_step_that_stops_keeps_next_on_that_step(self):
        os.environ["FAKE_MAKER_CHEATS"] = "1"
        try:
            for agent in ("forecaster", "test-writer"):
                self.xv("step", agent, "s1", cwd=self.wt)
            p = self.xv("step", "maker", "s1", cwd=self.wt, check=False)
        finally:
            del os.environ["FAKE_MAKER_CHEATS"]
        self.assertEqual(json.loads(p.stdout)["stop"]["order"], "unrecorded_move")
        self.assertEqual(self.record()["next"], "maker")

    def test_a_step_with_no_report_keeps_next_on_that_step(self):
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        os.environ["FAKE_NO_REPORT"] = "1"
        try:
            p = self.xv("step", "test-writer", "s1", cwd=self.wt, check=False)
        finally:
            del os.environ["FAKE_NO_REPORT"]
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(json.loads(p.stdout)["stop"]["order"], "no_report")
        self.assertEqual(self.record()["next"], "test-writer")

    def test_a_stop_raised_by_a_step_keeps_the_budget_it_was_raised_under(self):
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        os.environ["FAKE_NO_REPORT"] = "1"
        try:
            self.xv("step", "test-writer", "s1", cwd=self.wt, check=False)
        finally:
            del os.environ["FAKE_NO_REPORT"]
        self.xv("record", "set", "s1", "budget", '{"usd": 777}', "--by", "pat", cwd=self.wt)
        self.xv("record", "answer", "s1", "--by", "pat", "--answer", "go on", cwd=self.wt)
        self.assertEqual(self.record()["stops"][-1]["budget_change"]["to"], {"usd": 777})


class RedFailsAfterTheMakerTest(RepoCase):
    """After the maker, the red must fail on the code from before the maker, not at HEAD."""

    def setUp(self):
        super().setUp()
        self.wt = self.new_slice("s1")
        self.baseline = sh(["git", "rev-parse", "HEAD"], self.wt).stdout.strip()
        with open(os.path.join(self.wt, "fix.txt"), "w") as f:
            f.write("the maker's fix\n")
        sh(["git", "add", "fix.txt"], self.wt)
        sh(["git", "commit", "-qm", "the maker's fix"], self.wt)
        self.head = sh(["git", "rev-parse", "HEAD"], self.wt).stdout.strip()

    def red_fails(self, command, through_maker=True):
        from run import post_step
        data = {"id": "s1", "base": self.baseline, "wall_baseline": {"commit": self.baseline},
                "red": {"files": ["tests/test_new.py"], "command": command, "failure": "f"},
                "spend": [{"step": "maker"}] if through_maker else [],
                "checks": {"reports": [{"agent": "maker", "status": "done"}] if through_maker else []}}
        config = {"tests": {"paths": ["tests/**"]}}
        return post_step("test-writer", self.wt, data, config, self.head, {}, {})["red_fails"]

    def test_a_red_that_fails_before_the_fix_and_passes_at_head_is_red(self):
        self.assertIs(self.red_fails("test -f fix.txt"), True)

    def test_a_red_that_passes_before_the_fix_is_not_red(self):
        self.assertIs(self.red_fails("true"), False)

    def test_before_the_maker_the_red_is_still_run_at_head(self):
        self.assertIs(self.red_fails("test -f fix.txt", through_maker=False), False)

    def rerun(self, data, config, head):
        from run import post_step
        return post_step("test-writer", self.wt, data, config, head, {}, {})

    def commit_file(self, name):
        with open(os.path.join(self.wt, name), "w") as f:
            f.write("x\n")
        sh(["git", "add", name], self.wt)
        sh(["git", "commit", "-qm", name], self.wt)
        return sh(["git", "rev-parse", "HEAD"], self.wt).stdout.strip()

    def test_a_second_rerun_still_checks_the_code_from_before_the_maker(self):
        from run import pre_step
        # the real order: the maker's pre-step runs before its fix; the fix is already committed in setUp,
        # so rewind the record's view: the pre-maker commit is self.baseline
        config = {"tests": {"paths": ["tests/**"]}}
        data = {"id": "s1", "base": self.baseline, "wall_baseline": {"commit": self.baseline},
                "red": {"files": ["tests/test_new.py"], "command": "test -f fix.txt", "failure": "f"},
                "spend": [], "checks": {"reports": []}}
        sh(["git", "checkout", "-q", self.baseline], self.wt)
        pre_step("maker", self.wt, data, config)
        sh(["git", "checkout", "-q", "-"], self.wt)
        data["spend"].append({"step": "maker"})
        self.assertIs(self.rerun(data, config, self.head)["red_fails"], True)
        later = self.commit_file("more.txt")
        self.assertIs(self.rerun(data, config, later)["red_fails"], True)
        later = self.commit_file("more2.txt")
        self.assertIs(self.rerun(data, config, later)["red_fails"], True)

    def after_maker(self, command, setup):
        config = {"tests": {"paths": ["tests/**"]}, "worktrees": {"setup": setup}}
        data = {"id": "s1", "base": self.baseline, "wall_baseline": {"commit": self.baseline},
                "red": {"files": ["tests/test_new.py"], "command": command, "failure": "f"},
                "spend": [{"step": "maker"}], "checks": {"reports": [{"agent": "maker", "status": "done"}]}}
        return self.rerun(data, config, self.head)

    def test_the_check_worktree_runs_setup_first(self):
        # fails only if setup ran there and left its mark
        self.assertIs(self.after_maker("test ! -f SETUP-MARK", "touch SETUP-MARK")["red_fails"], True)

    def test_a_failing_setup_is_not_a_red_that_counts_as_failing(self):
        try:
            checks = self.after_maker("false", "exit 3")
        except Exception:
            return  # the setup_failed stop may surface as an error to the caller
        self.assertIsNot(checks["red_fails"], True)

    def test_a_failing_setup_in_the_check_worktree_is_the_setup_failed_stop(self):
        import orders
        checks = self.after_maker("false", "echo SETUP-BOOM; exit 3")
        data = {"id": "s1", "originator": "pat", "budget": {"usd": 2}, "spend": [{"step": "maker"}], "stops": [],
                "checks": {"reports": [{"agent": "test-writer", "status": "red"}], "test-writer": checks}}
        verdict = orders.verdict(data, "test-writer", {"tests": {"paths": ["tests/**"]}})
        fired = {f["order"]: f for f in verdict["fired"]}
        self.assertIn("setup_failed", fired)
        self.assertEqual(fired["setup_failed"]["seat"], "originator")
        self.assertIn("SETUP-BOOM", fired["setup_failed"]["question"])


class AcceptedShapeChangeTest(WatchLoopSetup):
    """shape_change: accepted counts only when the packet's accepted_by names a decision record
    on this slice that answered a shape_or_pitch stop; otherwise it is read as yes."""

    def decide(self, order="shape_or_pitch", listed=True):
        import record
        path, data, body = record.load(self.wt, "s1")
        rel = record.write_decision(self.wt, "s1", ["pat"], {"order": order, "question": "Shape?"}, "Accepted.")
        if listed:
            data["decisions"].append({"date": "2026-10-30", "who": ["pat"], "decision": "Accepted.", "record": rel})
            record.save(path, data, body)
        sh(["git", "add", "-A"], self.wt)
        sh(["git", "commit", "-qm", "a decision"], self.wt)
        return rel

    def run_with_packet(self, shape, accepted_by=None):
        os.environ["FAKE_SHAPE_CHANGE"] = shape
        if accepted_by:
            os.environ["FAKE_PACKET_EXTRA"] = f"accepted_by: {accepted_by}\n"
        try:
            p = self.xv("run", "s1", cwd=self.wt, check=False)
        finally:
            os.environ.pop("FAKE_SHAPE_CHANGE", None)
            os.environ.pop("FAKE_PACKET_EXTRA", None)
        return self.record(), json.loads(p.stdout)["stop"]["order"]

    def test_accepted_with_a_listed_shape_or_pitch_decision_is_kept_and_does_not_stop(self):
        rel = self.decide()
        data, order = self.run_with_packet("accepted", rel)
        self.assertEqual(data["shape_change"], "accepted")
        self.assertEqual(order, "ready_to_merge")

    def test_accepted_without_accepted_by_is_read_as_yes(self):
        self.decide()
        data, order = self.run_with_packet("accepted")
        self.assertEqual(data["shape_change"], "yes")
        self.assertEqual(order, "shape_or_pitch")

    def test_accepted_by_a_file_not_in_the_slice_decisions_is_read_as_yes(self):
        rel = self.decide(listed=False)
        data, order = self.run_with_packet("accepted", rel)
        self.assertEqual(data["shape_change"], "yes")
        self.assertEqual(order, "shape_or_pitch")

    def test_accepted_by_a_missing_file_is_read_as_yes(self):
        self.decide()
        data, order = self.run_with_packet("accepted", ".xv/decisions/no-such-record.md")
        self.assertEqual(data["shape_change"], "yes")
        self.assertEqual(order, "shape_or_pitch")

    def test_accepted_by_a_decision_of_another_order_is_read_as_yes(self):
        rel = self.decide(order="moves_to_accept")
        data, order = self.run_with_packet("accepted", rel)
        self.assertEqual(data["shape_change"], "yes")
        self.assertEqual(order, "shape_or_pitch")

    def test_xv_inspect_with_no_slice_record_reads_accepted_as_yes(self):
        rel = self.decide()
        sh(["git", "checkout", "-q", "-b", "pr"], self.repo)
        with open(os.path.join(self.repo, "change.txt"), "w") as f:
            f.write("a change\n")
        sh(["git", "add", "-A"], self.repo)
        sh(["git", "commit", "-qm", "a change"], self.repo)
        os.environ["FAKE_SHAPE_CHANGE"] = "accepted"
        os.environ["FAKE_PACKET_EXTRA"] = f"accepted_by: {rel}\n"
        try:
            p = self.xv("inspect", "--base", "main", cwd=self.repo, check=False)
        finally:
            del os.environ["FAKE_SHAPE_CHANGE"], os.environ["FAKE_PACKET_EXTRA"]
        self.assertEqual(json.loads(p.stdout)["stop"]["order"], "shape_or_pitch", p.stdout + p.stderr)

    def record_packet(self, shape, accepted_by=None):
        extra = f"accepted_by: {accepted_by}\n" if accepted_by else ""
        packet = os.path.join(self.wt, "hand-packet.md")
        with open(packet, "w") as f:
            f.write(f"---\nshape_change: {shape}\npitch_contradiction: no\n{extra}---\nA packet.\n")
        self.xv("record", "packet", "s1", packet, cwd=self.wt)
        return self.record()["shape_change"]

    def test_record_packet_keeps_accepted_with_a_listed_shape_or_pitch_decision(self):
        rel = self.decide()
        self.assertEqual(self.record_packet("accepted", rel), "accepted")

    def test_record_packet_reads_accepted_without_accepted_by_as_yes(self):
        self.decide()
        self.assertEqual(self.record_packet("accepted"), "yes")

    def test_record_packet_reads_accepted_by_an_unlisted_file_as_yes(self):
        rel = self.decide(listed=False)
        self.assertEqual(self.record_packet("accepted", rel), "yes")

    def test_record_packet_reads_accepted_by_a_missing_file_as_yes(self):
        self.decide()
        self.assertEqual(self.record_packet("accepted", ".xv/decisions/no-such-record.md"), "yes")

    def test_record_packet_reads_accepted_by_a_decision_of_another_order_as_yes(self):
        rel = self.decide(order="moves_to_accept")
        self.assertEqual(self.record_packet("accepted", rel), "yes")

    def test_the_inspector_brief_allows_accepted_and_names_accepted_by(self):
        text = open(os.path.join(HOME, "skills", "inspector", "SKILL.md")).read()
        may_not = text[text.index("## May not"):text.index("## Writes to the slice record")]
        self.assertNotIn("anything but `yes` or `no`", may_not)
        self.assertIn("accepted", may_not)
        self.assertIn("accepted_by", text)
        fields = [l for l in text.splitlines() if "pitch_contradiction" in l and "fixed fields" in l][0]
        self.assertNotIn("each `yes` or `no`, nothing else", fields)


class EveryPathOneVerdictTest(WatchLoopSetup):
    """`xv step`, `xv run` and the session path (`xv record report`, then `xv record packet`) are
    given the same record and the same packet, and leave the same verdict."""

    MISS = "Point 1 is not met: the list still leaves out milk that runs out today."

    def view(self):
        data = self.record()
        open_stops = [s for s in data["stops"] if s.get("answer") is None]
        return {"open": [(s["order"], s["seat"]) for s in open_stops], "status": data["status"],
                "next": data["next"]}

    def record_file(self):
        return os.path.join(self.wt, ".xv", "slices", "s1.md")

    def test_a_repeated_change_misses_scenario_gets_the_same_verdict_on_every_path(self):
        from unittest import mock
        for agent in ("forecaster", "test-writer", "maker", "cleaner"):
            self.xv("step", agent, "s1", cwd=self.wt)
        with mock.patch.dict(os.environ, {"FAKE_SCENARIO_MISS": self.MISS}):
            self.xv("step", "inspector", "s1", cwd=self.wt, check=False)  # the first miss: sent back
        for agent in ("maker", "cleaner"):
            self.xv("step", agent, "s1", cwd=self.wt)
        before = open(self.record_file()).read()

        with mock.patch.dict(os.environ, {"FAKE_SCENARIO_MISS": self.MISS}):
            self.xv("step", "inspector", "s1", cwd=self.wt, check=False)
        by_step = self.view()
        self.assertEqual(by_step["open"], [("change_misses_scenario", "originator")], by_step)

        with open(self.record_file(), "w") as f:
            f.write(before)
        with mock.patch.dict(os.environ, {"FAKE_SCENARIO_MISS": self.MISS}):
            ran = self.xv("run", "s1", cwd=self.wt, check=False)
        self.assertEqual(self.view(), by_step, ran.stdout + ran.stderr)

        with open(self.record_file(), "w") as f:
            f.write(before)
        report = os.path.join(self.wt, "g.json")
        with open(report, "w") as f:
            f.write("```xv-report\n" + json.dumps({"agent": "inspector", "status": "done", "summary": "done"})
                    + "\n```\n")
        packet = os.path.join(self.wt, "hand-packet.md")
        with open(packet, "w") as f:
            f.write("---\nslice: s1\nshape_change: no\npitch_contradiction: no\nchange_misses_scenario: yes\nexpected_moves: 0\n---\n\n# Packet\n\n"
                    "## Scenario misses\n\n- %s (evidence: tests/test_red.py:7)\n" % self.MISS)
        self.xv("record", "report", "s1", "inspector", report, cwd=self.wt)
        self.xv("record", "packet", "s1", packet, cwd=self.wt)
        self.assertEqual(self.view(), by_step)


class PreStepBudgetStopTest(WatchLoopSetup):
    def test_the_stop_xv_step_raises_before_a_step_is_answered_without_settled_once_the_budget_is_raised(self):
        self.xv("record", "add", "s1", "spend", json.dumps({"step": "forecaster", "usd": 5, "tokens": 1}),
                cwd=self.wt)
        p = self.xv("step", "test-writer", "s1", cwd=self.wt, check=False)
        self.assertEqual(json.loads(p.stdout)["stop"]["order"], "budget_spent", p.stdout + p.stderr)
        self.xv("record", "set", "s1", "budget", '{"usd": 20}', "--by", "pat", cwd=self.wt)
        a = self.xv("record", "answer", "s1", "--by", "pat", "--answer", "more", "--next", "test-writer",
                    cwd=self.wt, check=False)
        self.assertEqual(a.returncode, 0, a.stderr)


class NamedByTheTestWriterReachTheMakerTest(RepoCase):
    """The test-writer report's `old_tests_to_move` and `may_not_files_needed` are kept, shown to the maker, and honoured."""

    OLD = {"file": "tests/test_api.py", "test": "test_message", "why": "the reply text changes"}
    FILE = {"file": ".xv/picture.md", "why": "the red needs a new binding decision"}

    def setUp(self):
        super().setUp()
        self.wt = self.new_slice("s1")
        self.baseline = sh(["git", "rev-parse", "HEAD"], self.wt).stdout.strip()

    def report(self, agent, **keys):
        import record
        text = "```xv-report\n" + json.dumps({"agent": agent, "status": "red", "summary": "s", **keys}) + "\n```\n"
        data = {"moved_tests": [], "checks": {}}
        record.apply_report(data, "", agent, text)
        return data

    def test_the_record_keeps_the_old_tests_the_test_writer_report_names(self):
        data = self.report("test-writer", old_tests_to_move=[self.OLD], may_not_files_needed=[self.FILE])
        self.assertEqual(data.get("old_tests_to_move"), [self.OLD])

    def test_the_record_keeps_the_may_not_files_needed_the_test_writer_report_names(self):
        data = self.report("test-writer", old_tests_to_move=[self.OLD], may_not_files_needed=[self.FILE])
        self.assertEqual(data.get("may_not_files_needed"), [self.FILE])

    def test_an_entry_missing_its_file_or_why_is_not_kept(self):
        bad = [{"why": "no file"}, {"file": ".xv/picture.md"}, {"file": "", "why": "empty"},
               {"file": 7, "why": "wrong type"}, "just a string", None]
        data = self.report("test-writer", old_tests_to_move=bad, may_not_files_needed=bad)
        self.assertEqual(data.get("may_not_files_needed") or [], [])
        self.assertEqual(data.get("old_tests_to_move") or [], [])

    def test_a_value_that_is_not_a_list_is_not_kept(self):
        data = self.report("test-writer", old_tests_to_move="tests/test_api.py", may_not_files_needed=dict(file=".xv/picture.md"))
        self.assertEqual(data.get("may_not_files_needed") or [], [])
        self.assertEqual(data.get("old_tests_to_move") or [], [])

    def test_a_maker_that_writes_the_lists_about_itself_does_not_get_them_kept(self):
        data = self.report("maker", old_tests_to_move=[self.OLD], may_not_files_needed=[self.FILE])
        self.assertEqual(data.get("may_not_files_needed") or [], [])
        self.assertEqual(data.get("old_tests_to_move") or [], [])

    def test_the_makers_prompt_lists_the_named_tests_and_files(self):
        from prompt import pointers
        data = {"id": "s1", "old_tests_to_move": [self.OLD], "may_not_files_needed": [self.FILE]}
        text = pointers("maker", self.wt, {}, data)
        for word in ("tests/test_api.py", "test_message", "the reply text changes",
                     ".xv/picture.md", "the red needs a new binding decision"):
            self.assertIn(word, text)

    def test_the_makers_prompt_does_not_license_a_named_file_other_than_the_picture(self):
        from prompt import pointers
        data = {"id": "s1", "may_not_files_needed": [{"file": ".xv/pitch.md", "why": "the pitch changes"},
                                              {"file": ".xv/config.yml", "why": "a setting"}, self.FILE]}
        text = pointers("maker", self.wt, {}, data)
        self.assertIn("Named file you may change: .xv/picture.md", text)
        self.assertNotIn("you may change: .xv/pitch.md", text)
        self.assertNotIn("you may change: .xv/config.yml", text)

    def test_another_agents_prompt_does_not_license_the_files(self):
        from prompt import pointers
        data = {"id": "s1", "may_not_files_needed": [self.FILE]}
        self.assertNotIn("the red needs a new binding decision", pointers("cleaner", self.wt, {}, data))

    def maker_check(self, *, named, changes, text="changed by the maker\n"):
        from run import post_step
        for name in changes:
            os.makedirs(os.path.dirname(os.path.join(self.wt, name)), exist_ok=True)
            with open(os.path.join(self.wt, name), "a") as f:
                f.write(text)
            sh(["git", "add", name], self.wt)
        sh(["git", "commit", "-qm", "maker"], self.wt)
        data = {"id": "s1", "base": self.baseline, "wall_baseline": {"commit": self.baseline},
                "may_not_files_needed": named, "red": {"files": [], "command": "true", "failure": "f"},
                "spend": [{"step": "maker"}], "checks": {"reports": []}}
        config = {"tests": {"paths": ["tests/**"]}}
        return post_step("maker", self.wt, data, config, self.baseline, {}, {})["protected_changed"]

    def test_a_named_may_not_file_changed_by_the_maker_is_not_protected_changed(self):
        self.assertEqual(self.maker_check(named=[self.FILE], changes=[".xv/picture.md"]), [])

    def test_a_named_file_does_not_license_another_protected_file(self):
        self.assertEqual(self.maker_check(named=[self.FILE], changes=[".xv/picture.md", ".xv/rules.md"]),
                         [".xv/rules.md"])

    def test_a_protected_file_nobody_named_is_still_protected_changed(self):
        self.assertEqual(self.maker_check(named=[], changes=[".xv/picture.md"]), [".xv/picture.md"])

    def named_but_protected(self, name, text="changed by the maker\n"):
        named = [{"file": name, "why": "the red wants it"}]
        self.assertEqual(self.maker_check(named=named, changes=[name], text=text), [name])

    def test_naming_the_pitch_does_not_let_the_maker_change_it(self):
        self.named_but_protected(".xv/pitch.md")

    def test_naming_the_config_does_not_let_the_maker_change_it(self):
        self.named_but_protected(".xv/config.yml")

    def test_naming_the_slices_wall_file_does_not_let_the_maker_change_it(self):
        self.named_but_protected(".xv/slices/s1.wall.json", text='{"commit": "x", "files": {}}\n')

    def test_naming_the_rules_does_not_let_the_maker_change_it(self):
        self.named_but_protected(".xv/rules.md")

    def test_naming_picture_and_pitch_licenses_only_the_picture(self):
        named = [self.FILE, {"file": ".xv/pitch.md", "why": "the red wants it"}]
        self.assertEqual(self.maker_check(named=named, changes=[".xv/picture.md", ".xv/pitch.md"]),
                         [".xv/pitch.md"])

    def second_report(self, data, **keys):
        import record
        text = "```xv-report\n" + json.dumps({"agent": "test-writer", "status": "red", "summary": "s", **keys}) + "\n```\n"
        record.apply_report(data, "", "test-writer", text)

    def test_a_test_writer_report_that_leaves_the_lists_out_clears_the_earlier_ones(self):
        data = self.report("test-writer", old_tests_to_move=[self.OLD], may_not_files_needed=[self.FILE])
        self.second_report(data)
        self.assertEqual(data.get("may_not_files_needed") or [], [])
        self.assertEqual(data.get("old_tests_to_move") or [], [])

    def test_a_report_that_leaves_out_only_one_list_clears_only_that_one(self):
        data = self.report("test-writer", old_tests_to_move=[self.OLD], may_not_files_needed=[self.FILE])
        self.second_report(data, may_not_files_needed=[self.FILE])
        self.assertEqual(data.get("old_tests_to_move") or [], [])
        self.assertEqual(data.get("may_not_files_needed"), [self.FILE])

    def test_a_report_with_a_value_that_is_not_a_list_clears_the_earlier_lists(self):
        data = self.report("test-writer", old_tests_to_move=[self.OLD], may_not_files_needed=[self.FILE])
        self.second_report(data, old_tests_to_move="none", may_not_files_needed=None)
        self.assertEqual(data.get("may_not_files_needed") or [], [])
        self.assertEqual(data.get("old_tests_to_move") or [], [])

    def test_a_malformed_name_licenses_nothing(self):
        self.assertEqual(self.maker_check(named=[dict(file=".xv/picture.md"), ".xv/picture.md"],
                                          changes=[".xv/picture.md"]), [".xv/picture.md"])


class TestWriterChecksTest(WatchLoopSetup):
    """The checks after the test-writer step: what they accept, and what they no longer raise for no reason."""

    first = {}

    def writer(self, **env):
        from unittest import mock
        with mock.patch.dict(os.environ, env):
            return self.xv("step", "test-writer", "s1", cwd=self.wt, check=False)

    def covers_with(self, test, **env):
        extra = json.dumps({"covered": [{"outcome":"milk today", "test": test}]})
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        return self.writer(FAKE_REPORT_EXTRA=extra, **env)

    def assert_goes_on(self, p):
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(self.record()["next"], "maker")

    def assert_stops(self, p, *named):
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        stop = json.loads(p.stdout)["stop"]
        self.assertEqual(stop["seat"], "originator")
        for n in named:
            self.assertIn(n, stop["question"])
        self.assertNotIn("maker", [s["step"] for s in self.record()["spend"]])

    def amend(self, text):
        path = os.path.join(self.tmp, "amendment.md")
        with open(path, "w") as f:
            f.write(text)
        self.xv("slice", "amend", "s1", "--scenario-file", path, "--by", "pat", cwd=self.wt)

    # 1. a covers name that starts with the red file's path, split by :: . # / or ' > '
    def test_a_covers_name_with_the_path_class_and_test_split_by_dots_goes_on(self):
        self.assert_goes_on(self.covers_with("tests/test_red.py::Red.test_milk_today"))

    def test_a_covers_name_split_by_double_colons_after_the_path_goes_on(self):
        self.assert_goes_on(self.covers_with("tests/test_red.py::Red::test_milk_today"))

    def test_a_covers_name_split_by_a_hash_goes_on(self):
        self.assert_goes_on(self.covers_with("Red#test_milk_today"))

    def test_a_covers_name_split_by_a_hash_after_the_path_goes_on(self):
        self.assert_goes_on(self.covers_with("tests/test_red.py#Red#test_milk_today"))

    def test_a_covers_name_split_by_slashes_goes_on_when_each_part_is_in_the_file(self):
        p = self.covers_with("TestPantry/expiring_soon",
                             FAKE_RED_TEXT='func TestPantry(t *testing.T) { t.Run("expiring_soon", nil) }')
        self.assert_goes_on(p)

    def test_a_covers_name_split_by_arrows_goes_on_when_each_part_is_in_the_file(self):
        self.assert_goes_on(self.covers_with("tests/test_red.py > Red > test_milk_today"))

    def test_a_jest_name_with_spaces_in_a_part_goes_on_when_each_part_is_in_the_file(self):
        p = self.covers_with("tests/test_red.py > Case > does the thing",
                             FAKE_RED_TEXT="describe('Case', () => { it('does the thing', f) })")
        self.assert_goes_on(p)

    def test_a_covers_name_whose_later_part_is_not_in_the_file_stops(self):
        self.assert_stops(self.covers_with("tests/test_red.py::Red::test_cheese_ghost"), "test_cheese_ghost")

    def test_a_covers_name_whose_middle_part_is_not_in_the_file_stops(self):
        self.assert_stops(self.covers_with("tests/test_red.py > Ghost > test_milk_today"), "Ghost")

    def test_a_covers_name_whose_parts_are_out_of_order_in_the_file_stops(self):
        self.assert_stops(self.covers_with("tests/test_red.py > test_milk_today > Red"), "test_milk_today > Red")

    def test_a_covers_name_with_a_path_that_is_not_a_red_file_stops(self):
        self.assert_stops(self.covers_with("tests/test_store.py::Red::test_milk_today"), "tests/test_store.py")

    def test_a_covers_name_with_an_empty_part_between_separators_stops(self):
        self.assert_stops(self.covers_with("tests/test_red.py::Red::"), "tests/test_red.py::Red::")

    def test_a_covers_part_that_is_only_the_front_of_a_longer_name_stops(self):
        self.assert_stops(self.covers_with("tests/test_red.py::Red::test_milk"), "test_milk")

    # 4. the coverage from earlier passes stays after a send-back
    def send_back_to_the_test_writer(self):
        """Pass one stops on a not_covered item; a person sends the slice back to the test writer."""
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        self.writer(FAKE_NOT_COVERED='[{"outcome":"the grocer share", "why": "no seam"}]', **self.first)
        self.xv("record", "answer", "s1", "--by", "pat", "--answer", "go again", "--next", "test-writer",
                "--settled", "Pat said to cover the grocer share.", cwd=self.wt)

    def test_an_empty_covers_on_a_pass_after_a_send_back_does_not_stop(self):
        self.send_back_to_the_test_writer()
        self.assert_goes_on(self.writer(FAKE_REPORT_EXTRA='{"covered": []}'))

    def test_a_point_covered_on_the_earlier_pass_stays_covered_after_a_send_back(self):
        point = "1. A household sees milk running out soon."
        self.amend(point)
        self.first = {"FAKE_REPORT_EXTRA": json.dumps({"covered": [{"outcome":point, "test": "test_milk_today"}]})}
        self.send_back_to_the_test_writer()
        self.assert_goes_on(self.writer(FAKE_REPORT_EXTRA='{"covered": []}'))

    def test_a_point_kept_under_covers_kept_in_a_record_from_before_the_rename_stays_covered(self):
        point = "1. A household sees milk running out soon."
        self.amend(point)
        self.first = {"FAKE_REPORT_EXTRA": json.dumps({"covered": [{"outcome":point, "test": "test_milk_today"}]})}
        self.send_back_to_the_test_writer()
        path = os.path.join(self.wt, ".xv", "slices", "s1.md")
        with open(path) as f:
            text = f.read()
        self.assertIn('"covered_kept"', text)
        with open(path, "w") as f:
            f.write(text.replace('"covered_kept"', '"covers_kept"'))
        self.assert_goes_on(self.writer(FAKE_REPORT_EXTRA='{"covered": []}'))

    def test_a_kept_name_whose_test_is_gone_stops_on_the_pass_after_a_send_back(self):
        self.first = {"FAKE_RED_TEXT": "def test_cheese(self): pass",
                      "FAKE_REPORT_EXTRA": json.dumps({"covered": [{"outcome":"cheese", "test": "test_cheese"}]})}
        self.send_back_to_the_test_writer()
        self.assert_stops(self.writer(FAKE_REPORT_EXTRA='{"covered": []}'), "test_cheese")

    # #174 point 4: a not_covered item a person answered is not asked again; a new item is
    # amendment 9: only an answer that did not send the slice back settles the item
    def answer_without_a_send_back(self):
        """Pass one stops on a not_covered item; a person accepts it and the slice goes on to the maker."""
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        self.writer(FAKE_NOT_COVERED='[{"outcome":"the grocer share", "why": "no seam"}]', **self.first)
        self.xv("record", "answer", "s1", "--by", "pat", "--answer", "fine without it", "--next", "maker",
                cwd=self.wt)
        self.assertFalse(self.record()["stops"][-1].get("sendback"))

    def test_a_not_covered_item_a_person_answered_does_not_stop_again_on_a_later_pass(self):
        self.answer_without_a_send_back()
        p = self.writer(FAKE_NOT_COVERED='[{"outcome":"the grocer share", "why": "no seam"}]')
        self.assert_goes_on(p)
        self.assertEqual([s["order"] for s in self.record()["stops"]].count("red_misses_scenario"), 1)

    def test_a_not_covered_item_the_person_sent_back_stops_again_when_reported_again(self):
        self.send_back_to_the_test_writer()
        self.assertTrue(self.record()["stops"][-1].get("sendback"))
        p = self.writer(FAKE_NOT_COVERED='[{"outcome":"the grocer share", "why": "no seam"}]')
        self.assert_stops(p, "the grocer share")
        self.assertEqual([s["order"] for s in self.record()["stops"]].count("red_misses_scenario"), 2)

    def test_a_new_not_covered_item_still_stops_on_a_later_pass(self):
        self.answer_without_a_send_back()
        p = self.writer(FAKE_NOT_COVERED='[{"outcome":"the grocer share", "why": "no seam"},'
                                           ' {"outcome":"the pantry export", "why": "no seam"}]')
        self.assert_stops(p, "the pantry export")
        self.assertNotIn("the grocer share", json.loads(p.stdout)["stop"]["question"])

    # #205: a not_covered outcome a person settled does not stop again, however a later pass words it
    def settle_without_a_send_back(self, outcome, why="no seam"):
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        self.writer(FAKE_NOT_COVERED=json.dumps([{"outcome": outcome, "why": why}]))
        self.xv("record", "answer", "s1", "--by", "pat", "--answer", "fine without it", "--next", "maker",
                cwd=self.wt)

    def count_red_misses(self):
        return [s["order"] for s in self.record()["stops"]].count("red_misses_scenario")

    def test_a_settled_outcome_reported_by_its_number_alone_does_not_stop_again(self):
        self.settle_without_a_send_back("7. A line in CHANGELOG.md")
        p = self.writer(FAKE_NOT_COVERED=json.dumps([{"outcome": "7", "why": "a one-time wording change"}]))
        self.assert_goes_on(p)
        self.assertEqual(self.count_red_misses(), 1)

    def test_a_settled_outcome_reported_with_a_closing_full_stop_does_not_stop_again(self):
        self.settle_without_a_send_back("7. A line in CHANGELOG.md")
        p = self.writer(FAKE_NOT_COVERED=json.dumps(
            [{"outcome": "7. A line in CHANGELOG.md.", "why": "no test pins a wording"}]))
        self.assert_goes_on(p)
        self.assertEqual(self.count_red_misses(), 1)

    def test_a_settled_outcome_first_reported_by_its_number_does_not_stop_on_the_full_wording(self):
        self.settle_without_a_send_back("7", why="wording")
        p = self.writer(FAKE_NOT_COVERED=json.dumps(
            [{"outcome": "7. A line in CHANGELOG.md", "why": "other reason"}]))
        self.assert_goes_on(p)
        self.assertEqual(self.count_red_misses(), 1)

    def test_a_different_number_is_not_the_settled_outcome(self):
        self.settle_without_a_send_back("7. A line in CHANGELOG.md")
        p = self.writer(FAKE_NOT_COVERED=json.dumps([{"outcome": "17. A line in README.md", "why": "no seam"}]))
        self.assert_stops(p, "17")

    README_MARK = {"file": "tests/test_red.py", "test": "test_milk_today", "why": "checks the README wording",
                   "checks": "README.md"}

    def bundled_send_back(self, *no_test):
        """Pass one fires red_misses_scenario with another stop; one answer bundles both and sends the slice back."""
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        p = self.writer(FAKE_NOT_COVERED=json.dumps([{"outcome": "7. A line in CHANGELOG.md", "why": "no seam"}]),
                        FAKE_REPORT_EXTRA=json.dumps({"slice_only": [self.README_MARK]}))
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        self.xv("record", "answer", "s1", "--by", "pat", "--answer", "1", "--bundle", "red_misses_scenario",
                "--next", "test-writer", "--settled", "Outcome 7 has no test; the rest goes back.",
                *[a for n in no_test for a in ("--no-test", n)], cwd=self.wt)
        self.assertTrue(self.record()["stops"][-1].get("sendback"))

    def test_an_outcome_settled_in_a_bundled_answer_that_sent_the_slice_back_does_not_stop_again(self):
        self.bundled_send_back("7")
        before = self.count_red_misses()
        p = self.writer(FAKE_NOT_COVERED=json.dumps([{"outcome": "7", "why": "a one-time wording change"}]))
        self.assertEqual(self.count_red_misses(), before, p.stdout)
        self.assertNotIn("did not cover 7", p.stdout)

    # amendment 5: a send-back settles N only when the answer names it with --no-test N
    def test_a_bundled_send_back_without_no_test_stops_again_when_the_outcome_comes_back(self):
        self.bundled_send_back()
        before = self.count_red_misses()
        p = self.writer(FAKE_NOT_COVERED=json.dumps([{"outcome": "7. A line in CHANGELOG.md", "why": "no seam"}]))
        self.assert_stops(p, "7. A line in CHANGELOG.md")
        self.assertEqual(self.count_red_misses(), before + 1)

    def test_a_direct_send_back_with_no_test_settles_the_outcome_however_it_is_worded(self):
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        self.writer(FAKE_NOT_COVERED=json.dumps([{"outcome": "7. A line in CHANGELOG.md", "why": "no seam"}]))
        self.xv("record", "answer", "s1", "--by", "pat", "--answer", "no test for 7", "--next", "test-writer",
                "--settled", "Outcome 7 has no test.", "--no-test", "7", cwd=self.wt)
        self.assertTrue(self.record()["stops"][-1].get("sendback"))
        for worded in ("7", "7. A line in CHANGELOG.md.", "7. A line in CHANGELOG.md"):
            p = self.writer(FAKE_NOT_COVERED=json.dumps([{"outcome": worded, "why": "other reason"}]))
            self.assertNotIn("did not cover", p.stdout, worded)
        self.assertEqual(self.count_red_misses(), 1)

    def test_a_send_back_with_no_test_for_one_outcome_leaves_another_stopping(self):
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        self.writer(FAKE_NOT_COVERED=json.dumps([{"outcome": "7. A line in CHANGELOG.md", "why": "no seam"},
                                                 {"outcome": "8. A line in README.md", "why": "no seam"}]))
        self.xv("record", "answer", "s1", "--by", "pat", "--answer", "7 needs none", "--next", "test-writer",
                "--settled", "Outcome 7 has no test.", "--no-test", "7", cwd=self.wt)
        p = self.writer(FAKE_NOT_COVERED=json.dumps([{"outcome": "7", "why": "x"},
                                                     {"outcome": "8. A line in README.md", "why": "no seam"}]))
        self.assert_stops(p, "8. A line in README.md")
        self.assertNotIn("did not cover 7", json.loads(p.stdout)["stop"]["question"])

    def test_no_test_can_repeat_to_settle_two_outcomes(self):
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        self.writer(FAKE_NOT_COVERED=json.dumps([{"outcome": "7. A line in CHANGELOG.md", "why": "no seam"},
                                                 {"outcome": "8. A line in README.md", "why": "no seam"}]))
        self.xv("record", "answer", "s1", "--by", "pat", "--answer", "none needed", "--next", "test-writer",
                "--settled", "Outcomes 7 and 8 have no test.", "--no-test", "7", "--no-test", "8", cwd=self.wt)
        p = self.writer(FAKE_NOT_COVERED=json.dumps([{"outcome": "7", "why": "x"}, {"outcome": "8", "why": "y"}]))
        self.assertNotIn("did not cover", p.stdout)
        self.assertEqual(self.count_red_misses(), 1)

    def test_no_test_with_no_outcome_number_is_refused_and_the_stop_stays_open(self):
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        self.writer(FAKE_NOT_COVERED=json.dumps([{"outcome": "7. A line in CHANGELOG.md", "why": "no seam"}]))
        p = self.xv("record", "answer", "s1", "--by", "pat", "--answer", "none needed", "--next", "test-writer",
                    "--settled", "Outcome 7 has no test.", "--no-test", "seven", cwd=self.wt, check=False)
        self.assertNotEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("--no-test 7", p.stderr)
        self.assertFalse(self.record()["stops"][-1].get("answer"))

    def test_the_watch_brief_names_no_test_for_an_outcome_the_person_settles_as_having_no_test(self):
        text = open(os.path.join(HOME, "skills", "watch", "SKILL.md")).read()
        self.assertIn("xv record answer", text)
        self.assertIn("--no-test", text)

    def test_an_unsettled_outcome_still_stops_on_the_same_pass_as_a_settled_one(self):
        self.settle_without_a_send_back("7. A line in CHANGELOG.md")
        p = self.writer(FAKE_NOT_COVERED=json.dumps([{"outcome": "7", "why": "wording"},
                                                     {"outcome": "8. A line in README.md", "why": "no seam"}]))
        self.assert_stops(p, "8. A line in README.md")
        self.assertNotIn("did not cover 7", json.loads(p.stdout)["stop"]["question"])

    # #205, second case: the stop's stored question names only the primary fire; the others must settle too
    def test_a_second_not_covered_outcome_in_one_stop_is_settled_by_an_answer_without_a_send_back(self):
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        p = self.writer(FAKE_NOT_COVERED=json.dumps([{"outcome": "7. A line in CHANGELOG.md", "why": "no seam"},
                                                     {"outcome": "8. A line in README.md", "why": "no seam"}]))
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        self.xv("record", "answer", "s1", "--by", "pat", "--answer", "fine without them", "--next", "maker",
                cwd=self.wt)
        self.assertFalse(self.record()["stops"][-1].get("sendback"))
        before = self.count_red_misses()
        p = self.writer(FAKE_NOT_COVERED=json.dumps([{"outcome": "7", "why": "x"}, {"outcome": "8", "why": "y"}]))
        self.assertNotIn("did not cover", p.stdout)
        self.assertEqual(self.count_red_misses(), before)

    def test_a_not_covered_outcome_bundled_under_another_stop_is_settled_by_an_answer_without_a_send_back(self):
        # unrecorded_move comes first in the stop order, so it is primary; red_misses_scenario is held as also
        old = {"FAKE_SCENARIO_EDITS_OLD": "1"}
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        p = self.writer(FAKE_NOT_COVERED=json.dumps([{"outcome": "7. A line in CHANGELOG.md", "why": "no seam"}]),
                        **old)
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(json.loads(p.stdout)["stop"]["order"], "unrecorded_move")
        self.assertIn("did not cover 7", p.stdout)  # held as also
        self.xv("record", "answer", "s1", "--by", "pat", "--answer", "1", "--bundle", "red_misses_scenario",
                "--next", "maker", cwd=self.wt)
        self.assertFalse(self.record()["stops"][-1].get("sendback"))
        p = self.writer(FAKE_NOT_COVERED=json.dumps([{"outcome": "7", "why": "x"}]), **old)
        self.assertNotIn("did not cover 7", p.stdout)

    def test_a_not_covered_outcome_under_another_stop_still_stops_when_the_answer_does_not_bundle_it(self):
        # unrecorded_move comes first in the stop order, so it is primary; red_misses_scenario is held as also
        old = {"FAKE_SCENARIO_EDITS_OLD": "1"}
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        p = self.writer(FAKE_NOT_COVERED=json.dumps([{"outcome": "7. A line in CHANGELOG.md", "why": "no seam"}]),
                        **old)
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(json.loads(p.stdout)["stop"]["order"], "unrecorded_move")
        self.assertIn("did not cover 7", p.stdout)  # held as also
        self.xv("record", "answer", "s1", "--by", "pat", "--answer", "1", "--next", "maker", cwd=self.wt)
        self.assertFalse(self.record()["stops"][-1].get("sendback"))
        p = self.writer(FAKE_NOT_COVERED=json.dumps([{"outcome": "7", "why": "x"}]), **old)
        # 7 still fires; unrecorded_move fires again and stays primary, so 7 is held as also
        fired = json.loads(p.stdout)["fired"]
        self.assertTrue(any(f["order"] == "red_misses_scenario" and "did not cover 7" in f["question"]
                            for f in fired), p.stdout)

    def test_an_empty_covers_after_a_send_back_still_stops_when_nothing_was_kept(self):
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        self.writer(FAKE_REPORT_EXTRA='{"covered": []}')
        self.xv("record", "answer", "s1", "--by", "pat", "--answer", "again", "--next", "test-writer",
                "--settled", "Pat wants a covers list.", cwd=self.wt)
        self.assert_stops(self.writer(FAKE_REPORT_EXTRA='{"covered": []}'), "`covered`")


class TestWriterChecksAtTheBaseTest(RepoCase):
    """The base holds the xv code, so the checks can tell an existing subcommand from a new one."""

    def setUp(self):
        super().setUp()
        for d in ("bin", "scripts"):
            shutil.copytree(os.path.join(HOME, d), os.path.join(self.repo, d),
                            ignore=shutil.ignore_patterns("__pycache__"))
        cfg = os.path.join(self.repo, ".xv", "config.yml")
        text = open(cfg).read()
        start, end = text.index("agents:"), text.index("seats:")
        text = text[:start] + f'agents:\n  default: ["{sys.executable}", "{FAKE}", "{{prompt}}"]\n' + text[end:]
        open(cfg, "w").write(text)
        sh(["git", "add", "-A"], self.repo)
        sh(["git", "commit", "-qm", "xv at the base"], self.repo)
        self.wt = self.new_slice("s1", "Milk that runs out today shows as running out soon.")
        self.xv("record", "set", "s1", "budget", '{"usd": 1}', "--by", "pat", cwd=self.wt)
        self.xv("step", "forecaster", "s1", cwd=self.wt)

    record = WatchLoopSetup.record
    amend = TestWriterChecksTest.amend
    writer = TestWriterChecksTest.writer
    assert_goes_on = TestWriterChecksTest.assert_goes_on
    assert_stops = TestWriterChecksTest.assert_stops

    # 3. an existing subcommand with no new flag is not raised
    def test_an_xv_subcommand_that_exists_at_the_base_is_not_raised_when_the_red_lacks_it(self):
        self.amend("A person runs `xv slice amend`.")
        self.assert_goes_on(self.writer())

    def test_a_top_level_xv_command_that_exists_at_the_base_is_not_raised(self):
        self.amend("A person runs `xv decisions`.")
        self.assert_goes_on(self.writer())

    def test_a_new_flag_on_an_existing_command_is_still_raised(self):
        self.amend("A person runs `xv slice new --priority high`.")
        self.assert_stops(self.writer(), "--priority")

    def test_an_existing_command_does_not_hide_a_flag_beside_it(self):
        self.amend("A person runs `xv slice amend --expect-moves imports`.")
        p = self.writer()
        self.assert_stops(p, "--expect-moves")
        self.assertNotIn("`xv slice amend`", json.loads(p.stdout)["stop"]["question"])

    def test_a_command_that_does_not_exist_at_the_base_is_still_raised(self):
        self.amend("A person runs `xv ghost <id>`.")
        self.assert_stops(self.writer(), "xv ghost")

    def test_a_subcommand_that_does_not_exist_under_a_real_command_is_still_raised(self):
        self.amend("A person runs `xv slice ghost`.")
        self.assert_stops(self.writer(), "xv slice ghost")

    # 2. a red_gaps name a person accepted is not raised again
    def accept_the_stop(self):
        self.xv("record", "answer", "s1", "--by", "pat", "--answer", "fine, no test for it", "--next", "maker",
                cwd=self.wt)

    def test_a_gap_a_person_accepted_is_not_raised_when_the_test_writer_step_runs_again(self):
        self.amend("A person runs `xv ghost <id>`.")
        self.assert_stops(self.writer(), "xv ghost")
        self.accept_the_stop()
        self.assert_goes_on(self.writer())

    def test_a_gap_that_is_a_flag_a_person_accepted_is_not_raised_again(self):
        self.amend("The list takes `--since <date>`.")
        self.assert_stops(self.writer(), "--since")
        self.accept_the_stop()
        self.assert_goes_on(self.writer())

    def test_a_gap_a_person_did_not_accept_is_still_raised_beside_an_accepted_one(self):
        self.amend("The list takes `--since <date>`.")
        self.assert_stops(self.writer(), "--since")
        self.accept_the_stop()
        self.amend("Also `--until <date>`.")
        p = self.writer()
        self.assert_stops(p, "--until")
        self.assertNotIn("--since", json.loads(p.stdout)["stop"]["question"])

    def test_a_gap_is_raised_again_when_no_person_accepted_it(self):
        self.amend("The list takes `--since <date>`.")
        self.assert_stops(self.writer(), "--since")
        self.assert_stops(self.writer(), "--since")

    # 8. a flag the xv command already has at the base is not raised
    def test_a_flag_the_command_has_at_the_base_is_not_raised(self):
        self.amend("A person runs `xv slice amend --scenario-file notes.md`.")
        self.assert_goes_on(self.writer())

    def test_two_flags_the_command_has_at_the_base_are_not_raised(self):
        self.amend("A person runs `xv slice amend --scenario-file notes.md --by pat`.")
        self.assert_goes_on(self.writer())

    def test_a_flag_the_base_command_lacks_is_raised_beside_one_it_has(self):
        self.amend("A person runs `xv slice amend --scenario-file notes.md --expect-moves imports`.")
        p = self.writer()
        self.assert_stops(p, "--expect-moves")
        self.assertNotIn("--scenario-file", json.loads(p.stdout)["stop"]["question"])

    def test_a_flag_that_only_another_command_has_is_raised(self):
        self.amend("A person runs `xv slice amend --kind refactor`.")
        self.assert_stops(self.writer(), "--kind")


class AdoptingReposShared(WatchLoopSetup):
    """The setup both adopting-repo classes share. It holds no tests, so neither inherits the other's."""

    amend = TestWriterChecksTest.amend
    writer = TestWriterChecksTest.writer
    assert_goes_on = TestWriterChecksTest.assert_goes_on
    assert_stops = TestWriterChecksTest.assert_stops

    def check_a_subcommand_the_installed_xv_has_is_not_raised(self):
        self.amend("A person runs `xv slice amend`.")
        self.assert_goes_on(self.writer())

    def check_a_flag_the_installed_command_has_is_not_raised(self):
        self.amend("A person runs `xv slice amend --scenario-file notes.md`.")
        self.assert_goes_on(self.writer())

    def check_a_command_the_installed_xv_lacks_is_raised(self):
        self.amend("A person runs `xv ghost <id>`.")
        self.assert_stops(self.writer(), "xv ghost")

    def check_a_flag_the_installed_command_lacks_is_raised(self):
        self.amend("A person runs `xv slice amend --expect-moves imports`.")
        self.assert_stops(self.writer(), "--expect-moves")


class AtAnAdoptingReposBaseTest(AdoptingReposShared):
    """9. A base without xv's source: points 3 and 8 check against the installed xv."""

    def setUp(self):
        super().setUp()
        self.xv("step", "forecaster", "s1", cwd=self.wt)

    def test_the_base_holds_no_xv_source(self):
        self.assertFalse(os.path.exists(os.path.join(self.wt, "scripts")))

    def test_a_subcommand_the_installed_xv_has_is_not_raised(self):
        self.check_a_subcommand_the_installed_xv_has_is_not_raised()

    def test_a_flag_the_installed_command_has_is_not_raised(self):
        self.check_a_flag_the_installed_command_has_is_not_raised()

    def test_a_command_the_installed_xv_lacks_is_raised(self):
        self.check_a_command_the_installed_xv_lacks_is_raised()

    def test_a_flag_the_installed_command_lacks_is_raised(self):
        self.check_a_flag_the_installed_command_lacks_is_raised()


class AtAnAdoptingReposBaseWithItsOwnBinAndScriptsTest(AdoptingReposShared):
    """9. The adopting repo has its own `bin/` and `scripts/`, but not xv's: the installed xv still answers."""

    def setUp(self):
        RepoCase.setUp(self)
        cfg = os.path.join(self.repo, ".xv", "config.yml")
        text = open(cfg).read()
        start, end = text.index("agents:"), text.index("seats:")
        text = text[:start] + f'agents:\n  default: ["{sys.executable}", "{FAKE}", "{{prompt}}"]\n' + text[end:]
        open(cfg, "w").write(text)
        os.makedirs(os.path.join(self.repo, "bin"), exist_ok=True)
        os.makedirs(os.path.join(self.repo, "scripts"), exist_ok=True)
        with open(os.path.join(self.repo, "bin", "deploy"), "w") as f:
            f.write("#!/bin/sh\necho deploy\n")
        with open(os.path.join(self.repo, "scripts", "build.py"), "w") as f:
            f.write("print('build')\n")
        sh(["git", "add", "-A"], self.repo)
        sh(["git", "commit", "-qam", "fake agents and the adopting repo's own bin and scripts"], self.repo)
        self.wt = self.new_slice("s1", "Milk that runs out today shows as running out soon.")
        self.xv("record", "set", "s1", "budget", '{"usd": 1}', "--by", "pat", cwd=self.wt)
        self.xv("step", "forecaster", "s1", cwd=self.wt)

    def test_the_base_holds_no_xv_source(self):
        self.assertTrue(os.path.isdir(os.path.join(self.wt, "scripts")))
        self.assertTrue(os.path.isdir(os.path.join(self.wt, "bin")))
        self.assertFalse(os.path.exists(os.path.join(self.wt, "bin", "xv")))

    def test_a_subcommand_the_installed_xv_has_is_not_raised(self):
        self.check_a_subcommand_the_installed_xv_has_is_not_raised()

    def test_a_flag_the_installed_command_has_is_not_raised(self):
        self.check_a_flag_the_installed_command_has_is_not_raised()

    def test_a_command_the_installed_xv_lacks_is_raised(self):
        self.check_a_command_the_installed_xv_lacks_is_raised()

    def test_a_flag_the_installed_command_lacks_is_raised(self):
        self.check_a_flag_the_installed_command_lacks_is_raised()


class SliceOnlyFilesTest(WatchLoopSetup):
    """10. Marks on a file the config lists as always slice-only are accepted with no stop."""

    writer = TestWriterChecksTest.writer
    assert_goes_on = TestWriterChecksTest.assert_goes_on
    assert_stops = TestWriterChecksTest.assert_stops

    def run_marks(self, *checks, **extra):
        """One slice-only mark per `checks` value, each naming the file its test checks (`checks`)."""
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        out = []
        for i, c in enumerate(checks):
            m = {"file": "tests/test_red.py", "test": f"Red.test_line_{i}", "why": "one wording line"}
            if c is not MISSING:
                m["checks"] = c
            m.update(extra)
            out.append(m)
        return self.writer(FAKE_REPORT_EXTRA=json.dumps({"slice_only": out}))

    def assert_marks_stop(self, p, *named):
        self.assert_stops(p, *named)
        self.assertEqual(json.loads(p.stdout)["stop"]["order"], "slice_only_marks")

    def test_the_default_config_lists_changelog_as_always_slice_only(self):
        text = open(os.path.join(HOME, "defaults", "config.yml")).read()
        self.assertTrue(re.search(r"(?m)^\s*slice_only_files:.*CHANGELOG\.md", text), text)

    def test_this_repos_config_lists_changelog_as_always_slice_only(self):
        text = open(os.path.join(HOME, ".xv", "config.yml")).read()
        self.assertTrue(re.search(r"(?m)^\s*slice_only_files:.*CHANGELOG\.md", text), text)

    def test_a_mark_on_a_listed_file_goes_on_with_no_stop(self):
        self.assert_goes_on(self.run_marks("CHANGELOG.md"))

    def test_a_mark_on_a_listed_file_is_accepted_and_the_log_says_so(self):
        self.run_marks("CHANGELOG.md")
        self.assertEqual([m.get("accepted") for m in self.record()["slice_only"]], [True])
        log = self.xv("record", "show", "s1", cwd=self.wt).stdout
        line = next((l for l in log.splitlines() if "slice-only" in l and "CHANGELOG.md" in l
                     and "accepted" in l), None)
        self.assertIsNotNone(line, log)

    def test_a_mark_on_a_file_that_is_not_listed_still_stops(self):
        self.assert_marks_stop(self.run_marks("README.md"), "Red.test_line_0")

    def test_a_path_that_only_ends_in_a_listed_name_still_stops(self):
        self.assert_marks_stop(self.run_marks("docs/CHANGELOG.md"), "Red.test_line_0")

    def test_one_mark_on_an_unlisted_file_stops_beside_one_on_a_listed_file(self):
        p = self.run_marks("CHANGELOG.md", "README.md")
        self.assert_marks_stop(p, "Red.test_line_1")
        self.assertNotIn("Red.test_line_0", json.loads(p.stdout)["stop"]["question"])

    def test_a_mark_that_names_no_file_stops(self):
        self.assert_marks_stop(self.run_marks(MISSING), "Red.test_line_0")

    def test_a_mark_with_an_empty_file_name_stops(self):
        self.assert_marks_stop(self.run_marks(""), "Red.test_line_0")

    def test_a_mark_whose_file_is_not_a_string_stops(self):
        self.assert_marks_stop(self.run_marks(5), "Red.test_line_0")

    def test_a_mark_whose_file_is_a_list_stops(self):
        self.assert_marks_stop(self.run_marks(["CHANGELOG.md"]), "Red.test_line_0")

    def test_an_agent_that_claims_its_own_mark_accepted_on_an_unlisted_file_still_stops(self):
        self.assert_marks_stop(self.run_marks("README.md", accepted=True), "Red.test_line_0")

    def test_a_file_the_config_lists_is_accepted(self):
        cfg = os.path.join(self.repo, ".xv", "config.yml")
        text = open(cfg).read()
        open(cfg, "w").write(text.replace("tests:\n", 'tests:\n  slice_only_files: ["docs/NOTES.md"]\n', 1))
        sh(["git", "commit", "-qam", "list a file"], self.repo)
        wt = self.new_slice("s2", "Milk that runs out today shows as running out soon.")
        self.xv("record", "set", "s2", "budget", '{"usd": 1}', "--by", "pat", cwd=wt)
        self.xv("step", "forecaster", "s2", cwd=wt)
        from unittest import mock
        extra = {"slice_only": [{"file": "tests/test_red.py", "test": "Red.test_note", "why": "a note",
                                 "checks": "docs/NOTES.md"}]}
        with mock.patch.dict(os.environ, {"FAKE_REPORT_EXTRA": json.dumps(extra)}):
            p = self.xv("step", "test-writer", "s2", cwd=wt, check=False)
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)


class WallFilesTest(WatchLoopSetup):
    """#246: a slice-only mark that checks a file on tests.wall_files goes back to the test writer with no stop;
    the same mark on the next pass stops. Every test sets both lists, so none leans on a default."""

    writer = TestWriterChecksTest.writer
    assert_goes_on = TestWriterChecksTest.assert_goes_on
    assert_stops = TestWriterChecksTest.assert_stops

    def configure(self, slice_only_files, wall_files):
        """Write both lists into the repo's config, commit, and open slice s2 on top."""
        cfg = os.path.join(self.repo, ".xv", "config.yml")
        text = open(cfg).read()
        text = re.sub(r"(?m)^\s*(slice_only_files|wall_files):.*\n", "", text)
        text = text.replace("tests:\n", "tests:\n  slice_only_files: %s\n  wall_files: %s\n"
                            % (json.dumps(slice_only_files), json.dumps(wall_files)), 1)
        open(cfg, "w").write(text)
        sh(["git", "commit", "-qam", "set the lists"], self.repo)
        wt = self.new_slice("s2", "Milk that runs out today shows as running out soon.")
        self.xv("record", "set", "s2", "budget", '{"usd": 1}', "--by", "pat", cwd=wt)
        self.xv("step", "forecaster", "s2", cwd=wt)
        self.wt2 = wt
        return wt

    def run_mark(self, wt, checks):
        from unittest import mock
        extra = {"slice_only": [{"file": "tests/test_red.py", "test": "Red.test_line", "why": "a line",
                                 "checks": checks}]}
        with mock.patch.dict(os.environ, {"FAKE_REPORT_EXTRA": json.dumps(extra)}):
            return self.xv("step", "test-writer", "s2", cwd=wt, check=False)

    def rec(self):
        return json.loads(self.xv("record", "show", "s2", "--json", cwd=self.wt2).stdout)

    def assert_sent_back(self, p):
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)
        data = self.rec()
        self.assertEqual(data["next"], "test-writer")
        self.assertEqual([s for s in data["stops"] if s.get("answer") is None], [])
        self.assertNotIn("maker", [s["step"] for s in data["spend"]])

    def assert_marks_stop(self, p):
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        stop = json.loads(p.stdout)["stop"]
        self.assertEqual(stop["order"], "slice_only_marks")
        self.assertEqual(stop["seat"], "originator")
        self.assertIn("Red.test_line", stop["question"])

    def test_the_default_config_lists_the_briefs_and_the_core_doc_as_wall_files(self):
        text = open(os.path.join(HOME, "defaults", "config.yml")).read()
        m = re.search(r"(?m)^\s*wall_files:(.*)$", text)
        self.assertTrue(m, "no tests.wall_files in the default config")
        self.assertIn("skills/*/SKILL.md", m.group(1))
        self.assertIn("docs/core.md", m.group(1))

    def test_a_mark_on_a_file_the_config_lists_as_a_wall_file_goes_back_with_no_stop(self):
        wt = self.configure(["CHANGELOG.md"], ["docs/rules-for-agents.md"])
        self.assert_sent_back(self.run_mark(wt, "docs/rules-for-agents.md"))

    def test_the_send_back_names_the_test_and_the_file(self):
        wt = self.configure(["CHANGELOG.md"], ["docs/rules-for-agents.md"])
        self.assert_sent_back(self.run_mark(wt, "docs/rules-for-agents.md"))
        log = self.xv("record", "show", "s2", cwd=wt).stdout
        self.assertTrue([l for l in log.splitlines() if "Red.test_line" in l and "docs/rules-for-agents.md" in l], log)
        prompt = self.xv("prompt", "test-writer", "s2", cwd=wt).stdout
        self.assertIn("Red.test_line", prompt)
        self.assertIn("docs/rules-for-agents.md", prompt)

    def test_a_default_wall_file_is_not_sent_back_when_the_config_lists_another_path(self):
        wt = self.configure(["CHANGELOG.md"], ["docs/rules-for-agents.md"])
        self.assert_marks_stop(self.run_mark(wt, "docs/core.md"))

    def test_the_same_mark_on_the_next_pass_stops_as_slice_only_marks(self):
        wt = self.configure(["CHANGELOG.md"], ["docs/rules-for-agents.md"])
        self.assert_sent_back(self.run_mark(wt, "docs/rules-for-agents.md"))
        self.assert_marks_stop(self.run_mark(wt, "docs/rules-for-agents.md"))

    def test_a_mark_on_a_file_the_config_lists_as_slice_only_goes_on_with_no_stop(self):
        wt = self.configure(["docs/release-notes.md"], ["docs/rules-for-agents.md"])
        p = self.run_mark(wt, "docs/release-notes.md")
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(self.rec()["next"], "maker")

    def test_a_mark_on_a_file_on_neither_list_stops_with_slice_only_marks(self):
        wt = self.configure(["CHANGELOG.md"], ["docs/rules-for-agents.md"])
        self.assert_marks_stop(self.run_mark(wt, "README.md"))

    def test_a_mark_on_changelog_stops_when_the_config_drops_it_from_slice_only_files(self):
        wt = self.configure(["docs/release-notes.md"], ["docs/rules-for-agents.md"])
        self.assert_marks_stop(self.run_mark(wt, "CHANGELOG.md"))


class NotCoveredCheckedAtTheMergeTest(WatchLoopSetup):
    """#214: a not_covered outcome whose `checks` files are all in tests.slice_only_files does not stop at the red."""

    writer = TestWriterChecksTest.writer
    assert_goes_on = TestWriterChecksTest.assert_goes_on
    assert_stops = TestWriterChecksTest.assert_stops

    def run_outcome(self, **item):
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        n = {"outcome": "a line in the changelog", "why": "a one-time wording line"}
        for k, v in item.items():
            if v is not MISSING:
                n[k] = v
        return self.writer(FAKE_REPORT_EXTRA=json.dumps({"not_covered": [n]}))

    def test_an_outcome_that_checks_a_listed_file_goes_on_with_no_stop(self):
        p = self.run_outcome(checks=["CHANGELOG.md"])
        self.assert_goes_on(p)
        self.assertEqual(self.record()["stops"], [])

    def test_an_outcome_that_checks_a_listed_file_given_as_a_string_goes_on(self):
        self.assert_goes_on(self.run_outcome(checks="CHANGELOG.md"))

    def test_an_outcome_whose_checks_are_all_listed_goes_on(self):
        self.assert_goes_on(self.run_outcome(checks=["CHANGELOG.md", "CHANGELOG.md"]))

    def log_lines(self):
        return [l for l in self.xv("record", "show", "s1", cwd=self.wt).stdout.splitlines() if l.startswith("- 20")]

    def test_an_outcome_that_went_through_leaves_a_watch_log_line_naming_it_and_its_file(self):
        self.assert_goes_on(self.run_outcome(checks=["CHANGELOG.md"]))
        lines = [l for l in self.log_lines() if "a line in the changelog" in l and " watch: " in l]
        self.assertEqual(len(lines), 1, self.log_lines())
        self.assertIn("CHANGELOG.md", lines[0])

    def test_an_outcome_that_checks_an_unlisted_file_still_stops(self):
        p = self.run_outcome(checks=["README.md"])
        self.assert_stops(p, "a line in the changelog")
        self.assertEqual(json.loads(p.stdout)["stop"]["order"], "red_misses_scenario")

    def test_an_outcome_that_checks_one_listed_and_one_unlisted_file_still_stops(self):
        p = self.run_outcome(checks=["CHANGELOG.md", "README.md"])
        self.assert_stops(p, "a line in the changelog")

    def test_an_outcome_whose_path_only_ends_in_a_listed_name_still_stops(self):
        self.assert_stops(self.run_outcome(checks=["docs/CHANGELOG.md"]), "a line in the changelog")

    def test_an_outcome_with_no_checks_still_stops(self):
        self.assert_stops(self.run_outcome(checks=MISSING), "a line in the changelog")

    def test_an_outcome_with_empty_checks_still_stops(self):
        self.assert_stops(self.run_outcome(checks=[]), "a line in the changelog")

    def test_an_outcome_with_an_empty_file_name_still_stops(self):
        self.assert_stops(self.run_outcome(checks=""), "a line in the changelog")

    def test_an_outcome_whose_checks_is_not_a_string_or_list_still_stops(self):
        self.assert_stops(self.run_outcome(checks=5), "a line in the changelog")

    def test_an_outcome_whose_checks_list_holds_a_non_string_still_stops(self):
        self.assert_stops(self.run_outcome(checks=["CHANGELOG.md", 5]), "a line in the changelog")

    def test_an_agent_that_claims_the_outcome_accepted_on_an_unlisted_file_still_stops(self):
        self.assert_stops(self.run_outcome(checks=["README.md"], accepted=True), "a line in the changelog")


class RemovedSliceOnlyTestInCoversTest(WatchLoopSetup):
    """11. A covers name for a slice-only test the cleaner removed does not stop the slice."""

    writer = TestWriterChecksTest.writer
    assert_goes_on = TestWriterChecksTest.assert_goes_on
    assert_stops = TestWriterChecksTest.assert_stops

    def removed(self, test="Red.test_cheese", **moved):
        """Pass one covers a cheese test and the milk test; the cleaner then removes the cheese test."""
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        extra = {"covered": [{"outcome":"milk today", "test": "test_milk_today"},
                            {"outcome":"cheese", "test": "test_cheese"}]}
        self.writer(FAKE_RED_TEXT="def test_cheese(self): pass", FAKE_NOT_COVERED='[{"outcome":"x", "why": "y"}]',
                      FAKE_REPORT_EXTRA=json.dumps(extra))
        self.xv("record", "add", "s1", "slice_only", json.dumps(
            {"file": "tests/test_red.py", "test": "Red.test_cheese", "why": "one line", "accepted": True}),
            cwd=self.wt)
        move = {"file": "tests/test_red.py", "assertion": test, "why": "slice-only; removed", "by": "cleaner",
                "slice_only": True}
        move.update(moved)
        self.xv("record", "add", "s1", "moved_tests", json.dumps(move), cwd=self.wt)
        self.xv("record", "answer", "s1", "--by", "pat", "--answer", "again", "--next", "test-writer",
                "--settled", "Pat sent it back.", cwd=self.wt)

    def milk_only(self):
        return self.writer(FAKE_REPORT_EXTRA=json.dumps(
            {"covered": [{"outcome":"milk today", "test": "test_milk_today"}]}))

    def test_a_kept_name_for_a_removed_slice_only_test_does_not_stop(self):
        self.removed()
        self.assert_goes_on(self.milk_only())

    def test_a_reported_name_for_a_removed_slice_only_test_does_not_stop(self):
        self.removed()
        extra = {"covered": [{"outcome":"milk today", "test": "test_milk_today"},
                            {"outcome":"cheese", "test": "Red.test_cheese"}]}
        self.assert_goes_on(self.writer(FAKE_REPORT_EXTRA=json.dumps(extra)))

    def test_a_kept_name_goes_on_when_the_move_assertion_carries_the_cleaners_words(self):
        self.removed(test="Red.test_cheese (removed)")
        self.assert_goes_on(self.milk_only())

    def test_a_reported_name_goes_on_when_the_move_assertion_carries_the_cleaners_words(self):
        self.removed(test="Red.test_cheese (removed)")
        extra = {"covered": [{"outcome":"milk today", "test": "test_milk_today"},
                            {"outcome":"cheese", "test": "Red.test_cheese"}]}
        self.assert_goes_on(self.writer(FAKE_REPORT_EXTRA=json.dumps(extra)))

    def test_a_name_still_stops_when_the_words_after_the_semicolon_name_another_test(self):
        self.removed(test="Red.test_gouda (removed)")
        self.assert_stops(self.milk_only(), "test_cheese")

    def test_a_name_for_a_test_the_record_does_not_show_removed_still_stops(self):
        self.removed(test="Red.test_gouda")
        self.assert_stops(self.milk_only(), "test_cheese")

    def test_a_name_for_a_test_removed_by_the_maker_still_stops(self):
        self.removed(by="maker")
        self.assert_stops(self.milk_only(), "test_cheese")

    def test_a_name_for_a_removed_test_that_was_not_slice_only_still_stops(self):
        self.removed(slice_only=False)
        self.assert_stops(self.milk_only(), "test_cheese")


class ScenarioPointsAfterAmendTest(WatchLoopSetup):
    """5. After `xv slice amend` on a refactor slice, only the amendment's points need covers or not_covered."""

    def open_kind(self, kind):
        flags = ["--expect-moves", "imports"] if kind == "refactor" else []
        out = self.xv("slice", "new", "s2", "--by", "pat", "--kind", kind,
                      "--scenario", "1. Users see no change in the list.\n2. Users see no change in the tally.",
                      *flags).stdout
        self.wt = out.strip().splitlines()[-1]
        self.xv("record", "set", "s2", "budget", '{"usd": 1}', "--by", "pat", cwd=self.wt)
        self.xv("step", "forecaster", "s2", cwd=self.wt)
        path = os.path.join(self.tmp, "amend.md")
        with open(path, "w") as f:
            f.write("3. The tally also shows milk.")
        self.xv("slice", "amend", "s2", "--by", "pat", "--scenario-file", path, cwd=self.wt)

    def run_scenario(self, covered):
        from unittest import mock
        extra = {"covered": [{"outcome":c, "test": "test_milk_today"} for c in covered], "not_covered": []}
        with mock.patch.dict(os.environ, {"FAKE_REPORT_EXTRA": json.dumps(extra)}):
            p = self.xv("step", "test-writer", "s2", cwd=self.wt, check=False)
        return p, json.loads(self.xv("record", "show", "s2", "--json", cwd=self.wt).stdout)

    def test_a_refactor_slice_with_an_amendment_needs_only_the_amendments_point(self):
        self.open_kind("refactor")
        p, data = self.run_scenario(["3. The tally also shows milk."])
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(data["next"], "maker")

    def test_a_refactor_slice_still_sends_back_an_amendment_point_that_is_not_covered(self):
        self.open_kind("refactor")
        p, data = self.run_scenario(["1", "2"])
        self.assertEqual(data["next"], "test-writer")
        self.assertNotIn("maker", [s["step"] for s in data["spend"]])

    def test_a_feature_slice_with_an_amendment_still_needs_the_scenarios_own_points(self):
        self.open_kind("feature")
        p, data = self.run_scenario(["3. The tally also shows milk."])
        self.assertEqual(data["next"], "test-writer")


def _red_command(lines, code=1):
    """A red command that prints these lines and exits with this code. It joins with `&&`, which the scenario check accepts."""
    import shlex
    return "printf '%s\\n' " + " ".join(shlex.quote(x) for x in lines) + f" && exit {code}"


# What each of the 11 runners that failing_tests reads says when it could not start or find a test.
CANNOT_RUN = {
    "unittest, a file that cannot load": ["ImportError: Failed to import test module: test_gone", "FAILED (errors=1)"],
    "unittest, no tests": ["Ran 0 tests in 0.000s", "NO TESTS RAN"],
    "pytest, no tests": ["collected 0 items", "no tests ran in 0.01s"],
    "pytest, a file that cannot load": ["ERROR collecting tests/test_gone.py", "Interrupted: 1 error during collection"],
    "jest, no tests": ["No tests found, exiting with code 1"],
    "jest, a suite that cannot load": ["Test suite failed to run", "Cannot find module './gone' from 'test/a.test.js'"],
    "vitest, no tests": ["No test files found, exiting with code 1"],
    "go, a package that does not build": ["FAIL\texample.com/pantry [build failed]"],
    "rspec, a file that cannot load": ["An error occurred while loading ./spec/a_spec.rb",
                                       "0 examples, 0 failures, 1 error occurred outside of examples"],
    "jasmine, no specs": ["No specs found"],
    "minitest, a file that cannot load": ["cannot load such file -- ./test/a_test.rb (LoadError)"],
    "minitest, no tests": ["0 runs, 0 assertions, 0 failures, 0 errors, 0 skips"],
    "mocha, no tests": ['Error: No test files found: "test/*.js"'],
    "cargo, a crate that does not build": ["error: could not compile `pantry` (lib test) due to 1 previous error"],
    "playwright, no tests": ["Error: No tests found."],
}


class RedCannotRunTest(WatchLoopSetup):
    """A red that fails before any test runs is not a failing red (scenario points 1 to 4)."""

    def writer(self, command):
        from unittest import mock
        with mock.patch.dict(os.environ, {"FAKE_RED_COMMAND": command}):
            self.xv("step", "forecaster", "s1", cwd=self.wt)
            return self.xv("step", "test-writer", "s1", cwd=self.wt, check=False)

    def assert_cannot_run(self, command, *named):
        p = self.writer(command)
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        stop = json.loads(p.stdout)["stop"]
        self.assertEqual(stop["order"], "red_cannot_run")
        self.assertEqual(stop["seat"], "originator")
        for n in named:
            self.assertIn(n, stop["question"])
        data = self.record()
        self.assertEqual(data["next"], "test-writer")
        self.assertIsNot(data["checks"]["test-writer"].get("red_fails"), True)
        self.assertNotIn("maker", [s["step"] for s in data["spend"]])

    def assert_failing_red(self, command):
        p = self.writer(command)
        self.assertNotIn("red_cannot_run", p.stdout + p.stderr)
        self.assertIs(self.record()["checks"]["test-writer"]["red_fails"], True)
        self.assertEqual(self.record()["next"], "maker")

    # 1. exit codes 126 and 127
    def test_exit_127_stops_and_names_the_error(self):
        self.assert_cannot_run(_red_command(["sh: 1: nosuchrunner: not found"], 127), "127")

    def test_exit_126_stops_and_names_the_error(self):
        self.assert_cannot_run(_red_command(["sh: 1: ./run-tests: Permission denied"], 126), "126")

    def test_a_command_that_is_not_installed_stops(self):
        self.assert_cannot_run("xv-no-such-runner-anywhere tests", "127")

    # 2. a general error name counts only when the output names no real failing test
    def test_a_general_error_name_alone_stops(self):
        self.assert_cannot_run(_red_command(["Traceback (most recent call last):",
                                             "ImportError: No module named pantry_gone"]), "ImportError")

    def test_no_such_file_alone_stops(self):
        self.assert_cannot_run(_red_command(["python3: can't open file 'tests/gone.py': [Errno 2] No such file "
                                             "or directory"]), "No such file or directory")

    # 3. a red that runs its tests and some fail is a failing red, even with a general error name in the output
    def test_failing_tests_with_a_general_error_name_in_the_output_is_a_failing_red(self):
        self.assert_failing_red(_red_command(["ERROR: test_milk (tests.t.A.test_milk)",
                                              "ImportError: cannot import name 'gone' from 'pantry'",
                                              "FAILED (errors=1)"]))

    def test_a_failing_test_that_prints_no_such_file_is_a_failing_red(self):
        self.assert_failing_red(_red_command(["FAIL: test_milk (tests.t.A.test_milk)",
                                              "FileNotFoundError: [Errno 2] No such file or directory: 'x'"]))

    # 4. one file cannot load and other tests fail for real: the step still stops
    def test_a_file_that_cannot_load_beside_a_real_failure_still_stops(self):
        self.assert_cannot_run(_red_command(["ERROR: test_gone (unittest.loader._FailedTest.test_gone)",
                                             "ImportError: Failed to import test module: test_gone",
                                             "FAIL: test_milk (tests.t.A.test_milk)", "FAILED (failures=1, errors=1)"]),
                               "Failed to import test module: test_gone")

    def test_a_pytest_collection_error_beside_a_real_failure_still_stops(self):
        self.assert_cannot_run(_red_command(["ERROR collecting tests/test_gone.py",
                                             "FAILED tests/test_a.py::test_milk - assert 1 == 2",
                                             "Interrupted: 1 error during collection"]), "error during collection")


    # 2. the runner words of each of the 11 runners, one plain test per sample
    def assert_runner_words_stop(self, what):
        lines = CANNOT_RUN[what]
        self.assert_cannot_run(_red_command(lines), lines[0])

    def test_runner_words_stop_00_cargo_a_crate_that_does_not_build(self):
        self.assert_runner_words_stop("cargo, a crate that does not build")

    def test_runner_words_stop_01_go_a_package_that_does_not_build(self):
        self.assert_runner_words_stop("go, a package that does not build")

    def test_runner_words_stop_02_jasmine_no_specs(self):
        self.assert_runner_words_stop("jasmine, no specs")

    def test_runner_words_stop_03_jest_a_suite_that_cannot_load(self):
        self.assert_runner_words_stop("jest, a suite that cannot load")

    def test_runner_words_stop_04_jest_no_tests(self):
        self.assert_runner_words_stop("jest, no tests")

    def test_runner_words_stop_05_minitest_a_file_that_cannot_load(self):
        self.assert_runner_words_stop("minitest, a file that cannot load")

    def test_runner_words_stop_06_minitest_no_tests(self):
        self.assert_runner_words_stop("minitest, no tests")

    def test_runner_words_stop_07_mocha_no_tests(self):
        self.assert_runner_words_stop("mocha, no tests")

    def test_runner_words_stop_08_playwright_no_tests(self):
        self.assert_runner_words_stop("playwright, no tests")

    def test_runner_words_stop_09_pytest_a_file_that_cannot_load(self):
        self.assert_runner_words_stop("pytest, a file that cannot load")

    def test_runner_words_stop_10_pytest_no_tests(self):
        self.assert_runner_words_stop("pytest, no tests")

    def test_runner_words_stop_11_rspec_a_file_that_cannot_load(self):
        self.assert_runner_words_stop("rspec, a file that cannot load")

    def test_runner_words_stop_12_unittest_a_file_that_cannot_load(self):
        self.assert_runner_words_stop("unittest, a file that cannot load")

    def test_runner_words_stop_13_unittest_no_tests(self):
        self.assert_runner_words_stop("unittest, no tests")

    def test_runner_words_stop_14_vitest_no_tests(self):
        self.assert_runner_words_stop("vitest, no tests")


class AnsweredStopStaysAnsweredTest(WatchLoopSetup):
    """Scenario points 5 and 6: a bundled slice_only_marks is accepted, and a directed edit does not re-fire."""

    MARK = {"file": "tests/test_red.py", "test": "test_milk_today", "why": "checks the README wording",
            "checks": "README.md"}
    EDIT = ("--edit", "README.md", "--old", "It is small on purpose.",
            "--new", "It is small on purpose, and stays small.", "--kind", "doc")

    def scenario_with_not_covered(self):
        from unittest import mock
        env = {"FAKE_NOT_COVERED": '[{"outcome":"the grocer share", "why": "no seam"}]'}
        with mock.patch.dict(os.environ, env):
            self.xv("step", "forecaster", "s1", cwd=self.wt)
            return self.xv("step", "test-writer", "s1", cwd=self.wt, check=False)

    def open_stops(self):
        return [s for s in self.record()["stops"] if s.get("answer") is None]

    def add_mark(self):
        self.xv("record", "add", "s1", "slice_only", json.dumps(self.MARK), cwd=self.wt)

    def test_an_answer_that_bundles_slice_only_marks_accepts_them(self):
        self.scenario_with_not_covered()
        self.add_mark()
        self.assertFalse(self.record()["slice_only"][0].get("accepted"))
        self.xv("record", "answer", "s1", "--by", "pat", "--answer", "fine", "--bundle", "slice_only_marks",
                "--next", "maker", "--settled", "Pat accepts the marks.", cwd=self.wt)
        self.assertIs(self.record()["slice_only"][0].get("accepted"), True)

    def test_an_answer_that_does_not_bundle_them_leaves_them_unaccepted(self):
        self.scenario_with_not_covered()
        self.add_mark()
        self.xv("record", "answer", "s1", "--by", "pat", "--answer", "fine", "--next", "maker",
                "--settled", "Pat goes on.", cwd=self.wt)
        self.assertFalse(self.record()["slice_only"][0].get("accepted"))

    def directed_answer(self, *extra):
        self.xv("record", "offer", "s1", "--option", "Make the edit", "--settles", "The edit is made.", *self.EDIT,
                "--option", "Leave it", "--settles", "Nothing changes.", cwd=self.wt)
        return self.xv("record", "answer", "s1", "--by", "pat", "--answer", "make it", "--pick", "1",
                       "--next", "maker", *extra, cwd=self.wt, check=False)

    def test_after_a_directed_edit_the_stop_the_answer_closed_does_not_fire_again(self):
        self.scenario_with_not_covered()
        before = len(self.record()["stops"])
        p = self.directed_answer()
        v = json.loads(p.stdout)
        self.assertNotIn("red_misses_scenario", [f["order"] for f in v["fired"]])
        self.assertIsNone(v["stop"], p.stdout)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        data = self.record()
        self.assertEqual(len(data["stops"]), before, "no new stop in the record")
        self.assertEqual(self.open_stops(), [])
        self.assertEqual(data["next"], "maker", "the answer's --next stands")
        self.assertEqual(data["suite"], "green", "the suite still runs after the edit")

    def test_after_a_directed_edit_a_stop_bundled_with_the_answer_does_not_fire_again(self):
        self.scenario_with_not_covered()
        self.add_mark()
        before = len(self.record()["stops"])
        p = self.directed_answer("--bundle", "slice_only_marks")
        v = json.loads(p.stdout)
        self.assertNotIn("slice_only_marks", [f["order"] for f in v["fired"]])
        self.assertNotIn("red_misses_scenario", [f["order"] for f in v["fired"]])
        self.assertEqual(len(self.record()["stops"]), before)
        self.assertIs(self.record()["slice_only"][0].get("accepted"), True)

    def test_after_a_directed_edit_a_ready_to_merge_bundled_with_the_answer_does_not_fire_again(self):
        self.scenario_with_not_covered()
        before = len(self.record()["stops"])
        p = self.directed_answer("--bundle", "ready_to_merge")
        v = json.loads(p.stdout)
        self.assertNotIn("ready_to_merge", [f["order"] for f in v["fired"]])
        self.assertEqual(len(self.record()["stops"]), before)
        self.assertEqual(self.record()["next"], "maker")


class SliceNewInputsTest(RepoCase):
    """defects-tools 13 and 14: `xv slice new` checks its input paths first, and --ignore can repeat."""

    def branches(self):
        return sh(["git", "branch", "--list", "xv/*"], self.repo).stdout.strip()

    def nothing_made(self):
        self.assertEqual(self.branches(), "", "a branch was made")
        self.assertFalse(os.path.exists(os.path.join(self.repo, ".xv", "worktrees", "s1")), "a worktree was made")

    def refused(self, *flags):
        p = self.xv("slice", "new", "s1", "--by", "pat", *flags, check=False)
        self.assertNotEqual(p.returncode, 0, p.stdout)
        self.assertNotIn("Traceback", p.stderr)
        self.nothing_made()
        return p

    def test_a_missing_recording_path_is_refused_before_any_branch_or_worktree(self):
        p = self.refused("--scenario", "x", "--kind", "defect", "--recording", "/no/such/recording.har")
        self.assertIn("/no/such/recording.har", p.stderr)

    def test_a_missing_scenario_file_is_refused_before_any_branch_or_worktree(self):
        p = self.refused("--scenario-file", "/no/such/scenario.md")
        self.assertIn("/no/such/scenario.md", p.stderr)

    def may_ignore(self, *values):
        flags = [x for v in values for x in ("--ignore", v)]
        wt = self.xv("slice", "new", "s1", "--by", "pat", "--scenario", "x", *flags).stdout.strip().splitlines()[-1]
        with open(os.path.join(wt, ".xv", "slices", "s1.md")) as f:
            text = f.read()
        return text.split("## May ignore\n", 1)[1].split("\n## ", 1)[0].strip()

    def test_a_repeated_ignore_gives_a_bullet_list_in_order(self):
        self.assertEqual(self.may_ignore("First thing.", "Second thing.", "Third thing."),
                         "- First thing.\n- Second thing.\n- Third thing.")

    def test_a_single_ignore_stays_a_plain_paragraph(self):
        self.assertEqual(self.may_ignore("Only thing."), "Only thing.")


class RemovalNotMadeTest(WatchLoopSetup):
    """What an agent reports is checked against the tree: a removal the record says was made or was owed is looked
    for in the files, and a report missing from the last message is looked for in the whole run."""

    TEST = "Red.test_milk_today"
    MARK = {"file": "tests/test_red.py", "test": TEST, "why": "one wording line", "checks": "CHANGELOG.md"}

    def to_the_maker(self, mark=None):
        """Forecast and scenario; the scenario marks its one test slice-only, accepted because it checks CHANGELOG.md."""
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        self.step("test-writer", FAKE_REPORT_EXTRA=json.dumps({"slice_only": [mark or self.MARK]}), check=True)
        self.assertEqual([m.get("accepted") for m in self.record()["slice_only"]], [True])

    def step(self, agent, check=False, **env):
        from unittest import mock
        with mock.patch.dict(os.environ, env):
            return self.xv("step", agent, "s1", cwd=self.wt, check=check)

    def assert_removal_stop(self, p, *named):
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        stop = json.loads(p.stdout)["stop"]
        self.assertEqual((stop["order"], stop["seat"]), ("removal_not_made", "originator"))
        for n in named:
            self.assertIn(n, stop["question"])

    def assert_no_removal_stop(self, p):
        self.assertNotIn("removal_not_made", p.stdout, p.stdout + p.stderr)
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)

    def to_the_cleaner(self, mark=None):
        self.to_the_maker(mark)
        self.step("maker", check=True)

    # 1. after the cleaner
    def test_a_slice_only_test_still_in_its_file_after_the_cleaner_stops_naming_file_and_test(self):
        self.to_the_cleaner()
        self.assert_removal_stop(self.step("cleaner"), "tests/test_red.py", "test_milk_today")

    def test_a_slice_only_test_the_cleaner_removed_passes(self):
        self.to_the_cleaner()
        self.assert_no_removal_stop(self.step("cleaner", FAKE_CLEANER_REMOVES="test_milk_today"))
        self.assertNotIn("def test_milk_today", open(os.path.join(self.wt, "tests", "test_red.py")).read())

    def test_a_slice_only_test_the_cleaner_says_it_kept_and_why_passes(self):
        self.to_the_cleaner()
        kept = {"kept": [{"file": "tests/test_red.py", "test": self.TEST, "why": "it guards the inclusive start"}]}
        self.assert_no_removal_stop(self.step("cleaner", FAKE_CLEANER_REPORT_EXTRA=json.dumps(kept)))

    def test_a_kept_test_with_no_why_still_stops(self):
        self.to_the_cleaner()
        kept = {"kept": [{"file": "tests/test_red.py", "test": self.TEST, "why": ""}]}
        self.assert_removal_stop(self.step("cleaner", FAKE_CLEANER_REPORT_EXTRA=json.dumps(kept)), "test_milk_today")

    # 2. after any step
    def move_recorded(self, *flags):
        self.to_the_maker()
        line = ["--line", str(self.milk_line())] if "--slice-only" in flags else []
        self.xv("record", "move", "s1", "--file", "tests/test_red.py", *flags, *line, "--assertion", self.TEST,
                "--why", "slice-only; removed", "--by", "cleaner", cwd=self.wt)

    def milk_line(self):
        with open(os.path.join(self.wt, "tests", "test_red.py")) as f:
            text = f.read()
        return text[:text.index("    def test_milk_today")].count("\n") + 1

    def test_a_slice_only_move_for_a_test_still_there_stops_the_next_step(self):
        self.move_recorded("--slice-only")
        self.assert_removal_stop(self.step("maker"), "tests/test_red.py", "test_milk_today")

    def test_a_deleted_move_for_a_file_still_there_stops_the_next_step(self):
        self.move_recorded("--deleted")
        self.assert_removal_stop(self.step("maker"), "tests/test_red.py")

    def test_a_slice_only_move_for_a_test_that_is_gone_does_not_stop_a_later_step(self):
        self.to_the_cleaner()
        self.assert_no_removal_stop(self.step("cleaner", FAKE_CLEANER_REMOVES="test_milk_today"))
        p = self.step("inspector")  # it ends at ready_to_merge, a stop for the merge, so only the order is checked
        self.assertNotIn("removal_not_made", p.stdout, p.stdout + p.stderr)

    # 3. the whole run's last report
    def test_a_report_in_an_earlier_message_is_read_when_the_last_has_none(self):
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        p = self.step("test-writer", FAKE_EARLIER_REPORT="1")
        self.assertNotIn("no_report", p.stdout, p.stdout + p.stderr)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(self.record()["red"]["files"], ["tests/test_red.py"])

    def test_a_run_with_no_report_block_in_any_message_still_stops_with_no_report(self):
        # a run that shows every message, and none of them holds a block
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        p = self.step("test-writer", FAKE_NO_REPORT="1", FAKE_EARLIER_REPORT="1")
        log = open(self.run_log("test-writer")).read()
        self.assertEqual(log.count('"agent_message"'), 2)
        self.assertNotIn("xv-report", log)
        self.assertEqual(json.loads(p.stdout)["stop"]["order"], "no_report")

    def run_log(self, agent):
        runs = os.path.join(self.repo, ".git", "xv", "runs", "s1")
        return os.path.join(runs, sorted(f for f in os.listdir(runs) if f.endswith(f"-{agent}.out"))[-1])

    # 5. the cleaner's brief asks for the kept list
    def test_the_cleaners_report_example_has_a_kept_list_with_file_test_and_why(self):
        text = open(os.path.join(HOME, "skills", "cleaner", "SKILL.md")).read()
        example = text[text.index("```xv-report"):]
        self.assertIn('"kept"', example)
        kept = example[example.index('"kept"'):].split("]")[0]
        for key in ('"file"', '"test"', '"why"'):
            self.assertIn(key, kept)
        self.assertIn("`kept`", text[:text.index("```xv-report")])

    # 6. a test is found by its name anywhere in its file; a name that cannot be read stops
    def named(self, test, file="tests/test_red.py"):
        return dict(self.MARK, test=test, file=file)

    def test_a_slice_only_test_named_with_a_class_and_an_arrow_is_found_still_there(self):
        self.to_the_cleaner(self.named("Red > test_milk_today"))
        self.assert_removal_stop(self.step("cleaner"), "tests/test_red.py", "test_milk_today")

    def test_a_slice_only_test_named_with_a_class_and_an_arrow_passes_once_removed(self):
        self.to_the_cleaner(self.named("Red > test_milk_today"))
        self.assert_no_removal_stop(self.step("cleaner", FAKE_CLEANER_REMOVES="test_milk_today"))

    def test_a_slice_only_test_named_with_class_and_double_colon_is_found_still_there(self):
        self.to_the_cleaner(self.named("Red::test_milk_today"))
        self.assert_removal_stop(self.step("cleaner"), "tests/test_red.py", "test_milk_today")

    def test_a_slice_only_test_named_with_class_and_hash_is_found_still_there(self):
        self.to_the_cleaner(self.named("Red#test_milk_today"))
        self.assert_removal_stop(self.step("cleaner"), "tests/test_red.py", "test_milk_today")

    def test_a_slice_only_test_named_with_file_class_and_double_colons_is_found_still_there(self):
        self.to_the_cleaner(self.named("tests/test_red.py::Red::test_milk_today"))
        self.assert_removal_stop(self.step("cleaner"), "tests/test_red.py", "test_milk_today")

    def test_a_slice_only_test_named_with_file_and_double_colon_is_found_still_there(self):
        self.to_the_cleaner(self.named("tests/test_red.py::test_milk_today"))
        self.assert_removal_stop(self.step("cleaner"), "tests/test_red.py", "test_milk_today")

    def test_a_slice_only_test_named_with_class_and_double_colon_passes_once_removed(self):
        self.to_the_cleaner(self.named("Red::test_milk_today"))
        self.assert_no_removal_stop(self.step("cleaner", FAKE_CLEANER_REMOVES="test_milk_today"))

    def test_a_slice_only_test_named_with_class_and_hash_passes_once_removed(self):
        self.to_the_cleaner(self.named("Red#test_milk_today"))
        self.assert_no_removal_stop(self.step("cleaner", FAKE_CLEANER_REMOVES="test_milk_today"))

    def test_a_slice_only_test_named_with_a_dash_in_its_path_is_found_still_there(self):
        self.to_the_cleaner(self.named("tests/milk-red.py::Red::test_milk_today"))
        self.assert_removal_stop(self.step("cleaner"), "tests/test_red.py", "test_milk_today")

    def test_a_slice_only_entry_with_no_name_after_double_colon_stops_saying_so(self):
        self.to_the_cleaner(self.named("Red::"))
        p = self.step("cleaner")
        self.assert_removal_stop(p, "tests/test_red.py")
        self.assertIn("could not be read", json.loads(p.stdout)["stop"]["question"])

    def prose_move(self, sentence):
        self.to_the_maker()
        self.xv("record", "add", "s1", "moved_tests", json.dumps(
            {"file": "tests/test_red.py", "assertion": sentence, "why": "slice-only; removed", "by": "cleaner",
             "slice_only": True}), cwd=self.wt)
        return self.step("maker")

    def test_a_prose_assertion_with_a_dotted_name_and_no_plain_last_word_never_passes_unchecked(self):
        self.assert_removal_stop(self.prose_move("removed Red.test_milk_today as slice-only"), "tests/test_red.py")

    def test_a_prose_assertion_ending_in_a_full_stop_never_passes_unchecked(self):
        self.assert_removal_stop(self.prose_move("removed Red.test_milk_today."), "tests/test_red.py")

    def test_a_prose_assertion_with_a_hash_that_is_not_a_name_never_passes_unchecked(self):
        self.assert_removal_stop(self.prose_move("removed Red.test_milk_today for #183"), "tests/test_red.py")

    TITLE = "shows milk running out today"

    def js_file(self, title):
        with open(os.path.join(self.wt, "tests", "milk.test.js"), "w") as f:
            f.write('describe("milk", () => {\n  it("%s", () => {});\n});\n' % title)
        sh(["git", "add", "tests/milk.test.js"], self.wt)
        sh(["git", "commit", "-qm", "a js test"], self.wt)

    def test_a_slice_only_it_title_still_in_a_js_file_stops_naming_file_and_title(self):
        self.to_the_cleaner(self.named(self.TITLE, "tests/milk.test.js"))
        self.js_file(self.TITLE)
        self.assert_removal_stop(self.step("cleaner"), "tests/milk.test.js", self.TITLE)

    def test_a_slice_only_it_title_gone_from_a_js_file_passes(self):
        self.to_the_cleaner(self.named(self.TITLE, "tests/milk.test.js"))
        self.js_file("shows something else")
        self.assert_no_removal_stop(self.step("cleaner", FAKE_CLEANER_REMOVES="test_milk_today"))

    def test_a_slice_only_entry_whose_name_cannot_be_read_stops_saying_so(self):
        self.to_the_cleaner(self.named("Red >"))
        p = self.step("cleaner")
        self.assert_removal_stop(p, "tests/test_red.py")
        self.assertIn("could not be read", json.loads(p.stdout)["stop"]["question"])

    def test_a_slice_only_move_whose_name_cannot_be_read_stops_the_next_step_saying_so(self):
        p = self.prose_move(";")
        self.assert_removal_stop(p, "tests/test_red.py")
        self.assertIn("could not be read", json.loads(p.stdout)["stop"]["question"])

    # the session path: `xv record report`, then `xv orders --after <agent>`
    def session(self, agent, **report):
        path = os.path.join(self.tmp, f"{agent}-message.txt")
        body = dict(agent=agent, status="done" if agent == "cleaner" else "green", summary="s", **report)
        with open(path, "w") as f:
            f.write("done\n```xv-report\n" + json.dumps(body) + "\n```\n")
        self.xv("record", "report", "s1", agent, path, cwd=self.wt)
        return self.xv("orders", "s1", "--after", agent, cwd=self.wt, check=False)

    def test_a_session_cleaner_that_left_a_slice_only_test_stops_for_the_originator(self):
        self.to_the_cleaner()
        p = self.session("cleaner")
        self.assertIn("removal_not_made", p.stdout, p.stdout + p.stderr)
        self.assertIn("test_milk_today", p.stdout)
        self.assertIn("tests/test_red.py", p.stdout)

    def test_a_session_cleaner_that_kept_a_slice_only_test_and_said_why_passes(self):
        self.to_the_cleaner()
        kept = [{"file": "tests/test_red.py", "test": self.TEST, "why": "it guards the inclusive start"}]
        p = self.session("cleaner", kept=kept)
        self.assertNotIn("removal_not_made", p.stdout, p.stdout + p.stderr)

    def test_a_session_cleaner_that_removed_the_test_passes(self):
        self.to_the_cleaner()
        path = os.path.join(self.wt, "tests", "test_red.py")
        text = open(path).read()
        line = self.milk_line()
        with open(path, "w") as f:
            f.write(text[:text.index("    def test_milk_today")] + "    pass\n")
        self.xv("record", "move", "s1", "--file", "tests/test_red.py", "--slice-only", "--line", str(line),
                "--assertion", self.TEST,
                "--why", "slice-only; removed", "--by", "cleaner", cwd=self.wt)
        p = self.session("cleaner")
        self.assertNotIn("removal_not_made", p.stdout, p.stdout + p.stderr)

    def test_a_session_step_after_a_slice_only_move_for_a_test_still_there_stops(self):
        self.move_recorded("--slice-only")
        p = self.session("maker")
        self.assertIn("removal_not_made", p.stdout, p.stdout + p.stderr)
        self.assertIn("test_milk_today", p.stdout)


# stands in for `claude`: the result JSON holds the last message only; the whole run is in the session transcript
CLAUDE_WRAPPER = """#!PYTHON
import json, os, subprocess, sys
prompt = sys.argv[-1]
fake = subprocess.run(["PYTHON", "FAKE", prompt], capture_output=True, text=True).stdout
sid = "sess-0001"
mode = os.environ.get("WRAP_MODE", "report-earlier")
last = fake if mode == "report-last" else "all finished, nothing more to say"
messages = [fake, last] if mode == "report-earlier" else ["done, nothing to report", last]
if mode != "no-transcript":
    path = os.path.join(os.path.expanduser("~"), ".claude", "projects", "-work", sid + ".jsonl")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(json.dumps({"type": "user", "message": {"role": "user", "content": prompt}}) + "\\n")
        for i, text in enumerate(messages):
            msg = {"id": "m%d" % i, "role": "assistant", "content": [{"type": "text", "text": text}],
                   "usage": {"input_tokens": 1, "output_tokens": 1}}
            f.write(json.dumps({"type": "assistant", "timestamp": "2026-11-18T04:00:0%d.000Z" % i,
                                "message": msg}) + "\\n")
print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "result": last,
                  "session_id": sid, "total_cost_usd": 0.01, "num_turns": 2, "duration_ms": 10,
                  "usage": {"input_tokens": 1, "output_tokens": 1}}))
"""


class ClaudeWholeRunReportTest(RepoCase):
    """Claude Code's `--output-format json` holds only the last message: the earlier ones are in the session
    transcript, found by the result's session_id."""

    def setUp(self):
        super().setUp()
        from unittest import mock
        self.home = os.path.join(self.tmp, "home")
        os.makedirs(self.home)
        bindir = os.path.join(self.tmp, "bin")
        os.makedirs(bindir)
        self.claude = os.path.join(bindir, "claude")
        with open(self.claude, "w") as f:
            f.write(CLAUDE_WRAPPER.replace("PYTHON", sys.executable).replace("FAKE", FAKE))
        os.chmod(self.claude, 0o755)
        cfg = os.path.join(self.repo, ".xv", "config.yml")
        text = open(cfg).read()
        text = (text[:text.index("agents:")] + 'agents:\n  default: ["%s", "--output-format", "json", "{prompt}"]\n'
                % self.claude + text[text.index("seats:"):])
        open(cfg, "w").write(text)
        sh(["git", "commit", "-qam", "a claude-shaped agent"], self.repo)
        self.wt = self.new_slice("s1", "Milk that runs out today shows as running out soon.")
        self.xv("record", "set", "s1", "budget", '{"usd": 1}', "--by", "pat", cwd=self.wt)
        patch = mock.patch.dict(os.environ, {"HOME": self.home, "USERPROFILE": self.home})
        patch.start()
        self.addCleanup(patch.stop)

    def run_scenario(self, mode):
        from unittest import mock
        with mock.patch.dict(os.environ, {"WRAP_MODE": "report-last"}):  # the forecaster reports in its last message
            self.xv("step", "forecaster", "s1", cwd=self.wt)
        with mock.patch.dict(os.environ, {"WRAP_MODE": mode}):
            return self.xv("step", "test-writer", "s1", cwd=self.wt, check=False)

    def test_a_report_in_an_earlier_message_of_the_session_is_read_when_the_last_has_none(self):
        p = self.run_scenario("report-earlier")
        self.assertNotIn("no_report", p.stdout, p.stdout + p.stderr)
        data = json.loads(self.xv("record", "show", "s1", "--json", cwd=self.wt).stdout)
        self.assertEqual(data["red"]["files"], ["tests/test_red.py"])

    def test_a_session_with_no_report_block_in_any_message_still_stops_with_no_report(self):
        p = self.run_scenario("no-report")
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(json.loads(p.stdout)["stop"]["order"], "no_report")

    def test_a_result_whose_session_has_no_transcript_still_stops_with_no_report(self):
        p = self.run_scenario("no-transcript")
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(json.loads(p.stdout)["stop"]["order"], "no_report")


class RedLandsCase(WatchLoopSetup):
    """The red lands without stops a person must wave through (#225, #224): the test-writer step, with a stand-in agent."""

    def writer(self, **env):
        from unittest import mock
        with mock.patch.dict(os.environ, env):
            return self.xv("step", "test-writer", "s1", cwd=self.wt, check=False)

    def open_stops(self):
        return [s for s in self.record()["stops"] if s.get("answer") is None]

    def count_red_misses(self):
        return [s["order"] for s in self.record()["stops"]].count("red_misses_scenario")

    def not_covered(self, *outcomes):
        return json.dumps([{"outcome": o, "why": "no seam"} for o in outcomes])

    def stop_on_not_covered(self, *outcomes):
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        p = self.writer(FAKE_NOT_COVERED=self.not_covered(*outcomes))
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        return p

    def answer(self, *flags, check=False):
        return self.xv("record", "answer", "s1", "--by", "pat", "--answer", "none needed", "--next", "test-writer",
                       "--settled", "That outcome has no test.", *flags, cwd=self.wt, check=check)

    def covers(self, outcome, test):
        return json.dumps({"covered": [{"outcome": outcome, "test": test}]})

    CHEESE = {"FAKE_RED_TEXT": "def test_cheese(self): pass"}

    def cheese_then_send_back(self):
        """Pass one covers outcome 1 with test_cheese and stops on another outcome; a person sends the slice back."""
        self.xv("step", "forecaster", "s1", cwd=self.wt)
        p = self.writer(FAKE_NOT_COVERED=self.not_covered("the grocer share"), **self.CHEESE,
                        FAKE_REPORT_EXTRA=self.covers("1. A household sees cheese.", "test_cheese"))
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        self.xv("record", "answer", "s1", "--by", "pat", "--answer", "go again", "--next", "test-writer",
                "--settled", "Pat said to cover the grocer share.", cwd=self.wt)

    # 1. (#225) a kept entry is dropped when a later pass covers its outcome with a test of a new name
    def test_a_later_pass_that_covers_the_outcome_with_a_new_test_name_does_not_stop_on_the_old_name(self):
        self.cheese_then_send_back()
        p = self.writer(FAKE_REPORT_EXTRA=self.covers("1. The household sees cheese on the list.", "test_milk_today"))
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(self.open_stops(), [])
        self.assertEqual(self.record()["next"], "maker")

    def test_the_kept_entry_for_that_outcome_is_gone_from_the_record(self):
        self.cheese_then_send_back()
        self.writer(FAKE_REPORT_EXTRA=self.covers("1. The household sees cheese on the list.", "test_milk_today"))
        kept = self.record()["checks"]["test-writer"]["covered_kept"]
        self.assertEqual([c for c in kept if "test_cheese" in json.dumps(c["test"])], [])
        self.assertEqual(self.record()["checks"]["test-writer"]["unreadable"], [])

    # 2. a kept entry whose test is still in a red file stays kept
    def test_a_kept_entry_whose_test_is_still_in_a_red_file_stays_kept(self):
        self.cheese_then_send_back()
        p = self.writer(**self.CHEESE, FAKE_REPORT_EXTRA=self.covers("2. A household sees milk.", "test_milk_today"))
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        kept = self.record()["checks"]["test-writer"]["covered_kept"]
        self.assertEqual([c["outcome"] for c in kept if "test_cheese" in json.dumps(c["test"])],
                         ["1. A household sees cheese."])

    # 3. (#224) --no-test N refuses when no outcome in the open stop starts with N
    def test_no_test_for_a_number_no_outcome_starts_with_is_refused_and_lists_the_outcomes(self):
        self.stop_on_not_covered("7. A line in CHANGELOG.md", "8. A line in README.md")
        p = self.answer("--no-test", "9")
        self.assertNotEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("7. A line in CHANGELOG.md", p.stderr)
        self.assertIn("8. A line in README.md", p.stderr)
        self.assertEqual(len(self.open_stops()), 1)

    def test_no_test_for_a_number_that_only_begins_another_number_is_refused(self):
        self.stop_on_not_covered("17. A line in README.md")
        p = self.answer("--no-test", "1")
        self.assertNotEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("17. A line in README.md", p.stderr)
        self.assertEqual(len(self.open_stops()), 1)

    def test_a_refused_no_test_does_not_settle_the_outcome_it_missed(self):
        self.stop_on_not_covered("7. A line in CHANGELOG.md")
        self.answer("--no-test", "9")
        p = self.writer(FAKE_NOT_COVERED=self.not_covered("7. A line in CHANGELOG.md"))
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)

    # 4. --no-test "<the outcome's words>" settles an outcome that has no number
    def test_no_test_with_the_words_of_an_unnumbered_outcome_settles_it_for_a_later_pass(self):
        self.stop_on_not_covered("the grocer share")
        p = self.answer("--no-test", "the grocer share")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        before = self.count_red_misses()
        p = self.writer(FAKE_NOT_COVERED=self.not_covered("the grocer share"))
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertNotIn("did not cover", p.stdout)
        self.assertEqual(self.count_red_misses(), before)

    def test_no_test_with_words_no_outcome_has_is_refused_and_lists_the_outcomes(self):
        self.stop_on_not_covered("the grocer share", "the pantry export")
        p = self.answer("--no-test", "the milk list")
        self.assertNotEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("the grocer share", p.stderr)
        self.assertIn("the pantry export", p.stderr)
        self.assertEqual(len(self.open_stops()), 1)

    def test_settling_one_unnumbered_outcome_by_its_words_leaves_the_other_stopping(self):
        self.stop_on_not_covered("the grocer share", "the pantry export")
        self.assertEqual(self.answer("--no-test", "the grocer share").returncode, 0)
        p = self.writer(FAKE_NOT_COVERED=self.not_covered("the grocer share", "the pantry export"))
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        question = json.loads(p.stdout)["stop"]["question"]
        self.assertIn("the pantry export", question)
        self.assertNotIn("did not cover the grocer share", question)


class RedCommandFormSetup(RepoCase):
    """The setup the red-command-form tests share; it holds no tests, so a subclass re-runs none."""

    FORM = "cd tests && python3 -m unittest {modules}"
    FITS = "cd tests && python3 -m unittest test_red"
    MISSES = "python3 -m unittest tests.test_red"

    def setUp(self):
        super().setUp()
        cfg = os.path.join(self.repo, ".xv", "config.yml")
        text = open(cfg).read()
        start, end = text.index("agents:"), text.index("seats:")
        text = text[:start] + f'agents:\n  default: ["{sys.executable}", "{FAKE}", "{{prompt}}"]\n' + text[end:]
        if self.form:
            text = text.replace("tests:\n", f'tests:\n  red_command: "{self.form}"\n', 1)
        open(cfg, "w").write(text)
        sh(["git", "commit", "-qam", "fake agents and the red command form"], self.repo)
        self.wt = self.new_slice("s1", "Milk that runs out today shows as running out soon.")
        self.xv("record", "set", "s1", "budget", '{"usd": 1}', "--by", "pat", cwd=self.wt)
        self.xv("step", "forecaster", "s1", cwd=self.wt)

    form = FORM

    def record(self):
        return json.loads(self.xv("record", "show", "s1", "--json", cwd=self.wt).stdout)

    def writer(self, command):
        from unittest import mock
        env = {"FAKE_RED_COMMAND": command, "PYTHONPATH": self.wt}
        with mock.patch.dict(os.environ, env):
            return self.xv("step", "test-writer", "s1", cwd=self.wt, check=False)

    def open_stops(self):
        return [s for s in self.record()["stops"] if s.get("answer") is None]


class RedCommandFormTest(RedCommandFormSetup):
    """6, 7. (#209) `tests.red_command` names the form of the red command; a miss goes back before it runs."""

    def test_a_red_command_that_does_not_fit_the_form_goes_back_to_the_test_writer_with_no_stop(self):
        before = self.record().get("red")
        p = self.writer(self.MISSES)
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)
        data = self.record()
        self.assertEqual(self.open_stops(), [])
        self.assertEqual(data["next"], "test-writer")
        self.assertEqual(data.get("red"), before)
        self.assertNotIn("maker", [s["step"] for s in data["spend"]])

    def test_the_same_miss_on_the_next_pass_stops_for_the_person(self):
        self.writer(self.MISSES)
        p = self.writer(self.MISSES)
        self.assertEqual(p.returncode, 10, p.stdout + p.stderr)
        stop = json.loads(p.stdout)["stop"]
        self.assertEqual(stop["seat"], "originator")
        self.assertIn(self.MISSES, stop["question"])
        self.assertNotIn("maker", [s["step"] for s in self.record()["spend"]])

    def test_a_red_command_that_fits_the_form_goes_on_to_the_maker(self):
        p = self.writer(self.FITS)
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)
        data = self.record()
        self.assertEqual(data["next"], "maker")
        self.assertEqual(data["red"]["command"], self.FITS)
        self.assertTrue(data["checks"]["test-writer"]["red_fails"])

    def test_a_miss_then_a_fitting_pass_goes_on_and_the_stop_never_fires(self):
        self.writer(self.MISSES)
        p = self.writer(self.FITS)
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(self.record()["next"], "maker")
        self.assertEqual(self.open_stops(), [])


class RedCommandFormNotSetTest(RedCommandFormSetup):
    """7. With `tests.red_command` not set, nothing changes."""

    form = None

    def test_a_red_command_that_fits_the_form_goes_on_to_the_maker(self):
        p = self.writer(self.FITS)
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)
        data = self.record()
        self.assertEqual(data["next"], "maker")
        self.assertEqual(data["red"]["command"], self.FITS)
        self.assertTrue(data["checks"]["test-writer"]["red_fails"])

    def test_a_red_command_in_any_form_goes_on_to_the_maker_with_no_stop(self):
        p = self.writer(self.MISSES)
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(self.record()["next"], "maker")
        self.assertEqual(self.record()["red"]["command"], self.MISSES)

    def test_the_same_command_on_the_next_pass_never_stops_for_the_person(self):
        self.assertNotEqual(self.writer(self.MISSES).returncode, 10)
        p = self.writer(self.MISSES)
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(self.open_stops(), [])

    def test_a_pass_then_a_fitting_pass_goes_on_and_no_stop_fires(self):
        self.writer(self.MISSES)
        p = self.writer(self.FITS)
        self.assertNotEqual(p.returncode, 10, p.stdout + p.stderr)
        self.assertEqual(self.record()["next"], "maker")
        self.assertEqual(self.record()["red"]["command"], self.FITS)
        self.assertEqual(self.open_stops(), [])


class DefaultsConfigShowsRedCommandTest(unittest.TestCase):
    """12. (#209) defaults/config.yml shows `tests.red_command` as a commented example under `tests:`."""

    def tests_section(self):
        text = open(os.path.join(HOME, "defaults", "config.yml")).read()
        start = text.index("\ntests:\n") + len("\ntests:\n")
        rest = text[start:]
        m = re.search(r"^\S", rest, re.M)
        return rest[:m.start()] if m else rest

    def test_red_command_is_in_the_tests_section_as_a_commented_example(self):
        lines = [l for l in self.tests_section().splitlines() if "red_command" in l]
        self.assertTrue(lines, "no red_command in the tests: section of defaults/config.yml")
        self.assertTrue(any(re.match(r"\s*#\s*red_command:\s*\S", l) for l in lines), lines)
        self.assertFalse(any(re.match(r"\s*red_command:", l) for l in lines), "the example must stay commented")

    def test_the_example_names_the_modules_form(self):
        self.assertIn("{modules}", "\n".join(l for l in self.tests_section().splitlines() if "red_command" in l))

    def test_a_comment_says_a_red_command_that_does_not_fit_goes_back_to_the_test_writer(self):
        section = self.tests_section()
        self.assertRegex(section, r"(?is)#[^\n]*(not fit|does not fit|doesn't fit)[^\n]*test writer"
                                  r"|#[^\n]*test writer[^\n]*(not fit|does not fit|doesn't fit)")


class BuildTestsThatRepeatTheRedBriefTest(unittest.TestCase):
    """8, 9. (#238) The cleaner's and the inspector's briefs name a build test that repeats a red test."""

    def brief(self, name):
        with open(os.path.join(HOME, "skills", name, "SKILL.md"), encoding="utf-8") as f:
            return " ".join(f.read().split())

    def test_the_cleaner_brief_marks_a_build_test_that_repeats_a_red_test_as_slice_only(self):
        text = self.brief("cleaner")
        self.assertRegex(text, r"(?i)build test[^.]*repeats a red test")
        self.assertRegex(text, r"(?i)repeats a red test[^.]*slice-only|slice-only[^.]*repeats a red test")

    def test_the_cleaner_brief_says_to_name_the_red_test_it_repeats(self):
        self.assertRegex(self.brief("cleaner"), r"(?i)name the red test")

    def test_the_cleaner_brief_says_the_build_test_is_removed_as_a_recorded_move(self):
        text = self.brief("cleaner")
        self.assertRegex(text, r"(?i)repeats a red test.{0,700}recorded move")

    def test_the_inspector_brief_lists_each_removal_of_a_build_test_that_repeats_a_red_test(self):
        text = self.brief("inspector")
        self.assertRegex(text, r"(?i)repeats a red test")
        self.assertRegex(text, r"(?i)(repeats a red test.{0,400}inspection report"
                               r"|inspection report.{0,400}repeats a red test)")


# What a person should watch on the first green run: `xv record answer --no-test 9` refused with the open stop's
# outcomes listed; a later pass that covers an outcome with a new test name goes on with no stop; a red command that
# misses the configured form goes back once with no stop, and stops on the second miss.

if __name__ == "__main__":
    unittest.main()
