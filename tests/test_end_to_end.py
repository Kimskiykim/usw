import importlib.util
import json
import os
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


INIT = load("e2e_init", "skills/usw-initialize-project/scripts/init_usw.py")
RUNNER = load("e2e_runner", "skills/usw-run-flow/scripts/run_flow.py")
HANDOFF = load("e2e_handoff", "skills/usw-manage-handoff/scripts/handoff_state.py")


class TextFirstEndToEndTests(unittest.TestCase):
    def test_literal_resolve_begin_show_processes(self):
        for value in ("--help", "--", "--origin=local", "--experimental-structured",
                      "  текст   задачи  ", "строка\r\nвторая\n", "а\u0085б\u2028в\u2029г"):
            with self.subTest(value=value), tempfile.TemporaryDirectory() as raw:
                project = Path(raw)
                INIT.initialize_usw(project)
                shared = project / "usw/flows"
                (shared / "review.md").write_bytes(b"Review.")
                def command(module, *args, data=None):
                    result = subprocess.run([sys.executable, module.__file__, *args], input=data,
                                            capture_output=True, env=dict(os.environ, PYTHONIOENCODING="ascii"))
                    self.assertEqual(0, result.returncode, result.stderr)
                    return json.loads(result.stdout)
                flow = command(RUNNER, "resolve", project, shared, "review", "--", value)
                begin = command(HANDOFF, "begin", project, flow["name"], flow["origin"], flow["identity"],
                                "--input-stdin", data=flow["input"].encode("utf-8"))
                op = begin["operation"]
                self.assertEqual((op,), HANDOFF.validate_router((project / ".usw/HANDOFF.md").read_text(encoding="utf-8")))
                show = command(HANDOFF, "show", project, op)
                parsed = HANDOFF.parse_handoff(show["content"])
                self.assertEqual(op, parsed.metadata["Operation"])
                self.assertEqual(value, json.loads(parsed.sections["Input"]))

    def test_begin_stdin_rejects_empty_invalid_and_conflicting_sources(self):
        with tempfile.TemporaryDirectory() as raw:
            project = Path(raw)
            INIT.initialize_usw(project)
            router = project / ".usw/HANDOFF.md"
            original = router.read_bytes()
            for args, content in (([], b""), (["--input-stdin"], b"  \n"), (["--input-stdin"], b"\xff"),
                                  (["text", "--input-stdin"], b"other")):
                with self.subTest(args=args, content=content):
                    result = subprocess.run([sys.executable, HANDOFF.__file__, "begin", project,
                                             "review", "shared", "usw-markdown:shared:" + "a"*64, *args],
                                            input=content, capture_output=True)
                    self.assertEqual(2, result.returncode)
                    self.assertIn("error", json.loads(result.stderr))
                    self.assertEqual(original, router.read_bytes())
                    self.assertEqual([], list((project / ".usw/handoffs").glob("*.md")))

    def test_literal_tilde_directory_is_not_the_expanded_project(self):
        with tempfile.TemporaryDirectory() as raw:
            cwd = Path(raw).resolve()
            home = cwd / "home"
            for base in (home, cwd / "~"):
                shared = base / "project/usw/flows"
                shared.mkdir(parents=True)
                (shared / "review.md").write_bytes(b"review")
            result = subprocess.run([sys.executable, RUNNER.__file__, "inspect", "~/project", shared, "review"],
                                    cwd=cwd, env=dict(os.environ, HOME=str(home), USERPROFILE=str(home)), capture_output=True)
            self.assertEqual(2, result.returncode, result.stderr)
            self.assertEqual("shared_root_mismatch", json.loads(result.stderr)["error"])

    @unittest.skipIf(os.name == "nt", "POSIX resolves .. after following the directory symlink")
    def test_physical_project_is_shared_across_cli_commands(self):
        with tempfile.TemporaryDirectory() as raw:
            base = Path(raw).resolve()
            first, second = base / "first", base / "second"
            for project in (first, second):
                project.mkdir()
                INIT.initialize_usw(project)
                (project / "usw/flows/review.md").write_bytes(project.name.encode())
            (second / "child").mkdir()
            (first / "link").symlink_to(second / "child", target_is_directory=True)
            alias = first / "link/.."
            def invoke(module, *args, error=False):
                result = subprocess.run([sys.executable, module.__file__, *args], capture_output=True)
                self.assertEqual(2 if error else 0, result.returncode, result.stderr)
                return json.loads(result.stderr if error else result.stdout)
            shared = invoke(RUNNER, "config", alias)["shared_root"]
            self.assertEqual(second / "usw/flows", Path(shared))
            (second / "legacy").symlink_to(second / "usw/flows", target_is_directory=True)
            self.assertEqual("shared_root_mismatch", invoke(RUNNER, "inspect", alias, second / "legacy",
                                                          "review", error=True)["error"])
            self.assertEqual("shared_root_mismatch", invoke(RUNNER, "inspect", alias, first / "usw/flows",
                                                          "review", error=True)["error"])
            flow = invoke(RUNNER, "resolve", alias, alias / "usw/flows", "review", "input")
            self.assertEqual("second", flow["markdown"])
            started = invoke(HANDOFF, "begin", alias, "review", flow["origin"], flow["identity"], "input")
            self.assertTrue(Path(started["path"]).is_relative_to(second))
            self.assertEqual((), HANDOFF.validate_router((first / ".usw/HANDOFF.md").read_text(encoding="utf-8")))
            (second / "usw.yaml").write_bytes(b"schema_version: 1\nhandoff: " + b"9"*4500)
            for module, command in ((RUNNER, "config"), (HANDOFF, "show")):
                self.assertEqual("invalid_config", invoke(module, command, alias, error=True)["error"])

    def test_invalid_config_encoding_fails_before_writes_across_clis(self):
        with tempfile.TemporaryDirectory() as raw:
            project = Path(raw)
            config = project / "usw.yaml"
            config.write_bytes(b"schema_version: 1\n# \xff\n")
            for module, args in ((INIT, [project]), (HANDOFF, ["show", project]),
                                 (RUNNER, ["prepare-write", project, "review"])):
                with self.subTest(script=module.__file__):
                    result = subprocess.run([sys.executable, module.__file__, *args], capture_output=True)
                    self.assertNotEqual(0, result.returncode)
                    self.assertNotIn(b"Traceback", result.stderr)
                    if module is INIT:
                        self.assertIn(b"invalid_config", result.stderr + result.stdout)
                    else:
                        self.assertEqual("invalid_config", json.loads(result.stderr)["error"])
                    self.assertEqual([config], list(project.iterdir()))
                    self.assertEqual(b"schema_version: 1\n# \xff\n", config.read_bytes())

    def test_resume_reuses_registered_operation_and_exposes_changed_flow(self):
        with tempfile.TemporaryDirectory() as raw:
            project = Path(raw)
            INIT.initialize_usw(project)
            root = project / "usw/flows"
            target = root / "review.md"
            target.write_bytes(b"Read once")
            flow = RUNNER.resolve_markdown_flow(project, root, "review", origin="shared")
            path, op = HANDOFF.begin_handoff(project, flow.name, flow.origin, flow.identity, "task")
            HANDOFF.outcome_handoff(project, "paused", operation=op, done="sent", position="paused",
                                    next_action="verify", blocker="none", references=("receipt",))
            before = path.read_bytes()
            target.write_bytes(b"Changed")
            def invoke(module, *args):
                result = subprocess.run([sys.executable, module.__file__, *args], check=True, capture_output=True)
                return json.loads(result.stdout)
            show = invoke(HANDOFF, "resume", project, op)
            parsed = HANDOFF.parse_handoff(show["content"])
            self.assertEqual(op, parsed.metadata["Operation"])
            self.assertIn("receipt", parsed.sections["References"])
            checked = invoke(RUNNER, "inspect", project, root, "review", "--origin", "shared")
            self.assertNotEqual(parsed.metadata["Flow identity"], checked["identity"])
            self.assertEqual(before, path.read_bytes())
            target.write_bytes(b"Read once")
            checked = invoke(RUNNER, "inspect", project, root, "review", "--origin", "shared")
            self.assertEqual(parsed.metadata["Flow identity"], checked["identity"])
            self.assertEqual(op, invoke(HANDOFF, "assert-current", project, op)["operation"])
            HANDOFF.outcome_handoff(project, "completed", operation=op, done="sent, receipt verified",
                                    position="complete", next_action="none", blocker="none",
                                    references=("receipt",))
            self.assertEqual((op,), HANDOFF.validate_router((project / ".usw/HANDOFF.md").read_text(encoding="utf-8")))
            self.assertEqual("completed", HANDOFF.read_handoff(project, op)[2])

    def test_init_resolve_begin_outcome_and_finish(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            INIT.initialize_usw(project)
            flow = project / "usw/flows/review.md"
            flow.write_text("# Review\n\nFollow the input.\n", encoding="utf-8", newline="\n")

            invocation = RUNNER.prepare_markdown_run(
                project, project / "usw/flows", "review", "check the change"
            )
            router = project / ".usw/HANDOFF.md"
            first_state, operation = HANDOFF.begin_handoff(
                project,
                invocation.flow.name,
                invocation.flow.origin,
                invocation.flow.identity,
                invocation.user_input,
            )
            self.assertIn(
                operation, first_state.read_text(encoding="utf-8")
            )
            self.assertIn(
                HANDOFF.operation_relative_path(operation),
                router.read_text(encoding="utf-8"),
            )

            HANDOFF.outcome_handoff(
                project,
                "completed",
                operation=operation,
                done="Reviewed the change.",
                position="Flow completed.",
                next_action="Start another flow when needed.",
                blocker="None.",
                checks=("unit tests passed",),
                references=("review.md",),
            )
            self.assertEqual(
                "completed",
                HANDOFF.validate_handoff(
                    first_state.read_text(encoding="utf-8")
                ),
            )
            second_state, next_operation = HANDOFF.begin_handoff(
                project,
                invocation.flow.name,
                invocation.flow.origin,
                invocation.flow.identity,
                "new input",
            )
            self.assertNotEqual(operation, next_operation)
            self.assertEqual(
                "in_progress",
                HANDOFF.validate_handoff(
                    second_state.read_text(encoding="utf-8")
                ),
            )
            self.assertEqual(
                tuple(sorted((operation, next_operation))),
                HANDOFF.validate_router(
                    router.read_text(encoding="utf-8")
                ),
            )

            HANDOFF.finish_handoff(project, operation)
            HANDOFF.finish_handoff(project, next_operation)
            self.assertEqual(
                (),
                HANDOFF.validate_router(router.read_text(encoding="utf-8")),
            )

    def test_two_roots_aggregate_children_without_cross_operation_writes(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            INIT.initialize_usw(project)
            shared = project / "usw/flows"
            (shared / "root.md").write_text("Coordinate.\n", encoding="utf-8", newline="\n")
            (shared / "child.md").write_text("Inspect.\n", encoding="utf-8", newline="\n")
            root_invocations = [
                RUNNER.prepare_markdown_run(
                    project, shared, "root", value
                )
                for value in ("frontend", "backend")
            ]
            roots = []
            states = []
            for invocation in root_invocations:
                state, operation = HANDOFF.begin_handoff(
                    project,
                    invocation.flow.name,
                    invocation.flow.origin,
                    invocation.flow.identity,
                    invocation.user_input,
                )
                states.append(state)
                roots.append(
                    RUNNER.bind_root_execution(
                        invocation,
                        handoff_enabled=True,
                        operation=operation,
                    )
                )

            aggregates = []
            for index, root in enumerate(roots):
                child = RUNNER.prepare_nested_run(
                    project,
                    shared,
                    "child",
                    f"child {index}",
                    parent=root.context,
                    branch_label=f"branch-{index}",
                    assert_current=HANDOFF.assert_current_handoff,
                )
                result = RUNNER.record_nested_result(
                    child,
                    status="completed",
                    factual_result=f"Child {index} completed.",
                )
                aggregates.append(
                    RUNNER.collect_nested_results(
                        root.context, (result,)
                    )
                )

            HANDOFF.outcome_handoff(
                project,
                "completed",
                operation=roots[0].context.root_identity,
                done=aggregates[0].results[0].factual_result,
                position="First root completed.",
                next_action="Finish the first operation.",
                blocker="None.",
            )

            self.assertEqual(
                "completed",
                HANDOFF.validate_handoff(
                    states[0].read_text(encoding="utf-8")
                ),
            )
            self.assertEqual(
                "in_progress",
                HANDOFF.validate_handoff(
                    states[1].read_text(encoding="utf-8")
                ),
            )
            with self.assertRaisesRegex(RUNNER.FlowError, "another root"):
                RUNNER.collect_nested_results(
                    roots[1].context, aggregates[0].results
                )

    def test_quoted_handoff_false_disables_init_and_begin(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            (project / "usw.yaml").write_text(
                'schema_version: 1\n"handoff": false\n', encoding="utf-8"
            )
            local = project / ".usw"
            router = local / "HANDOFF.md"
            for existing in (False, True):
                with self.subTest(existing=existing):
                    if existing:
                        router.write_bytes(b"\xff")
                    INIT.initialize_usw(project)
                    self.assertEqual(existing, router.exists())
                    with self.assertRaisesRegex(HANDOFF.HandoffError, "handoff_disabled"):
                        HANDOFF.begin_handoff(
                            project, "demo", "shared", "sha256:" + "a" * 64, "input"
                        )
                    self.assertEqual(existing, router.exists())
                    if existing:
                        self.assertEqual(b"\xff", router.read_bytes())
                    self.assertFalse((local / "handoffs").exists())

    def test_handoff_false_runs_without_reading_existing_state(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            (project / "usw.yaml").write_text(
                "schema_version: 1\nhandoff: false\n", encoding="utf-8"
            )
            existing = project / ".usw/HANDOFF.md"
            existing.parent.mkdir()
            existing.write_text("invalid user bytes\n", encoding="utf-8", newline="\n")
            before = existing.read_bytes()

            INIT.initialize_usw(project)
            flow = project / "usw/flows/review.md"
            flow.write_text("Review.\n", encoding="utf-8", newline="\n")
            invocation = RUNNER.prepare_markdown_run(
                project, project / "usw/flows", "review", "input"
            )

            self.assertEqual("Review.\n", invocation.flow.markdown)
            self.assertEqual(before, existing.read_bytes())
            with self.assertRaisesRegex(HANDOFF.HandoffError, "disabled"):
                HANDOFF.read_handoff(project)
            self.assertEqual(before, existing.read_bytes())

    def test_old_flow_file_is_preserved_and_role_table_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            INIT.initialize_usw(project)
            legacy_flow = project / ".usw/FLOW.json"
            legacy_flow.write_text("{legacy", encoding="utf-8", newline="\n")
            old_role_table = (
                "# Developer Handoff\n\n"
                "| Subject | Role | Attempt | Current operation | Status | Updated |\n"
                "|---|---|---|---|---|---|\n"
                "| task/a/1 | Development | old:1/1 | op-001 | paused | 2026-07-30T10:00:00+03:00 |\n"
            )
            handoff = project / ".usw/HANDOFF.md"
            handoff.write_text(old_role_table, encoding="utf-8", newline="\n")
            flow = project / "usw/flows/review.md"
            flow.write_text("Review.\n", encoding="utf-8", newline="\n")

            invocation = RUNNER.prepare_markdown_run(
                project, project / "usw/flows", "review", "input"
            )
            self.assertEqual(1, len(invocation.warnings))
            with self.assertRaisesRegex(HANDOFF.HandoffError, "invalid_router"):
                HANDOFF.read_handoff(project)
            with self.assertRaisesRegex(HANDOFF.HandoffError, "invalid_router"):
                HANDOFF.begin_handoff(
                    project,
                    invocation.flow.name,
                    invocation.flow.origin,
                    invocation.flow.identity,
                    invocation.user_input,
                )
            self.assertEqual("{legacy", legacy_flow.read_text(encoding="utf-8"))
            self.assertEqual(old_role_table, handoff.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
