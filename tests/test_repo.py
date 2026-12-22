"""Structure checks for the marketplace. Run: python3 -m unittest discover tests"""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARKET = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
SKILLS = sorted(ROOT.glob("plugins/*/skills/*/SKILL.md"))


class Repo(unittest.TestCase):
    def test_manifests_match_disk(self):
        listed = set()
        for p in MARKET["plugins"]:
            base = ROOT / p["source"]
            own = json.loads((base / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
            for field in ("name", "version", "description"):
                self.assertEqual(own[field], p[field], f"{p['name']}: {field} differs")
            listed |= {(base / s / "SKILL.md").resolve() for s in p["skills"]}
        self.assertEqual(listed, {s.resolve() for s in SKILLS})

    def test_published_counts(self):
        packs, skills = len(MARKET["plugins"]), len(SKILLS)
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn(f"badge/packs-{packs}-", readme)
        self.assertIn(f"badge/skills-{skills}-", readme)
        self.assertIn(f"{skills} skills", MARKET["metadata"]["description"])
        for s in SKILLS:
            self.assertIn(f"`{s.parent.name}`", readme)

    def test_frontmatter(self):
        for s in SKILLS:
            with self.subTest(s.parent.name):
                head = s.read_text(encoding="utf-8").split("---\n")[1]
                name = re.search(r'^name:\s*"?([^"\n]+)"?$', head, re.M).group(1)
                desc = re.search(r"^description:\s*(.+)$", head, re.M).group(1)
                self.assertEqual(name, s.parent.name)
                self.assertLessEqual(len(desc.strip('"')), 1024)

    def test_relative_links_resolve(self):
        for md in ROOT.glob("**/*.md"):
            text = re.sub(r"```.*?```", "", md.read_text(encoding="utf-8"), flags=re.S)
            for target in re.findall(r"\]\(([^)#\s]+)[^)]*\)", text):
                if re.match(r"[a-z]+:", target):
                    continue
                self.assertTrue((md.parent / target).exists(), f"{md.relative_to(ROOT)} -> {target}")


if __name__ == "__main__":
    unittest.main()
