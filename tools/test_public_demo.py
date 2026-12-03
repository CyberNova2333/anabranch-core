#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only; Anabranch Core additional terms apply.
"""Contract tests for real Java fixture results and publication boundaries."""
import copy
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
sys.dont_write_bytecode = True
import public_demo as demo


class PublicDemoTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix="anabranch-demo-tests-")
        cls.base = Path(cls.temp.name)
        cls.out = cls.base / "site"
        cls.result = demo.build(cls.out)
        cls.sha = cls.result["sourceCommit"]
        cls.trace = json.loads((cls.out / "traces.json").read_bytes())

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def clone(self, name):
        target = self.base / name
        shutil.copytree(self.out, target)
        return target

    def test_real_java_choices(self):
        runs = {item["id"]: item["runs"] for item in self.trace["scenarios"]}
        self.assertEqual([f["output"]["source"] for f in runs["cold-start"]["fastestFirst"]], list("ABAABC"))
        self.assertEqual([f["output"]["source"] for f in runs["sample-speed"]["fastestFirst"]], list("ABABCA"))
        for scene in ["cold-start", "sample-speed"]:
            self.assertEqual([f["output"]["source"] for f in runs[scene]["weighted"]], list("AAABBC"))

    def test_java_failure_decisions_and_explicit_filter(self):
        for frames in self.trace["scenarios"][2]["runs"].values():
            self.assertEqual([f["output"]["decision"] for f in frames[:3]], ["RETRY_SAME", "SWITCH_SOURCE", "DISABLE_SOURCE"])
            self.assertEqual([f["attempt"] for f in frames[:3]], [1, 2, 3])
            self.assertEqual(frames[-1]["output"]["source"], "B")
            self.assertTrue(frames[-1]["inputs"][0]["disabled"])
            self.assertFalse(frames[-1]["inputs"][0]["candidate"])

    def test_stats_snapshots_are_independent(self):
        frames = self.trace["scenarios"][0]["runs"]["fastestFirst"]
        self.assertEqual([s["inFlight"] for s in frames[0]["inputs"]], [0, 0, 0])
        self.assertEqual([s["inFlight"] for s in frames[1]["inputs"]], [1, 0, 0])
        self.assertEqual([s["inFlight"] for s in frames[2]["inputs"]], [1, 1, 0])
        self.assertEqual([s["inFlight"] for s in frames[-1]["inputs"]], [3, 2, 0])

    def test_generator_is_byte_deterministic(self):
        self.assertEqual(demo.trace_bytes(), (self.out / "traces.json").read_bytes())

    def test_complete_original_licenses_and_sources(self):
        for name in demo.LICENSES:
            self.assertEqual((self.out / "licenses" / name).read_bytes(), (demo.ROOT / name).read_bytes())
        for name in demo.CORE:
            self.assertEqual((self.out / "source" / name).read_bytes(), (demo.ROOT / "src/io/anabranch" / name).read_bytes())

    def test_valid_complete_artifact(self):
        self.assertTrue(demo.verify(self.out, self.sha)["ok"])
        self.assertEqual(set(demo.doc_routes()), set(p for p in demo.expected_files() if p.startswith(("docs/", "api-reference/", "en/docs/", "en/api-reference/", "diagrams/"))))

    def test_extra_file_rejected(self):
        target = self.clone("extra")
        (target / "unexpected.txt").write_text("not approved")
        with self.assertRaisesRegex(ValueError, "allowlist"):
            demo.verify(target, self.sha)

    def test_missing_license_rejected(self):
        target = self.clone("missing")
        (target / "licenses/LICENSE").unlink()
        with self.assertRaisesRegex(ValueError, "allowlist"):
            demo.verify(target, self.sha)

    def test_modified_payload_rejected(self):
        target = self.clone("changed")
        (target / "assets/replay.js").write_text("alert('changed')")
        with self.assertRaisesRegex(ValueError, "bytes mismatch"):
            demo.verify(target, self.sha)

    def test_manifest_duplicate_rejected(self):
        target = self.clone("duplicate")
        path = target / "publication-files.json"
        manifest = json.loads(path.read_bytes())
        manifest["files"].append(manifest["files"][0])
        path.write_bytes(demo.json_bytes(manifest))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            demo.verify(target, self.sha)


    def rehash_manifest(self, target):
        path = target / "publication-files.json"
        data = json.loads(path.read_bytes())
        for entry in data["files"]:
            payload = (target / entry["path"]).read_bytes()
            entry["bytes"] = len(payload)
            entry["sha256"] = demo.sha(payload)
        path.write_bytes(demo.json_bytes(data))

    def test_rehashed_payload_still_requires_actual_source_and_fixed_pages(self):
        cases = [("CNAME", "other.example.test\\n"), ("assets/replay.js", "// substituted script\\n"),
                 ("source/Policy.java", "// substituted policy\\n"),
                 ("index.html", "<h1>Substituted page</h1>"),
                 ("en/index.html", "<h1>Substituted English page</h1>"),
                 ("404.html", "<h1>Substituted fallback</h1>"), (".nojekyll", "extra")]
        for index, (rel, content) in enumerate(cases):
            with self.subTest(path=rel):
                target = self.clone("rehashed-" + str(index))
                (target / rel).write_text(content)
                self.rehash_manifest(target)
                with self.assertRaisesRegex(ValueError, "Fixed publication|match source|template mismatch"):
                    demo.verify(target, self.sha)

    def test_rehashed_trace_receipt_and_pages_cannot_forge_a_java_choice(self):
        target = self.clone("forged-java")
        trace = copy.deepcopy(self.trace)
        trace["scenarios"][0]["runs"]["fastestFirst"][0]["output"]["source"] = "B"
        payload = demo.json_bytes(trace)
        (target / "traces.json").write_bytes(payload)
        receipt = json.loads((target / "demo-info.json").read_bytes())
        receipt["traceSha256"] = demo.sha(payload)
        receipt["traceBytes"] = len(payload)
        (target / "demo-info.json").write_bytes(demo.json_bytes(receipt))
        for lang, rel in [("zh", "index.html"), ("en", "en/index.html")]:
            (target / rel).write_text(demo.render_page(lang, receipt))
        self.rehash_manifest(target)
        with self.assertRaisesRegex(ValueError, "actual Java output"):
            demo.verify(target, self.sha)

    def test_wrong_commit_rejected(self):
        with self.assertRaisesRegex(ValueError, "identity"):
            demo.verify(self.out, "0" * 40)
        with self.assertRaisesRegex(ValueError, "Exact source SHA"):
            demo.verify(self.out, "main")

    def test_symlink_rejected(self):
        target = self.clone("symlink")
        (target / "assets/replay.js").unlink()
        (target / "assets/replay.js").symlink_to(self.out / "assets/replay.js")
        with self.assertRaisesRegex(ValueError, "Symbolic"):
            demo.verify(target, self.sha)

    def test_local_artifact_cannot_claim_publication(self):
        with self.assertRaisesRegex(ValueError, "Not a publication"):
            demo.verify(self.out, self.sha, require_publication=True)

    def test_builder_refuses_existing_or_source_output(self):
        with self.assertRaisesRegex(ValueError, "new directory outside"):
            demo.build(self.out)
        with self.assertRaisesRegex(ValueError, "new directory outside"):
            demo.build(demo.ROOT / "demo-output")

    def test_runtime_boundary_and_no_js_fallback(self):
        info = json.loads((self.out / "demo-info.json").read_bytes())
        for key in ["transferPerformed", "tlsTested", "downloadTested", "throughputMeasured"]:
            self.assertIs(info[key], False)
        for path, language in [("index.html", "zh-CN"), ("en/index.html", "en")]:
            page = (self.out / path).read_text()
            self.assertIn('lang="' + language + '"', page)
            self.assertIn("<noscript>", page)
            self.assertIn(info["traceSha256"], page)
            self.assertNotIn("@@", page)
            self.assertIn("script-src &#x27;self&#x27;", page)
        js = (self.out / "assets/replay.js").read_text()
        self.assertEqual(re.findall(r"fetch\(([^,]+)", js), ["'/traces.json'"])
        for forbidden in ["WebSocket", "XMLHttpRequest", "navigator.sendBeacon", "serviceWorker", "localStorage", "sessionStorage"]:
            self.assertNotIn(forbidden, js)

    def test_redirect_runs_fixed_target_and_retains_query_hash(self):
        cases = [{"target": target, "page": (self.out / rel).read_text()} for rel, target in demo.doc_routes().items()]
        script = """
const vm = require('node:vm'); const assert = require('node:assert/strict');
let input = ''; process.stdin.on('data', chunk => input += chunk); process.stdin.on('end', () => {
  for (const item of JSON.parse(input)) {
    const code = item.page.match(/<script>([\\s\\S]*?)<\\/script>/)[1];
    const link = {}; let destination;
    const search = '?next=https%3A%2F%2Fevil.invalid%2F&x=%22%3Cscript%3E';
    const hash = '#query%2Fone';
    vm.runInNewContext(code, {URL, document:{getElementById:()=>link},
      location:{search,hash,replace:url=>destination=url}});
    const actual = new URL(destination), expected = new URL(item.target);
    assert.equal(actual.origin, expected.origin); assert.equal(actual.pathname, expected.pathname);
    assert.equal(actual.search, search); assert.equal(actual.hash, hash); assert.equal(link.href, destination);
    assert.ok(item.page.includes('rel="canonical" href="' + item.target + '"'));
    assert.ok(item.page.includes('<noscript>'));
  }
  console.log(JSON.stringify({redirects:JSON.parse(input).length,ok:true}));
});
"""
        run = subprocess.run(["node", "-e", script], input=json.dumps(cases), text=True, capture_output=True, timeout=20)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertGreater(json.loads(run.stdout)["redirects"], 20)


if __name__ == "__main__":
    unittest.main(verbosity=2)
