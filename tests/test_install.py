import base64
from collections import Counter
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).parents[1]
INSTALL = ROOT / "install.sh"


@unittest.skipIf(
    os.name == "nt",
    "install.sh is a POSIX shell script; Windows installs through the agent's "
    "own extension or plugin manager instead",
)
class InstallTests(unittest.TestCase):
    SKILL_NAMES = (
        "usw-initialize-project",
        "usw-manage-handoff",
        "usw-create-flow",
        "usw-run-flow",
        "usw-find-flow",
        "usw-assess-flow",
    )
    COMMAND_NAMES = (
        "usw-init.md",
        "usw-handoff.md",
        "usw-resume.md",
        "usw-reviewer-llm-critic.md",
        "usw-find-flow.md",
        "usw-assess-flow.md",
        "usw-scout.md",
        "usw-hypothesis-checker.md",
        "usw-bounded-implementer.md",
        "usw-coverage-checker.md",
    )

    def run_install(self, home: Path, *args: str, install=INSTALL, env_extra=None) -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        env["HOME"] = str(home)
        env.pop("QWEN_HOME", None)
        env.pop("CODEX_HOME", None)
        env.pop("CLAUDE_HOME", None)
        env.update(env_extra or {})
        return subprocess.run(
            [str(install), *args],
            cwd=ROOT,
            env=env,
            text=True,
            capture_output=True,
            check=False,
        )

    def fixture(self, directory: Path) -> Path:
        source = directory / "source"
        source.mkdir()
        shutil.copy2(INSTALL, source / "install.sh")
        shutil.copytree(ROOT / "skills", source / "skills", ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo"))
        shutil.copytree(ROOT / "commands", source / "commands")
        return source

    def tree(self, path):
        def entry(p):
            if p.is_symlink():
                return ("link", os.readlink(p))
            if p.is_dir():
                return ("directory", None)
            return ("file", p.read_bytes())
        return {p.relative_to(path).as_posix(): entry(p) for p in (path, *path.rglob("*"))}

    def record_c01(self, name, home, args, overrides, before, result):
        evidence_dir = os.environ.get("USW_C01_EVIDENCE_DIR")
        if not evidence_dir:
            return
        def manifest(tree):
            return {path: [kind, base64.b64encode(value).decode("ascii")
                           if isinstance(value, bytes) else value]
                    for path, (kind, value) in sorted(tree.items())}
        data = {
            "command": [str(home.parent / "source/install.sh"), *args],
            "cwd": str(ROOT),
            "installer_sha256": hashlib.sha256((home.parent / "source/install.sh").read_bytes()).hexdigest(),
            "sandbox_home": str(home),
            "environment": {"HOME": str(home), **overrides},
            "before": manifest(before), "after": manifest(self.tree(home)),
            "exit": result.returncode, "stdout": result.stdout, "stderr": result.stderr,
        }
        (Path(evidence_dir) / (name + ".json")).write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

    def test_installation_source_contract_tokens(self):
        relative = "specs/component-installation/spec.md"
        delta = ROOT / "openspec/changes/protect-installation-sources" / relative
        spec = (delta if delta.exists() else ROOT / "openspec" / relative).read_text(encoding="utf-8")
        for token in ("install.sh", "--force", "QWEN_HOME", "init_usw.py", "safe_access.py",
                      "run_flow.py", "handoff_state.py", "usw-initialize-project/templates",
                      "usw-brainstorm-solutions", "usw-manage-artifacts"):
            self.assertIn(f"`{token}`", spec)

    def test_c01_overlap_rejected_before_any_mutation(self):
        for case in ("qwen-claude", "qwen-codex"):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as directory:
                base = Path(directory)
                source = self.fixture(base)
                home = base / "home"
                home.mkdir()
                (home / "sentinel").write_bytes(b"preserve bytes")
                (home / "link").symlink_to("sentinel")
                if case == "qwen-claude":
                    shared = home / "shared"
                    overrides = {"QWEN_HOME": str(shared), "CLAUDE_HOME": str(shared),
                                 "CODEX_HOME": str(home / "codex")}
                    agents = ("qwen", "claude")
                else:
                    shared = home / ".agents"
                    overrides = {"QWEN_HOME": str(shared), "CODEX_HOME": str(home / "codex"),
                                 "CLAUDE_HOME": str(home / "claude")}
                    agents = ("qwen", "codex")
                before = self.tree(home)
                result = self.run_install(home, "all", install=source / "install.sh", env_extra=overrides)
                self.record_c01(case, home, ["all"], overrides, before, result)
                self.assertNotEqual(0, result.returncode, result.stdout)
                self.assertEqual(before, self.tree(home))
                self.assertNotIn("Installed USW ", result.stdout)
                self.assertIn(str(shared / "skills" / self.SKILL_NAMES[0]), result.stderr)
                for agent in agents:
                    self.assertIn(agent, result.stderr.lower())
                legacy = shared / "skills/usw-init"
                legacy.mkdir(parents=True)
                (legacy / "old").write_bytes(b"legacy")
                before = self.tree(home)
                result = self.run_install(home, "all", install=source / "install.sh", env_extra=overrides)
                self.record_c01(case + "-legacy", home, ["all"], overrides, before, result)
                self.assertNotEqual(0, result.returncode)
                self.assertEqual(before, self.tree(home))
                self.assertNotIn("Installed USW ", result.stdout)
                self.assertIn(str(shared / "skills" / self.SKILL_NAMES[0]), result.stderr)
                for agent in agents:
                    self.assertIn(agent, result.stderr.lower())

    def test_c01_overlap_diagnostic_preserves_literal_backslashes(self):
        shells = ("default", "dash") if Path("/bin/dash").is_file() else ("default",)
        for shell in shells:
            for escape in ("\\c", "\\t"):
                with self.subTest(shell=shell, escape=escape), tempfile.TemporaryDirectory() as directory:
                    base = Path(directory)
                    source = self.fixture(base)
                    script = source / "install.sh"
                    if shell == "dash":
                        content = script.read_bytes()
                        self.assertTrue(content.startswith(b"#!/bin/sh\n"))
                        script.write_bytes(b"#!/bin/dash\n" + content[len(b"#!/bin/sh\n"):])
                    home = base / "home"
                    home.mkdir()
                    (home / "sentinel").write_bytes(b"unchanged")
                    (home / "link").symlink_to("sentinel")
                    shared = home / ("qwen" + escape + "root")
                    overrides = {"QWEN_HOME": str(shared), "CLAUDE_HOME": str(shared),
                                 "CODEX_HOME": str(home / "codex")}
                    before = self.tree(home)
                    result = self.run_install(home, "all", install=script, env_extra=overrides)
                    self.record_c01("p2-" + shell + "-" + escape[-1], home, ["all"], overrides, before, result)
                    self.assertNotEqual(0, result.returncode)
                    self.assertEqual(before, self.tree(home))
                    self.assertNotIn("Installed USW ", result.stdout)
                    target = shared / "skills" / self.SKILL_NAMES[0]
                    self.assertEqual(f"USW target overlaps at {target} for qwen and claude; refusing to install.\n",
                                     result.stderr)

    def test_c01_selected_agents_and_force_preserve_activation_order(self):
        for case in ("distinct-all", "unselected-claude", "forced-overlap"):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as directory:
                base = Path(directory)
                source = self.fixture(base)
                home = base / "home"
                home.mkdir()
                (home / "sentinel").write_bytes(b"preserve")
                qwen = home / "qwen"
                codex = home / "codex"
                claude = qwen if case != "distinct-all" else home / "claude"
                overrides = {"QWEN_HOME": str(qwen), "CODEX_HOME": str(codex),
                             "CLAUDE_HOME": str(claude)}
                args = ["qwen"] if case == "unselected-claude" else ["all"]
                if case == "forced-overlap":
                    args.append("--force")
                agents = [(qwen / "skills", qwen / "commands")]
                if case != "unselected-claude":
                    agents.extend(((home / ".agents/skills", codex / "prompts"),
                                   (claude / "skills", claude / "commands")))
                expected = []
                for skill_dir, command_dir in agents:
                    expected.extend((skill_dir / name, source / "skills" / name)
                                    for name in self.SKILL_NAMES)
                    expected.extend((command_dir / name, source / "commands" / name)
                                    for name in self.COMMAND_NAMES)
                before = self.tree(home)
                result = self.run_install(home, *args, install=source / "install.sh", env_extra=overrides)
                self.record_c01(case, home, args, overrides, before, result)
                self.assertEqual(0, result.returncode, result.stderr)
                activated = [line.split(" at ", 1)[1] for line in result.stdout.splitlines()
                             if line.startswith("Installed USW ")]
                self.assertEqual([str(target) for target, _ in expected], activated)
                self.assertEqual({"distinct-all": (48, 48), "unselected-claude": (16, 16),
                                  "forced-overlap": (48, 32)}[case],
                                 (len(activated), len(set(activated))))
                if case == "forced-overlap":
                    self.assertEqual(16, sum(count - 1 for count in Counter(activated).values()))
                for target, origin in expected:
                    self.assertEqual(self.tree(origin), self.tree(target), str(target))
                self.assertEqual(b"preserve", (home / "sentinel").read_bytes())
                for path in home.rglob("*"):
                    self.assertNotEqual("__pycache__", path.name)
                    self.assertNotIn(path.suffix, {".pyc", ".pyo"})

    def test_check_compares_installed_digests_without_writing(self):
        with tempfile.TemporaryDirectory() as raw:
            home = Path(raw)
            before = self.tree(home)
            missing = self.run_install(home, "claude", "--check")
            self.assertEqual(1, missing.returncode, missing.stderr)
            self.assertEqual(before, self.tree(home))
            self.assertEqual({"missing"}, {entry["status"] for entry in json.loads(missing.stdout)})
            installed = self.run_install(home, "all")
            self.assertEqual(0, installed.returncode, installed.stderr)
            same = self.run_install(home, "--check")
            self.assertEqual(0, same.returncode, same.stderr)
            items = json.loads(same.stdout)
            self.assertEqual(48, len(items))
            for entry in items:
                self.assertEqual("match", entry["status"])
                self.assertRegex(entry["installed_sha256"], r"^[a-f0-9]{64}$")
                self.assertEqual(entry["source_sha256"], entry["installed_sha256"])
            (home / ".qwen/skills/usw-run-flow/scripts/run_flow.py").write_bytes(b"local edit")
            (home / ".claude/commands/usw-init.md").unlink()
            (home / ".claude/skills/usw-init").mkdir()
            (home / ".agents/skills/usw-create-flow/__pycache__").mkdir(exist_ok=True)
            (home / ".agents/skills/usw-create-flow/__pycache__/compiled.pyc").write_bytes(b"cache")
            before = self.tree(home)
            diff = self.run_install(home, "all", "--check")
            self.assertEqual(1, diff.returncode, diff.stderr)
            self.assertCountEqual([("qwen", "usw-run-flow", "different"), ("claude", "usw-init.md", "missing"),
                                   ("claude", "usw-init", "obsolete")],
                                  [(e["agent"], e["component"], e["status"]) for e in json.loads(diff.stdout)
                                   if e["status"] != "match"])
            self.assertEqual(before, self.tree(home))
            self.assertEqual(2, self.run_install(home, "--check", "--force").returncode)
            self.assertEqual(before, self.tree(home))

    def test_check_only_ignores_objects_the_installer_filters_out(self):
        with tempfile.TemporaryDirectory() as raw:
            base = Path(raw)
            source = self.fixture(base)
            home = base / "home"
            script = source / "install.sh"
            (source / "dev").mkdir()
            (source / "dev/check_installation.py").symlink_to(ROOT / "dev/check_installation.py")
            (source / "skills/usw-run-flow/scripts/run_flow.py").write_bytes(b"fixture version")
            (base / "sitecustomize.py").write_text(
                "from pathlib import Path\nPath.home().joinpath('startup-marker').touch()\n",
                encoding="utf-8",
            )
            self.assertEqual(0, self.run_install(home, "qwen", install=script).returncode)
            report = self.run_install(home, "qwen", "--check", install=script,
                                      env_extra={"PYTHONIOENCODING": "utf-16", "PYTHONPATH": str(base)})
            self.assertEqual(0, report.returncode, report.stderr)
            self.assertEqual(16, len(json.loads(report.stdout)))
            self.assertFalse((home / "startup-marker").exists())
            root = home / ".qwen/skills/usw-run-flow"
            for name in ("extra.pyc/notes.md", "__pycache__/notes.md", "__pycache__", "link.pyo", "empty"):
                with self.subTest(name=name):
                    target = root / name
                    if name == "link.pyo":
                        target.symlink_to("missing")
                    elif name == "empty":
                        target.mkdir()
                    else:
                        target.parent.mkdir(exist_ok=True)
                        target.write_bytes(b"keep")
                    report = self.run_install(home, "qwen", "--check", install=script)
                    self.assertEqual(1, report.returncode, report.stderr)
                    self.assertEqual(["usw-run-flow"], [item["component"] for item in json.loads(report.stdout)
                                                       if item["status"] != "match"])
                    if name == "empty":
                        target.rmdir()
                    else:
                        target.unlink()
                        if target.parent != root:
                            target.parent.rmdir()
            (source / "skills/usw-initialize-project/scripts/safe_access.py").unlink()
            report = self.run_install(home, "qwen", "--check", install=script)
            self.assertEqual(2, report.returncode)
            self.assertIn("safe_access.py", report.stderr)

    def test_script_symlink_selects_the_physical_distribution(self):
        with tempfile.TemporaryDirectory() as raw:
            base = Path(raw)
            source = self.fixture(base)
            alternative = base / "alternative"
            shutil.copytree(source, alternative)
            (alternative / "install.sh").unlink()
            (alternative / "install.sh").symlink_to("../link")
            (base / "link").symlink_to(source / "install.sh")
            sentinel = Path("skills/usw-initialize-project/sentinel")
            (source / sentinel).write_bytes(b"keep")
            home = base / "home"
            before = self.tree(base)
            result = self.run_install(home, "qwen", "--force", install=alternative / "install.sh",
                                      env_extra={"QWEN_HOME": str(source)})
            self.assertNotEqual(0, result.returncode)
            self.assertEqual(before, self.tree(base))
            result = self.run_install(home, "qwen", install=alternative / "install.sh")
            self.assertEqual(0, result.returncode, result.stderr)
            self.assertEqual(b"keep", (home / ".qwen" / sentinel).read_bytes())

    def test_source_overlap_rejected_before_any_mutation(self):
        for case in ("direct", "equivalent", "alias", "commands", "nested", "current", "legacy",
                     "source-root", "source-skill", "source-command", "source-scripts", "source-template"):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as directory:
                base = Path(directory)
                home = base / "home"
                qwen = home / ".qwen"
                checkout = base
                if case in ("current", "legacy"):
                    name = self.SKILL_NAMES[0] if case == "current" else "usw-init"
                    checkout = qwen / "skills" / name
                    checkout.mkdir(parents=True)
                source = self.fixture(checkout)
                old = source / "skills/usw-init"
                old.mkdir()
                (old / "sentinel").write_bytes(b"keep")
                overrides = {}
                if case == "direct":
                    overrides["QWEN_HOME"] = str(source)
                elif case == "equivalent":
                    overrides["QWEN_HOME"] = str(source / "skills/..")
                elif case == "alias":
                    alias = base / "alias"
                    alias.symlink_to(source)
                    overrides["QWEN_HOME"] = str(alias)
                elif case == "commands":
                    (home / ".claude").mkdir(parents=True)
                    (home / ".claude/commands").symlink_to(source / "commands")
                elif case == "nested":
                    overrides["QWEN_HOME"] = str(source / "commands/new/home")
                elif case == "source-root":
                    qwen.mkdir(parents=True)
                    (source / "skills").rename(qwen / "skills")
                    (source / "skills").symlink_to(qwen / "skills")
                elif case.startswith("source-"):
                    alias = source / {
                        "source-skill": "skills/usw-assess-flow",
                        "source-command": "commands/usw-init.md",
                        "source-scripts": "skills/usw-run-flow/scripts",
                        "source-template": "skills/usw-initialize-project/templates/usw.yaml",
                    }[case]
                    real = qwen / "skills/usw-init" / alias.name
                    real.parent.mkdir(parents=True)
                    alias.rename(real)
                    alias.symlink_to(real)
                before = self.tree(base)
                result = self.run_install(home, "all", "--force", install=source / "install.sh",
                                          env_extra=overrides)
                self.assertNotEqual(0, result.returncode)
                self.assertIn("source", result.stderr)
                self.assertEqual("", result.stdout)
                self.assertEqual(before, self.tree(base))

    def test_installer_uses_physical_parent(self):
        for case in ("symlink", "newline"):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                base = self.fixture(root)
                second = self.fixture(base)
                if case == "symlink":
                    (second / "child").mkdir()
                    (base / "link").symlink_to(second / "child")
                    script = base / "link/../install.sh"
                else:
                    second = second.rename(root / "source\n")
                    script = second / "install.sh"
                (second / "commands/usw-route-task.md").write_bytes(b"keep")
                before = self.tree(root)
                result = self.run_install(root / "home", "qwen", "--force", install=script,
                                          env_extra={"QWEN_HOME": str(second)})
                self.assertNotEqual(0, result.returncode)
                self.assertEqual("", result.stdout)
                self.assertEqual(before, self.tree(root))

    def test_source_links_must_survive_cleanup_and_activation(self):
        for component in ("usw-init/link", self.SKILL_NAMES[0]):
            with self.subTest(component=component), tempfile.TemporaryDirectory() as directory:
                base = Path(directory)
                source = self.fixture(base)
                home = base / "home"
                payload = (source / "skills").rename(base / "payload")
                link = home / ".qwen/skills" / component
                link.parent.mkdir(parents=True)
                link.symlink_to(payload)
                (source / "skills").symlink_to(link)
                before = self.tree(base)
                result = self.run_install(home, "qwen", "--force", install=source / "install.sh")
                self.assertNotEqual(0, result.returncode)
                self.assertEqual("", result.stdout)
                self.assertEqual(before, self.tree(base))

    def test_source_under_filesystem_alias_of_legacy_skill(self):
        for spelling, legacy in (("u\u017fw-init", "usw-init"), ("usw-execute-tas\u212a", "usw-execute-task")):
            with self.subTest(spelling=spelling), tempfile.TemporaryDirectory() as directory:
                base = Path(directory)
                home = base / "home"
                checkout = home / ".qwen/skills" / spelling
                checkout.mkdir(parents=True)
                source = self.fixture(checkout)
                target = checkout.with_name(legacy)
                aliases = target.exists() and checkout.samefile(target)
                before = self.tree(base if aliases else source)
                result = self.run_install(home, "qwen", "--force", install=source / "install.sh")
                if aliases:
                    self.assertNotEqual(0, result.returncode)
                    self.assertEqual("", result.stdout)
                else:
                    self.assertEqual(0, result.returncode, result.stderr)
                self.assertEqual(before, self.tree(base if aliases else source))

    def test_distinct_source_and_legacy_links_to_same_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            source = self.fixture(base)
            home = base / "home"
            payload = (source / "skills").rename(base / "payload")
            alias = home / ".qwen/skills/source-link"
            alias.parent.mkdir(parents=True)
            alias.symlink_to(payload)
            legacy = alias.with_name("usw-init")
            legacy.symlink_to(payload)
            (source / "skills").symlink_to(alias)
            before = self.tree(payload)
            result = self.run_install(home, "qwen", "--force", install=source / "install.sh")
            self.assertEqual(0, result.returncode, result.stderr)
            self.assertFalse(legacy.is_symlink())
            self.assertTrue(alias.samefile(payload))
            self.assertEqual(before, self.tree(payload))

    def test_late_parent_inside_future_skill(self):
        for case in ("direct", "mixed-case", "alias", "unicode", "disjoint"):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as directory:
                base = Path(directory)
                source = self.fixture(base)
                (source / "commands/usw-route-task.md").write_bytes(b"keep")
                (source / "skills/usw-initialize-project/extras").symlink_to(source)
                home = base / "home"
                home.mkdir()
                ancestor = home
                if case == "alias":
                    ancestor = base / "alias"
                    ancestor.symlink_to(home)
                relative = {
                    "mixed-case": ".QWEN/Skills/USW-initialize-project",
                    "unicode": ".qwen/skills/u\u017fw-initialize-project",
                    "disjoint": ".other/skills/usw-initialize-project",
                }.get(case, ".qwen/skills/usw-initialize-project")
                claude = ancestor / relative / "extras"
                protected = source if case == "disjoint" else base
                before = self.tree(protected)
                result = self.run_install(home, "all", "--force", install=source / "install.sh",
                                          env_extra={"CLAUDE_HOME": str(claude)})
                if case == "disjoint":
                    self.assertEqual(0, result.returncode, result.stderr)
                else:
                    self.assertNotEqual(0, result.returncode)
                    self.assertEqual("", result.stdout)
                self.assertEqual(before, self.tree(protected))

    def test_late_parent_link_cannot_be_redirected_by_earlier_install(self):
        for existing in (False, True):
            with self.subTest(existing=existing), tempfile.TemporaryDirectory() as directory:
                base = Path(directory)
                source = self.fixture(base)
                (source / "commands/usw-route-task.md").write_bytes(b"keep")
                home = base / "home"
                early = home / ".qwen/skills" / self.SKILL_NAMES[0]
                early.parent.mkdir(parents=True)
                if existing:
                    old = base / "external/home/qwen/skills/target"
                    old.mkdir(parents=True)
                    (base / "external/source/commands").mkdir(parents=True)
                    early.symlink_to(old)
                late = home / ".claude/commands"
                late.parent.mkdir(parents=True)
                late.symlink_to(early / "../../../../source/commands")
                before = self.tree(base)
                result = self.run_install(home, "all", "--force", install=source / "install.sh")
                self.assertNotEqual(0, result.returncode)
                self.assertEqual("", result.stdout)
                self.assertEqual(before, self.tree(base))

    def test_missing_dependency_preserves_literal_backslashes(self):
        shells = ("sh", "dash") if Path("/bin/dash").is_file() else ("sh",)
        for shell in shells:
            with self.subTest(shell=shell), tempfile.TemporaryDirectory() as directory:
                base = Path(directory).resolve()
                source = self.fixture(base).rename(base / r"src\checked")
                script = source / "install.sh"
                if shell == "dash":
                    script.write_bytes(script.read_bytes().replace(b"#!/bin/sh", b"#!/bin/dash", 1))
                missing = source / "skills/usw-initialize-project/scripts/safe_access.py"
                missing.unlink()
                before = self.tree(base)
                result = self.run_install(base / "home", "all", "--force", install=script)
                self.assertNotEqual(0, result.returncode)
                self.assertIn(str(missing), result.stderr)
                self.assertEqual(before, self.tree(base))

    def test_force_replaces_leaf_link_to_source_without_changing_source(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            source = self.fixture(base)
            home = base / "home"
            target = home / ".qwen/skills" / self.SKILL_NAMES[0]
            target.parent.mkdir(parents=True)
            target.symlink_to(source / "skills" / target.name)
            before = self.tree(source)
            result = self.run_install(home, "qwen", "--force", install=source / "install.sh")
            self.assertEqual(0, result.returncode, result.stderr)
            self.assertFalse(target.is_symlink())
            self.assertEqual(before, self.tree(source))

    def test_partial_skill_copy_preserves_previous_tree(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            source = self.fixture(base)
            home = base / "home"
            target = home / ".agents/skills/usw-initialize-project"
            target.mkdir(parents=True)
            (target / "old").write_bytes(b"previous")
            before = self.tree(target)
            wrappers = base / "bin"
            wrappers.mkdir()
            cp = wrappers / "cp"
            cp.write_text('#!/bin/sh\ncase "$*" in *usw-initialize-project*) mkdir -p "$3"; printf partial > "$3/partial"; exit 1;; esac\nexec /bin/cp "$@"\n')
            cp.chmod(0o755)
            result = self.run_install(home, "codex", "--force", install=source / "install.sh", env_extra={"PATH": f"{wrappers}:{os.environ['PATH']}"})
            self.assertNotEqual(0, result.returncode)
            self.assertEqual(before, self.tree(target))

    def test_missing_late_source_preserves_early_and_legacy(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            source = self.fixture(base)
            (source / "commands" / self.COMMAND_NAMES[-1]).unlink()
            home = base / "home"
            early = home / ".agents/skills/usw-initialize-project/old"
            legacy = home / ".agents/skills/usw-init/old"
            for path in (early, legacy):
                path.parent.mkdir(parents=True)
                path.write_bytes(b"previous")
            result = self.run_install(home, "codex", "--force", install=source / "install.sh")
            self.assertNotEqual(0, result.returncode)
            for path in (early, legacy):
                self.assertTrue(path.is_file(), str(path))
                self.assertEqual(b"previous", path.read_bytes())

    def test_missing_dependency_preserves_entire_installation(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            source = self.fixture(base)
            home = base / "home"
            script = source / "install.sh"
            installed = self.run_install(home, "all", install=script)
            self.assertEqual(0, installed.returncode, installed.stderr)
            for entry in home.rglob("SKILL.md"):
                entry.write_bytes(b"previous skill")
            for relative in (".qwen/commands", ".codex/prompts", ".claude/commands"):
                for command in (home / relative).iterdir():
                    command.write_bytes(b"previous command")
            legacy = home / ".qwen/skills/usw-init"
            legacy.mkdir()
            (legacy / "old").write_bytes(b"legacy")
            before = self.tree(home)
            skills = source / "skills"
            templates = skills / "usw-initialize-project/templates"
            files = [*skills.glob("*/scripts/*.py"), *templates.rglob("*.md"), templates / "usw.yaml"]
            for path in sorted(files):
                with self.subTest(missing=path.relative_to(source)):
                    backup = path.rename(base / "omitted")
                    try:
                        result = self.run_install(home, "all", "--force", install=script)
                    finally:
                        backup.rename(path)
                    self.assertNotEqual(0, result.returncode)
                    self.assertIn(str(path), result.stderr)
                    self.assertEqual("", result.stdout)
                    self.assertEqual(before, self.tree(home))

    def test_installed_scripts_complete_flow_and_begin_in_isolation(self):
        # Record the actual shared modules each CLI executes, including runpy loads.
        launcher = """
import runpy, sys
def record(event, args):
    if event == "exec" and args[0].co_filename.endswith(("/init_usw.py", "/safe_access.py")):
        print(args[0].co_filename, file=sys.stderr)
sys.addaudithook(record)
sys.argv.pop(0)
runpy.run_path(sys.argv[0], run_name="__main__")
"""
        for agent, relative in (("qwen", ".qwen"), ("codex", ".agents"), ("claude", ".claude")):
            with self.subTest(agent=agent), tempfile.TemporaryDirectory() as directory:
                base = Path(directory).resolve()
                home, project = base / "home", base / "project"
                project.mkdir()
                source = self.fixture(base)
                result = self.run_install(home, agent, install=source / "install.sh")
                self.assertEqual(0, result.returncode, result.stderr)
                skills = home / relative / "skills"
                init = skills / "usw-initialize-project/scripts/init_usw.py"
                runner = skills / "usw-run-flow/scripts/run_flow.py"
                handoff = skills / "usw-manage-handoff/scripts/handoff_state.py"

                def cli(script, *args, stdin=None):
                    process = subprocess.run(
                        [sys.executable, "-I", "-B", "-X", "utf8", "-c", launcher, script, *args],
                        cwd=project, input=stdin, encoding="utf-8", capture_output=True,
                        env={"HOME": str(home), "PATH": os.environ["PATH"]},
                    )
                    self.assertEqual(0, process.returncode, process.stderr)
                    if script != init:
                        self.assertEqual({init, init.with_name("safe_access.py")},
                                         set(map(Path, process.stderr.splitlines())))
                        return json.loads(process.stdout)

                cli(init, project)
                markdown = "# Проверка\n"
                text = "  Ввод\nс пробелами  "
                plan = cli(runner, "prepare-write", project, "demo", "--origin", "shared")
                written = cli(runner, "write", project, "demo", plan["write_token"],
                              "--origin", "shared", stdin=markdown)
                lookup = (project, project / "usw/flows", "demo")
                inspected = cli(runner, "inspect", *lookup)
                resolved = cli(runner, "resolve", *lookup, "--", text)
                for report in (inspected, resolved):
                    self.assertEqual(markdown, report["markdown"])
                    self.assertEqual(written["identity"], report["identity"])
                self.assertEqual(text, resolved["input"])
                begun = cli(handoff, "begin", project, resolved["name"], resolved["origin"],
                            resolved["identity"], resolved["input"])
                self.assertRegex(begun["operation"], r"^usw-operation:[0-9a-f]{64}$")
                saved = cli(handoff, "show", project, begun["operation"])["content"]
                self.assertIn(begun["operation"], saved)
                self.assertEqual(text, json.loads(saved.split("## Input\n", 1)[1].strip().splitlines()[0]))

    def fault_env(self, base, fault, component):
        wrappers = base / "bin"
        wrappers.mkdir(exist_ok=True)
        bodies = {
            "cp": '''case "$FAULT:$*" in
              copy:*"$COMPONENT"*|copycleanup:*"$COMPONENT"*)
                case "$1" in -R) mkdir -p "$3"; printf partial > "$3/partial";; *) printf partial > "$2";; esac
                exit 1;; esac''',
            "find": '''case "$FAULT:$*" in find:*"$COMPONENT"*) exit 1;; esac''',
            "mv": '''case "$FAULT:$1:$2" in
              backup:*:*"$COMPONENT"*/backup|activate:*"$COMPONENT"*/new:*|rollback:*"$COMPONENT"*/new:*|rollback:*"$COMPONENT"*/backup:*) exit 1;; esac''',
            "rm": '''case "$FAULT:$*" in cleanup:*"$COMPONENT"*|copycleanup:*"$COMPONENT"*) exit 1;; esac''',
        }
        for name, body in bodies.items():
            real = shutil.which(name)
            wrapper = wrappers / name
            wrapper.write_text(f'#!/bin/sh\n{body}\nexec "{real}" "$@"\n')
            wrapper.chmod(0o755)
        return {"PATH": f"{wrappers}:{os.environ['PATH']}", "FAULT": fault, "COMPONENT": component}

    def test_faults_preserve_component_or_report_retained_backup(self):
        skill = "usw-initialize-project"
        command = self.COMMAND_NAMES[0]
        for fault, component, existed in (
            ("copy", skill, True), ("copy", command, True), ("copy", skill, False),
            ("find", skill, True), ("backup", skill, True), ("activate", skill, True),
            ("activate", command, True), ("activate", skill, False),
            ("rollback", skill, True), ("cleanup", skill, True), ("copycleanup", skill, True),
        ):
            with self.subTest(fault=fault, component=component, existed=existed), tempfile.TemporaryDirectory() as directory:
                base = Path(directory)
                source = self.fixture(base)
                home = base / "home"
                is_skill = component == skill
                target = home / (".agents/skills" if is_skill else ".codex/prompts") / component
                target.parent.mkdir(parents=True)
                if existed:
                    if is_skill:
                        (target / "nested").mkdir(parents=True)
                        (target / "nested/old").write_bytes(b"old skill")
                        (target / "nested/empty").mkdir()
                        (target / "link").symlink_to("nested/old")
                    else:
                        target.write_bytes(b"old command")
                before = self.tree(target) if existed else None
                result = self.run_install(home, "codex", "--force", install=source / "install.sh", env_extra=self.fault_env(base, fault, component))
                self.assertNotEqual(0, result.returncode, result.stdout)
                self.assertIn(str(target), result.stderr)
                self.assertNotIn(str(target), result.stdout)
                staging = list(target.parent.glob(".usw-install.*"))
                if fault == "rollback":
                    self.assertFalse(target.exists())
                    self.assertEqual(1, len(staging))
                    backup = staging[0] / "backup"
                    self.assertEqual(before, self.tree(backup))
                    self.assertIn(str(backup), result.stderr)
                elif fault == "cleanup":
                    self.assertEqual(self.tree(source / "skills" / skill), self.tree(target))
                    self.assertEqual(1, len(staging))
                    self.assertEqual(before, self.tree(staging[0] / "backup"))
                    self.assertIn(str(staging[0]), result.stderr)
                elif fault == "copycleanup":
                    self.assertEqual(before, self.tree(target))
                    self.assertEqual(1, len(staging))
                    self.assertIn(str(staging[0]), result.stderr)
                else:
                    self.assertEqual([], staging)
                    if not existed:
                        self.assertFalse(target.exists())
                    else:
                        self.assertEqual(before, self.tree(target))

    def test_leaf_symlinks_are_conflicts_or_replaced_without_following(self):
        for component, is_skill in ((self.SKILL_NAMES[0], True), (self.COMMAND_NAMES[0], False)):
            for dangling in (False, True):
                for force in (False, True):
                    with self.subTest(component=component, dangling=dangling, force=force), tempfile.TemporaryDirectory() as directory:
                        base = Path(directory)
                        source = self.fixture(base)
                        home = base / "home"
                        target = home / (".agents/skills" if is_skill else ".codex/prompts") / component
                        target.parent.mkdir(parents=True)
                        external = base / "external"
                        if not dangling:
                            external.write_bytes(b"external")
                        target.symlink_to(external)
                        before = self.tree(target)
                        result = self.run_install(home, "codex", *(('--force',) if force else ()), install=source / "install.sh")
                        self.assertEqual(0 if force else 1, result.returncode, result.stderr)
                        self.assertEqual(not force, target.is_symlink())
                        if force:
                            expected = source / ("skills" if is_skill else "commands") / component
                            self.assertEqual(self.tree(expected), self.tree(target))
                        if not force:
                            self.assertEqual(before, self.tree(target))
                        self.assertEqual(not dangling, external.exists())
                        if not dangling:
                            self.assertEqual(b"external", external.read_bytes())

    def test_late_conflict_and_late_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            source = self.fixture(base)
            home = base / "home"
            late = home / ".claude/commands" / self.COMMAND_NAMES[-1]
            late.parent.mkdir(parents=True)
            late.write_bytes(b"conflict")
            result = self.run_install(home, install=source / "install.sh")
            self.assertNotEqual(0, result.returncode)
            self.assertEqual(b"conflict", late.read_bytes())
            self.assertFalse((home / ".qwen").exists())
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            source = self.fixture(base)
            home = base / "home"
            early = home / ".agents/skills" / self.SKILL_NAMES[0]
            late = home / ".agents/skills" / self.SKILL_NAMES[1]
            for target in (early, late):
                target.mkdir(parents=True)
                (target / "old").write_bytes(b"old")
            before = self.tree(late)
            result = self.run_install(home, "codex", "--force", install=source / "install.sh", env_extra=self.fault_env(base, "copy", self.SKILL_NAMES[1]))
            self.assertNotEqual(0, result.returncode)
            self.assertEqual(self.tree(source / "skills" / self.SKILL_NAMES[0]), self.tree(early))
            self.assertEqual(before, self.tree(late))
            self.assertIn(str(late), result.stderr)
            self.assertRegex(result.stderr.lower(), r"mixed|смешан")

    def test_parent_symlink_and_staged_bytecode_cleanup(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            source = self.fixture(base)
            for name in ("skills", "commands"):
                real = (source / name).rename(base / name)
                (source / name).symlink_to(real)
            cache = source / "skills" / self.SKILL_NAMES[0] / "__pycache__"
            cache.mkdir()
            (cache / "test.pyc").write_bytes(b"cache")
            (source / "skills" / self.SKILL_NAMES[0] / "test.pyo").write_bytes(b"cache")
            home = base / "home"
            (home / ".agents").mkdir(parents=True)
            real_skills = base / "real-skills"
            real_skills.mkdir()
            (home / ".agents/skills").symlink_to(real_skills, target_is_directory=True)
            result = self.run_install(home, "codex", install=source / "install.sh")
            self.assertEqual(0, result.returncode, result.stderr)
            installed = real_skills / self.SKILL_NAMES[0]
            self.assertTrue((installed / "SKILL.md").is_file())
            self.assertFalse((installed / "__pycache__").exists())
            self.assertFalse((installed / "test.pyo").exists())
            self.assertTrue((cache / "test.pyc").is_file())

    def test_missing_skill_source_and_skill_entrypoint_preflight(self):
        for missing in ("directory", "entrypoint"):
            with self.subTest(missing=missing), tempfile.TemporaryDirectory() as directory:
                base = Path(directory)
                source = self.fixture(base)
                skill = source / "skills" / self.SKILL_NAMES[-1]
                if missing == "directory":
                    shutil.rmtree(skill)
                else:
                    (skill / "SKILL.md").unlink()
                home = base / "home"
                previous = home / ".agents/skills/usw-init/old"
                previous.parent.mkdir(parents=True)
                previous.write_bytes(b"previous")
                result = self.run_install(home, "codex", "--force", install=source / "install.sh")
                self.assertNotEqual(0, result.returncode)
                self.assertEqual(b"previous", previous.read_bytes())
                self.assertIn(str(skill), result.stderr)

    def test_installs_all_components_for_both_agents_by_default(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)

            result = self.run_install(home)

            self.assertEqual(0, result.returncode, result.stderr)
            for skills_dir in (home / ".qwen/skills", home / ".agents/skills", home / ".claude/skills"):
                for skill_name in self.SKILL_NAMES:
                    self.assertTrue((skills_dir / skill_name / "SKILL.md").is_file())
                self.assertEqual(
                    [],
                    [
                        path
                        for path in skills_dir.rglob("*")
                        if path.name == "__pycache__"
                        or path.suffix in {".pyc", ".pyo"}
                    ],
                )
                self.assertTrue(
                    (
                        skills_dir
                        / "usw-initialize-project/templates/task/task.md"
                    ).is_file()
                )
                self.assertTrue(
                    (
                        skills_dir
                        / "usw-initialize-project/references/llm-fallback.md"
                    ).is_file()
                )
                for example in (
                    "chat-review.md",
                    "dev-test.md",
                ):
                    self.assertTrue(
                        (
                            skills_dir
                            / "usw-initialize-project/templates/flows/examples"
                            / example
                        ).is_file()
                    )
            for commands_dir in (home / ".qwen/commands", home / ".codex/prompts", home / ".claude/commands"):
                for command_name in self.COMMAND_NAMES:
                    self.assertTrue((commands_dir / command_name).is_file())

    def test_refuses_to_overwrite_without_force(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            self.assertEqual(0, self.run_install(home).returncode)
            installed_skill = home / ".qwen/skills/usw-initialize-project/SKILL.md"
            installed_skill.write_text("local change\n", encoding="utf-8", newline="\n")

            result = self.run_install(home)

            self.assertEqual(1, result.returncode)
            self.assertEqual("local change\n", installed_skill.read_text(encoding="utf-8"))

    def test_force_replaces_existing_components(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            self.assertEqual(0, self.run_install(home).returncode)
            installed_skills = []
            for skills_dir in (home / ".qwen/skills", home / ".agents/skills", home / ".claude/skills"):
                for skill_name in self.SKILL_NAMES:
                    path = skills_dir / skill_name / "SKILL.md"
                    path.write_text("stale\n", encoding="utf-8", newline="\n")
                    installed_skills.append((skill_name, path))
            installed_commands = []
            for commands_dir in (home / ".qwen/commands", home / ".codex/prompts", home / ".claude/commands"):
                for command_name in self.COMMAND_NAMES:
                    path = commands_dir / command_name
                    path.write_text("stale\n", encoding="utf-8", newline="\n")
                    installed_commands.append((command_name, path))

            result = self.run_install(home, "--force")

            self.assertEqual(0, result.returncode, result.stderr)
            for skill_name, installed_path in installed_skills:
                source = (ROOT / "skills" / skill_name / "SKILL.md").read_text(
                    encoding="utf-8"
                )
                self.assertEqual(source, installed_path.read_text(encoding="utf-8"))
            for command_name, installed_path in installed_commands:
                source = (ROOT / "commands" / command_name).read_text(
                    encoding="utf-8"
                )
                self.assertEqual(source, installed_path.read_text(encoding="utf-8"))

    def test_force_removes_legacy_names(self):
        with tempfile.TemporaryDirectory() as directory:
            source = self.fixture(Path(directory))
            home = Path(directory) / "home"
            skill_dirs = (home / ".qwen/skills", home / ".agents/skills", home / ".claude/skills")
            for base in skill_dirs:
                other = base / "usw-manage-artifacts-custom"
                other.mkdir(parents=True)
                (other / "SKILL.md").write_bytes(b"keep")
            legacy_skills = [
                base / name
                for base in skill_dirs
                for name in (
                    "usw-brainstorm-solutions",
                    "usw-manage-artifacts",
                    "usw-init",
                    "usw-refine-task",
                    "usw-execute-task",
                    "usw-verify-task",
                    "usw-route-task",
                    "usw-refine-intent",
                    "usw-plan-small-steps",
                    "usw-explain-me",
                    "usw-structured-review",
                )
            ]
            for path in legacy_skills:
                path.mkdir(parents=True)
                (path / "SKILL.md").write_text("legacy\n", encoding="utf-8", newline="\n")
            legacy_commands = [
                base / name
                for base in (home / ".qwen/commands", home / ".codex/prompts", home / ".claude/commands")
                for name in (
                    "usw-route-task.md",
                    "usw-refine-intent.md",
                    "usw-plan-small-steps.md",
                    "usw-explain-me.md",
                )
            ]
            for path in legacy_commands:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("legacy\n", encoding="utf-8", newline="\n")

            result = self.run_install(home, "--force", install=source / "install.sh")

            self.assertEqual(0, result.returncode, result.stderr)
            for path in (*legacy_skills, *legacy_commands):
                self.assertFalse(path.exists(), str(path))
            for base in skill_dirs:
                self.assertEqual(b"keep", (base / "usw-manage-artifacts-custom/SKILL.md").read_bytes())


if __name__ == "__main__":
    unittest.main()
