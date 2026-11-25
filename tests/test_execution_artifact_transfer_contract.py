import re
import unittest
from pathlib import Path


SPEC = Path(__file__).resolve().parents[1] / "openspec/specs/execution-artifacts/spec.md"
REQUIREMENT = "### Requirement: Автор проверяет v1 evidence до передачи"


class ExecutionArtifactTransferContractTests(unittest.TestCase):
    def test_v1_author_checks_evidence_before_transfer(self):
        text = SPEC.read_text(encoding="utf-8")
        match = re.search(
            rf"^{re.escape(REQUIREMENT)}\n(.*?)(?=^### Requirement:|\Z)",
            text,
            re.MULTILINE | re.DOTALL,
        )
        self.assertIsNotNone(match, "Missing v1 author pre-transfer requirement")
        body, positive, negative = match.group(1).split("#### Scenario: ")

        for token in (
            "`v1`",
            "автор MUST проверить",
            "итоговые байты этим парсером до передачи",
            "только если",
            "каждого ожидаемого evidence ID",
            "текущие `Source identity`, `Contract revision`",
            "допустимый `Result`",
            "Парсер, его редакция и ожидаемый набор MUST быть заданы",
        ):
            with self.subTest(token=token):
                self.assertIn(token, " ".join(body.split()))

        self.assertIn("текущие identities и допустимые результаты", positive)
        self.assertIn("получатель самостоятельно проверяет переход", positive)
        self.assertIn("`exit 0`", negative)
        self.assertIn("хотя бы один ожидаемый ID", negative)
        self.assertIn("с текущими identities и допустимым результатом", negative)
        self.assertIn("автор не передаёт", negative)
