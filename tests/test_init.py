import json
import os
import re
import shutil
import stat
import tempfile
import unittest

from helpers import HOME, RepoCase, sh

from xvlib import load_config


class InitTest(RepoCase):
    def setUp(self):
        super().setUp()
        shutil.rmtree(os.path.join(self.repo, ".xv"))
        sh(["git", "commit", "-qam", "no project layer"], self.repo)

    def test_init_writes_the_layer_and_guesses_tests_and_roots(self):
        self.xv("init")
        config = load_config(self.repo)
        self.assertEqual(config["tests"]["command"], "python3 -m unittest discover -s tests -t .")
        self.assertEqual(config["source"]["roots"], ["pantry"])
        self.assertFalse(config["promote"]["include_name"], "no gh and no remote: init cannot tell, so the name stays out")
        for name in ("pitch.md", "picture.md", "standards.md", "estimation.md", "learnings.md", "rules.md"):
            self.assertTrue(os.path.exists(os.path.join(self.repo, ".xv", name)), name)
        self.assertIn("- pantry/api: pantry/api.py", open(os.path.join(self.repo, ".xv", "boundary-all.md")).read())
        status = sh(["git", "status", "--porcelain", "--ignored", ".xv/boundary-all.md"], self.repo).stdout
        self.assertTrue(status.startswith("!!"), "the outsider read's input stays out of the repo")

    def test_a_src_layout_puts_src_on_the_path(self):
        os.makedirs(os.path.join(self.repo, "src"))
        self.xv("init")
        self.assertTrue(load_config(self.repo)["tests"]["command"].startswith("PYTHONPATH=src "))

    def test_init_never_overwrites(self):
        os.makedirs(os.path.join(self.repo, ".xv"))
        with open(os.path.join(self.repo, ".xv", "pitch.md"), "w") as f:
            f.write("ours\n")
        out = self.xv("init").stdout
        self.assertIn('"pitch.md"', out.split('"kept"')[1])
        self.assertEqual(open(os.path.join(self.repo, ".xv", "pitch.md")).read(), "ours\n")

    def touch(self, *parts):
        path = os.path.join(self.repo, *parts)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w").close()

    def test_a_rails_app_with_a_package_json_gets_rspec_and_asks_which_runner(self):
        self.touch("package.json")
        self.touch("Gemfile")
        self.touch("spec", "a_spec.rb")
        self.touch("tests", "a.test.js")
        out = json.loads(self.xv("init").stdout)
        self.assertEqual(out["tests"]["command"], "bundle exec rspec")
        self.assertEqual([r["marker"] for r in out["runners"]], ["Gemfile", "package.json"])
        self.assertEqual(out["runners"][1]["command"], "npm test")
        self.assertIn("spec/**", out["tests"]["paths"])
        self.assertIn("**/*.test.*", out["tests"]["paths"])

    def test_the_runner_whose_test_folder_exists_wins(self):
        self.touch("package.json")
        self.touch("Gemfile")
        self.touch("e2e", "a.js")
        out = json.loads(self.xv("init").stdout)
        self.assertEqual(out["tests"]["command"], "npm test")
        self.assertEqual(len(out["runners"]), 2)

    def test_a_gemfile_with_only_test_runs_rake_and_one_runner_is_not_listed(self):
        self.touch("Gemfile")
        self.touch("test", "a_test.rb")
        out = json.loads(self.xv("init").stdout)
        self.assertEqual(out["tests"]["command"], "bundle exec rake test")
        self.assertNotIn("runners", out)

    def test_a_rails_layout_proposes_app_lib_and_the_javascript_in_app(self):
        self.touch("config", "routes.rb")
        self.touch("app", "models", "a.rb")
        self.touch("app", "javascript", "a.js")
        self.touch("lib", "b.rb")
        self.xv("init")
        self.assertEqual(load_config(self.repo)["source"]["roots"], ["app", "lib", "app/javascript"])

    def with_fake_gh(self, payload):
        bin_dir = tempfile.mkdtemp(prefix="xv-gh-")
        self.addCleanup(shutil.rmtree, bin_dir, True)
        gh = os.path.join(bin_dir, "gh")
        with open(gh, "w") as f:
            f.write(f"#!/bin/sh\necho '{json.dumps(payload)}'\n")
        os.chmod(gh, os.stat(gh).st_mode | stat.S_IXUSR)
        old = os.environ["PATH"]
        os.environ["PATH"] = bin_dir + os.pathsep + old
        self.addCleanup(os.environ.__setitem__, "PATH", old)

    def test_a_private_repo_does_not_share_its_name_by_default(self):
        self.with_fake_gh({"nameWithOwner": "acme/app", "description": "d", "isPrivate": True})
        self.xv("init")
        promote = load_config(self.repo)["promote"]
        self.assertEqual((promote["include_name"], promote["name"]), (False, "acme/app"))

    def test_a_public_repo_keeps_the_name_on(self):
        self.with_fake_gh({"nameWithOwner": "acme/app", "description": "d", "isPrivate": False})
        self.xv("init")
        self.assertTrue(load_config(self.repo)["promote"]["include_name"])


def put(repo, rel, text="", mode=None):
    path = os.path.join(repo, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)
    if mode:
        os.chmod(path, mode)


def commit_all(repo):
    sh(["git", "add", "-A"], repo)
    sh(["git", "commit", "-qm", "more"], repo)


class InitPythonGuessesTest(RepoCase):
    """Scenario 1 to 3: the Python guesses."""

    fixture = False

    def init_config(self):
        commit_all(self.repo)
        out = self.xv("init").stdout
        return json.loads(out), load_config(self.repo)

    def test_tests_without_an_init_file_get_no_top_level_flag(self):
        put(self.repo, "app/mod.py", "X = 1\n")
        put(self.repo, "tests/test_mod.py", "import unittest\n")
        _, config = self.init_config()
        self.assertEqual(config["tests"]["command"], "python3 -m unittest discover -s tests")

    def test_tests_with_an_init_file_keep_the_top_level_flag(self):
        put(self.repo, "app/mod.py", "X = 1\n")
        put(self.repo, "tests/__init__.py")
        put(self.repo, "tests/test_mod.py", "import unittest\n")
        _, config = self.init_config()
        self.assertEqual(config["tests"]["command"], "python3 -m unittest discover -s tests -t .")

    def test_tests_below_the_code_give_the_command_and_paths_for_that_folder(self):
        put(self.repo, "tools/foo/foo.py", "X = 1\n")
        put(self.repo, "tools/foo/tests/test_foo.py", "import unittest\n")
        _, config = self.init_config()
        self.assertEqual(config["tests"]["command"], "python3 -m unittest discover -s tools/foo/tests")
        self.assertIn("tools/foo/tests/**", config["tests"]["paths"])

    def test_a_nested_tests_folder_with_an_init_file_keeps_the_top_level_flag(self):
        put(self.repo, "tools/foo/foo.py", "X = 1\n")
        put(self.repo, "tools/foo/tests/__init__.py")
        put(self.repo, "tools/foo/tests/test_foo.py", "import unittest\n")
        _, config = self.init_config()
        self.assertIn("-s tools/foo/tests", config["tests"]["command"])
        self.assertIn("-t .", config["tests"]["command"])
        self.assertIn("tools/foo/tests/**", config["tests"]["paths"])

    def test_an_executable_with_a_python_shebang_and_no_extension_is_a_module(self):
        put(self.repo, "bin/mytool", "#!/usr/bin/env python3\nprint('hi')\n", 0o755)
        out, _ = self.init_config()
        text = open(os.path.join(self.repo, ".xv", "boundary-all.md")).read()
        self.assertIn("bin/mytool", text)
        self.assertGreater(out["modules"], 0)

    def test_a_file_that_cannot_run_or_has_no_python_shebang_is_not_a_module(self):
        put(self.repo, "bin/notrun", "#!/usr/bin/env python3\nprint('hi')\n", 0o644)
        put(self.repo, "bin/plain", "just words\n", 0o755)
        put(self.repo, "bin/shell", "#!/bin/sh\necho hi\n", 0o755)
        out, _ = self.init_config()
        text = open(os.path.join(self.repo, ".xv", "boundary-all.md")).read()
        for name in ("notrun", "plain", "shell"):
            self.assertNotIn("bin/" + name, text)
        self.assertEqual(out["modules"], 0)

    def test_zero_modules_says_why(self):
        put(self.repo, "README.md", "nothing here\n")
        out, _ = self.init_config()
        self.assertEqual(out["modules"], 0)
        why = [k for k, v in out.items()
               if k != "modules" and k.startswith("modules") and isinstance(v, str) and v.strip()]
        self.assertTrue(why, f"a modules_* key holding the reason; got keys {sorted(out)}")

    def test_a_repo_with_modules_gives_no_zero_modules_reason(self):
        put(self.repo, "app/mod.py", "X = 1\n")
        out, _ = self.init_config()
        self.assertGreater(out["modules"], 0)
        self.assertEqual([k for k in out if k != "modules" and k.startswith("modules")], [])


class InitPrivateRepoNameTest(RepoCase):
    """Scenario 4: when init cannot tell whether the repo is private, the name stays out."""

    def setUp(self):
        super().setUp()
        shutil.rmtree(os.path.join(self.repo, ".xv"))
        sh(["git", "commit", "-qam", "no project layer"], self.repo)

    def path_with(self, gh_script=None):
        bin_dir = tempfile.mkdtemp(prefix="xv-nogh-")
        self.addCleanup(shutil.rmtree, bin_dir, True)
        os.symlink(shutil.which("git"), os.path.join(bin_dir, "git"))
        if gh_script is not None:
            gh = os.path.join(bin_dir, "gh")
            with open(gh, "w") as f:
                f.write(gh_script)
            os.chmod(gh, 0o755)
        old = os.environ["PATH"]
        os.environ["PATH"] = bin_dir
        self.addCleanup(os.environ.__setitem__, "PATH", old)

    def run_init(self):
        p = self.xv("init")
        return load_config(self.repo)["promote"], p.stdout

    def test_no_gh_and_no_remote_writes_false_and_says_why(self):
        self.path_with()
        promote, out = self.run_init()
        self.assertIs(promote["include_name"], False)
        self.assertIn("include_name", out)

    def test_no_gh_with_a_remote_writes_false(self):
        self.path_with()
        sh(["git", "remote", "add", "origin", "git@example.com:acme/app.git"], self.repo)
        promote, out = self.run_init()
        self.assertIs(promote["include_name"], False)
        self.assertIn("include_name", out)

    def test_a_failed_gh_writes_false_and_says_why(self):
        self.path_with("#!/bin/sh\necho boom >&2\nexit 1\n")
        sh(["git", "remote", "add", "origin", "git@example.com:acme/app.git"], self.repo)
        promote, out = self.run_init()
        self.assertIs(promote["include_name"], False)
        self.assertIn("include_name", out)

    def test_a_known_public_repo_keeps_true_and_says_nothing_about_it(self):
        self.path_with('#!/bin/sh\necho \'{"nameWithOwner": "acme/app", "description": "d", "isPrivate": false}\'\n')
        promote, out = self.run_init()
        self.assertIs(promote["include_name"], True)
        self.assertNotIn("include_name", out)


class InitNoGitTest(RepoCase):
    """Scenario 8, last sentence."""

    fixture = False

    def test_init_in_a_folder_with_no_git_stops_and_says_so(self):
        bare = tempfile.mkdtemp(prefix="xv-nogit-")
        self.addCleanup(shutil.rmtree, bare, True)
        p = self.xv("init", cwd=bare, check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertRegex(p.stderr.lower(), r"git")
        self.assertFalse(os.path.exists(os.path.join(bare, ".xv")))


class HooksPathInsideRepoTest(RepoCase):
    """Scenario 9: a hooks folder inside the repo is tracked, so the hook becomes a tracked file."""

    def test_a_hooks_path_inside_the_repo_says_the_hook_becomes_a_tracked_file(self):
        sh(["git", "config", "core.hooksPath", ".githooks"], self.repo)
        p = self.xv("wall", "install-hook")
        text = (p.stdout + p.stderr).lower()
        self.assertIn(".githooks", text)
        self.assertRegex(text, r"tracked")
        self.assertRegex(text, r"commit|exclude")
        self.assertTrue(os.path.exists(os.path.join(self.repo, ".githooks", "pre-commit")))

    def test_a_hooks_path_outside_the_repo_says_nothing_about_tracking(self):
        outside = tempfile.mkdtemp(prefix="xv-hooks-")
        self.addCleanup(shutil.rmtree, outside, True)
        sh(["git", "config", "core.hooksPath", outside], self.repo)
        p = self.xv("wall", "install-hook")
        self.assertNotRegex((p.stdout + p.stderr).lower(), r"tracked")

    def test_the_default_hooks_folder_says_nothing_about_tracking(self):
        p = self.xv("wall", "install-hook")
        self.assertNotRegex((p.stdout + p.stderr).lower(), r"tracked")


def read_text(*parts):
    with open(os.path.join(HOME, *parts)) as f:
        return f.read()


def section_of(text, heading):
    m = re.search(r"^## " + re.escape(heading) + r"[^\n]*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    return m.group(1) if m else ""


class InitBriefTest(unittest.TestCase):
    """Scenarios 5 to 9: what the xv-init brief asks and says."""

    def setUp(self):
        self.text = read_text("skills", "xv-init", "SKILL.md")
        self.outsider = read_text("skills", "xv-init", "outsider-read.md")
        self.sharing = section_of(self.text, "5.")

    def test_the_sharing_step_says_where_each_promote_setting_lives(self):
        self.assertIn(".xv/config.yml", self.sharing)
        for key in ("include_name", "name", "description", "stack", "attribution"):
            self.assertIn(key, self.sharing)

    def test_the_sharing_step_says_what_reads_the_settings(self):
        self.assertRegex(self.sharing, r"(?i)xv[ -]promote[^\n]*read|read[^\n]*xv[ -]promote")

    def test_the_sharing_step_gives_an_example_description(self):
        self.assertRegex(self.sharing, r"(?is)description[^\n]*(for example|e\.g\.|such as)[^\n]*[\"`“]")

    def test_the_brief_offers_to_leave_attribution_empty_so_the_drafter_names_itself(self):
        self.assertRegex(self.sharing, r"(?is)offer[^\n]*attribution[^\n]*empty|attribution[^\n]*empty[^\n]*(name|itself)")
        self.assertRegex(self.sharing, r"(?is)empty[^\n]*(names itself|name itself|its own name)")

    def test_the_brief_tells_the_person_to_set_up_before_xv_init(self):
        head = self.text.split("## 1.")[0]
        self.assertRegex(head, r"(?is)seed code")
        self.assertRegex(head, r"(?is)passing test")
        self.assertRegex(head, r"(?is)first commit")
        self.assertRegex(head, r"(?is)(before|then)[^\n]*`xv init`")

    def test_the_brief_says_xv_init_with_no_git_stops(self):
        self.assertRegex(self.text, r"(?is)no git[^\n]*(stop|refus)|(stop|refus)[^\n]*no git|not[^\n]*git repo[^\n]*(stop|refus)")

    def test_the_brief_tells_the_person_to_commit_or_exclude_the_hook_file(self):
        step = section_of(self.text, "7.")
        self.assertIn("core.hooksPath", step)
        self.assertRegex(step, r"(?i)commit[^\n]*(or|,)[^\n]*exclude")

    def test_the_picture_rules_are_in_the_outsider_read_and_the_interview(self):
        for name, text in (("outsider-read", self.outsider), ("SKILL", self.text)):
            low = text.lower()
            self.assertRegex(low, r"forced by the tools|the tools force|tools force", name)
            self.assertRegex(low, r"in the shape", name)
            self.assertRegex(low, r"stale", name)
            self.assertRegex(low, r"issue tracker", name)
            self.assertRegex(low, r"already settled", name)
            self.assertRegex(low, r"real other option|real alternative", name)


class InitChangelogTest(unittest.TestCase):
    def test_changelog_has_an_unreleased_line_for_the_init_fixes(self):
        text = read_text("CHANGELOG.md")
        unreleased = text.split("## Unreleased")[1].split("\n## ")[0]
        for issue in ("#219", "#221", "#76", "#79", "#218", "#222"):
            self.assertIn(issue, unreleased)
        self.assertIn("Sean Kennedy", unreleased)
        self.assertRegex(unreleased, r"xtremevibing\.com")


class TrialRepoTest(RepoCase):
    def setUp(self):
        super().setUp()
        shutil.rmtree(os.path.join(self.repo, ".xv"))
        sh(["git", "commit", "-qam", "no project layer"], self.repo)
        self.inner = os.path.join(self.repo, ".xv")
        self.kept = os.path.join(self.repo, ".git", "xv-trial.git")

    def commit_inside(self):
        sh(["git", "-C", self.inner, "add", "-A"], self.repo)
        sh(["git", "-C", self.inner, "-c", "user.name=t", "-c", "user.email=t@example.com",
            "commit", "-qm", "layer"], self.repo)

    def test_repo_without_trial_is_an_error(self):
        p = self.xv("init", "--repo", check=False)
        self.assertEqual(p.returncode, 2)
        self.assertIn("--repo goes with --trial", p.stderr)

    def test_trial_repo_makes_xv_its_own_uncommitted_repo(self):
        out = json.loads(self.xv("init", "--trial", "--repo").stdout)
        self.assertTrue(os.path.isdir(os.path.join(self.inner, ".git")))
        self.assertEqual(sh(["git", "-C", self.inner, "rev-list", "--all", "--count"], self.repo).stdout.strip(), "0")
        self.assertIn("Commit inside it", out["next"])
        self.assertEqual(sh(["git", "status", "--porcelain"], self.repo).stdout, "")

    def test_adopt_moves_the_trial_repo_aside_and_says_where(self):
        self.xv("init", "--trial", "--repo")
        self.commit_inside()
        sh(["git", "-C", self.inner, "remote", "add", "origin", "git@example.com:me/trial.git"], self.repo)
        out = json.loads(self.xv("init", "--adopt").stdout)
        self.assertEqual(out["trial_repo"], {"moved_to": self.kept, "origin": "git@example.com:me/trial.git"})
        self.assertFalse(os.path.exists(os.path.join(self.inner, ".git")))
        self.assertEqual(sh(["git", "--git-dir", self.kept, "rev-list", "--count", "HEAD"], self.repo).stdout.strip(), "1")
        self.assertIn(".xv/config.yml", sh(["git", "status", "--porcelain", "-uall"], self.repo).stdout)

    def test_adopt_refuses_while_the_trial_repo_has_uncommitted_changes(self):
        self.xv("init", "--trial", "--repo")
        p = self.xv("init", "--adopt", check=False)
        self.assertEqual(p.returncode, 2)
        self.assertIn("not committed there", p.stderr)
        self.assertTrue(os.path.isdir(os.path.join(self.inner, ".git")))

    def test_adopt_will_not_overwrite_an_earlier_trial_repo(self):
        self.xv("init", "--trial", "--repo")
        self.commit_inside()
        os.makedirs(self.kept)
        p = self.xv("init", "--adopt", check=False)
        self.assertEqual(p.returncode, 2)
        self.assertIn("already exists", p.stderr)
        self.assertTrue(os.path.isdir(os.path.join(self.inner, ".git")))


if __name__ == "__main__":
    unittest.main()
