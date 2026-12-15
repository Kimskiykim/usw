import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).parents[1]


def load(name: str, relative: str):
    path = ROOT / relative
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


ARTIFACTS = load(
    "atomic_artifacts",
    "research/structured-runtime/legacy/usw-manage-artifacts/scripts/artifact_writer.py",
)


class AtomicSkillContractTests(unittest.TestCase):
    def test_flow_skills_reference_frontmatter_without_client_extensions(self):
        for name in ("create", "find", "assess", "run"):
            content = (ROOT / "skills" / f"usw-{name}-flow/SKILL.md").read_text(encoding="utf-8")
            with self.subTest(skill=name):
                self.assertIn("flow-frontmatter", content)
                self.assertIn("`description`", content)
                self.assertNotIn("allowed-tools", content)
                self.assertNotIn("license", content)
        create = (ROOT / "skills/usw-create-flow/SKILL.md").read_text(encoding="utf-8")
        for token in ("`name`", "`compatibility`", "`metadata`", "1024", "500", '"1.0"'):
            self.assertIn(token, create)

    def test_production_skills_do_not_import_research_runtime(self):
        for path in (ROOT / "skills").rglob("*"):
            if path.is_file() and "__pycache__" not in path.parts:
                self.assertNotIn(
                    "research/structured-runtime",
                    path.read_text(encoding="utf-8"),
                    path,
                )

    def test_skills_do_not_discover_project_root_from_git(self):
        paths = (
            "skills/usw-initialize-project/SKILL.md",
            "skills/usw-initialize-project/references/llm-fallback.md",
            "skills/usw-manage-handoff/SKILL.md",
            "skills/usw-run-flow/SKILL.md",
            "skills/usw-find-flow/SKILL.md",
            "skills/usw-assess-flow/SKILL.md",
        )
        for relative in paths:
            content = (ROOT / relative).read_text(encoding="utf-8").lower()
            self.assertNotIn("ближайший git root", content, relative)
            self.assertNotIn("nearest git root", content, relative)

    def test_flow_skills_resolve_shared_root_from_project_config(self):
        for skill_name in ("usw-run-flow", "usw-find-flow", "usw-assess-flow"):
            content = (ROOT / "skills" / skill_name / "SKILL.md").read_text(
                encoding="utf-8"
            )
            self.assertIn("run_flow.py config <project>", content, skill_name)
            self.assertIn("shared_root", content, skill_name)
            if skill_name != "usw-run-flow":
                self.assertIn("inspect --origin <origin> <project> <shared-root> <name>", content)

    def test_run_begin_example_preserves_input_and_respects_disabled_handoff(self):
        skill = (ROOT / "skills/usw-run-flow/SKILL.md").read_text(encoding="utf-8")
        example = skill.split("```python\n", 1)[1].split("\n```", 1)[0]
        with tempfile.TemporaryDirectory() as raw:
            project = Path(raw)
            init = ROOT / "skills/usw-initialize-project/scripts/init_usw.py"
            subprocess.run([sys.executable, init, project], capture_output=True, check=True)
            (project / "usw/flows/review.md").write_bytes(b"Review")
            value = "--help\n  текст  \r\n"
            command = [sys.executable, "-c", example, ROOT / "skills", project, "review", value]
            result = subprocess.run(command, capture_output=True)
            self.assertEqual(0, result.returncode, result.stderr)
            op = json.loads(result.stdout)["operation"]
            handoff = ROOT / "skills/usw-manage-handoff/scripts/handoff_state.py"
            show = subprocess.run([sys.executable, handoff, "show", project, op],
                                  capture_output=True, check=True)
            self.assertIn(json.dumps(value, ensure_ascii=False), json.loads(show.stdout)["content"])
            router = project / ".usw/HANDOFF.md"
            router.write_bytes(b"unreadable")
            (project / "usw.yaml").write_bytes(b"schema_version: 1\nhandoff: false\n")
            result = subprocess.run(command, capture_output=True)
            self.assertEqual(0, result.returncode, result.stderr)
            self.assertFalse(json.loads(result.stdout)["handoff"])
            self.assertEqual(b"unreadable", router.read_bytes())
            self.assertEqual(1, len(list((project / ".usw/handoffs").glob("*.md"))))

    def test_run_flow_resolve_template_delimits_literal_input(self):
        skill = (ROOT / "skills/usw-run-flow/SKILL.md").read_text(encoding="utf-8")
        resolution = skill.split("\n## Разрешение\n", 1)[1].split("\n## ", 1)[0]
        commands = [
            line.split("`")[1]
            for line in resolution.splitlines()
            if ". Вызвать `scripts/run_flow.py resolve " in line
        ]
        self.assertEqual(
            [
                "scripts/run_flow.py resolve [--origin <origin>] "
                "<project> <shared-root> <name> -- <input>"
            ],
            commands,
        )

    def test_atomic_skills_declare_input_write_output_and_return_boundaries(self):
        skills = (
            "usw-initialize-project", "usw-manage-handoff",
            "usw-create-flow",
            "usw-run-flow", "usw-find-flow",
        )
        for skill_name in skills:
            with self.subTest(skill=skill_name):
                content = (ROOT / "skills" / skill_name / "SKILL.md").read_text(encoding="utf-8").lower()
                self.assertTrue("точка возврата" in content)
                self.assertNotIn("call_next_skill", content)

    def test_handoff_skills_share_the_routed_operation_contract(self):
        manage = (ROOT / "skills/usw-manage-handoff/SKILL.md").read_text(
            encoding="utf-8"
        )
        run = (ROOT / "skills/usw-run-flow/SKILL.md").read_text(
            encoding="utf-8"
        )
        initialize = (
            ROOT / "skills/usw-initialize-project/SKILL.md"
        ).read_text(encoding="utf-8")
        fallback = (
            ROOT
            / "skills/usw-initialize-project/references/llm-fallback.md"
        ).read_text(encoding="utf-8")

        for content in (manage, run, initialize, fallback):
            self.assertIn(".usw/handoffs/", content)
        self.assertIn("assert-current", manage)
        self.assertIn("Неподдерживаемый формат HANDOFF отклоняется", manage)
        self.assertIn("cleanup --all", manage)
        command = (ROOT / "commands/usw-handoff.md").read_text(encoding="utf-8")
        self.assertIn("cleanup --all", command)
        self.assertNotIn("{{updated_at}}", fallback)

    def test_run_flow_reads_packaged_siblings_with_agent_tools(self):
        run = " ".join(
            (ROOT / "skills/usw-run-flow/SKILL.md")
            .read_text(encoding="utf-8")
            .split()
        )

        for fragment in (
            "`flow_directory`",
            "`flow_identity`",
            "`flow_markdown`",
            "`user_input`",
            "читать его обычным инструментом агента",
        ):
            self.assertIn(fragment, run)
        for obsolete in (
            "`scripts/run_flow.py resource`",
            "`resource_identity`",
            "`content_base64`",
            "`resource_path`",
            "`stale_flow_resource`",
        ):
            self.assertNotIn(obsolete, run)

    def test_nested_child_does_not_own_durable_state(self):
        """Deliberate phrase assertion: the harness cannot observe state calls."""

        run = (ROOT / "skills/usw-run-flow/SKILL.md").read_text(
            encoding="utf-8"
        )

        self.assertIn(
            "Вложенный дочерний flow не владеет постоянным состоянием и не вызывает "
            "Begin, Outcome, Save или Finish.",
            " ".join(run.split()),
        )

    def test_outcome_error_uses_exact_show_not_assumed_status(self):
        for name in ("usw-run-flow", "usw-manage-handoff"):
            text = " ".join((ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8").split())
            with self.subTest(skill=name):
                self.assertIn("show <project> <operation-id>", text)

    def test_create_flow_keeps_rejected_blocks_out(self):
        """Deliberate phrase assertion: semantic absence has no honest marker."""

        create = (ROOT / "skills/usw-create-flow/SKILL.md").read_text(
            encoding="utf-8"
        )

        self.assertIn("отклонённые блоки не встраивать", create)

    def test_create_flow_delegates_target_selection_and_write_safety(self):
        create = (ROOT / "skills/usw-create-flow/SKILL.md").read_text(
            encoding="utf-8"
        )

        for fragment in (
            "текущую открытую папку как `<project>`",
            "`../usw-run-flow/scripts/run_flow.py prepare-write`",
            "`../usw-run-flow/scripts/run_flow.py write`",
            "`write_token`",
            "через stdin",
            "`markdown`",
            "`path`",
            "`origin`",
            "`layout`",
            "`workspace_not_initialized`",
            "`usw-init`",
            "`write_unverified`",
            "`written: true`",
            "записано, но проверка не подтверждена",
        ):
            self.assertIn(fragment, create)
        for model_owned_rule in (
            "<project>/<flows.root>",
            "<flow-root>/<name>.md",
            "<flow-root>/<name>/FLOW.md",
            "symlink",
            "проверить два кандидата",
            "flows.root",
            "<project>/.usw/flows",
            "другие файлы не изменились",
            "selector",
            "entrypoint",
        ):
            self.assertNotIn(model_owned_rule.casefold(), create.casefold())

    def test_writer_writes_only_authorized_planning_artifact(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            outcome = ARTIFACTS.write_planning_artifact(
                project,
                artifact_root="usw",
                role="proposal",
                relative_path="changes/example/proposal.md",
                content="proposal\n",
                permitted_roles=frozenset({"proposal"}),
            )
            self.assertEqual("completed", outcome.status)
            self.assertEqual(frozenset({"proposal"}), outcome.written_roles)
            self.assertEqual("proposal\n", (project / "usw/changes/example/proposal.md").read_text(encoding="utf-8"))

    def test_writer_rejects_symlinked_managed_path(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            actual = project / "usw/actual"
            actual.mkdir(parents=True)
            (project / "usw/link").symlink_to(actual, target_is_directory=True)
            with self.assertRaisesRegex(ValueError, "symbolic link"):
                ARTIFACTS.write_planning_artifact(
                    project,
                    artifact_root="usw",
                    role="proposal",
                    relative_path="link/proposal.md",
                    content="proposal\n",
                    permitted_roles=frozenset({"proposal"}),
                )


if __name__ == "__main__":
    unittest.main()
