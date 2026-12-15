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
        self.assertEqual(len(rows), 240)
        seen = set()
        for row in rows:
            key, grade, check, verify, source = map(str.strip, row.strip("|").split("|"))
            self.assertRegex(key, r"^FE-[A-Z0-9]+-\d{3}$")
            self.assertNotIn(key, seen)
            seen.add(key)
            self.assertRegex(grade, r"^(强制|推荐) P[0-3]$")
            self.assertTrue(check and verify and source)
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
        self.assertEqual(files[self.path.name]["rules"], ["core", "vue", "async", "tracking"])
        self.assertEqual(files[self.path.name]["signals"]["FE-TRACK"], {"base": [2], "head": [3]})
        self.assertEqual(files["gone.js"]["signals"]["FE-WS"], {"base": [1]})
        self.assertNotIn("PRIVATE_EXAMPLE", json.dumps(data))

    def test_empty(self):
        self.assertEqual(plan(self.root, "HEAD", "HEAD")["files"], [])

    def test_policy(self):
        policy_file = self.root / "review.toml"
        policy_file.write_text("""
disabled = ["FE-TRACK-001"]
exclude = ["**/gone.js"]
[severity]
FE-JS-001 = "P2"
[[rule]]
id = "TEAM-UI-001"
paths = ["**/*.vue"]
grade = "强制"
severity = "P1"
source = "Example"
check = "Keep draft"
verify = "Close and reopen"
""", encoding="utf-8")
        data = plan(self.root, "HEAD^", "HEAD", policy_file, details=True)
        self.assertEqual(data["excluded"], ["gone.js"])
        self.assertEqual(data["catalog"]["FE-JS-001"]["severity"], "P2")
        self.assertNotIn("FE-TRACK-001", data["catalog"])
        self.assertEqual([f["path"] for f in data["files"] if "TEAM-UI-001" in f["ids"]],
                         [self.path.name])

    def test_invalid_policy(self):
        for body in ['disabled=["FE-FAKE-000"]', 'disabled="bad"', '[[rule]]',
                     '[severity]\nFE-JS-001 = "unknown"', 'typo = true']:
            path = self.root / "config.toml"
            path.write_text(body)
            with self.assertRaises(ValueError):
                plan(self.root, "HEAD^", "HEAD", path)

    def test_mixed_packages(self):
        for package in ["react", "vue"]:
            folder = self.root / package
            folder.mkdir()
            (folder / "package.json").write_text(json.dumps({"dependencies": {package: "1"}}))
            (folder / "Widget.tsx").write_text("export const Widget = () => <b />")
        component = self.root / "vue/Item.vue"
        component.write_text('<script lang="ts" setup>\nconst count = 0\n</script>')
        self.save()
        data = plan(self.root, "HEAD~2", "HEAD")
        routes = {f["path"]: f["rules"] for f in data["files"]}
        self.assertIn("react", routes["react/Widget.tsx"])
        self.assertNotIn("react", routes["vue/Widget.tsx"])
        component.write_text(component.read_text().replace("0", "1"))
        self.save()
        self.assertIn("typescript", plan(self.root, "HEAD^", "HEAD")["files"][0]["rules"])

    @unittest.skipUnless((ROOT / "lint/node_modules/eslint").exists(), "optional lint tools")
    def test_lint_controls(self):
        samples = {
            "ok.js": "function price(cost) { return cost }",
            "bad.js": "function price() { return missingCost }",
            "bad.vue": '<template><p v-if="row.ok" v-for="row in rows">{{row}}</p></template>',
            "ok.vue": '<template><p v-for="row in rows" :key="row.id">{{row}}</p></template>',
            "ok.css": ".a { color: red }",
            "bad.css": ".a { color: red; color: red }",
            "bad.tsx": "import {useState} from 'react'; export function App({flag}: {flag:boolean}) { if (flag) useState(1); return <div/> }",
            "ok.tsx": "import {useState} from 'react'; export function App() { useState(1); return <div/> }",
            "ok.ts": "export const value: number = 42",
            "bad.ts": "export const value = (num:number) => num === NaN",
        }
        for name, code in samples.items():
            (self.root / name).write_text(code)
        self.save()
        data = plan(self.root, "HEAD^", "HEAD")
        run = subprocess.run(["node", str(ROOT / "lint/check.mjs"), str(self.root)],
                             text=True, input=json.dumps(data), capture_output=True)
        self.assertEqual(run.returncode, 0, run.stderr + run.stdout)
        result = json.loads(run.stdout)
        hits = {(f["path"], f["id"]) for f in result["candidates"]}
        self.assertEqual(hits, {("bad.js", "FE-JS-001"), ("bad.vue", "FE-VUE-021"),
                                ("bad.css", "FE-CSS-005"), ("bad.tsx", "FE-REACT-001"),
                                ("bad.ts", "FE-JS-010")})
        self.assertTrue(all(f["changed"] for f in result["candidates"]))


class Coverage(unittest.TestCase):
    def test_sources_and_routes(self):
        from scripts.policy import catalog
        sources = (ROOT / "references/f2e.md").read_text(encoding="utf-8")
        anchors = re.findall(r"\]\((https://github.com/alibaba/f2e-spec/blob/[a-f0-9]{40}/[^)]+#L\d+)\)", sources)
        self.assertEqual(len(set(anchors)), 255)
        self.assertEqual(len(anchors), 255)
        self.assertEqual(len(re.findall(r" · L\d+ \| ", render())), 255)
        entry = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        counts = dict(re.findall(r"\]\(rules/(\w+)\.md\) \| (\d+) \|", entry))
        self.assertEqual(len(counts), 16)
        for group, n in counts.items():
            self.assertEqual(sum(v["group"] == group for v in catalog().values()), int(n))

    def test_scoring(self):
        from scripts.evaluate import cases, score
        from scripts.policy import catalog
        truth = cases()
        self.assertEqual(len(truth), 16)
        for _, ids in truth.values():
            self.assertLessEqual(ids, catalog().keys())
        output = {k: sorted(ids) for k, (_, ids) in truth.items()}
        self.assertEqual(score(output)["recall"], 1)
        output["C01"] = []
        output["C02"] = ["FE-JS-001", "FE-JS-001"]
        result = score(output)
        self.assertEqual([result[k] for k in ("fp", "fn", "duplicates")], [1, 1, 1])
        self.assertEqual(result["negative_case_fpr"], 1 / 8)
        with self.assertRaises(ValueError):
            score({})
