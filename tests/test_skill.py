import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.bundle import ROOT, OUTPUT, render
from scripts.plan import plan


class Distribution(unittest.TestCase):
    def test_portable(self):
        body = render()
        self.assertEqual(OUTPUT.read_text(encoding="utf-8"), body)
        self.assertNotIn("](rules/", body)
        self.assertNotIn("scripts/", body)
        for source in (ROOT / "rules").glob("*.md"):
            self.assertIn(source.read_text(encoding="utf-8").strip(), body)

    def test_rules(self):
        rows = [row for row in render().splitlines() if row.startswith("| FE-")]
        self.assertEqual(len(rows), 24)
        seen = set()
        for row in rows:
            key, grade, check, verify = map(str.strip, row.strip("|").split("|"))
            self.assertRegex(key, r"^FE-[A-Z0-9]+-\d{3}$")
            self.assertNotIn(key, seen)
            seen.add(key)
            self.assertRegex(grade, r"^(强制|推荐) P[0-3]$")
            self.assertTrue(check and verify)
        example = (ROOT / "examples/review.md").read_text(encoding="utf-8")
        self.assertIn("FE-ASYNC-001", example)
        self.assertTrue(set(re.findall(r"FE-[A-Z0-9]+-\d{3}", example)) <= seen)


class Snapshots(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.git("init", "-q")
        self.path = self.root / "A [1] 搜索.vue"
        self.path.write_text("initial\ntrackOld()\n", encoding="utf-8")
        (self.root / "gone.js").write_text("socket.send()\n")
        self.save()
        self.path.write_text("initial\nawait lookup()\ntrackNew('PRIVATE_EXAMPLE')\n")
        (self.root / "gone.js").unlink()
        (self.root / "form.js").write_text("export const ok = true\n")
        self.save()
        self.path.write_text("notInSnapshot()\n")

    def git(self, *args):
        subprocess.run(["git", "-c", "user.name=Example", "-c", "user.email=test@example.org",
                        "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null",
                        *args], cwd=self.root, check=True)

    def save(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "sample")

    def test_review(self):
        data = plan(self.root, "HEAD^", "HEAD")
        files = {f["path"]: f for f in data["files"]}
        self.assertEqual(set(files), {self.path.name, "form.js", "gone.js"})
        self.assertEqual(files[self.path.name]["rules"], ["core", "vue", "interaction"])
        self.assertEqual(files[self.path.name]["signals"]["FE-TRACK"], {"base": [2], "head": [3]})
        self.assertEqual(files["gone.js"]["signals"]["FE-WS"], {"base": [1]})
        self.assertNotIn("PRIVATE_EXAMPLE", json.dumps(data))

    def test_empty(self):
        self.assertEqual(plan(self.root, "HEAD", "HEAD")["files"], [])
