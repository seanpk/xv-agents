import os
import unittest

from helpers import HOME, RepoCase, sh

import boundary


class BoundaryTest(RepoCase):
    def test_a_new_outbound_module_and_route_are_shape_hints(self):
        sh(["git", "apply", os.path.join(HOME, "evals", "setups", "share-with-grocer.patch")], self.repo)
        res = boundary.change(self.repo, "HEAD")
        self.assertEqual(res["modules_added"], ["pantry/grocer"])
        self.assertIn(["pantry/api", "pantry/grocer"], [list(e) for e in res["edges_added"]])
        self.assertEqual(res["outbound_added"], ["pantry/grocer"])
        self.assertEqual(res["surfaces"]["added"], ["/share"])
        self.assertEqual(len(res["shape_hints"]), 4)

    def test_a_message_change_has_no_shape_hints(self):
        sh(["git", "apply", os.path.join(HOME, "evals", "setups", "message-wording.patch")], self.repo)
        self.assertEqual(boundary.change(self.repo, "HEAD")["shape_hints"], [])

    def test_the_whole_repo_picture_names_the_modules(self):
        text = boundary.render_all(self.repo)
        self.assertIn("- pantry/api: pantry/api.py", text)
        self.assertIn("m1 --> m2", text)  # pantry/api -> pantry/store

    def test_a_module_under_a_nested_root_is_named_with_the_root(self):
        config = {"source": {"roots": [".", "app", "app/javascript", "app/javascript/shared"]}}
        names = {p: boundary.module_of(p, config) for p in (
            "app/controllers/a.rb", "app/javascript/controllers/a.js", "config/routes.rb",
            "app/javascript/config/a.js", "app/helpers/a.rb", "app/javascript/helpers/a.js",
            "app/javascript/shared/helpers/a.js", "app/strategies/a.rb", "app/javascript/shared/strategies/a.js")}
        self.assertEqual(len(set(names.values())), len(names))
        self.assertEqual(names["app/javascript/shared/helpers/a.js"], "app/javascript/shared/helpers")
        self.assertEqual(names["config/routes.rb"], "config")  # root "." keeps its names

    def test_a_file_directly_under_a_nested_root(self):
        config = {"source": {"roots": [".", "app"]}}
        self.assertEqual(boundary.module_of("app/foo.rb", config), "app/foo")
        self.assertEqual(boundary.module_of("app/index.js", config), "app")
        self.assertEqual(boundary.module_of("top.py", config), "top")

    def test_an_import_between_same_named_folders_is_an_edge(self):
        config = {"source": {"roots": [".", "app", "app/javascript"]}}
        files = {"app/controllers/a.rb": "require_relative '../javascript/controllers/b'\n",
                 "app/javascript/controllers/b.rb": "x = 1\n"}
        g = boundary.graph(files.get, list(files), config)
        self.assertEqual(g["edges"], [("app/controllers", "app/javascript/controllers")])


SHEBANG_CONFIG = {"source": {"roots": ["bin"], "exclude": []}, "tests": {"paths": ["tests/**"]}}


class ShebangModuleTest(RepoCase):
    """An executable with a Python shebang and no .py ending is a module in graph and change, as in whole."""

    fixture = False

    def put(self, rel, text, mode=0o644):
        path = os.path.join(self.repo, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)
        os.chmod(path, mode)

    def commit(self, msg):
        sh(["git", "add", "-A"], self.repo)
        sh(["git", "commit", "-qm", msg], self.repo)
        return sh(["git", "rev-parse", "HEAD"], self.repo).stdout.strip()

    def script_repo(self, mode=0o755, shebang="#!/usr/bin/env python3\n"):
        self.put("bin/helper.py", "X = 1\n")
        self.put("bin/mytool", shebang + "import helper\nprint(helper.X)\n", mode)

    @staticmethod
    def named(items, part):
        return [i for i in items if part in (i if isinstance(i, str) else i[0])]

    def test_graph_has_the_script_as_a_node_with_its_import_edge(self):
        self.script_repo()
        self.commit("base")
        g = boundary.whole(self.repo, SHEBANG_CONFIG)["graph"]
        self.assertTrue(self.named(g["modules"], "mytool"), g)
        self.assertTrue(any("mytool" in a and "helper" in b for a, b in g["edges"]), g["edges"])

    def test_change_counts_an_edited_script_as_touched(self):
        self.script_repo()
        base = self.commit("base")
        self.put("bin/mytool", "#!/usr/bin/env python3\nimport helper\nprint('edited')\n", 0o755)
        self.commit("edit the script")
        res = boundary.change(self.repo, base, SHEBANG_CONFIG)
        self.assertTrue(self.named(res["touched"], "mytool"), res["touched"])
        self.assertTrue(self.named(res["after"]["modules"], "mytool"), res["after"])

    def test_change_sees_a_new_script_and_its_edge(self):
        self.put("bin/helper.py", "X = 1\n")
        base = self.commit("base")
        self.script_repo()
        self.commit("add the script")
        res = boundary.change(self.repo, base, SHEBANG_CONFIG)
        self.assertTrue(self.named(res["modules_added"], "mytool"), res["modules_added"])
        self.assertTrue(any("mytool" in a and "helper" in b for a, b in res["edges_added"]), res["edges_added"])

    def test_change_sees_a_removed_script_in_the_base(self):
        self.script_repo()
        base = self.commit("base")
        sh(["git", "rm", "-q", "bin/mytool"], self.repo)
        self.commit("remove the script")
        res = boundary.change(self.repo, base, SHEBANG_CONFIG)
        self.assertTrue(self.named(res["modules_removed"], "mytool"), res["modules_removed"])
        self.assertTrue(any("mytool" in a and "helper" in b for a, b in res["edges_removed"]), res["edges_removed"])

    def test_a_script_that_cannot_run_is_not_a_node(self):
        self.script_repo(mode=0o644)
        base = self.commit("base")
        self.put("bin/mytool", "#!/usr/bin/env python3\nimport helper\nprint('edited')\n", 0o644)
        self.commit("edit")
        g = boundary.whole(self.repo, SHEBANG_CONFIG)["graph"]
        res = boundary.change(self.repo, base, SHEBANG_CONFIG)
        self.assertFalse(self.named(g["modules"], "mytool"), g)
        self.assertFalse(self.named(res["touched"], "mytool"), res["touched"])

    def test_a_script_whose_shebang_names_another_language_is_not_a_node(self):
        self.script_repo(shebang="#!/bin/sh\n")
        base = self.commit("base")
        self.put("bin/mytool", "#!/bin/sh\necho edited\n", 0o755)
        self.commit("edit")
        g = boundary.whole(self.repo, SHEBANG_CONFIG)["graph"]
        res = boundary.change(self.repo, base, SHEBANG_CONFIG)
        self.assertFalse(self.named(g["modules"], "mytool"), g)
        self.assertFalse(self.named(res["touched"], "mytool"), res["touched"])


if __name__ == "__main__":
    unittest.main()
