"""Контракты поставляемых текстов. Поведение модели проверяется отдельно в evals."""

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CREATE = ROOT / "skills/usw-create-flow"
REFS = CREATE / "references"
TEMPLATES = ROOT / "skills/usw-initialize-project/templates"


def read(path):
    return path.read_text(encoding="utf-8")


def example(recipe):
    text = read(REFS / "recipes" / (recipe + ".md"))
    return text.split("```markdown\n", 1)[1].split("\n```", 1)[0]


class CommandContracts(unittest.TestCase):
    def test_wrappers_have_one_available_target_and_a_missing_skill_exit(self):
        for command, skill in (
            ("init", "initialize-project"),
            ("find-flow", "find-flow"),
            ("assess-flow", "assess-flow"),
            ("handoff", "manage-handoff"),
            ("resume", "manage-handoff"),
        ):
            with self.subTest(command=command):
                prompt = read(ROOT / f"commands/usw-{command}.md")
                targets = re.findall(r"`(usw-[a-z-]+)`", prompt)
                self.assertEqual(targets, ["usw-" + skill])
                self.assertTrue((ROOT / "skills" / targets[0] / "SKILL.md").is_file())
                self.assertRegex(prompt, r"skill\s+недоступен[^.]+останов")
                self.assertNotIn(".py", prompt)

    def test_assignment_fields_are_self_contained_and_identical(self):
        contracts = []
        for role in ("scout", "hypothesis-checker", "coverage-checker", "bounded-implementer"):
            prompt = read(ROOT / f"commands/usw-{role}.md")
            contract = prompt.split("## Контракт задания\n\n")[1].split("\n\n")[0]
            contracts.append(contract)
            self.assertEqual(re.findall(r"`([^\n`]+):`", contract),
                             ["Goal", "Scope", "Inputs", "Version", "Allowed actions",
                              "Result file", "Done when"])
        self.assertEqual(len(set(contracts)), 1)

    def test_critic_discovery_and_follow_up_vote_use_separate_outputs(self):
        critic = read(ROOT / "commands/usw-reviewer-llm-critic.md")
        for path in (ROOT / "usw/flows/chat-review.md", TEMPLATES / "flows/examples/chat-review.md"):
            with self.subTest(path=path):
                discovery, vote = read(path).split("**PARALLEL voting**")
                for marker in ("No material LLM slop found.", "Review incomplete."):
                    self.assertIn(marker, critic)
                    self.assertIn(marker, discovery)
                    self.assertNotIn(marker, vote)
                vote = vote.split("**GATE majority-vote**")[0]
                for field in ("`ID`", "evidence", "`support`", "`reject`", "`abstain`"):
                    self.assertIn(field, vote)
                self.assertNotIn("CALL COMMAND", vote)


class AuthoringContracts(unittest.TestCase):
    def test_prepare_precedes_new_flow_notice_and_write(self):
        skill = read(CREATE / "SKILL.md")
        before, design = skill.split("## Проектирование от цели")
        self.assertIn("run_flow.py prepare-write", before)
        design, write = design.split("## Запись")
        self.assertIn("run_flow.py write", write)
        notice = "\n".join(line for line in design.splitlines() if line.startswith(">"))
        for token in ("--structured", "-s", "version-2", "CALL", "GATE", "LOOP", "PARALLEL"):
            self.assertIn(f"`{token}`", notice)

    def test_catalog_maps_each_condition_and_addition_to_a_recipe(self):
        index = read(REFS / "recipes.md")
        paths = []
        for line in index.splitlines():
            if "](recipes/" not in line:
                continue
            condition, addition, link = line.strip("|").split("|")
            self.assertTrue(condition.strip() and addition.strip())
            paths.extend(re.findall(r"\]\(recipes/([^)]*)\)", link))
        self.assertCountEqual([path.name for path in (REFS / "recipes").glob("*.md")], paths)

    def test_required_branches_have_explicit_unfinished_outcomes(self):
        for name in ("independent-checks", "subagent-orchestration"):
            with self.subTest(recipe=name):
                gate = example(name).split("GATE", 1)[1]
                for status in ("failed", "blocked", "decision_required"):
                    self.assertIn(f"`{status}`", gate)

    def test_code_review_receives_a_subject_separate_from_evidence(self):
        reviewer = example("artifact-passing").split("CALL SUBAGENT `reviewer`", 1)[1].split("GATE")[0]
        for field in ("Goal:", "Scope:", "Version:", "Inputs:", "Done when:"):
            self.assertIn(field, reviewer)
        self.assertRegex(reviewer, r"Scope: [^\n]*код")
        self.assertRegex(reviewer, r"Inputs: [^\n]*evidence")

    def test_examples_are_individually_identifiable_and_adaptable(self):
        for name in ("chat-review", "dev-test", "refine-intent", "plan-small-steps"):
            with self.subTest(example=name):
                text = read(TEMPLATES / f"flows/examples/{name}.md")
                self.assertIn("<flows.root>/<name>.md", text)
                self.assertIn("examples/", text)
                self.assertIn("адаптировать", text)

    @unittest.skipIf(os.name == "nt", "install.sh требует POSIX")
    def test_installed_structured_example_survives_write_and_inspect(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory).resolve()
            project = home / "project"
            project.mkdir()
            env = dict(os.environ, HOME=str(home), CODEX_HOME=str(home / ".codex"))

            def invoke(*args, data=None, code=0):
                result = subprocess.run(args, cwd=project, env=env, input=data, capture_output=True)
                self.assertEqual(code, result.returncode, result.stderr)
                return result.stderr if code else result.stdout

            invoke(ROOT / "install.sh", "codex")
            skills = home / ".agents/skills"
            commands = home / ".codex/prompts"
            for prompt in (ROOT / "commands").glob("usw-*.md"):
                self.assertEqual(prompt.read_bytes(), (commands / prompt.name).read_bytes())
            invoke(sys.executable, "-B", skills / "usw-initialize-project/scripts/init_usw.py", project)
            for path in (TEMPLATES / "flows/examples").glob("*.md"):
                self.assertEqual(path.read_bytes(), (project / "usw/flows/examples" / path.name).read_bytes())

            create = skills / "usw-create-flow"
            sample = read(create / "references/version-2.md").split("## Пример")[1]
            body = sample.split("```markdown\n", 1)[1].split("```")[0]
            name = re.search(r"^name: (.+)$", body, re.MULTILINE).group(1)
            script = create / "../usw-run-flow/scripts/run_flow.py"
            cli = (sys.executable, "-B", script)
            origin = ("--origin", "shared")
            plan = json.loads(invoke(*cli, "prepare-write", project, name, *origin))
            self.assertFalse(Path(plan["path"]).exists())
            write = (*cli, "write", project, name, plan["write_token"], *origin)
            self.assertEqual(body, json.loads(invoke(*write, data=body.encode()))["markdown"])
            stale = json.loads(invoke(*write, data=b"replace", code=2))
            self.assertEqual("stale_flow_target", stale["error"])
            shared = json.loads(invoke(*cli, "config", project))["shared_root"]
            result = json.loads(invoke(*cli, "inspect", *origin, project, shared, name))
            self.assertEqual(body, result["markdown"])
            self.assertEqual(body.encode(), Path(plan["path"]).read_bytes())
