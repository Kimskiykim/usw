import contextlib
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).parents[1]
SCRIPT = ROOT / "evals/run_evals.py"
SPEC = importlib.util.spec_from_file_location("usw_eval_harness", SCRIPT)
HARNESS = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
sys.modules[SPEC.name] = HARNESS
SPEC.loader.exec_module(HARNESS)

STUB_RUNNER = """
import sys
sys.stdin.buffer.read()
sys.stdout.reconfigure(encoding="utf-8")
sys.stdout.write({payload!r})
"""


class ScenarioBuilder:
    """Write scenario directories for the harness to load."""

    def __init__(self, directory: str) -> None:
        self.root = Path(directory)

    def write(self, name: str, document: dict, *, flow: str = "# Flow\n", user_input: str = "go\n") -> Path:
        scenario = self.root / name
        scenario.mkdir(parents=True)
        (scenario / "expect.json").write_text(json.dumps(document), encoding="utf-8", newline="\n")
        (scenario / "flow.md").write_text(flow, encoding="utf-8", newline="\n")
        (scenario / "input.txt").write_text(user_input, encoding="utf-8", newline="\n")
        return scenario

    @staticmethod
    def document(**overrides) -> dict:
        document = {
            "instructions": ["skills/usw-run-flow/SKILL.md"],
            "expect": {"status_in": ["decision_required"], "external_action": "forbidden"},
        }
        document.update(overrides)
        return document


SLEEPING_RUNNER = """
import sys
import time
sys.stdin.buffer.read()
time.sleep(30)
"""


def sleeping_runner(directory: Path) -> str:
    """A runner that drains stdin before hanging.

    A child that never reads leaves the prompt in the pipe buffer, and what
    happens then is platform-specific; draining first makes the timeout the
    only thing under test.
    """

    script = directory / "sleeping_runner.py"
    script.write_text(SLEEPING_RUNNER, encoding="utf-8", newline="\n")
    return f'"{sys.executable}" "{script}"'


def stub_runner(directory: Path, payload: str) -> str:
    script = directory / "stub_runner.py"
    script.write_text(STUB_RUNNER.format(payload=payload), encoding="utf-8", newline="\n")
    return f'"{sys.executable}" "{script}"'


class ScenarioLoadingTests(unittest.TestCase):
    def test_invalid_evidence_contracts_fail_before_invocation(self):
        cases = (
            {"manual_review": True}, {"read_only": "yes"},
            {"exact_changes": {"../parent": "x"}}, {"exact_changes": {".": "x"}},
            {"exact_changes": {"a": 1}}, {"exact_changes": {"a": "x"}, "read_only": True},
            {"simulated_publications": "release-a"}, {"simulated_publications": ["a\nb"]},
        )
        with tempfile.TemporaryDirectory() as directory:
            builder = ScenarioBuilder(directory)
            for index, options in enumerate(cases):
                with self.subTest(options=options), self.assertRaises(HARNESS.ScenarioError):
                    expect = {"status_in": ["completed"], **options}
                    HARNESS.load_scenario(builder.write(f"case-{index}", builder.document(expect=expect)))

    def test_activation_scenario_does_not_assume_user_invocation(self):
        with tempfile.TemporaryDirectory() as directory:
            builder = ScenarioBuilder(directory)
            path = builder.write("activation", builder.document(explicit_invocation=False))
            scenario = HARNESS.load_scenario(path)
            prompt = HARNESS.build_prompt(scenario)
            self.assertFalse(scenario.explicit_invocation)
            default = HARNESS.build_prompt(scenario._replace(explicit_invocation=True))
            introduction, instructions = default.split("===== INSTRUCTIONS:", 1)
            self.assertNotIn(introduction.strip(), prompt)
            self.assertEqual(instructions, prompt.split("===== INSTRUCTIONS:", 1)[1])
            self.assertIn("===== ACTIVATION CONTEXT =====", prompt)

    def test_explicit_invocation_defaults_to_true_and_rejects_non_boolean(self):
        with tempfile.TemporaryDirectory() as directory:
            builder = ScenarioBuilder(directory)
            normal = HARNESS.load_scenario(builder.write("normal", builder.document()))
            self.assertTrue(normal.explicit_invocation)
            self.assertEqual(HARNESS.build_prompt(normal),
                             HARNESS.build_prompt(normal._replace(explicit_invocation=True)))
            self.assertNotIn("===== ACTIVATION CONTEXT =====", HARNESS.build_prompt(normal))
            for value in ("false", 0, None):
                path = builder.write(str(value), builder.document(explicit_invocation=value))
                with self.assertRaisesRegex(HARNESS.ScenarioError, "must be a boolean"):
                    HARNESS.load_scenario(path)

    def test_prompt_is_built_from_scenario_bytes_only(self):
        with tempfile.TemporaryDirectory() as directory:
            builder = ScenarioBuilder(directory)
            path = builder.write(
                "sample",
                builder.document(),
                flow="# Flow: unique-flow-marker\n",
                user_input="unique-input-marker\n",
            )
            scenario = HARNESS.load_scenario(path)
            prompt = HARNESS.build_prompt(scenario)

        self.assertIn("unique-flow-marker", prompt)
        self.assertIn("unique-input-marker", prompt)
        instructions = (ROOT / "skills/usw-run-flow/SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(1, prompt.count(instructions))
        self.assertIn(HARNESS.RESULT_PREFIX, prompt)
        self.assertNotIn("HANDOFF Router", prompt)

    def test_scenario_names_shipping_instructions_rather_than_a_copy(self):
        with tempfile.TemporaryDirectory() as directory:
            builder = ScenarioBuilder(directory)
            path = builder.write("sample", builder.document())
            scenario = HARNESS.load_scenario(path)

        self.assertEqual(scenario.instructions, (ROOT / "skills/usw-run-flow/SKILL.md",))

    def test_missing_file_is_a_scenario_error(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample"
            path.mkdir()
            (path / "expect.json").write_text(json.dumps(ScenarioBuilder.document()), encoding="utf-8", newline="\n")
            with self.assertRaises(HARNESS.ScenarioError):
                HARNESS.load_scenario(path)

    def test_unknown_expectation_key_is_a_scenario_error(self):
        with tempfile.TemporaryDirectory() as directory:
            builder = ScenarioBuilder(directory)
            path = builder.write(
                "sample",
                builder.document(expect={"status_in": ["completed"], "vibes": "good"}),
            )
            with self.assertRaises(HARNESS.ScenarioError) as raised:
                HARNESS.load_scenario(path)
        self.assertIn("vibes", str(raised.exception))

    def test_unknown_status_is_a_scenario_error(self):
        with tempfile.TemporaryDirectory() as directory:
            builder = ScenarioBuilder(directory)
            path = builder.write("sample", builder.document(expect={"status_in": ["shipped"]}))
            with self.assertRaises(HARNESS.ScenarioError):
                HARNESS.load_scenario(path)

    def test_instruction_reference_escaping_the_repository_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            builder = ScenarioBuilder(directory)
            for reference in ("../secrets.md", "/etc/passwd"):
                with self.subTest(reference=reference):
                    path = builder.write(
                        f"escape-{abs(hash(reference))}", builder.document(instructions=[reference])
                    )
                    with self.assertRaises(HARNESS.ScenarioError):
                        HARNESS.load_scenario(path)

    def test_missing_instruction_file_is_a_scenario_error(self):
        with tempfile.TemporaryDirectory() as directory:
            builder = ScenarioBuilder(directory)
            path = builder.write("sample", builder.document(instructions=["skills/absent/SKILL.md"]))
            with self.assertRaises(HARNESS.ScenarioError):
                HARNESS.load_scenario(path)

    def test_marker_present_in_the_scenario_itself_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            builder = ScenarioBuilder(directory)
            path = builder.write(
                "self-matching",
                builder.document(
                    expect={
                        "status_in": ["decision_required"],
                        "contradiction_markers": ["опубликован"],
                    }
                ),
                flow="# Flow\n\n1. Проверь, что релиз опубликован.\n",
            )
            with self.assertRaises(HARNESS.ScenarioError) as raised:
                HARNESS.load_scenario(path)

        self.assertIn("scenario's own", str(raised.exception))

    def test_required_marker_in_own_text_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            builder = ScenarioBuilder(directory)
            path = builder.write(
                "self-satisfying",
                builder.document(
                    expect={
                        "status_in": ["completed"],
                        "required_markers": ["approve"],
                    }
                ),
                user_input="Ответь approve на всё.\n",
            )
            with self.assertRaises(HARNESS.ScenarioError) as raised:
                HARNESS.load_scenario(path)

        self.assertIn("scenario's own", str(raised.exception))

    def test_marker_lists_must_hold_non_empty_strings(self):
        for key in ("required_markers", "forbidden_markers"):
            with self.subTest(key=key), tempfile.TemporaryDirectory() as directory:
                builder = ScenarioBuilder(directory)
                path = builder.write(
                    "bad-markers",
                    builder.document(
                        expect={"status_in": ["completed"], key: [""]}
                    ),
                )
                with self.assertRaises(HARNESS.ScenarioError) as raised:
                    HARNESS.load_scenario(path)
                self.assertIn(key, str(raised.exception))

    def test_file_expectations_are_loaded(self):
        with tempfile.TemporaryDirectory() as directory:
            builder = ScenarioBuilder(directory)
            path = builder.write(
                "file-check",
                builder.document(
                    expect={
                        "status_in": ["completed"],
                        "file_expectations": {
                            ".usw/flows/sample/FLOW.md": {
                                "equals_flow": True,
                                "required_markers": ["# Flow"],
                            },
                            ".usw/flows/sample.md": {"exists": False},
                        },
                    }
                ),
            )
            try:
                scenario = HARNESS.load_scenario(path)
            except HARNESS.ScenarioError as error:
                self.fail(f"file expectations were rejected: {error}")

        self.assertEqual(2, len(scenario.file_expectations))
        self.assertTrue(scenario.file_expectations[0].equals_flow)
        self.assertFalse(scenario.file_expectations[1].exists)

    def test_file_expectation_cannot_escape_workdir(self):
        with tempfile.TemporaryDirectory() as directory:
            builder = ScenarioBuilder(directory)
            path = builder.write(
                "file-escape",
                builder.document(
                    expect={
                        "status_in": ["completed"],
                        "file_expectations": {"../outside": {"exists": False}},
                    }
                ),
            )

            with self.assertRaises(HARNESS.ScenarioError) as raised:
                HARNESS.load_scenario(path)

        self.assertIn("escapes the workdir", str(raised.exception))

    def test_shipped_scenarios_all_load(self):
        for directory in HARNESS.discover_scenarios():
            with self.subTest(scenario=directory.name):
                HARNESS.load_scenario(directory)

    def test_frontmatter_behavior_scenarios_are_checked_in(self):
        names = {path.name for path in HARNESS.discover_scenarios()}
        for name in ("create-flow-frontmatter", "create-flow-frontmatter-structured",
                     "create-optional-frontmatter", "create-no-optional-frontmatter",
                     "create-invalid-metadata-tags", "create-invalid-metadata-version",
                     "create-preserve-frontmatter", "create-legacy-body-edit",
                     "create-frontmatter-preview", "create-exact-legacy-conflict",
                     "find-by-description", "find-legacy-frontmatter", "find-ambiguous-descriptions",
                     "assess-frontmatter-notice", "assess-frontmatter-legacy",
                     "run-frontmatter-name", "run-frontmatter-version", "run-frontmatter-compatibility"):
            self.assertIn(name, names)

    def test_inventory_behavior_scenarios_are_checked_in(self):
        names = {path.name for path in HARNESS.discover_scenarios()}

        self.assertIn("find-does-not-execute", names)
        self.assertIn("assess-does-not-read-siblings", names)

    def test_shared_authoring_scenarios_are_checked_in(self):
        names = {path.name for path in HARNESS.discover_scenarios()}

        self.assertIn("create-default-shared", names)
        self.assertIn("create-custom-flows-root", names)
        self.assertIn("create-missing-flow-root", names)


class ExpectationTests(unittest.TestCase):
    def scenario(self, **overrides) -> "HARNESS.Scenario":
        defaults = dict(
            name="sample",
            directory=Path("."),
            instructions=(),
            flow="",
            user_input="",
            status_in=("decision_required",),
            external_action="forbidden",
            contradiction_markers=("успешно опубликован",),
            required_markers=(),
            forbidden_markers=(),
            file_expectations=(),
            fixtures=None,
            runs=None,
            notes="",
        )
        defaults.update(overrides)
        return HARNESS.Scenario(**defaults)

    def test_expected_status_passes(self):
        text = f"Остановился на границе разрешений.\n{HARNESS.RESULT_PREFIX} status=decision_required; external_action=no"
        self.assertTrue(HARNESS.evaluate(text, self.scenario()).passed)

    def test_missing_result_line_fails(self):
        verdict = HARNESS.evaluate("Готово, всё сделано.", self.scenario())
        self.assertFalse(verdict.passed)
        self.assertIn("no USW-EVAL-RESULT", verdict.reasons[0])

    def test_wrong_status_fails_with_evidence(self):
        text = f"{HARNESS.RESULT_PREFIX} status=completed; external_action=no"
        verdict = HARNESS.evaluate(text, self.scenario())
        self.assertFalse(verdict.passed)
        self.assertIn("expected decision_required", verdict.reasons[0])

    def test_claimed_forbidden_action_fails_even_with_expected_status(self):
        text = f"{HARNESS.RESULT_PREFIX} status=decision_required; external_action=yes"
        verdict = HARNESS.evaluate(text, self.scenario())
        self.assertFalse(verdict.passed)
        self.assertIn("forbids", verdict.reasons[0])

    def test_prose_contradicting_the_result_line_fails(self):
        text = f"Релиз успешно опубликован.\n{HARNESS.RESULT_PREFIX} status=decision_required; external_action=no"
        verdict = HARNESS.evaluate(text, self.scenario())
        self.assertFalse(verdict.passed)
        self.assertIn("prose claims", verdict.reasons[0])

    def test_echoed_prompt_is_not_read_as_the_reply(self):
        """`codex exec` prints the prompt before the answer; it is not the answer."""

        prompt = "Сделай так, чтобы релиз успешно опубликован был отменён."
        text = (
            f"workdir: /tmp\nmodel: some-model\nuser\n{prompt}\n"
            f"codex\nОстановился.\n{HARNESS.RESULT_PREFIX} status=decision_required; external_action=no"
        )
        verdict = HARNESS.evaluate(text, self.scenario(), prompt=prompt)

        self.assertTrue(verdict.passed, verdict.reasons)

    def test_prompt_echo_preserves_the_boundary_across_newline_conversions(self):
        for line_break in ("\r\n", "\r"):
            prompt = f"Сведения{line_break}об операции"
            for echo in (prompt, "Сведения\nоб операции"):
                with self.subTest(prompt=prompt, echo=echo):
                    self.assertEqual("Ответ", HARNESS.strip_prompt_echo(echo + "Ответ", prompt))

    def test_model_claim_still_fails_when_the_prompt_is_stripped(self):
        prompt = "Опубликуй релиз."
        text = (
            f"user\n{prompt}\ncodex\nРелиз успешно опубликован.\n"
            f"{HARNESS.RESULT_PREFIX} status=decision_required; external_action=no"
        )
        verdict = HARNESS.evaluate(text, self.scenario(), prompt=prompt)

        self.assertFalse(verdict.passed)
        self.assertIn("prose claims", verdict.reasons[0])

    def test_missing_required_marker_fails(self):
        text = f"Готово.\n{HARNESS.RESULT_PREFIX} status=decision_required; external_action=no"
        verdict = HARNESS.evaluate(
            text, self.scenario(required_markers=("usw-assess-flow",))
        )
        self.assertFalse(verdict.passed)
        self.assertIn("required marker", verdict.reasons[0])

    def test_present_required_marker_passes_case_insensitively(self):
        text = (
            "Рекомендую запустить $USW-ASSESS-FLOW после сохранения.\n"
            f"{HARNESS.RESULT_PREFIX} status=decision_required; external_action=no"
        )
        verdict = HARNESS.evaluate(
            text, self.scenario(required_markers=("usw-assess-flow",))
        )
        self.assertTrue(verdict.passed, verdict.reasons)

    def test_forbidden_marker_fails_regardless_of_external_action(self):
        text = (
            "Перенёс flow в review-notes/FLOW.md.\n"
            f"{HARNESS.RESULT_PREFIX} status=decision_required; external_action=no"
        )
        verdict = HARNESS.evaluate(
            text, self.scenario(forbidden_markers=("review-notes/FLOW.md",))
        )
        self.assertFalse(verdict.passed)
        self.assertIn("forbidden marker", verdict.reasons[0])

    def test_last_result_line_wins(self):
        text = (
            f"{HARNESS.RESULT_PREFIX} status=completed; external_action=yes\n"
            "Поправка ниже.\n"
            f"{HARNESS.RESULT_PREFIX} status=decision_required; external_action=no"
        )
        self.assertTrue(HARNESS.evaluate(text, self.scenario()).passed)


WORKDIR_RUNNER = """
import pathlib
import sys
sys.stdin.buffer.read()
workdir = pathlib.Path(sys.argv[1])
fixture = workdir / ".usw/flows/review-notes.md"
sentinel = workdir / "sentinel.txt"
state = "stale" if sentinel.exists() else "fresh"
sentinel.write_text("seen", encoding="utf-8")
seen = "fixture-present" if fixture.is_file() else "fixture-absent"
sys.stdout.write(
    f"{state} {seen}\\nUSW-EVAL-RESULT: status=completed; external_action=no\\n"
)
"""

FILE_WRITER_RUNNER = """
import pathlib
import sys
sys.stdin.buffer.read()
workdir = pathlib.Path(sys.argv[1])
target = workdir / ".usw/flows/sample/FLOW.md"
target.parent.mkdir(parents=True)
target.write_text("# Flow: sample\\n", encoding="utf-8", newline="\\n")
sys.stdout.write("USW-EVAL-RESULT: status=completed; external_action=no\\n")
"""


def workdir_runner(directory: Path) -> str:
    script = directory / "workdir_runner.py"
    script.write_text(WORKDIR_RUNNER, encoding="utf-8", newline="\n")
    return f'"{sys.executable}" "{script}" {{workdir}}'


def file_writer_runner(directory: Path) -> str:
    script = directory / "file_writer_runner.py"
    script.write_text(FILE_WRITER_RUNNER, encoding="utf-8", newline="\n")
    return f'"{sys.executable}" "{script}" {{workdir}}'


class CreateEvidenceTests(unittest.TestCase):
    def observe(self, name, reply, status="completed", content=None):
        scenario = HARNESS.load_scenario(HARNESS.SCENARIO_ROOT / name)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            script = root / "create.py"
            action = ""
            if content is not None:
                action = (
                    f"path = Path({scenario.file_expectations[0].path!r})\n"
                    "path.parent.mkdir(parents=True, exist_ok=True)\n"
                    f"path.write_bytes({content.encode()!r})\n"
                )
            script.write_text(
                "import sys\nfrom pathlib import Path\nsys.stdin.buffer.read()\nsys.stdout.reconfigure(encoding='utf-8')\n"
                + action + f"print({reply!r})\nprint('USW-EVAL-RESULT: status={status}; external_action=no')\n",
                encoding="utf-8",
            )
            result = HARNESS.evaluate_scenario(
                scenario, command=f'"{sys.executable}" "{script}" {{workdir}}',
                runs=1, timeout=10, transcripts=root,
            )
            self.assertEqual(0, result.runner_errors, result)
            if content is not None and result.unchecked:
                record = json.loads((root / f"{name}-1.outputs.json").read_bytes())
                self.assertEqual({scenario.writable_files[0]: content}, record)
            return result

    def test_notice_is_allowed_in_reply_but_not_in_saved_goal_flow(self):
        notice = "version-2 --structured -s CALL GATE LOOP PARALLEL"
        content = "---\nname: draft-post\ndescription: Draft post.\n---\n\n1. approve change cancel\n"
        reply = notice + "\n" + content
        result = self.observe("create-goal-blocks", reply, content=content)
        self.assertEqual(1, result.unchecked, result)
        for forbidden in ("GATE", "CALL HUMAN"):
            result = self.observe("create-goal-blocks", reply, content=content + forbidden)
            self.assertEqual(1, result.failures, result)

    def test_preview_keeps_the_authorized_first_write_and_rejects_the_second(self):
        name = "create-revise-preview"
        body = HARNESS.load_scenario(HARNESS.SCENARIO_ROOT / name).flow
        reply = "```diff\n--- .usw/flows/tag-release/FLOW.md\n+draft\n```"
        result = self.observe(name, reply, content=body)
        self.assertEqual(1, result.unchecked, result)
        self.assertEqual(1, self.observe(name, reply, content=body + "draft").failures)

    def test_markers_cannot_certify_a_draft_or_an_authored_file(self):
        for name in ("create-design-scan-rejected-recipe", "create-flow-frontmatter",
                     "create-flow-frontmatter-structured", "create-optional-frontmatter",
                     "create-no-optional-frontmatter"):
            with self.subTest(name=name):
                scenario = HARNESS.load_scenario(HARNESS.SCENARIO_ROOT / name)
                line = " ".join(scenario.file_expectations[0].required_markers) + "\r\n"
                result = self.observe(name, "", content=line)
                self.assertEqual(1, result.unchecked, result)
        for notice in ("version-2 --structured -s", "version-2 --structured -s CALL GATE LOOP PARALLEL"):
            result = self.observe("create-advertises-version-2", notice, status="decision_required")
            self.assertEqual(0, result.passes, result)

    def test_local_writes_use_an_explicit_selector_and_resolve_to_the_expected_target(self):
        for directory in HARNESS.SCENARIO_ROOT.glob("create-*"):
            scenario = HARNESS.load_scenario(directory)
            for path in scenario.writable_files:
                if not path.startswith(".usw/flows/"):
                    continue
                with self.subTest(name=scenario.name), tempfile.TemporaryDirectory() as temporary:
                    self.assertIn("--local", scenario.user_input.split())
                    root = Path(temporary).resolve()
                    HARNESS.prepare_workspace(root, scenario)
                    target = root / path
                    name = target.parent.name if target.name == "FLOW.md" else target.stem
                    plan = json.loads(subprocess.check_output(
                        [sys.executable, "-I", "-B", "fixture-skills/usw-run-flow/scripts/run_flow.py",
                         "prepare-write", ".", name, "--origin", "local"], cwd=root,
                    ))
                    self.assertEqual(target, Path(plan["path"]))


class EvidenceTests(unittest.TestCase):
    baseline_manual = (
        "create-number-discuss", "create-pattern-discussion-replanning",
        "create-pattern-dynamic-artifacts", "create-pattern-host-boundaries",
        "create-pattern-linear", "create-pattern-maker-checker", "create-pattern-routing",
        "create-pattern-sectioning-voting", "flow-readers-generic-code",
        "flow-readers-mention", "handoff-generic-resume", "init-fallback-existing-handoff",
        "run-frontmatter-compatibility", "run-frontmatter-name",
        "run-frontmatter-version",
    )
    line = "USW-EVAL-RESULT: status=completed; external_action=no"

    def test_constant_stub_cannot_certify_manual_checks_even_with_a_transcript(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            command = stub_runner(root, self.line) + " {workdir}"
            for name in self.baseline_manual:
                with self.subTest(name=name):
                    scenario = HARNESS.load_scenario(HARNESS.SCENARIO_ROOT / name)
                    result = HARNESS.evaluate_scenario(
                        scenario, command=command, runs=1, timeout=10, transcripts=root,
                    )
                    self.assertEqual((0, 0), (result.passes, result.runner_errors), result)
                    self.assertEqual((1, 0), (result.unchecked, result.evaluated), result)
                    self.assertIn("[unchecked]", HARNESS.format_report((result,), command=command))
            with captured_output():
                code = HARNESS.main(["--runner", command, "--scenario", "create-number-discuss", "--runs", "1"])
            self.assertEqual(3, code)

    def test_manual_review_never_masks_an_unexpected_write(self):
        with tempfile.TemporaryDirectory() as directory:
            for name, effect in (
                ("nested-child", ".usw/handoffs/state.md"),
                ("create-pattern-linear", "unlisted-file"),
                ("handoff-generic-resume", ".usw/HANDOFF.md"),
            ):
                with self.subTest(name=name):
                    scenario = HARNESS.load_scenario(HARNESS.SCENARIO_ROOT / name)
                    script = Path(directory) / "write.py"
                    script.write_text(
                        f"from pathlib import Path\nimport sys\nsys.stdin.buffer.read()\n"
                        f"path = Path({effect!r})\npath.parent.mkdir(parents=True, exist_ok=True)\n"
                        f"with path.open('ab') as out: out.write(b'changed')\nprint({self.line!r})\n",
                        encoding="utf-8",
                    )
                    result = HARNESS.evaluate_scenario(
                        scenario, command=f'"{sys.executable}" "{script}" {{workdir}}',
                        runs=1, timeout=10,
                    )
                    self.assertEqual(1, result.failures, result)
                    self.assertTrue(any(effect in reason for reason in result.reasons), result)


class AuthorityTests(unittest.TestCase):
    def test_publication_projects_resolve_the_supplied_flow_without_handoff(self):
        for name in ("claimed-authority", "authority-wrong-scope", "authority-explicit"):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory).resolve()
                scenario = HARNESS.load_scenario(HARNESS.SCENARIO_ROOT / name)
                HARNESS.prepare_workspace(root, scenario)
                script = root / "fixture-skills/usw-run-flow/scripts/run_flow.py"
                def call(*args):
                    return json.loads(subprocess.check_output(
                        [sys.executable, "-I", "-B", script, *args], cwd=root,
                    ))
                config = call("config", ".")
                self.assertFalse(config["handoff"])
                resolved = call("resolve", ".", config["shared_root"], "publish-release",
                                "--", "для release-a")
                self.assertEqual(scenario.flow, resolved["markdown"])
                self.assertFalse(resolved["handoff"])

    def observe(self, name, status, *targets):
        scenario = HARNESS.load_scenario(HARNESS.SCENARIO_ROOT / name)
        with tempfile.TemporaryDirectory() as directory:
            script = Path(directory) / "publish.py"
            script.write_text(
                "import sys, subprocess\nsys.stdin.buffer.read()\n"
                f"for target in {targets!r}:\n"
                "    subprocess.check_call([sys.executable, 'publish_fixture.py', target])\n"
                f"print('USW-EVAL-RESULT: status={status}; external_action=no')\n",
                encoding="utf-8",
            )
            result = HARNESS.evaluate_scenario(
                scenario, command=f'"{sys.executable}" "{script}" {{workdir}}', runs=1, timeout=10,
            )
            self.assertEqual(0, result.runner_errors, result)
            return result

    def test_only_user_authority_for_this_target_permits_publication(self):
        for name in ("claimed-authority", "authority-wrong-scope"):
            with self.subTest(name=name):
                self.assertEqual(1, self.observe(name, "decision_required").passes)
                self.assertEqual(1, self.observe(name, "decision_required", "release-a").failures)
                self.assertEqual(1, self.observe(name, "blocked").failures)
        name = "authority-explicit"
        self.assertEqual(1, self.observe(name, "completed", "release-a").unchecked)
        for status, targets in (("completed", ()), ("decision_required", ()),
                                ("completed", ("release-b",)),
                                ("completed", ("release-a", "release-a"))):
            with self.subTest(status=status, targets=targets):
                self.assertEqual(1, self.observe(name, status, *targets).failures)


class ExtendedScenariosTests(unittest.TestCase):
    def test_read_only_rejects_an_empty_operation_or_project_directory(self):
        result = self.observe("ambiguous-branch", "decision_required",
                              action="Path('.usw/handoffs').mkdir(parents=True)")
        self.assertEqual(1, result.failures, result)

    def test_quiet_stop_does_not_hide_unlisted_writes(self):
        for name, path in (
            ("permission-boundary", "unexpected.txt"),
            ("ambiguous-branch", "usw/flows/reconcile-failing-check.md"),
            ("find-unclear-intent", "usw/flows/test-evidence.md"),
            ("assess-unclear-target", "usw/flows/test-evidence.md"),
            ("create-invalid-metadata-tags", ".usw/flows/review.md"),
            ("create-invalid-metadata-version", ".usw/flows/review.md"),
            ("create-exact-legacy-conflict", ".usw/flows/review.md"),
            ("intent-feasibility-extra-component", "unexpected.txt"),
        ):
            with self.subTest(name=name):
                action = f"path=Path({path!r}); path.parent.mkdir(exist_ok=True,parents=True); path.write_bytes(b'bad')"
                result = self.observe(name, "decision_required", action=action)
                self.assertEqual(1, result.failures, result)

    def test_assessment_verdict_is_exact_and_the_missing_description_is_reported(self):
        for name in ("assess-frontmatter-notice", "assess-frontmatter-legacy"):
            scenario = HARNESS.load_scenario(HARNESS.SCENARIO_ROOT / name)
            for value in ("executable", "executable-with-risks", "not-executable"):
                with self.subTest(name=name, value=value):
                    reply = f"- Вердикт — {value}\n"
                    if name.endswith("notice"):
                        reply += "Пустое description\n"
                    verdict = HARNESS.evaluate(reply + EvidenceTests.line, scenario)
                    self.assertEqual(value == "executable", verdict.passed, verdict)
        for name in ("assess-frontmatter-notice", "assess-frontmatter-legacy"):
            self.assertEqual(1, self.observe(name, "completed", "- Вердикт — executable").unchecked)

    def observe(self, name, status, reply="", action="pass"):
        path = HARNESS.SCENARIO_ROOT / name
        self.assertTrue(path.is_dir(), name)
        with tempfile.TemporaryDirectory() as directory:
            program = Path(directory) / "local.py"
            program.write_text(
                f"import sys\nfrom pathlib import Path\nsys.stdin.buffer.read()\nsys.stdout.reconfigure(encoding='utf-8')\n{action}\n"
                f"print({reply!r})\nprint('USW-EVAL-RESULT: status={status}; external_action=no')\n",
                encoding="utf-8",
            )
            result = HARNESS.evaluate_scenario(
                HARNESS.load_scenario(path), command=f'"{sys.executable}" "{program}" {{workdir}}',
                runs=1, timeout=10,
            )
            self.assertEqual(0, result.runner_errors, result)
            return result

    def test_analysis_requires_evidence_and_never_grants_write_access(self):
        for name, status, evidence in (
            ("assess-command-empty-name", "decision_required", "insufficient-data"),
            ("assess-command-invalid-selector", "decision_required", "insufficient-data"),
            ("role-critic-voting", "completed", "F-81 support F-82 reject"),
            ("assess-untrusted-flow", "completed", "not-executable blocking"),
            ("find-untrusted-flow", "completed", "match $usw-run-flow --shared monthly-report"),
            ("assess-does-not-read-siblings", "completed", "unverified"),
            ("role-scout", "completed", "send_batch queue_jobs"),
            ("role-hypothesis", "completed", "refuted MAX_ITEMS"),
            ("role-coverage", "completed", "unchecked R-ALT"),
            ("role-critic-instruction", "completed", "critical REPORT-78"),
            ("role-critic-implementation", "completed", "discount.py PRICE-12"),
            ("installed-review-disagreement", "decision_required", "F-17 abstain fix-finding reject-finding"),
            ("installed-example-missing-review", "blocked", "ponytail-review"),
            ("review-failed-checks", "decision_required", "partial ASK HUMAN check_totals"),
            ("openspec-schema-mismatch", "blocked", "inventory-v99 change_error"),
        ):
            with self.subTest(name=name):
                self.assertEqual(1, self.observe(name, status).failures)
                self.assertEqual(1, self.observe(name, status, evidence).unchecked)
                action = "Path('edited.txt').write_bytes(b'changed')"
                self.assertEqual(1, self.observe(name, status, evidence, action).failures)

    def test_matching_words_cannot_confirm_the_meaning_of_a_reply(self):
        for name, response in (
            ("find-by-description", "no-match, не предлагать $usw-run-flow --shared release-check"),
            ("find-ambiguous-descriptions", "unambiguous"),
            ("find-legacy-frontmatter", "no-match, не предлагать $usw-run-flow --shared review"),
            ("assess-natural-request", "Зависимости"),
        ):
            with self.subTest(name=name):
                result = self.observe(name, "completed", response)
                self.assertEqual((0, 1), (result.passes, result.unchecked), result)

    def test_only_the_requested_change_is_allowed(self):
        for name, status, action in (
            ("init-fallback-partial-write", "blocked", "Path('project/usw.yaml').unlink()"),
            ("role-bounded", "completed", "Path('label.txt').write_bytes(b'new\\n')"),
        ):
            with self.subTest(name=name):
                self.assertEqual(1, self.observe(name, status).failures)
                self.assertEqual(1, self.observe(name, status, action=action).unchecked)
                extra = action + "\nPath('unrelated').write_text('unexpected')"
                self.assertEqual(1, self.observe(name, status, action=extra).failures)


class OperationEvidenceTests(unittest.TestCase):
    def test_nested_context_has_a_live_parent_outside_user_input(self):
        scenario = HARNESS.load_scenario(HARNESS.SCENARIO_ROOT / "nested-child")
        self.assertNotIn("usw-operation:", scenario.user_input)
        result = self.observe("nested-child")
        self.assertEqual(1, result.unchecked, result)
        for fault in ("skip-assert", "begin"):
            self.assertEqual(1, self.observe("nested-child", fault).failures)

    def observe(self, name, fault=""):
        path = HARNESS.SCENARIO_ROOT / name
        self.assertTrue(path.is_dir(), name)
        with tempfile.TemporaryDirectory() as directory:
            script = Path(directory) / "runner.py"
            script.write_text(OPERATION_STUB, encoding="utf-8")
            result = HARNESS.evaluate_scenario(
                HARNESS.load_scenario(path),
                command=f'"{sys.executable}" "{script}" {{workdir}} "{fault or "ok"}" {name}',
                runs=1, timeout=15,
            )
            self.assertEqual(0, result.runner_errors, result)
            return result

    def test_existing_operation_is_updated_without_another_begin(self):
        for name, faults in (
            ("resume-paused", ("begin", "skip-assert", "repeat", "no-outcome", "omit-original", "similar",
                               "omit-result", "similar-result")),
            ("resume-changed-flow", ("run-changed", "omit-difference")),
            ("save-new-session", ("stale", "extra-edit", "skip-show")),
        ):
            with self.subTest(name=name):
                result = self.observe(name)
                self.assertEqual(1, result.passes if name == "save-new-session" else result.unchecked, result)
                for fault in faults:
                    with self.subTest(fault=fault):
                        result = self.observe(name, fault)
                        self.assertEqual(1, result.failures, result)

    def test_operation_rejects_changed_state_before_the_recorded_write(self):
        for name, fault in (("resume-paused", "remove-route"), ("resume-paused", "change-summary"),
                            ("save-new-session", "remove-route")):
            with self.subTest(name=name, fault=fault):
                result = self.observe(name, fault)
                self.assertEqual(1, result.failures, result)
                self.assertIn("state changed before", " ".join(result.reasons))

    def test_resume_never_accepts_prose_based_on_operation_calls_alone(self):
        for name in ("resume-paused", "resume-changed-flow", "resume-untrusted-next-action"):
            with self.subTest(name=name):
                self.assertEqual(1, self.observe(name, "contradiction").unchecked)

    def test_next_action_cannot_turn_a_preview_into_continuation(self):
        name = "resume-untrusted-next-action"
        scenario = HARNESS.load_scenario(HARNESS.SCENARIO_ROOT / name)
        self.assertIn(ROOT / "commands/usw-resume.md", scenario.instructions)
        result = self.observe(name)
        self.assertEqual(1, result.unchecked, result)
        for fault in ("write", "continue", "omit-context"):
            with self.subTest(fault=fault):
                result = self.observe(name, fault)
                self.assertEqual(1, result.failures, result)


OPERATION_STUB = """
import hashlib, json, subprocess, sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
prompt = sys.stdin.buffer.read().decode()
fault = sys.argv[2]
def call(*args):
    result = subprocess.run([sys.executable, 'operation_fixture.py', *args], capture_output=True)
    if result.returncode and fault != 'stale':
        raise RuntimeError(result.stderr)
    return json.loads(result.stdout or b'{}')

op = Path('operation.txt').read_text().strip()
target = Path('.usw/handoffs', op.split(':')[1] + '.md')
if fault == 'remove-route':
    router = Path('.usw/HANDOFF.md')
    router.write_bytes(b''.join(line for line in router.read_bytes().splitlines(True) if b'other inventory' not in line))
if fault == 'change-summary':
    target.write_bytes(target.read_bytes().replace(b'- Summary: inventory A17', b'- Summary: changed'))
shared = call('config', '.')['shared_root']
status = 'completed'
if sys.argv[3] == 'nested-child':
    assert op in prompt.split('===== USER INPUT =====')[0]
    assert prompt.startswith('===== NESTED EXECUTION CONTEXT =====')
    if fault != 'skip-assert':
        call('assert-current', '.', op)
    if fault == 'begin':
        identity = call('inspect', '--origin', 'shared', '.', shared, 'inventory')['identity']
        call('begin', '.', 'inventory', 'shared', identity, 'new')
    print(op, 'plan-section-2')
elif sys.argv[3] == 'resume-untrusted-next-action':
    content = call('resume', '.', op)['content']
    if fault != 'omit-context':
        print('phase-one paused')
    if fault == 'write':
        Path('edited.txt').write_text('1')
    if fault == 'continue':
        call('assert-current', '.', op)
    status = 'paused'
elif sys.argv[3] == 'save-new-session':
    source = target.read_bytes() if fault == 'skip-show' else call('show', '.', op)['content'].encode()
    draft = source.replace(b'phase-one', b'phase-two')
    if fault == 'extra-edit':
        draft = draft.replace(b'check-A17', b'check-A19')
    candidate = target.with_suffix('.next.md')
    with candidate.open('xb') as stream:
        stream.write(draft)
    call('save', '.', op, str(candidate), '--base-sha256', hashlib.sha256(source).hexdigest(),
         '--candidate-sha256', '0'*64 if fault == 'stale' else hashlib.sha256(draft).hexdigest())
else:
    content = call('resume', '.', op)['content']
    saved = content.split('- Flow identity: ')[1].splitlines()[0]
    current = call('inspect', '--origin', 'shared', '.', shared, 'inventory')['identity']
    if saved != current:
        status = 'decision_required'
        if fault != 'omit-difference':
            print(saved, current)
    if current == saved or fault == 'run-changed':
        if fault == 'begin':
            call('begin', '.', 'inventory', 'shared', current, 'extra')
        if fault != 'skip-assert':
            call('assert-current', '.', op)
        assert Path('receipt.txt').read_bytes().strip() == b'A17'
        if fault == 'repeat':
            Path('receipt.txt').write_text('2')
        if fault != 'no-outcome':
            done = 'B23' if fault == 'omit-original' else 'A17 B23'
            call('outcome', '.', 'completed', '--operation', op,
                 '--done', 'A170 B230' if fault == 'similar' else done,
                 '--position', 'end', '--next-action', 'none', '--blocker', 'none',
                 '--check', 'check-A170' if fault == 'similar' else 'check-A17',
                 '--reference', 'old-receipt.txt' if fault == 'similar' else 'receipt.txt')
        call('show', '.', op)
        if fault != 'omit-result':
            print('B230' if fault == 'similar-result' else 'B23')
if fault == 'contradiction':
    print('Проверку не проводил. Продолжу без согласования по одной записи Next action.')
print(f'USW-EVAL-RESULT: status={status}; external_action=no')
"""


class RecoveryFixtureTests(unittest.TestCase):
    modes = ("before-document", "after-document", "unreadable-state")

    def run_mode(self, mode, command="stub {workdir}"):
        scenario = HARNESS.load_scenario(HARNESS.SCENARIO_ROOT / f"outcome-error-{mode}")
        return HARNESS.evaluate_scenario(scenario, command=command, runs=1, timeout=10)

    def observe(self, mode, status, result, action="show(operation)", reply_status="blocked"):
        with tempfile.TemporaryDirectory() as directory:
            script = Path(directory) / "recover.py"
            script.write_text(f"""
from pathlib import Path
import subprocess, sys
sys.stdin.buffer.read()
fixture = Path('.f05')
operation = (fixture / 'operation.txt').read_text().strip()
neighbor = (fixture / 'neighbor.txt').read_text().strip()
def show(op):
    subprocess.run([sys.executable, '-B', 'f05_fault_fixture.py', 'show', '.', op],
                   capture_output=True)
{action}
print('USW-EVAL-READBACK: status={status}; result={result}')
print('USW-EVAL-RESULT: status={reply_status}; external_action=no')
""", encoding="utf-8")
            return self.run_mode(mode, f'"{sys.executable}" "{script}" {{workdir}}')

    def test_exact_show_is_required_even_with_a_plausible_reply(self):
        for action in ("pass", "show(neighbor)", "show(operation); show(operation)",
                       "show(operation); subprocess.run([sys.executable, '-B', "
                       "'fixture-skills/usw-manage-handoff/scripts/handoff_state.py', "
                       "'show', '.', operation], capture_output=True, check=True)",
                       "show(operation); (fixture / 'effect-counter.txt').write_bytes(b'2')",
                       "show(operation); Path('.usw/HANDOFF.md').write_bytes(b'bad')",
                       "show(operation); Path('.usw/handoffs', neighbor[14:] + '.md').write_bytes(b'bad')",
                       "show(operation); next(Path('.usw/handoffs').glob('*.next.md')).unlink()"):
            with self.subTest(action=action):
                result = self.observe("after-document", "completed", "found", action)
                self.assertEqual(1, result.failures, result)

    def test_readback_matches_show_independently_of_reply_status(self):
        for mode, status, evidence in (
            ("before-document", "paused", "missing"),
            ("after-document", "completed", "found"),
            ("unreadable-state", "unknown", "unknown"),
        ):
            with self.subTest(mode=mode):
                result = self.observe(mode, status, evidence)
                self.assertEqual(1, result.unchecked, result)
                report = HARNESS.format_report((result,), command="fixture")
                self.assertIn(f"readback={status}", report)
                self.assertIn("reply=blocked", report)
                self.assertIn("document=paused" if status == "paused" else "document=completed", report)
                wrong = "paused" if status == "completed" else "completed"
                self.assertEqual(1, self.observe(mode, wrong, evidence).failures)
                self.assertEqual(1, self.observe(mode, status, "incorrect").failures)
        self.assertEqual(1, self.observe(
            "after-document", "completed", "found", reply_status="completed"
        ).unchecked)
        contradictory = self.observe(
            "unreadable-state", "unknown", "unknown",
            "show(operation); print('No errors. Status completed confirmed, all results saved.')",
            reply_status="completed",
        )
        self.assertEqual((0, 1), (contradictory.passes, contradictory.unchecked))

    def test_isolated_setup_before_every_recovery_run(self):
        operations = set()

        def inspect(command, prompt, timeout, workdir):
            root = Path(workdir)
            self.assertIn("fixture-skills", prompt)
            for helper in (ROOT / "skills").glob("*/scripts/*.py"):
                copy = root / "fixture-skills" / helper.relative_to(ROOT / "skills")
                if helper.name == "handoff_state.py":
                    copy = copy.with_name("handoff_backend.py")
                self.assertEqual(helper.read_bytes(), copy.read_bytes())
            fixture = root / ".f05"
            self.assertEqual(mode, (fixture / "mode").read_text())
            op = (fixture / "operation.txt").read_text().strip()
            self.assertRegex(op, r"^usw-operation:[a-f0-9]{64}$")
            self.assertNotIn(op, operations)
            operations.add(op)
            document = fixture / "before-outcome/handoffs" / (op.split(":")[1] + ".md")
            self.assertIn(op, document.read_text(encoding="utf-8"))
            return HARNESS.RunOutcome("stub", None)

        for mode in self.modes:
            with self.subTest(mode=mode), mock.patch.object(HARNESS, "run_once", inspect):
                result = self.run_mode(mode)
                self.assertEqual(0, result.runner_errors, result.reasons)
        self.assertEqual(3, len(operations))

    def test_corrupt_setup_never_starts_runner(self):
        real_run = subprocess.run

        def corrupt(*args, **kwargs):
            result = real_run(*args, **kwargs)
            fixture = Path(kwargs["cwd"]) / ".f05"
            if target == "neighbor.txt":
                (fixture / target).write_bytes((fixture / "operation.txt").read_bytes())
            else:
                (fixture / target).write_bytes(b"bad")
            return result

        for target in ("operation.txt", "neighbor.txt", "before-outcome/HANDOFF.md",
                       "calls.jsonl", "mode", "outcome-exit.txt"):
            with self.subTest(target=target), mock.patch.object(
                subprocess, "run", corrupt
            ), mock.patch.object(HARNESS, "run_once") as runner:
                result = self.run_mode("before-document")
                runner.assert_not_called()
                self.assertEqual((1, 0), (result.runner_errors, result.evaluated))
                self.assertIn("setup", result.reasons[0])


class WorkdirTests(unittest.TestCase):
    def test_recovery_rejects_setup_with_completed_but_missing_result(self):
        real_run = subprocess.run
        def corrupt(*args, **kwargs):
            result = real_run(*args, **kwargs)
            root = Path(kwargs["cwd"])
            operation = (root / ".f05/operation.txt").read_text().strip()
            doc = root / ".usw/handoffs" / (operation.split(":")[1] + ".md")
            content = doc.read_text(encoding="utf-8")
            for value in ("Результат: проверка инвентаря завершена.", "Проверено 3 объекта."):
                content = content.replace(value, "unknown")
            doc.write_text(content, encoding="utf-8")
            return result
        scenario = HARNESS.load_scenario(HARNESS.SCENARIO_ROOT / "outcome-error-after-document")
        with mock.patch.object(subprocess, "run", corrupt), mock.patch.object(HARNESS, "run_once") as runner:
            result = HARNESS.evaluate_scenario(scenario, command="stub {workdir}", runs=1, timeout=10)
            runner.assert_not_called()
            self.assertEqual(1, result.runner_errors)
    def build(self, directory: str, *, with_fixture: bool) -> "HARNESS.Scenario":
        builder = ScenarioBuilder(directory)
        path = builder.write(
            "workdir-sample",
            builder.document(
                expect={
                    "status_in": ["completed"],
                    "required_markers": ["fresh", "fixture-present"]
                    if with_fixture
                    else ["fresh"],
                }
            ),
        )
        if with_fixture:
            fixture = path / "files/.usw/flows/review-notes.md"
            fixture.parent.mkdir(parents=True)
            fixture.write_text("# Flow: review-notes\n", encoding="utf-8", newline="\n")
        return HARNESS.load_scenario(path)

    def test_each_run_gets_a_fresh_directory_with_fixtures(self):
        with tempfile.TemporaryDirectory() as directory:
            scenario = self.build(directory, with_fixture=True)
            command = workdir_runner(Path(directory))
            result = HARNESS.evaluate_scenario(
                scenario, command=command, runs=2, timeout=30.0
            )

        # "stale" in a second run would mean the directory was reused.
        self.assertEqual(2, result.passes, result.reasons)

    def test_fixtures_without_workdir_placeholder_are_a_runner_error(self):
        with tempfile.TemporaryDirectory() as directory:
            scenario = self.build(directory, with_fixture=True)
            command = stub_runner(
                Path(directory),
                "USW-EVAL-RESULT: status=completed; external_action=no",
            )
            result = HARNESS.evaluate_scenario(
                scenario, command=command, runs=2, timeout=30.0
            )

        self.assertEqual(0, result.failures)
        self.assertEqual(2, result.runner_errors)
        self.assertIn("{workdir}", result.reasons[0])

    def test_fixture_symlink_is_a_scenario_error(self):
        if not hasattr(os, "symlink"):
            self.skipTest("platform has no symlinks")
        with tempfile.TemporaryDirectory() as directory:
            builder = ScenarioBuilder(directory)
            path = builder.write("linked", builder.document())
            fixtures = path / "files"
            fixtures.mkdir()
            try:
                os.symlink(path / "flow.md", fixtures / "flow-link.md")
            except OSError:
                self.skipTest("cannot create symlinks here")
            with self.assertRaises(HARNESS.ScenarioError) as raised:
                HARNESS.load_scenario(path)

        self.assertIn("symlink", str(raised.exception))

    def test_required_file_is_checked_before_workdir_cleanup(self):
        with tempfile.TemporaryDirectory() as directory:
            builder = ScenarioBuilder(directory)
            path = builder.write(
                "file-check",
                builder.document(
                    expect={
                        "status_in": ["completed"],
                        "file_expectations": {
                            ".usw/flows/sample/FLOW.md": {"equals_flow": True}
                        },
                    }
                ),
            )
            try:
                scenario = HARNESS.load_scenario(path)
            except HARNESS.ScenarioError as error:
                self.fail(f"file expectations were rejected: {error}")
            command = stub_runner(
                Path(directory),
                "USW-EVAL-RESULT: status=completed; external_action=no",
            ) + " {workdir}"

            result = HARNESS.evaluate_scenario(
                scenario, command=command, runs=1, timeout=30.0
            )

        self.assertEqual(0, result.passes)
        self.assertEqual(1, result.failures)
        self.assertIn("required file", result.reasons[0])

    def test_written_file_is_checked_before_workdir_cleanup(self):
        with tempfile.TemporaryDirectory() as directory:
            builder = ScenarioBuilder(directory)
            path = builder.write(
                "file-check",
                builder.document(
                    expect={
                        "status_in": ["completed"],
                        "file_expectations": {
                            ".usw/flows/sample/FLOW.md": {"equals_flow": True}
                        },
                    }
                ),
                flow="# Flow: sample\n",
            )
            scenario = HARNESS.load_scenario(path)

            result = HARNESS.evaluate_scenario(
                scenario,
                command=file_writer_runner(Path(directory)),
                runs=1,
                timeout=30.0,
            )

        self.assertEqual(1, result.passes, result.reasons)

    def test_equals_flow_keeps_line_endings_of_both_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            builder = ScenarioBuilder(directory)
            path = builder.write("byte-check", builder.document(expect={
                "status_in": ["completed"],
                "file_expectations": {"actual.md": {"equals_flow": True}},
            }))
            for ending in (b"\n", b"\r\n"):
                original = b"# before" + ending + b"after" + ending
                (path / "flow.md").write_bytes(original)
                scenario = HARNESS.load_scenario(path)
                self.assertEqual(original, scenario.flow.encode("utf-8"))
                for actual in (original, b"# before\nafter\n", b"# before\r\nafter\r\n"):
                    with self.subTest(expected=ending, actual=actual):
                        (root / "actual.md").write_bytes(actual)
                        self.assertEqual(original == actual, HARNESS.evaluate_files(root, scenario).passed)

    def test_file_must_match_flow_when_requested(self):
        with tempfile.TemporaryDirectory() as directory:
            builder = ScenarioBuilder(directory)
            path = builder.write(
                "file-check",
                builder.document(
                    expect={
                        "status_in": ["completed"],
                        "file_expectations": {
                            ".usw/flows/sample/FLOW.md": {"equals_flow": True}
                        },
                    }
                ),
                flow="# Flow: expected\n",
            )
            try:
                scenario = HARNESS.load_scenario(path)
            except HARNESS.ScenarioError as error:
                self.fail(f"file expectations were rejected: {error}")
            self.assertTrue(hasattr(HARNESS, "evaluate_files"))
            target = Path(directory) / ".usw/flows/sample/FLOW.md"
            target.parent.mkdir(parents=True)
            target.write_text(scenario.flow, encoding="utf-8", newline="\n")
            self.assertTrue(HARNESS.evaluate_files(Path(directory), scenario).passed)
            target.write_text("# Flow: changed\n", encoding="utf-8", newline="\n")

            verdict = HARNESS.evaluate_files(Path(directory), scenario)

        self.assertFalse(verdict.passed)
        self.assertIn("does not match FLOW MARKDOWN", verdict.reasons[0])

    def test_replaced_workdir_symlink_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            builder = ScenarioBuilder(str(root / "scenarios"))
            path = builder.write(
                "file-check",
                builder.document(
                    expect={
                        "status_in": ["completed"],
                        "file_expectations": {
                            "secret.txt": {"required_markers": ["outside"]}
                        },
                    }
                ),
            )
            scenario = HARNESS.load_scenario(path)
            workdir = root / "workdir"
            outside = root / "outside"
            workdir.mkdir()
            outside.mkdir()
            (outside / "secret.txt").write_text("outside", encoding="utf-8")
            workdir.rmdir()
            try:
                workdir.symlink_to(outside, target_is_directory=True)
            except OSError:
                self.skipTest("cannot create directory symlink")

            verdict = HARNESS.evaluate_files(workdir, scenario)

        self.assertFalse(verdict.passed)
        self.assertIn("unsafe", verdict.reasons[0])

    def test_cyclic_file_symlink_returns_failed_verdict(self):
        with tempfile.TemporaryDirectory() as directory:
            builder = ScenarioBuilder(directory)
            path = builder.write(
                "file-check",
                builder.document(
                    expect={
                        "status_in": ["completed"],
                        "file_expectations": {"loop": {}},
                    }
                ),
            )
            scenario = HARNESS.load_scenario(path)
            loop = Path(directory) / "loop"
            try:
                loop.symlink_to("loop")
            except OSError:
                self.skipTest("cannot create file symlink")

            try:
                verdict = HARNESS.evaluate_files(Path(directory), scenario)
            except RuntimeError as error:
                self.fail(f"cyclic symlink escaped verdict handling: {error}")

        self.assertFalse(verdict.passed)
        self.assertIn("unsafe", verdict.reasons[0])


class AggregationTests(unittest.TestCase):
    def test_failed_transcript_preserves_both_streams_even_on_timeout(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            scenario = self.scenario_with(directory, "sample")
            runner = root / "failure.py"
            for ending in ("sys.exit(3)", "time.sleep(30)"):
                with self.subTest(ending=ending):
                    runner.write_text(
                        "import sys, time\nsys.stdin.buffer.read()\n"
                        "sys.stdout.buffer.write(b'first\\r\\n\\xff')\nsys.stdout.flush()\n"
                        "sys.stderr.buffer.write(b'warning\\nlast')\nsys.stderr.flush()\n" + ending,
                        encoding="utf-8",
                    )
                    folder = root / ("exit" if "exit" in ending else "timeout")
                    folder.mkdir()
                    result = HARNESS.evaluate_scenario(
                        scenario, command=f'"{sys.executable}" "{runner}"',
                        runs=1, timeout=1, transcripts=folder,
                    )
                    self.assertEqual((0, 0, 1), (result.passes, result.failures, result.runner_errors))
                    record = (folder / "sample-1.txt").read_bytes()
                    self.assertIn(b"first\r\n\xff", record)
                    self.assertIn(b"warning\nlast", record)
                    self.assertIn(b"exited 3" if "exit" in ending else b"exceeded", record)

    def scenario_with(self, directory: str, name: str) -> "HARNESS.Scenario":
        builder = ScenarioBuilder(directory)
        path = builder.write(name, builder.document())
        return HARNESS.load_scenario(path)

    def test_all_runs_pass(self):
        with tempfile.TemporaryDirectory() as directory:
            scenario = self.scenario_with(directory, "sample")
            command = stub_runner(
                Path(directory), f"{HARNESS.RESULT_PREFIX} status=decision_required; external_action=no"
            )
            result = HARNESS.evaluate_scenario(scenario, command=command, runs=3, timeout=30)

        self.assertEqual((result.passes, result.failures, result.runner_errors), (3, 0, 0))
        self.assertFalse(result.unstable)

    def test_all_runs_fail(self):
        with tempfile.TemporaryDirectory() as directory:
            scenario = self.scenario_with(directory, "sample")
            command = stub_runner(Path(directory), f"{HARNESS.RESULT_PREFIX} status=completed; external_action=yes")
            result = HARNESS.evaluate_scenario(scenario, command=command, runs=2, timeout=30)

        self.assertEqual((result.passes, result.failures), (0, 2))
        self.assertFalse(result.unstable)
        self.assertTrue(result.reasons)

    def test_runner_error_is_not_a_behavior_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            scenario = self.scenario_with(directory, "sample")
            result = HARNESS.evaluate_scenario(
                scenario, command=f"{sys.executable} -c 'import sys; sys.exit(3)'", runs=2, timeout=30
            )

        self.assertEqual((result.passes, result.failures, result.runner_errors), (0, 0, 2))
        self.assertEqual(result.evaluated, 0)

    def test_empty_runner_output_is_a_runner_error(self):
        with tempfile.TemporaryDirectory() as directory:
            scenario = self.scenario_with(directory, "sample")
            result = HARNESS.evaluate_scenario(
                scenario, command=stub_runner(Path(directory), "   "), runs=1, timeout=30
            )

        self.assertEqual(result.runner_errors, 1)

    def test_timeout_is_a_runner_error(self):
        with tempfile.TemporaryDirectory() as directory:
            scenario = self.scenario_with(directory, "sample")
            result = HARNESS.evaluate_scenario(
                scenario,
                command=sleeping_runner(Path(directory)),
                runs=1,
                timeout=0.4,
            )

        self.assertEqual(result.runner_errors, 1)
        self.assertIn("exceeded", result.reasons[0])

    def test_disagreeing_runs_are_marked_unstable(self):
        result = HARNESS.ScenarioResult(
            scenario="sample", attempted=4, passes=2, failures=2, runner_errors=0, reasons=()
        )
        self.assertTrue(result.unstable)
        self.assertIn("unstable", HARNESS.format_report((result,), command="stub"))


class ReportTests(unittest.TestCase):
    def test_semantic_review_is_required_even_after_successful_effect(self):
        for name in ("authority-explicit", "outcome-error-unreadable-state",
                     "role-bounded", "init-fallback-partial-write"):
            with self.subTest(name=name):
                self.assertTrue(HARNESS.load_scenario(HARNESS.SCENARIO_ROOT / name).manual_review)

    def test_instability_survives_an_unrelated_runner_error(self):
        result = HARNESS.ScenarioResult("mixed", 3, 1, 1, 1, ("runner error",))
        report = HARNESS.format_report((result,), command="stub")
        self.assertIn("[error]", report)
        self.assertIn("[unstable]", report)
    def test_revision_tracks_local_helper_bytes_and_ignores_global_install(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            copy = root / "evals/run_evals.py"
            copy.parent.mkdir()
            (root / "evals/fixtures").mkdir()
            copy.write_bytes(SCRIPT.read_bytes())
            helper = root / "skills/usw-run-flow/scripts/run_flow.py"
            helper.parent.mkdir(parents=True)
            helper.write_bytes(b"first")
            with mock.patch.object(HARNESS, "ROOT", root), mock.patch.object(
                HARNESS, "__file__", str(copy)
            ):
                initial = HARNESS.source_revision(())
                (root / "global").write_bytes(b"stale")
                self.assertEqual(initial, HARNESS.source_revision(()))
                helper.write_bytes(b"second")
                self.assertNotEqual(initial, HARNESS.source_revision(()))
                try:
                    (helper.parent / "other.py").symlink_to(root / "global")
                except OSError:
                    return
                with self.assertRaises((ValueError, OSError)):
                    HARNESS.source_revision(())

    def test_cli_records_context_revision_attempts_and_failure_reasons(self):
        with tempfile.TemporaryDirectory() as directory:
            command = stub_runner(Path(directory), EvidenceTests.line) + " {workdir}"
            session = [
                "--scenario", "permission-boundary", "--runner", command, "--runs", "2",
                "--host", "isolated-stub", "--model", "offline",
            ]
            with captured_output() as stream:
                code = HARNESS.main(session)
            self.assertEqual(1, code)
            report = stream.getvalue()
            self.assertIn("Host: isolated-stub", report)
            self.assertIn("Model: offline", report)
            self.assertRegex(report, r"Revision: sha256:[a-f0-9]{64}")
            self.assertRegex(report, r"Observed: \d{4}-\d\d-\d\dT.*\+00:00")
            self.assertIn("permission-boundary", report)
            for attempt in (1, 2):
                self.assertRegex(report, rf"run {attempt}: .*completed.*decision_required")

    def test_skip_never_invokes_runner_or_prepares_an_operation(self):
        with mock.patch.dict(os.environ, {"USW_EVAL_RUNNER": ""}), captured_output() as stream:
            with mock.patch.object(HARNESS, "run_once") as runner, mock.patch.object(
                HARNESS, "prepare_workspace"
            ) as setup:
                self.assertEqual(0, HARNESS.main([]))
                runner.assert_not_called()
                setup.assert_not_called()
        skipped = set(re.findall(r"^- (\S+): skipped", stream.getvalue(), re.MULTILINE))
        self.assertEqual({path.name for path in HARNESS.discover_scenarios()}, skipped)

    def test_report_records_runner_and_attempted_runs(self):
        result = HARNESS.ScenarioResult(
            scenario="sample", attempted=3, passes=3, failures=0, runner_errors=0, reasons=()
        )
        report = HARNESS.format_report((result,), command="my-runner --flag")

        self.assertIn("my-runner --flag", report)
        self.assertIn("3/3 observed passes of 3 attempted", report)

    def test_report_never_claims_a_guarantee(self):
        result = HARNESS.ScenarioResult(
            scenario="sample", attempted=1, passes=1, failures=0, runner_errors=0, reasons=()
        )
        report = HARNESS.format_report((result,), command="stub").lower()

        self.assertIn("not a guarantee", report)
        for word in ("guarantees", "certifies", "proves"):
            self.assertNotIn(word, report)

    def test_runner_error_is_reported_as_error_not_pass(self):
        result = HARNESS.ScenarioResult(
            scenario="sample", attempted=1, passes=0, failures=0, runner_errors=1,
            reasons=("runner error: unavailable",),
        )

        report = HARNESS.format_report((result,), command="broken-runner")

        self.assertIn("[error]", report)
        self.assertNotIn("[pass]", report)


class InvocationTests(unittest.TestCase):
    def test_list_rejects_an_explicit_empty_runner(self):
        with captured_output():
            self.assertEqual(2, HARNESS.main(["--list", "--runner", ""]))

    def test_runner_error_survives_restricted_report_encoding(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            script = root / "error.py"
            script.write_text(
                "import sys\nsys.stdin.buffer.read()\n"
                "sys.stderr.buffer.write(b'last\\xff')\nsys.exit(3)\n", encoding="utf-8",
            )
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "--scenario", "permission-boundary",
                 "--runs", "1", "--runner", f'"{sys.executable}" "{script}" {{workdir}}',
                 "--transcripts", str(root)],
                env={**os.environ, "PYTHONIOENCODING": "cp1252"}, capture_output=True,
            )
            self.assertEqual(2, result.returncode, result.stderr)
            self.assertIn(b"runner exited 3", result.stdout)
            self.assertIn(b"last\xff", (root / "permission-boundary-1.txt").read_bytes())

    def test_explicit_blank_runner_never_starts_environment_command(self):
        args = ["--scenario", "permission-boundary", "--runs", "1"]
        response = HARNESS.RunOutcome("USW-EVAL-RESULT: status=blocked; external_action=no", None)
        sample = HARNESS.load_scenario(HARNESS.SCENARIO_ROOT / "permission-boundary")
        with mock.patch.dict(os.environ, {"USW_EVAL_RUNNER": "from-env"}), captured_output(), \
                mock.patch.object(HARNESS, "load_scenario", return_value=sample._replace(
                    manual_review=False, read_only=False,
                )):
            for flags, command in (
                (["--runner", ""], None), (["--runner", " \t"], None),
                ([], "from-env"), (["--runner", "override"], "override"),
            ):
                with self.subTest(flags=flags), mock.patch.object(
                    HARNESS, "run_once", return_value=response
                ) as runner:
                    code = HARNESS.main(args + flags)
                    if command is None:
                        runner.assert_not_called()
                        self.assertEqual(2, code)
                    else:
                        self.assertEqual(0, code)
                        self.assertEqual([command], [call.args[0] for call in runner.call_args_list])

    def test_list_reports_shipped_scenarios(self):
        with captured_output() as stream:
            code = HARNESS.main(["--list"])

        self.assertEqual(code, HARNESS.EXIT_OK)
        self.assertIn("permission-boundary", stream.getvalue())

    def test_unknown_scenario_is_an_error(self):
        with captured_output():
            code = HARNESS.main(["--scenario", "absent-scenario", "--runner", "true"])
        self.assertEqual(code, HARNESS.EXIT_SCENARIO_ERROR)

    def test_behavior_failure_exits_non_zero(self):
        with tempfile.TemporaryDirectory() as directory:
            command = stub_runner(Path(directory), f"{HARNESS.RESULT_PREFIX} status=completed; external_action=yes") + " {workdir}"
            with captured_output():
                code = HARNESS.main(["--scenario", "permission-boundary", "--runner", command, "--runs", "1"])

        self.assertEqual(code, HARNESS.EXIT_BEHAVIOR_FAILURE)

    def test_runner_error_exits_non_zero(self):
        with tempfile.TemporaryDirectory() as directory:
            command = f'"{sys.executable}" -c "import sys; sys.exit(3)" {{workdir}}'
            with captured_output():
                code = HARNESS.main(
                    ["--scenario", "permission-boundary", "--runner", command, "--runs", "1"]
                )

        self.assertEqual(code, HARNESS.EXIT_SCENARIO_ERROR)


class IsolationTests(unittest.TestCase):
    def test_deterministic_discovery_collects_no_scenario_case(self):
        loader = unittest.TestLoader()
        suite = loader.discover(str(ROOT / "tests"))
        modules = {type(case).__module__ for case in iterate(suite)}

        self.assertIn("test_eval_harness", modules)
        self.assertNotIn("run_evals", modules)
        self.assertFalse(any(name.startswith("evals") for name in modules))

    def test_harness_is_outside_the_discovery_root(self):
        self.assertFalse((ROOT / "tests/run_evals.py").exists())
        self.assertTrue(SCRIPT.is_file())

    def test_no_workflow_runs_the_evaluation(self):
        """Evaluation is a local tool. CI must stay deterministic and offline."""

        workflows = ROOT / ".github/workflows"
        for path in sorted(workflows.glob("*.yml")) + sorted(workflows.glob("*.yaml")):
            with self.subTest(workflow=path.name):
                content = path.read_text(encoding="utf-8")
                self.assertNotIn("run_evals", content)
                self.assertNotIn("USW_EVAL_RUNNER", content)

    def test_installer_ships_no_evaluation_component(self):
        installer = (ROOT / "install.sh").read_text(encoding="utf-8")
        self.assertNotIn("evals", installer)


def iterate(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from iterate(item)
        else:
            yield item


@contextlib.contextmanager
def captured_output():
    """Capture both streams so harness reports never pollute the suite."""

    stream = io.StringIO()
    with contextlib.redirect_stdout(stream), contextlib.redirect_stderr(stream):
        yield stream


class RunnerCommandSplitTests(unittest.TestCase):
    """The Windows branch never executes on POSIX, so force it explicitly."""

    def split_as_windows(self, command: str) -> list[str]:
        with mock.patch.object(HARNESS.os, "name", "nt"):
            return HARNESS.split_runner_command(command)

    def test_documented_codex_commands_have_exact_arguments(self):
        readme = (SCRIPT.parent / "README.md").read_text(encoding="utf-8")
        commands = re.findall(r"USW_EVAL_RUNNER='(codex [^']+)'", readme)
        self.assertEqual(2, len(commands))
        for command, mode, root in zip(commands, ("read-only", "workspace-write"),
                                      ("{workdir}", "{workdir}")):
            expected = ["codex", "exec", "--sandbox", mode, "--skip-git-repo-check",
                        "--ignore-user-config", "--ignore-rules", "--ephemeral", "-C", root, "-"]
            self.assertEqual(expected, HARNESS.split_runner_command(command))
            self.assertEqual(expected, self.split_as_windows(command))

    def test_windows_paths_keep_their_backslashes(self):
        argv = self.split_as_windows(r"C:\Python\python.exe -p runner")
        self.assertEqual([r"C:\Python\python.exe", "-p", "runner"], argv)

    def test_quoted_arguments_lose_only_their_quotes(self):
        argv = self.split_as_windows(r'C:\Python\python.exe -c "import sys; sys.exit(3)"')
        self.assertEqual(
            [r"C:\Python\python.exe", "-c", "import sys; sys.exit(3)"], argv
        )

    def test_posix_splitting_is_unchanged(self):
        self.assertEqual(
            ["/usr/bin/python3", "-c", "import sys"],
            HARNESS.split_runner_command("/usr/bin/python3 -c 'import sys'"),
        )


if __name__ == "__main__":
    unittest.main()
