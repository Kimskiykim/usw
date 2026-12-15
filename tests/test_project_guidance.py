from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]


class ProjectGuidanceTests(unittest.TestCase):
    def test_resume_rechecks_evidence_against_comparable_versions(self):
        skill = (ROOT / "skills/usw-manage-handoff/SKILL.md").read_text(encoding="utf-8")
        resume = " ".join(skill.split("## Resume", 1)[1].split("\n## ", 1)[0].split())
        self.assertIn("без сопоставимой версии", resume)
        self.assertIn("причину повторной проверки", resume)

    def test_retired_instructions_warn_even_when_opened_separately(self):
        archive = ROOT / "research/structured-runtime"
        for path in ("legacy/usw-manage-artifacts/SKILL.md",
                     "references/create-flow-version-1.md",
                     "references/create-flow-version-2.md",
                     "references/run-flow-version-2.md"):
            with self.subTest(path=path):
                body = (archive / path).read_text(encoding="utf-8").split("# ", 1)[1]
                self.assertIn("Архив. Не использовать", body.split("\n\n")[1])

    def test_assessment_report_explicitly_limits_the_verdict(self):
        skill = (ROOT / "skills/usw-assess-flow/SKILL.md").read_text(encoding="utf-8")
        contract = skill.split("## Контракт вывода", 1)[1].split("## Инварианты", 1)[0]
        template = contract.split("```markdown", 1)[1].split("```", 1)[0]
        self.assertIn("смысловой анализ модели с указанием доказательств", template)
        self.assertIn("Машинная гарантия отсутствует", template)

    def test_verify_and_archive_use_project_rules_in_generated_context(self):
        config = (ROOT / "openspec/config.yaml").read_text(encoding="utf-8").split("rules:", 1)[0]
        for guide in ("06-testing-and-quality.md", "08-process-conventions.md"):
            self.assertIn(guide, config)
        quality = (ROOT / "openspec/context/06-testing-and-quality.md").read_text(encoding="utf-8")
        for token in ("openspec-verify-change", "Not verified", "Not applicable", "Ready for archive"):
            self.assertIn(token, quality)
        process = (ROOT / "openspec/context/08-process-conventions.md").read_text(encoding="utf-8")
        for token in ("--store", "planningHome", "schemaName", "applyRequires", "requires",
                      "existingOutputPaths", "openspec-bulk-archive-change", "openspec-onboard"):
            self.assertIn(token, process)

    def test_cookbook_examples_keep_verification_and_resolvable_links(self):
        cookbook = ROOT / "usw/cookbook"
        pack = (cookbook / "context-packs.md").read_text(encoding="utf-8")
        compact = pack.split("## Короткий пример", 1)[1].split("\n## ", 1)[0]
        for token in ("Baseline", "Freshness", "Peer-check", "draft", "passed"):
            self.assertIn(token, compact)
        for source in cookbook.glob("*.md"):
            for link in re.findall(r"\]\((\.\./[^)]+)\)", source.read_text(encoding="utf-8")):
                relative, _, fragment = link.partition("#")
                path = source.parent / relative
                self.assertTrue(path.exists(), link)
                if fragment:
                    headings = re.findall(r"^#+ (.+)$", path.read_text(encoding="utf-8"), re.M)
                    self.assertIn(fragment, [h.lower().replace(" ", "-") for h in headings], link)
