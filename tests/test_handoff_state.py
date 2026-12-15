import contextlib
import hashlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).parents[1]
SCRIPT = ROOT / "skills/usw-manage-handoff/scripts/handoff_state.py"
SPEC = importlib.util.spec_from_file_location("generic_handoff", SCRIPT)
HANDOFF = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
sys.modules[SPEC.name] = HANDOFF
SPEC.loader.exec_module(HANDOFF)


def legacy_operation_shape(content: str) -> str:
    lines = [
        line
        for line in content.splitlines()
        if not line.startswith(("- Summary: ", "- Started: "))
    ]
    workspace = lines.index("## Workspace")
    return "\n".join(lines[: workspace - 1]) + "\n"


class HandoffStateTests(unittest.TestCase):
    identity = "usw-markdown:shared:" + "a" * 64

    def save_versions(self, path, candidate):
        return {
            "base_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "candidate_sha256": hashlib.sha256(candidate.read_bytes()).hexdigest(),
        }

    def initialize(self, directory: str, *, enabled: bool = True) -> tuple[Path, Path]:
        project = Path(directory)
        (project / "usw.yaml").write_text(
            f"schema_version: 1\nhandoff: {'true' if enabled else 'false'}\n",
            encoding="utf-8",
        )
        local = project / ".usw"
        local.mkdir()
        handoff = local / "HANDOFF.md"
        handoff.write_text(HANDOFF.render_readable_router(), encoding="utf-8", newline="\n")
        return project, handoff

    def test_legacy_state_is_rejected_without_changes(self):
        for state in ("single-idle", "single-active", "old-operation"):
            for action in ("show", "resume", "parent", "begin", "outcome", "save", "finish", "cleanup", "cleanup-all"):
                with self.subTest(state=state, action=action), tempfile.TemporaryDirectory() as directory:
                    project, handoff = self.initialize(directory)
                    content = HANDOFF.render_begin("review", "shared", self.identity, "old input")
                    operation = HANDOFF.parse_handoff(content).metadata["Operation"]
                    operations = project / ".usw/handoffs"
                    operations.mkdir()
                    if state == "single-idle":
                        handoff.write_text(
                            "# Developer Handoff\n\n- Updated: 2026-07-30T10:00:00+00:00\n"
                            "- Status: idle\n\n## Active work\n\nNo active work.\n",
                            encoding="utf-8",
                        )
                    elif state == "single-active":
                        handoff.write_text(content, encoding="utf-8")
                    else:
                        handoff.write_text(HANDOFF.render_router([operation]), encoding="utf-8")
                        (operations / HANDOFF.operation_filename(operation)).write_text(
                            legacy_operation_shape(content), encoding="utf-8"
                        )
                    candidate = operations / HANDOFF.operation_candidate_filename(operation)
                    candidate.write_text(content, encoding="utf-8")
                    (operations / "unregistered.md").write_text("preserve me\n", encoding="utf-8")

                    def snapshot():
                        return {
                            p.relative_to(project): p.read_bytes()
                            for p in (project / ".usw").rglob("*")
                            if p.is_file() and p.name != ".lock"
                        }

                    before = snapshot()
                    actions = {
                        "show": lambda: HANDOFF.discover_handoffs(project),
                        "resume": lambda: HANDOFF.read_handoff(project),
                        "parent": lambda: HANDOFF.assert_current_handoff(project, operation),
                        "begin": lambda: HANDOFF.begin_handoff(project, "review", "shared", self.identity, "new input"),
                        "outcome": lambda: HANDOFF.outcome_handoff(
                            project, "paused", operation=operation, done="Checked.",
                            position="Paused.", next_action="Continue.", blocker="None.",
                        ),
                        "save": lambda: HANDOFF.save_handoff(project, operation, candidate),
                        "finish": lambda: HANDOFF.finish_handoff(project, operation),
                        "cleanup": lambda: HANDOFF.cleanup_handoffs(project),
                        "cleanup-all": lambda: HANDOFF.cleanup_handoffs(project, all_operations=True),
                    }
                    with self.assertRaises(HANDOFF.HandoffError):
                        actions[action]()
                    self.assertEqual(before, snapshot())

    def test_mutation_rejects_legacy_sibling_before_writing_target(self):
        for action in ("outcome", "save"):
            with self.subTest(action=action), tempfile.TemporaryDirectory() as directory:
                project, handoff = self.initialize(directory)
                path, operation = HANDOFF.begin_handoff(
                    project, "review", "shared", self.identity, "current input"
                )
                old_path, _ = HANDOFF.begin_handoff(
                    project, "review", "shared", self.identity, "old input"
                )
                old_path.write_text(
                    legacy_operation_shape(old_path.read_text(encoding="utf-8")),
                    encoding="utf-8",
                )
                candidate = project / ".usw" / HANDOFF.operation_candidate_relative_path(operation)
                candidate.write_text(
                    path.read_text(encoding="utf-8").replace("Nothing yet.", "Checked one file."),
                    encoding="utf-8",
                )
                paths = (handoff, path, old_path, candidate)
                before = [p.read_bytes() for p in paths]
                with self.assertRaisesRegex(HANDOFF.HandoffError, "invalid_handoff"):
                    if action == "save":
                        HANDOFF.save_handoff(
                            project, operation, candidate,
                            base_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                            candidate_sha256=hashlib.sha256(candidate.read_bytes()).hexdigest(),
                        )
                    else:
                        HANDOFF.outcome_handoff(
                            project, "paused", operation=operation, done="Checked one file.",
                            position="Paused.", next_action="Continue.", blocker="None.",
                        )
                self.assertEqual(before, [p.read_bytes() for p in paths])

    def test_full_operation_with_unknown_history_remains_supported(self):
        with tempfile.TemporaryDirectory() as directory:
            project, _ = self.initialize(directory)
            path, operation = HANDOFF.begin_handoff(
                project, "review", "shared", self.identity, "input"
            )
            content = path.read_text(encoding="utf-8")
            started = HANDOFF.parse_handoff(content).metadata["Started"]
            path.write_text(
                content.replace(f"- Started: {started}", "- Started: unknown")
                .replace("- Base revision: not-git", "- Base revision: unknown"),
                encoding="utf-8",
            )
            HANDOFF.read_handoff(project, operation)
            HANDOFF.outcome_handoff(
                project, "paused", operation=operation, done="Checked.",
                position="Paused.", next_action="Continue.", blocker="None.",
            )
            parsed = HANDOFF.parse_handoff(path.read_text(encoding="utf-8"))
            self.assertEqual("unknown", parsed.metadata["Started"])
            self.assertEqual("unknown", HANDOFF._parse_workspace(parsed.sections["Workspace"])[0])

    def test_project_root_is_exact_inside_parent_git_repo(self):
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            (parent / ".git").mkdir()
            project = parent / "nested"
            project.mkdir()

            self.assertEqual(project.resolve(), HANDOFF.find_project_root(project))

    def test_router_round_trips_empty_and_sorted_operations(self):
        empty = HANDOFF.render_router()
        self.assertEqual(
            "# Developer Handoff Router\n\n"
            "## Operations\n\n"
            "No registered operations.\n",
            empty,
        )
        self.assertEqual((), HANDOFF.validate_router(empty))

        first = "usw-operation:" + "1" * 64
        second = "usw-operation:" + "2" * 64
        content = HANDOFF.render_router([second, first])

        self.assertEqual((first, second), HANDOFF.validate_router(content))
        self.assertEqual(content, HANDOFF.render_router([first, second]))
        self.assertNotIn("Status", content)

    def test_runtime_router_shows_task_flow_status_operation_and_cleanup(self):
        with tempfile.TemporaryDirectory() as directory:
            project, handoff = self.initialize(directory)
            _, operation = HANDOFF.begin_handoff(
                project,
                "chat-review",
                "shared",
                self.identity,
                "Review the payment change",
                summary="Review payment change",
            )
            HANDOFF.outcome_handoff(
                project,
                "completed",
                operation=operation,
                done="Review completed.",
                position="At the terminal boundary.",
                next_action="Clean up the terminal handoff.",
                blocker="None.",
            )

            content = handoff.read_text(encoding="utf-8")
            self.assertIn(
                "| Task | Flow | Status | Operation | Updated |", content
            )
            self.assertIn(
                "| Review payment change | `chat-review` | `completed` |",
                content,
            )
            self.assertIn(
                f"[`{operation.removeprefix('usw-operation:')[:8]}…`]",
                content,
            )
            self.assertIn("`/usw-handoff cleanup`", content)
            self.assertNotIn("usw-routes", content)
            self.assertEqual((operation,), HANDOFF.validate_router(content))
            with self.assertRaisesRegex(HANDOFF.HandoffError, "table row"):
                HANDOFF.validate_router(
                    content.replace(
                        operation.removeprefix("usw-operation:")[:8],
                        "deadbeef",
                        1,
                    )
                )

    def test_router_rejects_duplicate_malformed_and_arbitrary_paths(self):
        operation = "usw-operation:" + "1" * 64
        entry = (
            f"- `{operation}` -> "
            f"`{HANDOFF.operation_relative_path(operation)}`"
        )
        prefix = "# Developer Handoff Router\n\n## Operations\n\n"

        for content in (
            prefix + f"{entry}\n{entry}\n",
            prefix + f"- `{operation}` -> `../outside.md`\n",
            prefix + f"- `{operation}` -> `handoffs/{'2' * 64}.md`\n",
            prefix + "No registered operations.\n" + entry + "\n",
        ):
            with self.subTest(content=content), self.assertRaises(
                HANDOFF.HandoffError
            ):
                HANDOFF.parse_router(content)

        with self.assertRaisesRegex(HANDOFF.HandoffError, "duplicate"):
            HANDOFF.render_router([operation, operation])

    def test_router_rejects_old_role_table(self):
        old_role_table = (
            "# Developer Handoff\n\n"
            "| Subject | Role | Attempt | Current operation | Status | Updated |\n"
            "|---|---|---|---|---|---|\n"
            "| task/a/1 | Development | x:1/1 | op-001 | paused | 2026-07-30T10:00:00+03:00 |\n"
        )
        with self.assertRaisesRegex(HANDOFF.HandoffError, "invalid_router"):
            HANDOFF.parse_router(old_role_table)

    def test_invalid_router_is_rejected_without_state_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            project, handoff = self.initialize(directory)
            malformed = "# Developer Handoff Router\ninvalid\n"
            handoff.write_text(malformed, encoding="utf-8", newline="\n")
            operations = project / ".usw/handoffs"
            operations.mkdir()
            existing = operations / "existing.md"
            existing.write_text("preserve me\n", encoding="utf-8", newline="\n")

            with self.assertRaisesRegex(HANDOFF.HandoffError, "invalid_router"):
                HANDOFF.begin_handoff(
                    project, "review", "shared", self.identity, "input"
                )

            self.assertEqual(malformed.encode(), handoff.read_bytes())
            self.assertEqual(b"preserve me\n", existing.read_bytes())
            self.assertEqual([existing], list(operations.iterdir()))

    def test_operation_paths_are_derived_and_read_descriptor_relative(self):
        with tempfile.TemporaryDirectory() as directory:
            project, _ = self.initialize(directory)
            content = HANDOFF.render_begin(
                "review", "shared", self.identity, "input"
            )
            operation = HANDOFF.parse_handoff(content).metadata["Operation"]

            with HANDOFF._locked_local_directory(project) as (_, local_descriptor):
                with HANDOFF._opened_operation_directory(
                    project, local_descriptor, create=True
                ) as (operation_directory, _):
                    self.assertEqual(
                        project / ".usw/handoffs",
                        operation_directory,
                    )
                    self.assertEqual(
                        0o700 if os.name != "nt" else operation_directory.stat().st_mode & 0o777,
                        operation_directory.stat().st_mode & 0o777
                    )
                    operation_path = (
                        operation_directory / HANDOFF.operation_filename(operation)
                    )
                    operation_path.write_text(content, encoding="utf-8", newline="\n")

                path, saved, parsed = HANDOFF._read_operation_at(
                    project, local_descriptor, operation
                )

            self.assertEqual(operation_path, path)
            self.assertEqual(content, saved)
            self.assertEqual(operation, parsed.metadata["Operation"])
            self.assertEqual(
                f"handoffs/{HANDOFF.operation_filename(operation)}",
                HANDOFF.operation_relative_path(operation),
            )
            for invalid in ("../../outside", "usw-operation:" + "g" * 64):
                with self.assertRaisesRegex(
                    HANDOFF.HandoffError, "operation identity"
                ):
                    HANDOFF.operation_filename(invalid)

    def test_operation_directory_symlink_and_identity_mismatch_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            project, _ = self.initialize(directory)
            outside = project / "outside"
            outside.mkdir()
            os.symlink(outside, project / ".usw/handoffs")

            with HANDOFF._locked_local_directory(project) as (_, descriptor):
                with self.assertRaisesRegex(HANDOFF.HandoffError, "unsafe"):
                    with HANDOFF._opened_operation_directory(project, descriptor):
                        pass

        with tempfile.TemporaryDirectory() as directory:
            project, _ = self.initialize(directory)
            first_content = HANDOFF.render_begin(
                "review", "shared", self.identity, "first"
            )
            second_content = HANDOFF.render_begin(
                "review", "shared", self.identity, "second"
            )
            first = HANDOFF.parse_handoff(first_content).metadata["Operation"]
            second = HANDOFF.parse_handoff(second_content).metadata["Operation"]
            operation_directory = project / ".usw/handoffs"
            operation_directory.mkdir()
            victim = project / "victim.md"
            victim.write_text(first_content, encoding="utf-8", newline="\n")
            os.symlink(
                victim,
                operation_directory / HANDOFF.operation_filename(first),
            )

            with HANDOFF._locked_local_directory(project) as (_, descriptor):
                with self.assertRaisesRegex(HANDOFF.HandoffError, "unsafe"):
                    HANDOFF._read_operation_at(project, descriptor, first)

                mismatched = (
                    operation_directory / HANDOFF.operation_filename(second)
                )
                mismatched.write_text(first_content, encoding="utf-8", newline="\n")
                with self.assertRaisesRegex(
                    HANDOFF.HandoffError, "identity does not match"
                ):
                    HANDOFF._read_operation_at(project, descriptor, second)

    def test_show_and_resume_use_zero_one_many_discovery(self):
        with tempfile.TemporaryDirectory() as directory:
            project, _ = self.initialize(directory)
            empty = subprocess.run(
                [sys.executable, str(SCRIPT), "show", str(project)],
                check=True,
                capture_output=True,
                text=True,
            )
            empty_payload = json.loads(empty.stdout)
            self.assertEqual("idle", empty_payload["status"])
            self.assertNotIn("legacy", empty_payload)

            first_path, first = HANDOFF.begin_handoff(
                project, "review", "shared", self.identity, "first"
            )
            path, content, status = HANDOFF.read_handoff(project)
            self.assertEqual(
                (first_path, "in_progress"),
                (path, status),
            )
            self.assertIn(first, content)
            selected = subprocess.run(
                [sys.executable, str(SCRIPT), "show", str(project)],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertNotIn("legacy", json.loads(selected.stdout))

            _, second = HANDOFF.begin_handoff(
                project, "review", "shared", self.identity, "second"
            )
            with self.assertRaisesRegex(
                HANDOFF.HandoffError, "select one"
            ):
                HANDOFF.read_handoff(project)

            selected_path, selected_content, selected_status = (
                HANDOFF.read_handoff(project, first)
            )
            self.assertEqual(first_path, selected_path)
            self.assertEqual("in_progress", selected_status)
            self.assertIn(first, selected_content)

            for command in ("show", "resume"):
                many = subprocess.run(
                    [sys.executable, str(SCRIPT), command, str(project)],
                    check=True,
                    capture_output=True,
                    text=True,
                )
                payload = json.loads(many.stdout)
                self.assertEqual("selection_required", payload["status"])
                self.assertNotIn("legacy", payload)
                operations = {
                    item["operation"]: item for item in payload["operations"]
                }
                self.assertEqual({first, second}, set(operations))
                self.assertEqual("first", operations[first]["summary"])
                self.assertEqual("second", operations[second]["summary"])
                for item in operations.values():
                    self.assertEqual("review", item["flow"])
                    self.assertEqual("in_progress", item["status"])
                    self.assertEqual(item["started"], item["updated"])
                    self.assertTrue(Path(item["path"]).is_file())

    def test_handoff_json_in_restricted_output_encoding(self):
        with tempfile.TemporaryDirectory(prefix="путь") as raw:
            project, _ = self.initialize(raw)
            _, operation = HANDOFF.begin_handoff(project, "review", "shared", self.identity, "сверить")
            for encoding in ("ascii", "cp1252"):
                env = dict(os.environ, PYTHONIOENCODING=encoding)
                command = [sys.executable, SCRIPT, "show", project]
                result = subprocess.run([*command, operation], capture_output=True, env=env)
                self.assertEqual(0, result.returncode, result.stderr)
                self.assertIn("сверить", json.loads(result.stdout)["content"])
                result = subprocess.run([*command, "нет"], capture_output=True, env=env)
                self.assertEqual(2, result.returncode)
                self.assertIn("error", json.loads(result.stderr))

    def test_json_line_separators_round_trip_input_digest_and_workspace(self):
        for ch in ("\u0085", "\u2028", "\u2029"):
            with self.subTest(ch=ord(ch)), tempfile.TemporaryDirectory() as raw:
                project, _ = self.initialize(raw)
                text = f"а{ch}б\\u2028"
                path, op = HANDOFF.begin_handoff(project, "review", "shared", self.identity,
                                                text, expected_writes=(text,))
                _, content, _ = HANDOFF.read_handoff(project, op)
                self.assertNotIn(ch, content)
                parsed = HANDOFF.parse_handoff(content)
                self.assertEqual(text, json.loads(parsed.sections["Input"]))
                self.assertEqual("sha256:" + hashlib.sha256(text.encode()).hexdigest(),
                                 parsed.metadata["Input digest"])
                self.assertEqual((text,), HANDOFF._parse_workspace(parsed.sections["Workspace"])[1])

    def test_begin_binds_origin_flow_and_exact_input(self):
        with tempfile.TemporaryDirectory() as directory:
            project, handoff = self.initialize(directory)
            path, operation = HANDOFF.begin_handoff(
                project,
                "review",
                "shared",
                self.identity,
                "exact\n## not-a-handoff-section\ninput",
            )
            parsed = HANDOFF.parse_handoff(path.read_text(encoding="utf-8"))

            self.assertEqual(
                project.resolve()
                / ".usw"
                / HANDOFF.operation_relative_path(operation),
                path,
            )
            self.assertEqual("in_progress", parsed.status)
            self.assertEqual(operation, parsed.metadata["Operation"])
            self.assertRegex(parsed.metadata["Invocation"], r"^[0-9a-f]{32}$")
            self.assertEqual(
                '"exact\\n## not-a-handoff-section\\ninput"',
                parsed.sections["Input"],
            )
            if os.name != "nt":
                # Windows does not implement POSIX permission bits, so handoff
                # documents are not mode-restricted there. See the platform
                # section of the README.
                self.assertEqual(0o600, path.stat().st_mode & 0o777)
            self.assertEqual(
                (operation,),
                HANDOFF.parse_router(
                    handoff.read_text(encoding="utf-8")
                ).operations,
            )

    def test_begin_records_summary_start_and_workspace_context(self):
        with tempfile.TemporaryDirectory() as directory:
            project, _ = self.initialize(directory)
            subprocess.run(
                ["git", "init", "-q", str(project)],
                check=True,
            )
            subprocess.run(
                [
                    "git",
                    "-C",
                    str(project),
                    "-c",
                    "user.name=USW Test",
                    "-c",
                    "user.email=usw@example.invalid",
                    "commit",
                    "--allow-empty",
                    "-qm",
                    "initial",
                ],
                check=True,
            )
            revision = subprocess.run(
                ["git", "-C", str(project), "rev-parse", "HEAD"],
                check=True,
                capture_output=True,
                text=True,
            ).stdout.strip()

            path, _ = HANDOFF.begin_handoff(
                project,
                "review",
                "shared",
                self.identity,
                "review authentication",
                summary="  Review authentication safely  ",
                expected_writes=("src/auth.py", "tests/test_auth.py"),
            )
            parsed = HANDOFF.parse_handoff(path.read_text(encoding="utf-8"))

            self.assertEqual(
                "Review authentication safely",
                parsed.metadata["Summary"],
            )
            self.assertEqual(
                parsed.metadata["Started"],
                parsed.metadata["Updated"],
            )
            self.assertEqual(
                "\n".join(
                    (
                        f"- Base revision: {revision}",
                        '- Expected writes: ["src/auth.py", "tests/test_auth.py"]',
                        "- Observed changes: []",
                    )
                ),
                parsed.sections["Workspace"],
            )

    def test_workspace_base_distinguishes_unborn_from_git_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            project, _ = self.initialize(directory)
            subprocess.run(
                ["git", "init", "-q", str(project)],
                check=True,
            )

            self.assertEqual("unborn", HANDOFF._workspace_base(project))

            failed = subprocess.CompletedProcess(
                args=("git",),
                returncode=128,
                stdout="",
                stderr="fatal: cannot read git metadata",
            )
            with mock.patch.object(HANDOFF.subprocess, "run", return_value=failed):
                self.assertEqual("unknown", HANDOFF._workspace_base(project))

            symbolic = subprocess.CompletedProcess(
                args=("git",),
                returncode=0,
                stdout="refs/heads/main\n",
                stderr="",
            )
            with mock.patch.object(
                HANDOFF.subprocess,
                "run",
                side_effect=(failed, symbolic, failed),
            ):
                self.assertEqual("unknown", HANDOFF._workspace_base(project))

    def test_workspace_base_ignores_inherited_git_repository_selection(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            project = root / "project"
            foreign = root / "foreign"
            project.mkdir()
            foreign.mkdir()
            self.initialize(str(project))
            for repository, message in (
                (project, "project revision"),
                (foreign, "foreign revision"),
            ):
                subprocess.run(
                    ["git", "init", "-q", str(repository)],
                    check=True,
                )
                subprocess.run(
                    [
                        "git",
                        "-C",
                        str(repository),
                        "-c",
                        "user.name=USW Test",
                        "-c",
                        "user.email=usw@example.invalid",
                        "commit",
                        "--allow-empty",
                        "-qm",
                        message,
                    ],
                    check=True,
                )
            project_revision = subprocess.run(
                ["git", "-C", str(project), "rev-parse", "HEAD"],
                check=True,
                capture_output=True,
                text=True,
            ).stdout.strip()

            with mock.patch.dict(
                os.environ,
                {"GIT_DIR": str(foreign / ".git")},
                clear=False,
            ):
                self.assertEqual(project_revision, HANDOFF._workspace_base(project))

    def test_begin_derives_a_bounded_one_line_summary(self):
        content = HANDOFF.render_begin(
            "review",
            "shared",
            self.identity,
            "  Review   authentication\n" + "carefully " * 30,
        )

        summary = HANDOFF.parse_handoff(content).metadata["Summary"]

        self.assertLessEqual(len(summary), 120)
        self.assertNotIn("\n", summary)
        self.assertTrue(summary.startswith("Review authentication carefully"))

    def test_outcome_reads_neighbors_once_and_verifies_published_bytes(self):
        for count in (1, 50, 250):
            with self.subTest(count=count), tempfile.TemporaryDirectory() as raw:
                project, router = self.initialize(raw)
                folder = router.parent / "handoffs"
                folder.mkdir()
                operations = []
                for i in range(count):
                    content = HANDOFF.render_begin("review", "shared", self.identity, f"task {i}")
                    op = HANDOFF.parse_handoff(content).metadata["Operation"]
                    operations.append(op)
                    (folder / HANDOFF.operation_filename(op)).write_bytes(content.encode())
                router.write_bytes(HANDOFF.render_router(operations).encode())
                with mock.patch.object(HANDOFF, "_read_regular_at", wraps=HANDOFF._read_regular_at) as read:
                    HANDOFF.outcome_handoff(project, "completed", operation=op, done="done",
                                            position="done", next_action="none", blocker="none")
                names = [call.args[1] for call in read.call_args_list if call.args[1] != "HANDOFF.md"]
                expected = [HANDOFF.operation_filename(item) for item in operations]
                self.assertEqual(count + 1, len(names))
                self.assertCountEqual([*expected, HANDOFF.operation_filename(op)], names)
                published = router.read_bytes()
                self.assertEqual("completed", HANDOFF.read_handoff(project, op)[2])
                HANDOFF.discover_handoffs(project)
                self.assertEqual(published, router.read_bytes())

    def test_bad_neighbor_identified_and_recovered_without_dropping_routes(self):
        with tempfile.TemporaryDirectory() as raw:
            project, router = self.initialize(raw)
            good_path, good = HANDOFF.begin_handoff(project, "review", "shared", self.identity, "first")
            bad_path, bad = HANDOFF.begin_handoff(project, "review", "shared", self.identity, "second")
            backup = bad_path.read_bytes()
            def outcome():
                HANDOFF.outcome_handoff(project, "paused", operation=good, done="done", position="paused",
                                        next_action="continue", blocker="none")
            def begin():
                return HANDOFF.begin_handoff(project, "review", "shared", self.identity, "next")
            def snapshot():
                return {p: p.read_bytes() for p in router.parent.rglob("*") if p.is_file()}
            huge = b"9" * 5000
            for content in (b"broken", b"\xff", good_path.read_bytes(),
                            backup.replace(b'"second"', huge),
                            backup.replace(b"Expected writes: []", b"Expected writes: [" + huge + b"]")):
                bad_path.write_bytes(content)
                before = snapshot()
                self.assertEqual("in_progress", HANDOFF.read_handoff(project, good)[2])
                for try_write in (outcome, begin, lambda: HANDOFF.discover_handoffs(project)):
                    with self.assertRaises(HANDOFF.HandoffError) as caught:
                        try_write()
                    self.assertIn(bad, caught.exception.detail)
                    self.assertIn(str(bad_path), caught.exception.detail)
                    self.assertEqual(before, snapshot())
                result = subprocess.run([sys.executable, SCRIPT, "show", project, bad], capture_output=True)
                self.assertEqual(2, result.returncode)
                detail = json.loads(result.stderr)["detail"]
                self.assertIn(bad, detail)
                self.assertIn(str(bad_path), detail)
                self.assertEqual(before, snapshot())
            bad_path.unlink()
            with self.assertRaisesRegex(HANDOFF.HandoffError, "registered operation document is missing") as error:
                HANDOFF.discover_handoffs(project)
            self.assertIn(bad, error.exception.detail)
            self.assertIn(str(bad_path), error.exception.detail)
            self.assertEqual(bad, HANDOFF.parse_handoff(backup.decode()).metadata["Operation"])
            bad_path.write_bytes(backup)
            outcome()
            _, new = begin()
            self.assertEqual({good, bad, new}, set(HANDOFF.validate_router(router.read_text(encoding="utf-8"))))
            self.assertEqual("paused", HANDOFF.read_handoff(project, good)[2])

    def test_fractional_timestamp_precision_survives_parsing(self):
        with tempfile.TemporaryDirectory() as raw:
            project, _ = self.initialize(raw)
            path, _ = HANDOFF.begin_handoff(project, "review", "shared", self.identity, "task")
            text = path.read_text(encoding="utf-8")
            updated = HANDOFF.parse_handoff(text).metadata["Updated"]
            for digits in ("1", "12", "123", "1234", "12345", "123456"):
                for zone in ("Z", "+03:00"):
                    value = f"2026-03-03T10:36:01.{digits}{zone}"
                    with self.subTest(value=value):
                        doc = text.replace(f"Updated: {updated}", f"Updated: {value}")
                        self.assertEqual(value, HANDOFF.parse_handoff(doc).metadata["Updated"])
            with self.assertRaises(HANDOFF.HandoffError):
                HANDOFF.parse_handoff(text.replace(f"Updated: {updated}", "Updated: 2026-03-03T10:36:01.1234567Z"))

    def test_discovery_validates_time_and_router_before_any_replacement(self):
        for defect in ("time", "offset", "renderer"):
            with self.subTest(defect=defect), tempfile.TemporaryDirectory() as raw:
                project, router = self.initialize(raw)
                path, op = HANDOFF.begin_handoff(project, "review", "shared", self.identity, "task")
                if defect != "renderer":
                    text = path.read_text(encoding="utf-8")
                    updated = HANDOFF.parse_handoff(text).metadata["Updated"]
                    broken = "2026-10-04`00:00:00+00:00" if defect == "time" else "2026-10-04T00:00:00+00:60"
                    path.write_bytes(text.replace(f"Updated: {updated}", "Updated: " + broken).encode())
                    context = contextlib.nullcontext()
                else:
                    context = mock.patch.object(HANDOFF, "render_readable_router", return_value="not valid")
                before = router.read_bytes(), path.read_bytes()
                with context, self.assertRaises(HANDOFF.HandoffError):
                    HANDOFF.discover_handoffs(project)
                self.assertEqual(before, (router.read_bytes(), path.read_bytes()))
                self.assertEqual((op,), HANDOFF.validate_router(router.read_text(encoding="utf-8")))

    def test_invalid_started_timestamp_names_started_field(self):
        content = HANDOFF.render_begin(
            "review", "shared", self.identity, "input"
        )
        started = HANDOFF.parse_handoff(content).metadata["Started"]
        content = content.replace(
            f"- Started: {started}",
            "- Started: not-a-timestamp",
        )

        with self.assertRaisesRegex(
            HANDOFF.HandoffError,
            "Started must be ISO 8601",
        ):
            HANDOFF.parse_handoff(content)

    def test_workspace_hints_are_bounded(self):
        with self.assertRaisesRegex(HANDOFF.HandoffError, "at most 32"):
            HANDOFF.render_begin(
                "review",
                "shared",
                self.identity,
                "input",
                expected_writes=tuple(f"area-{index}" for index in range(33)),
            )
        with self.assertRaisesRegex(HANDOFF.HandoffError, "bounded lines"):
            HANDOFF.render_begin(
                "review",
                "shared",
                self.identity,
                "input",
                expected_writes=("x" * 241,),
            )

    def test_workspace_rejects_non_string_hints(self):
        content = HANDOFF.render_begin(
            "review",
            "shared",
            self.identity,
            "input",
        ).replace("- Expected writes: []", "- Expected writes: [1]")

        with self.assertRaisesRegex(HANDOFF.HandoffError, "bounded lines"):
            HANDOFF.parse_handoff(content)

    def test_cli_outcome_preserves_repeated_done_facts(self):
        with tempfile.TemporaryDirectory() as directory:
            project, _ = self.initialize(directory)
            path, operation = HANDOFF.begin_handoff(
                project, "review", "shared", self.identity, "review auth"
            )
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "outcome", str(project), "paused",
                 "--operation", operation,
                 "--done", "First fact.", "--done", "Second fact.",
                 "--done", "Third fact.", "--position", "Paused.",
                 "--next-action", "Continue.", "--blocker", "none"],
                capture_output=True, text=True,
            )
            self.assertEqual(0, result.returncode, result.stderr)
            state = HANDOFF.parse_handoff(path.read_text(encoding="utf-8"))
            self.assertEqual("First fact.\n\nSecond fact.\n\nThird fact.",
                             state.sections["Done"])

    def test_cli_outcome_rejects_empty_repeated_done_without_writing(self):
        for facts in (("", "valid"), ("valid", " ", "later"), ("valid", "")):
            with self.subTest(facts=facts), tempfile.TemporaryDirectory() as directory:
                project, router = self.initialize(directory)
                path, operation = HANDOFF.begin_handoff(
                    project, "review", "shared", self.identity, "review auth"
                )
                before = path.read_bytes(), router.read_bytes()
                done_args = [item for fact in facts for item in ("--done", fact)]
                result = subprocess.run(
                    [sys.executable, str(SCRIPT), "outcome", str(project), "paused",
                     "--operation", operation, *done_args, "--position", "Paused.",
                     "--next-action", "Continue.", "--blocker", "none"],
                    capture_output=True, text=True,
                )
                self.assertEqual(2, result.returncode)
                self.assertEqual("invalid_outcome", json.loads(result.stderr)["error"])
                self.assertEqual(before, (path.read_bytes(), router.read_bytes()))

    def test_cli_carries_workspace_hints_from_begin_to_outcome(self):
        with tempfile.TemporaryDirectory() as directory:
            project, _ = self.initialize(directory)
            begun = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "begin",
                    str(project),
                    "review",
                    "shared",
                    self.identity,
                    "review auth",
                    "--summary",
                    "Review auth",
                    "--expected-write",
                    "src/auth.py",
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            begin_payload = json.loads(begun.stdout)

            subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "outcome",
                    str(project),
                    "completed",
                    "--operation",
                    begin_payload["operation"],
                    "--done",
                    "Review complete.",
                    "--position",
                    "At the end.",
                    "--next-action",
                    "Finish the operation.",
                    "--blocker",
                    "None.",
                    "--observed-change",
                    "src/auth.py",
                ],
                check=True,
                capture_output=True,
                text=True,
            )

            state = HANDOFF.parse_handoff(
                Path(begin_payload["path"]).read_text(encoding="utf-8")
            )
            _, expected, observed = HANDOFF._parse_workspace(
                state.sections["Workspace"]
            )
            self.assertEqual("Review auth", state.metadata["Summary"])
            self.assertEqual(("src/auth.py",), expected)
            self.assertEqual(("src/auth.py",), observed)

    def test_outcome_preserves_workspace_context_and_records_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            project, _ = self.initialize(directory)
            path, operation = HANDOFF.begin_handoff(
                project,
                "review",
                "shared",
                self.identity,
                "review auth",
                summary="Review auth",
                expected_writes=("src/auth.py",),
            )
            before = HANDOFF.parse_handoff(path.read_text(encoding="utf-8"))
            base, expected, _ = HANDOFF._parse_workspace(
                before.sections["Workspace"]
            )

            with mock.patch.object(
                HANDOFF,
                "_timestamp",
                return_value="2026-07-31T12:00:00+00:00",
            ):
                HANDOFF.outcome_handoff(
                    project,
                    "completed",
                    operation=operation,
                    done="Authentication reviewed.",
                    position="Review complete.",
                    next_action="Finish the operation.",
                    blocker="None.",
                    observed_changes=("src/auth.py", "tests/test_auth.py"),
                )

            after = HANDOFF.parse_handoff(path.read_text(encoding="utf-8"))
            after_base, after_expected, observed = HANDOFF._parse_workspace(
                after.sections["Workspace"]
            )
            self.assertEqual(before.metadata["Started"], after.metadata["Started"])
            self.assertEqual("2026-07-31T12:00:00+00:00", after.metadata["Updated"])
            self.assertEqual((base, expected), (after_base, after_expected))
            self.assertEqual(
                ("src/auth.py", "tests/test_auth.py"),
                observed,
            )

    def test_save_rejects_legacy_operation_candidate(self):
        with tempfile.TemporaryDirectory() as directory:
            project, _ = self.initialize(directory)
            path, operation = HANDOFF.begin_handoff(
                project,
                "review",
                "shared",
                self.identity,
                "input",
            )
            candidate = (
                project
                / ".usw"
                / HANDOFF.operation_candidate_relative_path(operation)
            )
            candidate.write_text(
                legacy_operation_shape(path.read_text(encoding="utf-8")),
                encoding="utf-8",
            )
            before = path.read_bytes()

            with self.assertRaisesRegex(HANDOFF.HandoffError, "invalid_handoff"):
                HANDOFF.save_handoff(project, operation, candidate, **self.save_versions(path, candidate))

            self.assertEqual(before, path.read_bytes())
            self.assertTrue(candidate.exists())

    def test_save_preserves_started_and_workspace_baseline(self):
        replacements = (
            (
                "started",
                lambda content, parsed: content.replace(
                    f'- Started: {parsed.metadata["Started"]}',
                    "- Started: 2026-07-01T00:00:00+00:00",
                ),
            ),
            (
                "base revision",
                lambda content, parsed: content.replace(
                    "- Base revision: not-git",
                    "- Base revision: unknown",
                ),
            ),
            (
                "expected writes",
                lambda content, parsed: content.replace(
                    '- Expected writes: ["src/auth.py"]',
                    '- Expected writes: ["src/other.py"]',
                ),
            ),
        )
        for name, replace in replacements:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                project, _ = self.initialize(directory)
                path, operation = HANDOFF.begin_handoff(
                    project,
                    "review",
                    "shared",
                    self.identity,
                    "input",
                    expected_writes=("src/auth.py",),
                )
                content = path.read_text(encoding="utf-8")
                parsed = HANDOFF.parse_handoff(content)
                candidate = (
                    project
                    / ".usw"
                    / HANDOFF.operation_candidate_relative_path(operation)
                )
                candidate.write_text(
                    replace(content, parsed),
                    encoding="utf-8",
                )

                with self.assertRaisesRegex(
                    HANDOFF.HandoffError,
                    "immutable recovery context",
                ):
                    HANDOFF.save_handoff(project, operation, candidate, **self.save_versions(path, candidate))

                self.assertEqual(content, path.read_text(encoding="utf-8"))

    def test_operation_identity_is_unique_and_changes_with_input_and_origin(self):
        first = HANDOFF.parse_handoff(
            HANDOFF.render_begin("review", "shared", self.identity, "one")
        )
        repeated = HANDOFF.parse_handoff(
            HANDOFF.render_begin("review", "shared", self.identity, "one")
        )
        different_input = HANDOFF.parse_handoff(
            HANDOFF.render_begin("review", "shared", self.identity, "two")
        )
        local_identity = "usw-markdown:local:" + "a" * 64
        local = HANDOFF.parse_handoff(
            HANDOFF.render_begin("review", "local", local_identity, "one")
        )
        self.assertNotEqual(
            first.metadata["Operation"], repeated.metadata["Operation"]
        )
        self.assertNotEqual(
            first.metadata["Invocation"], repeated.metadata["Invocation"]
        )
        self.assertNotEqual(
            first.metadata["Operation"], different_input.metadata["Operation"]
        )
        self.assertNotEqual(
            first.metadata["Operation"], local.metadata["Operation"]
        )

    def test_recoverable_statuses_do_not_block_independent_begin(self):
        for status in sorted(HANDOFF.RECOVERABLE_STATUSES):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as directory:
                project, handoff = self.initialize(directory)
                path, first = HANDOFF.begin_handoff(
                    project, "review", "shared", self.identity, "input"
                )
                active = path.read_text(encoding="utf-8").replace(
                    "- Status: in_progress", f"- Status: {status}"
                )
                path.write_text(active, encoding="utf-8", newline="\n")
                _, second = HANDOFF.begin_handoff(
                    project, "review", "shared", self.identity, "new input"
                )
                self.assertNotEqual(first, second)
                self.assertEqual(
                    tuple(sorted((first, second))),
                    HANDOFF.parse_router(
                        handoff.read_text(encoding="utf-8")
                    ).operations,
                )

    def test_terminal_statuses_remain_registered_after_new_begin(self):
        for status in sorted(HANDOFF.TERMINAL_STATUSES):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as directory:
                project, handoff = self.initialize(directory)
                first_path, first = HANDOFF.begin_handoff(
                    project, "review", "shared", self.identity, "first input"
                )
                HANDOFF.outcome_handoff(
                    project,
                    status,
                    operation=first,
                    done="First operation stopped.",
                    position="At a terminal boundary.",
                    next_action="Start another flow when needed.",
                    blocker="None.",
                )

                second_path, second = HANDOFF.begin_handoff(
                    project, "review", "shared", self.identity, "second input"
                )

                self.assertNotEqual(first, second)
                self.assertEqual(
                    tuple(sorted((first, second))),
                    HANDOFF.parse_router(
                        handoff.read_text(encoding="utf-8")
                    ).operations,
                )
                self.assertEqual(
                    status,
                    HANDOFF.validate_handoff(
                        first_path.read_text(encoding="utf-8")
                    ),
                )
                current = HANDOFF.parse_handoff(
                    second_path.read_text(encoding="utf-8")
                )
                self.assertEqual("in_progress", current.status)
                self.assertEqual('"second input"', current.sections["Input"])

    def test_unpublished_write_failures_leave_the_previous_tree_intact(self):
        for action in ("begin", "outcome"):
            for step in ("write", "flush", "fsync", "close"):
                with self.subTest(action=action, step=step), tempfile.TemporaryDirectory() as raw:
                    project, router = self.initialize(raw)
                    _, op = HANDOFF.begin_handoff(project, "review", "shared", self.identity, "first")
                    def snapshot():
                        return {p: p.read_bytes() for p in router.parent.rglob("*") if p.is_file()}
                    before = snapshot()
                    fdopen, sync = os.fdopen, os.fsync
                    def check(stage):
                        if stage == step:
                            raise OSError(f"{step} failed")
                    def writer(fd, mode, **kwargs):
                        handle = fdopen(fd, mode, **kwargs)
                        wrapper = mock.MagicMock(wraps=handle)
                        wrapper.__enter__.return_value = wrapper
                        def finish(*_):
                            handle.close()
                            check("close")
                        wrapper.__exit__.side_effect = finish
                        wrapper.write.side_effect = lambda text: (handle.write(text), check("write"))
                        wrapper.flush.side_effect = lambda: (handle.flush(), check("flush"))
                        return wrapper
                    with (mock.patch.object(HANDOFF, "_workspace_base", return_value="not-git"),
                          mock.patch.object(os, "fdopen", side_effect=lambda *a, **kw: writer(*a, **kw)
                                            if len(a) > 1 and a[1] == "w" else fdopen(*a, **kw)),
                          mock.patch.object(os, "fsync", side_effect=lambda fd: (check("fsync"), sync(fd))),
                          self.assertRaisesRegex(OSError, f"{step} failed")):
                        if action == "begin":
                            HANDOFF.begin_handoff(project, "review", "shared", self.identity, "private")
                        else:
                            HANDOFF.outcome_handoff(project, "paused", operation=op, done="private",
                                                    position="paused", next_action="continue", blocker="none")
                    self.assertEqual(before, snapshot())

    def test_begin_rollback_never_unlinks_a_replacement_document(self):
        with tempfile.TemporaryDirectory() as raw:
            project, router = self.initialize(raw)
            def replace(*args, **kwargs):
                path, = (router.parent / "handoffs").glob("*.md")
                path.rename(path.with_suffix(".saved"))
                path.write_bytes(b"foreign")
                raise OSError("publication failed")
            with mock.patch.object(HANDOFF, "_write_readable_router_locked", replace):
                with self.assertRaisesRegex(OSError, "publication failed"):
                    HANDOFF.begin_handoff(project, "review", "shared", self.identity, "test")
            self.assertEqual([b"foreign"], [p.read_bytes() for p in (router.parent / "handoffs").glob("*.md")])

    def test_outcome_does_not_replace_or_remove_foreign_staging_files(self):
        for stage in ("before", "after"):
            with self.subTest(stage=stage), tempfile.TemporaryDirectory() as raw:
                project, router = self.initialize(raw)
                path, op = HANDOFF.begin_handoff(project, "review", "shared", self.identity, "test")
                before = path.read_bytes()
                probe = HANDOFF.SAFE_ACCESS.open_safe_directory(path.parent)
                backend = type(probe)
                probe.close()
                write, replace = backend.write_exclusive, backend.replace
                def swap(handle, name, content, mode):
                    created = write(handle, name, content, mode)
                    if stage == "before" and handle.path == path.parent:
                        (path.parent / name).rename(path.parent / "saved")
                        (path.parent / name).write_bytes(b"foreign")
                    return created
                def reuse(handle, name, dest):
                    replace(handle, name, dest)
                    if stage == "after" and dest == path.name:
                        (path.parent / name).write_bytes(b"foreign")
                error = self.assertRaises((HANDOFF.HandoffError, OSError)) if stage == "before" else contextlib.nullcontext()
                with mock.patch.object(backend, "write_exclusive", swap), mock.patch.object(backend, "replace", reuse), error:
                    HANDOFF.outcome_handoff(project, "paused", operation=op, done="private",
                                            position="paused", next_action="continue", blocker="none")
                self.assertEqual([b"foreign"], [p.read_bytes() for p in path.parent.glob(".*.tmp")])
                if stage == "before":
                    self.assertEqual(before, path.read_bytes())

    def test_begin_preserves_published_operation_after_router_failure(self):
        backend = (
            HANDOFF._DescriptorDirectory
            if HANDOFF.SAFE_ACCESS.supports_descriptor_relative_access()
            else HANDOFF._PathnameDirectory
        )
        for failure in ("sync", "readback"):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as directory:
                project, handoff = self.initialize(directory)
                local = (project / ".usw").resolve()
                original_sync = backend.sync
                original_read = backend.read_text
                injected = False

                def fail_once(handle, phase):
                    nonlocal injected
                    if (
                        not injected and failure == phase and handle.path == local
                        and HANDOFF.parse_router(handoff.read_text(encoding="utf-8")).operations
                    ):
                        injected = True
                        raise OSError("router publication failure")

                def sync(handle):
                    original_sync(handle)
                    fail_once(handle, "sync")

                def read_text(handle, name):
                    content = original_read(handle, name)
                    if name == "HANDOFF.md":
                        fail_once(handle, "readback")
                    return content

                with (
                    mock.patch.object(backend, "sync", sync),
                    mock.patch.object(backend, "read_text", read_text),
                    self.assertRaisesRegex(
                        OSError if failure == "sync" else HANDOFF.HandoffError,
                        "router publication failure" if failure == "sync" else "unsafe file",
                    ),
                ):
                    HANDOFF.begin_handoff(
                        project, "review", "shared", self.identity, "original input"
                    )

                self.assertTrue(injected)
                operations = HANDOFF.parse_router(handoff.read_text(encoding="utf-8")).operations
                self.assertEqual(1, len(operations))
                path, content, status = HANDOFF.read_handoff(project, operations[0])
                self.assertTrue(path.is_file())
                self.assertEqual("in_progress", status)
                self.assertEqual(
                    '"original input"', HANDOFF.parse_handoff(content).sections["Input"]
                )

    def test_begin_preserves_operation_when_router_publication_is_unknown(self):
        for failure in ("missing", "invalid", "undecodable", "unreadable"):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as directory:
                project, handoff = self.initialize(directory)
                original_read = HANDOFF._read_router_locked
                write_started = False

                def fail_write(*args, **kwargs):
                    nonlocal write_started
                    write_started = True
                    if failure == "missing":
                        handoff.unlink()
                    elif failure == "invalid":
                        handoff.write_text("invalid router\n", encoding="utf-8")
                    elif failure == "undecodable":
                        handoff.write_bytes(b"\xff")
                    raise OSError("original router write failure")

                def read_router(*args, **kwargs):
                    if write_started and failure == "unreadable":
                        raise OSError("router cannot be read")
                    return original_read(*args, **kwargs)

                with (
                    mock.patch.object(HANDOFF, "_write_readable_router_locked", fail_write),
                    mock.patch.object(HANDOFF, "_read_router_locked", read_router),
                    self.assertRaisesRegex(OSError, "original router write failure") as caught,
                ):
                    HANDOFF.begin_handoff(
                        project, "review", "shared", self.identity, "preserve input"
                    )

                documents = list((project / ".usw/handoffs").glob("*.md"))
                self.assertEqual(1, len(documents))
                self.assertIn(str(documents[0].resolve()), str(caught.exception))
                state = HANDOFF.parse_handoff(documents[0].read_text(encoding="utf-8"))
                self.assertEqual('"preserve input"', state.sections["Input"])

    def test_begin_removes_only_unpublished_operation_after_router_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            project, handoff = self.initialize(directory)
            previous_path, previous = HANDOFF.begin_handoff(
                project, "review", "shared", self.identity, "existing input"
            )
            before_router = handoff.read_bytes()
            before_operation = previous_path.read_bytes()
            with (
                mock.patch.object(
                    HANDOFF, "_write_readable_router_locked",
                    side_effect=OSError("failure before publication"),
                ),
                self.assertRaisesRegex(OSError, "failure before publication"),
            ):
                HANDOFF.begin_handoff(
                    project, "review", "shared", self.identity, "new input"
                )

            self.assertEqual(before_router, handoff.read_bytes())
            self.assertEqual(before_operation, previous_path.read_bytes())
            self.assertEqual(
                [previous_path],
                list((project.resolve() / ".usw/handoffs").glob("*.md")),
            )
            self.assertEqual((previous,), HANDOFF.parse_router(handoff.read_text(encoding="utf-8")).operations)

    def test_concurrent_begin_registers_both_operations(self):
        with tempfile.TemporaryDirectory() as directory:
            project, handoff = self.initialize(directory)
            arguments = [
                sys.executable,
                str(SCRIPT),
                "begin",
                str(project),
                "review",
                "shared",
                self.identity,
                "same input",
            ]
            processes = [
                subprocess.Popen(
                    arguments,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                )
                for _ in range(2)
            ]
            results = [process.communicate(timeout=10) for process in processes]

            self.assertEqual([0, 0], sorted(process.returncode for process in processes))
            operations = HANDOFF.parse_router(
                handoff.read_text(encoding="utf-8")
            ).operations
            self.assertEqual(2, len(operations))
            self.assertEqual(
                2, sum('"status": "in_progress"' in out for out, _ in results)
            )
            for operation in operations:
                state = (
                    project
                    / ".usw"
                    / HANDOFF.operation_relative_path(operation)
                )
                self.assertEqual(
                    "in_progress",
                    HANDOFF.validate_handoff(
                        state.read_text(encoding="utf-8")
                    ),
                )

    def test_begin_requires_exact_readback_and_preserves_competing_state(self):
        with tempfile.TemporaryDirectory() as directory:
            project, handoff = self.initialize(directory)
            competing = HANDOFF.render_begin(
                "other", "shared", self.identity, "competing input"
            )
            competing_operation = HANDOFF.parse_handoff(
                competing
            ).metadata["Operation"]
            competing_router = HANDOFF.render_router([competing_operation])
            original_replace = HANDOFF.os.replace

            def replace_then_compete(*args, **kwargs):
                original_replace(*args, **kwargs)
                handoff.write_text(competing_router, encoding="utf-8", newline="\n")

            with mock.patch.object(
                HANDOFF.os,
                "replace",
                side_effect=replace_then_compete,
            ):
                with self.assertRaisesRegex(
                    HANDOFF.HandoffError, "exact readback"
                ):
                    HANDOFF.begin_handoff(
                        project,
                        "review",
                        "shared",
                        self.identity,
                        "original input",
                    )

            self.assertEqual(
                competing_router, handoff.read_text(encoding="utf-8")
            )

    def test_outcome_statuses_and_terminal_transition(self):
        for status in sorted(HANDOFF.OUTCOME_STATUSES):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as directory:
                project, handoff = self.initialize(directory)
                path, operation = HANDOFF.begin_handoff(
                    project, "review", "shared", self.identity, "input"
                )
                HANDOFF.outcome_handoff(
                    project,
                    status,
                    operation=operation,
                    done="One fact.",
                    position="At a natural boundary.",
                    next_action="Inspect or finish.",
                    blocker="None.",
                    checks=("check passed",),
                    references=("result.md",),
                )
                self.assertEqual(
                    status,
                    HANDOFF.validate_handoff(
                        path.read_text(encoding="utf-8")
                    ),
                )
                if status in {"failed", "completed"}:
                    with self.assertRaisesRegex(
                        HANDOFF.HandoffError, "terminal"
                    ):
                        HANDOFF.outcome_handoff(
                            project,
                            "paused",
                            operation=operation,
                            done="No.",
                            position="No.",
                            next_action="No.",
                            blocker="None.",
                        )

    def test_failed_outcome_exact_show_preserves_actual_state_and_neighbor(self):
        for failure in ("before-document", "after-document", "unreadable"):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as directory:
                project, router = self.initialize(directory)
                project, router = project.resolve(), router.resolve()
                path, operation = HANDOFF.begin_handoff(
                    project, "review", "shared", self.identity, "first"
                )
                HANDOFF.outcome_handoff(
                    project, "paused", operation=operation, done="Old fact.",
                    position="Old position.", next_action="Continue.", blocker="None.",
                )
                neighbor_path, neighbor = HANDOFF.begin_handoff(
                    project, "review", "shared", self.identity, "second"
                )
                for op, content in ((operation, path.read_bytes()), (neighbor, neighbor_path.read_bytes())):
                    (project / ".usw/handoffs" / HANDOFF.operation_candidate_filename(op)).write_bytes(content)
                counter = project / "effect-counter.txt"
                counter.write_text("1\n")

                def snapshot():
                    return {p.relative_to(project): p.read_bytes() for p in (project / ".usw").rglob("*")
                            if p.is_file() and p.name != ".lock"}

                before = snapshot()
                target = "_write_operation_at" if failure == "before-document" else "_write_readable_router_locked"
                with mock.patch.object(HANDOFF, target, side_effect=OSError("injected write failure")) as writer:
                    with self.assertRaisesRegex(OSError, "injected write failure"):
                        HANDOFF.outcome_handoff(
                            project, "completed", operation=operation, done="New fact.",
                            position="Finished.", next_action="Review.", blocker="None.",
                        )
                    after_outcome = snapshot()
                    if failure == "before-document":
                        self.assertEqual(before, after_outcome)
                    else:
                        self.assertNotEqual(before[path.relative_to(project)], after_outcome[path.relative_to(project)])
                        self.assertEqual(before[router.relative_to(project)], after_outcome[router.relative_to(project)])
                    for p in (neighbor_path, project / ".usw/handoffs" / HANDOFF.operation_candidate_filename(operation),
                              project / ".usw/handoffs" / HANDOFF.operation_candidate_filename(neighbor)):
                        self.assertEqual(before[p.relative_to(project)], after_outcome[p.relative_to(project)])
                    output, error = io.StringIO(), io.StringIO()
                    with contextlib.redirect_stdout(output), contextlib.redirect_stderr(error):
                        if failure == "unreadable":
                            with mock.patch.object(HANDOFF, "_read_router_locked", side_effect=OSError("injected read failure")):
                                result = HANDOFF.main(["show", str(project), operation])
                        else:
                            result = HANDOFF.main(["show", str(project), operation])
                    self.assertEqual(after_outcome, snapshot())
                    self.assertEqual("1\n", counter.read_text())
                    self.assertEqual(1, writer.call_count, "exact show must not write router or document")
                    if failure == "unreadable":
                        self.assertEqual(2, result)
                        self.assertEqual("handoff_io_error", json.loads(error.getvalue())["error"])
                        self.assertEqual("", output.getvalue())
                    else:
                        self.assertEqual(0, result, error.getvalue())
                        observed = json.loads(output.getvalue())
                        self.assertEqual("paused" if failure == "before-document" else "completed", observed["status"])
                        self.assertIn("Old fact." if failure == "before-document" else "New fact.", observed["content"])
                        if failure == "before-document":
                            self.assertNotIn("New fact.", observed["content"])

    def test_concurrent_outcomes_update_only_their_operations(self):
        with tempfile.TemporaryDirectory() as directory:
            project, handoff = self.initialize(directory)
            first_path, first = HANDOFF.begin_handoff(
                project, "review", "shared", self.identity, "first"
            )
            second_path, second = HANDOFF.begin_handoff(
                project, "review", "shared", self.identity, "second"
            )
            processes = []
            for operation in (first, second):
                processes.append(
                    subprocess.Popen(
                        [
                            sys.executable,
                            str(SCRIPT),
                            "outcome",
                            str(project),
                            "completed",
                            "--operation",
                            operation,
                            "--done",
                            "Completed independently.",
                            "--position",
                            "At the terminal boundary.",
                            "--next-action",
                            "Finish this operation.",
                            "--blocker",
                            "None.",
                        ],
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE,
                        text=True,
                    )
                )
            results = [process.communicate(timeout=10) for process in processes]

            self.assertEqual([0, 0], [process.returncode for process in processes])
            self.assertTrue(all(not error for _, error in results))
            self.assertEqual(
                tuple(sorted((first, second))),
                HANDOFF.parse_router(
                    handoff.read_text(encoding="utf-8")
                ).operations,
            )
            for path in (first_path, second_path):
                self.assertEqual(
                    "completed",
                    HANDOFF.validate_handoff(
                        path.read_text(encoding="utf-8")
                    ),
                )

    def test_finish_unregisters_and_removes_the_selected_operation(self):
        with tempfile.TemporaryDirectory() as directory:
            project, handoff = self.initialize(directory)
            path, operation = HANDOFF.begin_handoff(
                project, "review", "shared", self.identity, "input"
            )
            HANDOFF.finish_handoff(project, operation)
            self.assertEqual(
                (), HANDOFF.validate_router(handoff.read_text(encoding="utf-8"))
            )
            self.assertFalse(path.exists())

    def test_cleanup_rejects_incomplete_all_flag(self):
        for option in ("--a", "--al", "--unknown"):
            with self.subTest(option=option), tempfile.TemporaryDirectory() as directory:
                project, router = self.initialize(directory)
                for status in ("in_progress", "completed"):
                    path, op = HANDOFF.begin_handoff(
                        project, "demo", "shared", self.identity, status
                    )
                    if status == "completed":
                        HANDOFF.outcome_handoff(
                            project, status, operation=op, done="done",
                            position="end", next_action="finish", blocker="none",
                        )
                    candidate = path.with_name(HANDOFF.operation_candidate_filename(op))
                    candidate.write_bytes(path.read_bytes())
                (router.parent / "handoffs" / "unregistered.md").write_bytes(b"keep")
                (project / "product.txt").write_bytes(b"keep")

                def snapshot():
                    return {
                        item.relative_to(project): item.read_bytes()
                        for item in project.rglob("*") if item.is_file()
                    }

                before = snapshot()
                result = subprocess.run(
                    [sys.executable, str(SCRIPT), "cleanup", str(project), option],
                    capture_output=True, check=False,
                )
                self.assertEqual(snapshot(), before)
                self.assertEqual(result.returncode, 2)

    def test_cleanup_removes_terminal_operations_and_preserves_active_ones(self):
        with tempfile.TemporaryDirectory() as directory:
            project, handoff = self.initialize(directory)
            terminal_path, terminal = HANDOFF.begin_handoff(
                project, "review", "shared", self.identity, "terminal"
            )
            active_path, active = HANDOFF.begin_handoff(
                project, "review", "shared", self.identity, "active"
            )
            HANDOFF.outcome_handoff(
                project,
                "completed",
                operation=terminal,
                done="Done.",
                position="At the terminal boundary.",
                next_action="Clean up.",
                blocker="None.",
            )

            _, removed = HANDOFF.cleanup_handoffs(project)

            self.assertEqual((terminal,), removed)
            self.assertFalse(terminal_path.exists())
            self.assertTrue(active_path.exists())
            self.assertEqual(
                (active,),
                HANDOFF.validate_router(handoff.read_text(encoding="utf-8")),
            )

    def test_cleanup_all_removes_every_status_and_candidate(self):
        with tempfile.TemporaryDirectory() as directory:
            project, handoff = self.initialize(directory)
            paths = []
            operations = []
            for status in sorted(HANDOFF.NON_IDLE_STATUSES):
                path, operation = HANDOFF.begin_handoff(
                    project, "review", "shared", self.identity, status
                )
                if status != "in_progress":
                    HANDOFF.outcome_handoff(
                        project, status, operation=operation, done="Recorded.",
                        position="Stopped.", next_action="Cleanup.", blocker="None."
                    )
                candidate = path.with_suffix(".next.md")
                candidate.write_bytes(path.read_bytes())
                paths.extend((path, candidate))
                operations.append(operation)
            orphan = paths[0].parent / "unregistered.md"
            orphan.write_bytes(b"keep orphan")
            product = project / "product.txt"
            product.write_bytes(b"keep product")

            result = subprocess.run(
                [sys.executable, str(SCRIPT), "cleanup", str(project), "--all"],
                capture_output=True, text=True, check=True,
            )

            self.assertEqual(set(operations), set(json.loads(result.stdout)["removed_operations"]))
            self.assertEqual((), HANDOFF.validate_router(handoff.read_text(encoding="utf-8")))
            self.assertTrue(all(not path.exists() for path in paths))
            self.assertEqual(b"keep orphan", orphan.read_bytes())
            self.assertEqual(b"keep product", product.read_bytes())
            self.assertEqual((handoff.resolve(), ()), HANDOFF.cleanup_handoffs(project, all_operations=True))

    def test_cleanup_all_corrupt_document_blocks_all_mutations(self):
        with tempfile.TemporaryDirectory() as directory:
            project, handoff = self.initialize(directory)
            records = sorted(
                HANDOFF.begin_handoff(
                    project, "review", "shared", self.identity, user_input
                )
                for user_input in ("first", "second")
            )
            files = [handoff]
            for path, _ in records:
                candidate = path.with_suffix(".next.md")
                candidate.write_bytes(path.read_bytes())
                files.extend((path, candidate))
            records[-1][0].write_bytes(b"corrupted operation")
            before = {path: path.read_bytes() for path in files}

            with self.assertRaisesRegex(HANDOFF.HandoffError, "invalid_handoff"):
                HANDOFF.cleanup_handoffs(project, all_operations=True)

            self.assertEqual(before, {path: path.read_bytes() for path in files})

    def test_router_error_after_unregistration_reports_all_unconfirmed_ids(self):
        for action in ("finish", "cleanup"):
            with self.subTest(action=action), tempfile.TemporaryDirectory() as raw:
                project, router = self.initialize(raw)
                path, op = HANDOFF.begin_handoff(project, "review", "shared", self.identity, "first")
                original = HANDOFF._write_readable_router_locked
                def interrupted(*args, **kwargs):
                    original(*args, **kwargs)
                    raise OSError("readback failed")
                stderr = io.StringIO()
                args = [action, str(project), *([op] if action == "finish" else ["--all"])]
                with mock.patch.object(HANDOFF, "_write_readable_router_locked", interrupted), contextlib.redirect_stderr(stderr):
                    self.assertEqual(2, HANDOFF.main(args))
                report = json.loads(stderr.getvalue())
                self.assertEqual("partial_cleanup", report["error"])
                self.assertEqual([op], report["unconfirmed_operations"])
                self.assertEqual([], report["removed_operations"])
                self.assertEqual((), HANDOFF.validate_router(router.read_text(encoding="utf-8")))
                self.assertTrue(path.exists())

    def test_finish_and_cleanup_report_exact_ids_even_after_partial_deletion(self):
        for action in ("finish", "cleanup"):
            with self.subTest(action=action), tempfile.TemporaryDirectory() as raw:
                project, router = self.initialize(raw)
                path, op = HANDOFF.begin_handoff(project, "review", "shared", self.identity, "first")
                if action == "finish":
                    result = subprocess.run([sys.executable, SCRIPT, "finish", project], capture_output=True, check=True)
                    self.assertEqual([op], json.loads(result.stdout)["removed_operations"])
                    continue
                other, second = HANDOFF.begin_handoff(project, "review", "shared", self.identity, "second")
                first, last = sorted((op, second))
                unlink = os.unlink
                def stop(name, *args, **kwargs):
                    if Path(name).name == HANDOFF.operation_filename(last):
                        raise PermissionError("denied")
                    return unlink(name, *args, **kwargs)
                error = io.StringIO()
                with mock.patch.object(os, "unlink", stop), contextlib.redirect_stderr(error):
                    self.assertEqual(2, HANDOFF.main(["cleanup", str(project), "--all"]))
                report = json.loads(error.getvalue())
                self.assertEqual("partial_cleanup", report["error"])
                self.assertEqual([first, last], report["unregistered_operations"])
                self.assertEqual([first], report["removed_operations"])
                self.assertEqual([last], report["unconfirmed_operations"])
                self.assertEqual((), HANDOFF.validate_router(router.read_text(encoding="utf-8")))
                self.assertTrue((path.parent / HANDOFF.operation_filename(last)).is_file())

    def test_cleanup_all_unregistration_precedes_batch_deletion_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            project, handoff = self.initialize(directory)
            records = sorted(
                HANDOFF.begin_handoff(
                    project, "review", "shared", self.identity, user_input
                )
                for user_input in ("first", "second")
            )
            first_path, _ = records[0]
            orphan_path, orphan_operation = records[1]
            original_unlink = HANDOFF.os.unlink

            def fail_second_document(name, *args, **kwargs):
                self.assertEqual((), HANDOFF.validate_router(handoff.read_text(encoding="utf-8")))
                if os.path.basename(str(name)) == orphan_path.name:
                    raise OSError("simulated batch deletion failure")
                return original_unlink(name, *args, **kwargs)

            with (
                mock.patch.object(HANDOFF.os, "unlink", side_effect=fail_second_document),
                self.assertRaisesRegex(OSError, "batch deletion failure"),
            ):
                HANDOFF.cleanup_handoffs(project, all_operations=True)

            self.assertFalse(first_path.exists())
            self.assertTrue(orphan_path.exists())
            self.assertEqual((), HANDOFF.validate_router(handoff.read_text(encoding="utf-8")))
            with self.assertRaisesRegex(HANDOFF.HandoffError, "stale_operation"):
                HANDOFF.read_handoff(project, orphan_operation)
            self.assertEqual(
                (handoff.resolve(), ()),
                HANDOFF.cleanup_handoffs(project, all_operations=True),
            )
            self.assertTrue(orphan_path.exists())

    def test_cleanup_all_respects_disabled_handoff(self):
        with tempfile.TemporaryDirectory() as directory:
            project, handoff = self.initialize(directory, enabled=False)
            handoff.write_bytes(b"do not read")
            with self.assertRaisesRegex(HANDOFF.HandoffError, "disabled"):
                HANDOFF.cleanup_handoffs(project, all_operations=True)
            self.assertEqual(b"do not read", handoff.read_bytes())

    def test_finish_requires_selection_and_preserves_competing_operation(self):
        with tempfile.TemporaryDirectory() as directory:
            project, handoff = self.initialize(directory)
            first_path, first = HANDOFF.begin_handoff(
                project, "review", "shared", self.identity, "first"
            )
            second_path, second = HANDOFF.begin_handoff(
                project, "review", "shared", self.identity, "second"
            )

            with self.assertRaisesRegex(
                HANDOFF.HandoffError, "select one"
            ):
                HANDOFF.finish_handoff(project)
            HANDOFF.finish_handoff(project, first)

            self.assertFalse(first_path.exists())
            self.assertTrue(second_path.exists())
            self.assertEqual(
                (second,),
                HANDOFF.parse_router(
                    handoff.read_text(encoding="utf-8")
                ).operations,
            )
            HANDOFF.finish_handoff(project)
            self.assertFalse(second_path.exists())
            self.assertEqual(
                (), HANDOFF.validate_router(handoff.read_text(encoding="utf-8"))
            )

    def test_finish_unregistration_makes_cleanup_failure_a_safe_orphan(self):
        with tempfile.TemporaryDirectory() as directory:
            project, handoff = self.initialize(directory)
            path, operation = HANDOFF.begin_handoff(
                project, "review", "shared", self.identity, "input"
            )
            original_unlink = HANDOFF.os.unlink

            def fail_operation_cleanup(name, *args, **kwargs):
                # The pathname backend passes a full path where the
                # descriptor-relative one passes a bare entry name.
                if os.path.basename(str(name)) == HANDOFF.operation_filename(operation):
                    raise OSError("simulated cleanup failure")
                return original_unlink(name, *args, **kwargs)

            with (
                mock.patch.object(
                    HANDOFF.os,
                    "unlink",
                    side_effect=fail_operation_cleanup,
                ),
                self.assertRaisesRegex(OSError, "cleanup failure"),
            ):
                HANDOFF.finish_handoff(project, operation)

            self.assertEqual(
                (), HANDOFF.validate_router(handoff.read_text(encoding="utf-8"))
            )
            self.assertTrue(path.exists())

    def test_old_role_table_is_rejected_without_mutation(self):
        with tempfile.TemporaryDirectory() as directory:
            project, handoff = self.initialize(directory)
            old_role_table = (
                "# Developer Handoff\n\n"
                "| Subject | Role | Attempt | Current operation | Status | Updated |\n"
                "|---|---|---|---|---|---|\n"
                "| task/a/1 | Development | x:1/1 | op-001 | paused | 2026-07-30T10:00:00+03:00 |\n"
            )
            handoff.write_text(old_role_table, encoding="utf-8", newline="\n")
            operation = "usw-operation:" + "0" * 64
            candidate = project / ".usw/handoffs" / ("0" * 64 + ".next.md")

            commands = (
                lambda: HANDOFF.discover_handoffs(project),
                lambda: HANDOFF.read_handoff(project),
                lambda: HANDOFF.begin_handoff(
                    project, "review", "shared", self.identity, "input"
                ),
                lambda: HANDOFF.outcome_handoff(
                    project, "completed", operation=operation, done="Done.",
                    position="Done.", next_action="Finish.", blocker="None."
                ),
                lambda: HANDOFF.save_handoff(project, operation, candidate),
                lambda: HANDOFF.assert_current_handoff(project, operation),
                lambda: HANDOFF.finish_handoff(project),
                lambda: HANDOFF.cleanup_handoffs(project),
            )
            for command in commands:
                with self.subTest(command=command), self.assertRaisesRegex(
                    HANDOFF.HandoffError, "invalid_router"
                ):
                    command()
                self.assertEqual(old_role_table.encode(), handoff.read_bytes())
                self.assertFalse(candidate.exists())

    def test_disabled_config_does_not_read_or_change_handoff(self):
        with tempfile.TemporaryDirectory() as directory:
            project, handoff = self.initialize(directory, enabled=False)
            handoff.write_bytes(b"\xff invalid")
            before = handoff.read_bytes()

            for operation in (
                lambda: HANDOFF.read_handoff(project),
                lambda: HANDOFF.finish_handoff(project),
                lambda: HANDOFF.begin_handoff(
                    project, "review", "shared", self.identity, "input"
                ),
            ):
                with self.assertRaisesRegex(HANDOFF.HandoffError, "disabled"):
                    operation()
            self.assertEqual(before, handoff.read_bytes())

    def test_assert_current_is_read_only_for_exact_recoverable_parent(self):
        for status in sorted(HANDOFF.RECOVERABLE_STATUSES):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as directory:
                project, handoff = self.initialize(directory)
                path, operation = HANDOFF.begin_handoff(
                    project, "review", "shared", self.identity, "input"
                )
                if status != "in_progress":
                    path.write_text(
                        path.read_text(encoding="utf-8").replace(
                            "- Status: in_progress", f"- Status: {status}"
                        ),
                        encoding="utf-8",
                    )
                before_router = handoff.read_bytes()
                before_operation = path.read_bytes()

                self.assertEqual(
                    path,
                    HANDOFF.assert_current_handoff(project, operation),
                )
                self.assertEqual(before_router, handoff.read_bytes())
                self.assertEqual(before_operation, path.read_bytes())

    def test_assert_current_rejects_stale_terminal_and_disabled_state(self):
        with tempfile.TemporaryDirectory() as directory:
            project, handoff = self.initialize(directory)
            path, operation = HANDOFF.begin_handoff(
                project, "review", "shared", self.identity, "input"
            )
            path.write_text(
                path.read_text(encoding="utf-8").replace(
                    "- Status: in_progress", "- Status: completed"
                ),
                encoding="utf-8",
            )
            before = (handoff.read_bytes(), path.read_bytes())

            for requested in (operation, "usw-operation:" + "0" * 64):
                with self.subTest(requested=requested), self.assertRaisesRegex(
                    HANDOFF.HandoffError, "parent"
                ):
                    HANDOFF.assert_current_handoff(project, requested)
            self.assertEqual(before, (handoff.read_bytes(), path.read_bytes()))

        with tempfile.TemporaryDirectory() as directory:
            project, handoff = self.initialize(directory, enabled=False)
            handoff.write_bytes(b"\xff invalid")
            before = handoff.read_bytes()
            with self.assertRaisesRegex(HANDOFF.HandoffError, "disabled"):
                HANDOFF.assert_current_handoff(
                    project, "usw-operation:" + "0" * 64
                )
            self.assertEqual(before, handoff.read_bytes())

    def test_missing_and_symlinked_handoff_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            (project / "usw.yaml").write_text(
                "schema_version: 1\nhandoff: true\n", encoding="utf-8"
            )
            with self.assertRaisesRegex(HANDOFF.HandoffError, "/usw-init"):
                HANDOFF.read_handoff(project)

            local = project / ".usw"
            local.mkdir()
            victim = project / "victim"
            victim.write_text(HANDOFF.render_readable_router(), encoding="utf-8", newline="\n")
            os.symlink(victim, local / "HANDOFF.md")
            with self.assertRaisesRegex(HANDOFF.HandoffError, "unsafe"):
                HANDOFF.read_handoff(project)
            self.assertEqual(
                HANDOFF.render_readable_router(), victim.read_text(encoding="utf-8")
            )

    def test_save_binds_exact_show_and_draft_without_losing_newer_outcome(self):
        with tempfile.TemporaryDirectory() as directory:
            project, router = self.initialize(directory)
            path, op = HANDOFF.begin_handoff(
                project, "review", "shared", self.identity, "задача"
            )
            draft = path.with_suffix(".next.md")

            def invoke(command, *args):
                return subprocess.run(
                    [sys.executable, str(SCRIPT), command, str(project), op, *args],
                    capture_output=True, encoding="utf-8",
                )

            def snapshot():
                return router.read_bytes(), path.read_bytes(), draft.read_bytes()

            shown = json.loads(invoke("show").stdout)
            base = hashlib.sha256(path.read_bytes()).hexdigest()
            self.assertEqual(base, shown.get("document_sha256"))
            draft.write_bytes(shown["content"].replace("Nothing yet.", "draft").encode())
            expected = hashlib.sha256(draft.read_bytes()).hexdigest()
            HANDOFF.outcome_handoff(
                project, "blocked", operation=op, done="new work", position="step 2",
                next_action="wait", blocker="offline", checks=("verified",)
            )
            current = json.loads(invoke("show").stdout)
            live = current["document_sha256"]
            self.assertNotEqual(base, live)
            for args in (
                (), ("--base-sha256", live), ("--candidate-sha256", expected),
                ("--base-sha256", base, "--candidate-sha256", expected),
            ):
                with self.subTest(args=args):
                    before = snapshot()
                    self.assertEqual(2, invoke("save", str(draft), *args).returncode)
                    self.assertEqual(before, snapshot())
            backup = draft.with_suffix(".backup")
            draft.rename(backup)
            with draft.open("xb") as output:
                output.write(current["content"].replace("step 2", "step 3").encode())
            before = snapshot()
            stale = invoke("save", str(draft), "--base-sha256", live, "--candidate-sha256", expected)
            self.assertEqual(2, stale.returncode)
            self.assertEqual("stale_candidate", json.loads(stale.stderr)["error"])
            self.assertEqual(before, snapshot())
            fresh = invoke("save", str(draft), "--base-sha256", live, "--candidate-sha256",
                           hashlib.sha256(draft.read_bytes()).hexdigest())
            self.assertEqual(0, fresh.returncode, fresh.stderr)
            self.assertFalse(draft.exists())
            self.assertEqual(expected, hashlib.sha256(backup.read_bytes()).hexdigest())
            saved = HANDOFF.parse_handoff(path.read_text(encoding="utf-8"))
            self.assertEqual("blocked", saved.status)
            self.assertEqual("step 3", saved.sections["Current position"])
            self.assertIn("verified", saved.sections["Checks"])

    def test_save_verifies_version_before_interpreting_changed_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            project, router = self.initialize(directory)
            path, op = HANDOFF.begin_handoff(project, "review", "shared", self.identity, "task")
            other, _ = HANDOFF.begin_handoff(project, "review", "shared", self.identity, "neighbor")
            draft = path.with_suffix(".next.md")
            draft.write_bytes(path.read_bytes())
            versions = self.save_versions(path, draft)
            for content in (other.read_bytes(), b"\xff"):
                with self.subTest(content=content[:10]):
                    draft.write_bytes(content)
                    before = router.read_bytes(), path.read_bytes()
                    with self.assertRaisesRegex(HANDOFF.HandoffError, "stale_candidate"):
                        HANDOFF.save_handoff(project, op, draft, **versions)
                    self.assertEqual(before, (router.read_bytes(), path.read_bytes()))
                    self.assertEqual(content, draft.read_bytes())
            with self.assertRaisesRegex(HANDOFF.HandoffError, "invalid_handoff"):
                HANDOFF.save_handoff(project, op, draft, **self.save_versions(path, draft))
            draft.write_bytes(path.read_bytes())
            HANDOFF.outcome_handoff(project, "completed", operation=op, done="done",
                                    position="end", next_action="stop", blocker="none")
            with self.assertRaisesRegex(HANDOFF.HandoffError, "stale_operation"):
                HANDOFF.save_handoff(project, op, draft, **versions)

    def test_two_saves_in_one_second_reject_stale_base(self):
        with tempfile.TemporaryDirectory() as directory, mock.patch.object(
            HANDOFF, "_timestamp", return_value="2026-12-15T10:00:00+00:00"
        ):
            project, router = self.initialize(directory)
            path, op = HANDOFF.begin_handoff(project, "review", "shared", self.identity, "task")
            source = path.read_bytes()
            draft = path.with_suffix(".next.md")
            draft.write_bytes(source.replace(b"Nothing yet.", b"first"))
            with self.assertRaisesRegex(HANDOFF.HandoffError, "missing_save_version"):
                HANDOFF.save_handoff(project, op, draft)
            base = hashlib.sha256(source).hexdigest()
            HANDOFF.save_handoff(project, op, draft, base_sha256=base,
                                 candidate_sha256=hashlib.sha256(draft.read_bytes()).hexdigest())
            draft.write_bytes(source.replace(b"Nothing yet.", b"second"))
            before = router.read_bytes(), path.read_bytes(), draft.read_bytes()
            with self.assertRaisesRegex(HANDOFF.HandoffError, "stale_operation"):
                HANDOFF.save_handoff(project, op, draft, base_sha256=base,
                                     candidate_sha256=hashlib.sha256(draft.read_bytes()).hexdigest())
            self.assertEqual(before, (router.read_bytes(), path.read_bytes(), draft.read_bytes()))

    def test_save_accepts_only_operation_scoped_candidate(self):
        with tempfile.TemporaryDirectory() as directory:
            project, handoff = self.initialize(directory)
            path, operation = HANDOFF.begin_handoff(
                project, "review", "shared", self.identity, "input"
            )
            candidate = (
                project
                / ".usw"
                / HANDOFF.operation_candidate_relative_path(operation)
            )
            candidate.write_text(
                path.read_text(encoding="utf-8").replace(
                    "Before model execution.",
                    "After one recoverable step.",
                ),
                encoding="utf-8",
            )
            saved, status = HANDOFF.save_handoff(
                project, operation, candidate,
                base_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                candidate_sha256=hashlib.sha256(candidate.read_bytes()).hexdigest(),
            )
            self.assertEqual((path, "in_progress"), (saved, status))
            self.assertFalse(candidate.exists())
            self.assertIn(
                "After one recoverable step.",
                path.read_text(encoding="utf-8"),
            )

            wrong = project / "wrong.md"
            wrong.write_text(HANDOFF.render_readable_router(), encoding="utf-8", newline="\n")
            with self.assertRaisesRegex(HANDOFF.HandoffError, "candidate must"):
                HANDOFF.save_handoff(project, operation, wrong)

    def test_save_refreshes_updated_timestamp(self):
        with tempfile.TemporaryDirectory() as directory:
            project, _ = self.initialize(directory)
            path, operation = HANDOFF.begin_handoff(
                project, "review", "shared", self.identity, "input"
            )
            before = HANDOFF.parse_handoff(path.read_text(encoding="utf-8"))
            candidate = (
                project
                / ".usw"
                / HANDOFF.operation_candidate_relative_path(operation)
            )
            candidate.write_text(
                path.read_text(encoding="utf-8").replace(
                    "Before model execution.",
                    "After one recoverable step.",
                ),
                encoding="utf-8",
            )

            with mock.patch.object(
                HANDOFF,
                "_timestamp",
                return_value="2026-07-31T13:00:00+00:00",
            ):
                HANDOFF.save_handoff(
                    project, operation, candidate,
                    base_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                    candidate_sha256=hashlib.sha256(candidate.read_bytes()).hexdigest(),
                )

            saved = HANDOFF.parse_handoff(path.read_text(encoding="utf-8"))
            self.assertNotEqual(before.metadata["Updated"], saved.metadata["Updated"])
            self.assertEqual(
                "2026-07-31T13:00:00+00:00",
                saved.metadata["Updated"],
            )

    def test_concurrent_operation_scoped_save_candidates_do_not_collide(self):
        with tempfile.TemporaryDirectory() as directory:
            project, _ = self.initialize(directory)
            operations = [
                HANDOFF.begin_handoff(
                    project, "review", "shared", self.identity, value
                )
                for value in ("first", "second")
            ]
            processes = []
            for index, (path, operation) in enumerate(operations, start=1):
                candidate = (
                    project
                    / ".usw"
                    / HANDOFF.operation_candidate_relative_path(operation)
                )
                candidate.write_text(
                    path.read_text(encoding="utf-8").replace(
                        "Before model execution.",
                        f"Saved operation {index}.",
                    ),
                    encoding="utf-8",
                )
                processes.append(
                    subprocess.Popen(
                        [
                            sys.executable,
                            str(SCRIPT),
                            "save",
                            str(project),
                            operation,
                            str(candidate),
                            "--base-sha256", hashlib.sha256(path.read_bytes()).hexdigest(),
                            "--candidate-sha256", hashlib.sha256(candidate.read_bytes()).hexdigest(),
                        ],
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE,
                        text=True,
                    )
                )

            results = [process.communicate(timeout=10) for process in processes]

            self.assertEqual([0, 0], [process.returncode for process in processes])
            self.assertTrue(all(not error for _, error in results))
            for index, (path, operation) in enumerate(operations, start=1):
                self.assertIn(
                    f"Saved operation {index}.",
                    path.read_text(encoding="utf-8"),
                )
                self.assertFalse(
                    (
                        project
                        / ".usw"
                        / HANDOFF.operation_candidate_relative_path(operation)
                    ).exists()
                )

    def test_stale_outcome_cannot_rewrite_after_exact_finish(self):
        with tempfile.TemporaryDirectory() as directory:
            project, handoff = self.initialize(directory)
            _, first = HANDOFF.begin_handoff(
                project, "review", "shared", self.identity, "same input"
            )
            _, second = HANDOFF.begin_handoff(
                project, "review", "shared", self.identity, "same input"
            )
            HANDOFF.finish_handoff(project, first)
            before = handoff.read_bytes()

            with self.assertRaisesRegex(HANDOFF.HandoffError, "stale"):
                HANDOFF.outcome_handoff(
                    project,
                    "completed",
                    operation=first,
                    done="Stale result.",
                    position="Wrong operation.",
                    next_action="Do nothing.",
                    blocker="None.",
                )

            self.assertNotEqual(first, second)
            self.assertEqual(before, handoff.read_bytes())

    def test_late_outcome_and_queued_save_cannot_restore_finished_route(self):
        with tempfile.TemporaryDirectory() as directory:
            project, handoff = self.initialize(directory)
            path, operation = HANDOFF.begin_handoff(
                project, "review", "shared", self.identity, "input"
            )
            saved_state = path.read_bytes()
            candidate = (
                project
                / ".usw"
                / HANDOFF.operation_candidate_relative_path(operation)
            )
            HANDOFF.finish_handoff(project, operation)
            idle = handoff.read_bytes()
            candidate.write_bytes(saved_state)

            with self.assertRaisesRegex(HANDOFF.HandoffError, "stale"):
                HANDOFF.outcome_handoff(
                    project,
                    "completed",
                    operation=operation,
                    done="Late result.",
                    position="The operation was already finished.",
                    next_action="Do nothing.",
                    blocker="None.",
                )
            with self.assertRaisesRegex(HANDOFF.HandoffError, "stale"):
                HANDOFF.save_handoff(project, operation, candidate)

            self.assertEqual(idle, handoff.read_bytes())
            self.assertTrue(candidate.exists())

    def test_save_cannot_clear_or_change_operation(self):
        with tempfile.TemporaryDirectory() as directory:
            project, handoff = self.initialize(directory)
            path, operation = HANDOFF.begin_handoff(
                project, "review", "shared", self.identity, "input"
            )
            candidate = (
                project
                / ".usw"
                / HANDOFF.operation_candidate_relative_path(operation)
            )
            current = path.read_bytes()

            candidate.write_text(HANDOFF.render_readable_router(), encoding="utf-8", newline="\n")
            with self.assertRaisesRegex(HANDOFF.HandoffError, "invalid_handoff"):
                HANDOFF.save_handoff(project, operation, candidate, **self.save_versions(path, candidate))
            self.assertEqual(current, path.read_bytes())

            candidate.write_text(
                HANDOFF.render_begin(
                    "review", "shared", self.identity, "different input"
                ),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(HANDOFF.HandoffError, "operation identity"):
                HANDOFF.save_handoff(project, operation, candidate, **self.save_versions(path, candidate))
            self.assertIn(
                HANDOFF.operation_relative_path(operation),
                handoff.read_text(encoding="utf-8"),
            )

    def test_save_cannot_change_exact_input_or_flow_context(self):
        with tempfile.TemporaryDirectory() as directory:
            project, handoff = self.initialize(directory)
            path, operation = HANDOFF.begin_handoff(
                project, "review", "shared", self.identity, "original input"
            )
            candidate = (
                project
                / ".usw"
                / HANDOFF.operation_candidate_relative_path(operation)
            )
            current = path.read_text(encoding="utf-8")

            candidate.write_text(
                current.replace('"original input"', '"different input"'),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(HANDOFF.HandoffError, "input digest"):
                HANDOFF.save_handoff(project, operation, candidate, **self.save_versions(path, candidate))
            self.assertEqual(current, path.read_text(encoding="utf-8"))

            candidate.write_text(
                current.replace("- Flow: review", "- Flow: other"),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(
                HANDOFF.HandoffError, "immutable operation context"
            ):
                HANDOFF.save_handoff(project, operation, candidate, **self.save_versions(path, candidate))
            self.assertEqual(current, path.read_text(encoding="utf-8"))

    def test_invalid_next_action_is_rejected(self):
        content = HANDOFF.render_begin(
            "review", "shared", self.identity, "input"
        ).replace(
            "Execute the loaded Markdown flow.",
            "First action.\nSecond action.",
        )
        with self.assertRaisesRegex(HANDOFF.HandoffError, "Next action"):
            HANDOFF.parse_handoff(content)


if __name__ == "__main__":
    unittest.main()
