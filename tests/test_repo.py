"""Structure tests: marketplace, plugin manifests, skills, and repository hygiene."""
import glob
import json
import os
import re
import subprocess
import unittest


def read(path, **kw):
    with open(path, **kw) as f:
        return f.read()


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def plugins():
    return sorted(os.path.dirname(os.path.dirname(p)) for p in glob.glob(os.path.join(ROOT, "*", ".codex-plugin", "plugin.json")))


class RepoTests(unittest.TestCase):
    def test_marketplace_lists_every_plugin(self):
        market = json.loads(read(os.path.join(ROOT, ".agents", "plugins", "marketplace.json")))
        self.assertEqual(market["name"], "boost-agents")
        listed = {}
        for entry in market["plugins"]:
            path = os.path.normpath(os.path.join(ROOT, entry["source"]["path"]))
            self.assertTrue(os.path.isdir(path), entry)
            listed[path] = entry["name"]
        self.assertEqual(sorted(listed), plugins(), "every plugin folder must be in the marketplace, and only those")
        for path, name in listed.items():
            self.assertEqual(name, os.path.basename(path))

    def test_plugin_manifests(self):
        for plugin in plugins():
            name = os.path.basename(plugin)
            m = json.loads(read(os.path.join(plugin, ".codex-plugin", "plugin.json")))
            self.assertEqual(m["name"], name)
            self.assertRegex(name, r"^[a-z][a-z0-9\-]*$")
            self.assertRegex(m["version"], r"^\d+\.\d+\.\d+$")
            self.assertTrue(os.path.isdir(os.path.join(plugin, m["skills"])))
            hooks = json.loads(read(os.path.join(plugin, m["hooks"])))
            for group in hooks["hooks"]["Stop"]:
                for h in group["hooks"]:
                    self.assertIn("${PLUGIN_ROOT}", h["command"])
                    script = re.search(r'\$\{PLUGIN_ROOT\}/([^"\s]+)', h["command"]).group(1)
                    self.assertTrue(os.path.isfile(os.path.join(plugin, script)), script)
                    harness = re.search(r"--harness (\w+)", h["command"])
                    self.assertTrue(harness and os.path.isdir(os.path.join(plugin, "models", harness.group(1))), h["command"])
            for doc in ("README.md", "CHANGELOG.md"):
                self.assertTrue(os.path.isfile(os.path.join(plugin, doc)), f"{name}/{doc}")
            self.assertIn(m["version"].split(".")[0] + ".", read(os.path.join(plugin, "CHANGELOG.md")))

    def test_skills_are_named_boost(self):
        for plugin in plugins():
            skills = glob.glob(os.path.join(plugin, "skills", "*", "SKILL.md"))
            self.assertEqual(len(skills), 1)
            head = read(skills[0]).split("---")[1]
            self.assertRegex(head, r"(?m)^name: boost$")
            self.assertRegex(head, r"(?m)^description: .{40,}")
            text = read(skills[0])
            for link in re.findall(r"\]\(([^)#]+)\)", text):
                if not link.startswith("http"):
                    self.assertTrue(os.path.exists(os.path.join(os.path.dirname(skills[0]), link)), link)

    def test_skill_display_name_matches_plugin(self):
        """The Codex app labels a plugin skill "<plugin>: <skill>" unless the skill declares the
        same display name as the plugin, as OpenAI's own plugins do."""
        for plugin in plugins():
            shown = json.loads(read(os.path.join(plugin, ".codex-plugin", "plugin.json")))["interface"]["displayName"]
            for yaml in glob.glob(os.path.join(plugin, "skills", "*", "agents", "openai.yaml")) or [None]:
                self.assertIsNotNone(yaml, f"{plugin}: add skills/<skill>/agents/openai.yaml")
                self.assertRegex(read(yaml), r'(?m)^  display_name: "%s"$' % re.escape(shown))

    def test_skill_keeps_state_outside_the_plugin(self):
        """Codex approves plugin hooks against the plugin's contents; the skill must not write inside it."""
        for plugin in plugins():
            text = read(glob.glob(os.path.join(plugin, "skills", "*", "SKILL.md"))[0])
            self.assertIn("~/.agents/boost/lessons.md", text)

    def test_relative_markdown_links_resolve(self):
        for md in glob.glob(os.path.join(ROOT, "**", "*.md"), recursive=True):
            if "/bench/sets/" in md or "/bench/runs/" in md:
                continue
            for link in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", read(md)):
                if re.match(r"[a-z]+:", link):
                    continue
                self.assertTrue(os.path.exists(os.path.normpath(os.path.join(os.path.dirname(md), link))),
                                f"{os.path.relpath(md, ROOT)} -> {link}")

    def test_no_private_paths_or_run_output(self):
        tracked = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"], cwd=ROOT,
                                 capture_output=True, text=True).stdout.split()
        self.assertFalse([f for f in tracked if f.startswith("bench/runs/")])
        pattern = re.compile(r"/Users/[A-Za-z]|/home/[a-z]+/")
        hits = []
        for f in tracked:
            if f.endswith((".png", ".db", ".sqlite", ".gz", ".zip")) or f == "tests/test_repo.py":
                continue
            try:
                if pattern.search(read(os.path.join(ROOT, f), errors="ignore")):
                    hits.append(f)
            except (IsADirectoryError, FileNotFoundError):
                pass
        self.assertEqual(hits, [], "files contain user home paths")


if __name__ == "__main__":
    unittest.main()
