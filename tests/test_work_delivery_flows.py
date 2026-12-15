import copy
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FLOWS = ROOT / "usw/flows"
NAMES = ("human-guided-work", "autonomous-team-work")
RUNNER = ROOT / "skills/usw-run-flow/scripts/run_flow.py"


class WorkDeliveryFlowsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.project = Path(self.temp.name).resolve()
        (self.project / "src").mkdir()
        self.manifest = {"role": "developer", "scope": ["src"], "references": []}
        for kind in ("intent", "contract", "environment", "authority"):
            path = self.project / f"{kind}.md"
            path.write_text(kind, encoding="utf-8")
            self.manifest["references"].append({
                "kind": kind, "path": path.name,
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            })

    def guard(self, manifest=None, *args, script=None):
        script = script or FLOWS / NAMES[0] / "scripts/check_context.py"
        result = subprocess.run(
            [sys.executable, str(script), str(self.project), "--role", "developer", *args],
            input=json.dumps(self.manifest if manifest is None else manifest),
            capture_output=True, text=True, check=False,
        )
        self.assertTrue(script.is_file(), "Пакетный guard отсутствует")
        return result, json.loads(result.stdout)

    def snapshot(self):
        return {str(p.relative_to(self.project)): p.read_bytes()
                for p in self.project.rglob("*") if p.is_file()}

    def test_current_context_allows_declared_new_target_without_writing(self):
        before = self.snapshot()
        result, data = self.guard(None, "--target", "src/new.py")
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertTrue(data["ok"])
        self.assertEqual(before, self.snapshot())

    def test_each_stale_reference_blocks_even_with_unchanged_product(self):
        for reference in self.manifest["references"]:
            with self.subTest(kind=reference["kind"]):
                path = self.project / reference["path"]
                old = path.read_bytes()
                path.write_bytes(old + b" updated")
                before = self.snapshot()
                result, data = self.guard()
                self.assertNotEqual(0, result.returncode)
                self.assertEqual("stale_reference", data["error"])
                self.assertEqual(before, self.snapshot())
                path.write_bytes(old)

    def test_invalid_context_is_json_even_with_a_restricted_output_encoding(self):
        for name in NAMES:
            with self.subTest(name=name):
                result = subprocess.run(
                    [sys.executable, FLOWS / name / "scripts/check_context.py",
                     self.project, "--role", "developer"],
                    env={**os.environ, "PYTHONIOENCODING": "cp1252"},
                    input=b"{}", capture_output=True,
                )
                self.assertEqual(1, result.returncode)
                self.assertEqual("invalid_context", json.loads(result.stdout)["error"])

    def test_missing_or_malformed_context_and_wrong_role_are_rejected(self):
        cases = [[], {}, {**self.manifest, "role": "tester"},
                 {**self.manifest, "scope": []},
                 {**self.manifest, "scope": ["."]},
                 {**self.manifest, "references": self.manifest["references"][:-1]}]
        missing = copy.deepcopy(self.manifest)
        missing["references"][0]["path"] = "missing.md"
        cases.append(missing)
        malformed = copy.deepcopy(self.manifest)
        malformed["references"][0]["sha256"] = "not-a-hash"
        cases.append(malformed)
        for manifest in cases:
            with self.subTest(manifest=manifest):
                before = self.snapshot()
                result, data = self.guard(manifest)
                self.assertNotEqual(0, result.returncode)
                self.assertFalse(data["ok"])
                self.assertEqual(before, self.snapshot())

    def test_scope_prefix_traversal_and_symlink_targets_are_rejected(self):
        (self.project / "src/alias").symlink_to(self.project, target_is_directory=True)
        for target in ("src-other/file", "../escape", "/tmp/escape", "src/../file",
                       "src/alias/intent.md", "src\\file", "C:/file", ".git/config"):
            with self.subTest(target=target):
                before = self.snapshot()
                result, data = self.guard(None, "--target", target)
                self.assertNotEqual(0, result.returncode)
                self.assertFalse(data["ok"])
                self.assertEqual(before, self.snapshot())

    def test_symlink_reference_does_not_become_a_trusted_input(self):
        (self.project / "alias.md").symlink_to(self.project / "intent.md")
        self.manifest["references"][0]["path"] = "alias.md"
        result, data = self.guard()
        self.assertNotEqual(0, result.returncode)
        self.assertEqual("unsafe_path", data["error"])

    def test_each_package_can_be_copied_alone_and_resolved_in_custom_root(self):
        for name in NAMES:
            with self.subTest(name=name):
                package = self.project / "workflows" / name
                shutil.copytree(FLOWS / name, package)
                (self.project / "usw.yaml").write_text(
                    "schema_version: 1\nflows:\n  root: workflows\n", encoding="utf-8")
                result = subprocess.run(
                    [sys.executable, str(RUNNER), "resolve", str(self.project),
                     str(self.project / "workflows"), name, "Требование пользователя", "--origin", "shared"],
                    capture_output=True, text=True, check=False,
                )
                self.assertEqual(0, result.returncode, result.stdout + result.stderr)
                data = json.loads(result.stdout)
                self.assertEqual(str(package), data["flow_directory"])
                self.assertEqual((package / "FLOW.md").read_bytes().decode("utf-8"), data["markdown"])
                self.assertFalse((self.project / ".usw/HANDOFF.md").exists())
                result, _ = self.guard(script=package / "scripts/check_context.py")
                self.assertEqual(0, result.returncode)

    def test_shared_resources_and_stable_flow_contracts(self):
        for resource in ("protocol.md", "scripts/check_context.py"):
            self.assertEqual(*[(FLOWS / name / resource).read_bytes() for name in NAMES])
        for name in NAMES:
            text = (FLOWS / name / "FLOW.md").read_text(encoding="utf-8")
            for token in (f"name: {name}", "protocol.md", "scripts/check_context.py",
                          "decision_required", "blocked", "handoff: false"):
                self.assertIn(token, text)
        human = (FLOWS / NAMES[0] / "FLOW.md").read_text(encoding="utf-8")
        team = (FLOWS / NAMES[1] / "FLOW.md").read_text(encoding="utf-8")
        self.assertIn("approve", human)
        self.assertIn("HUMAN", team)
        self.assertIn("наблюдател", team.lower())


if __name__ == "__main__":
    unittest.main()
