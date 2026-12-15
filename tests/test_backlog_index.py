import re
import shutil
import tempfile
import unittest
from collections import Counter
from pathlib import Path, PureWindowsPath


ROOT = Path(__file__).resolve().parents[1]
OPEN = {"backlog", "частично выполнена"}
CLOSED = {"исправлено", "исправлена", "принято", "выполнена"}


def sources(root):
    yield root / "usw/BACKLOG.md"
    yield from sorted((root / "usw/backlog").glob("*.md"))


def links(source):
    for link in re.findall(r"\]\(([^)]+)\)", source.read_text(encoding="utf-8")):
        if not link.startswith(("https://", "http://", "#")):
            yield link


class BacklogIndexTests(unittest.TestCase):
    def check_index(self, root):
        index, *cards = sources(root)
        expected = {}
        for card in cards:
            content = card.read_text(encoding="utf-8")
            self.assertTrue(content.startswith("# " + card.stem + " "), card)
            statuses = re.findall(r"^- Статус: (.+)$", content, re.M)
            priorities = re.findall(r"^- Приоритет: (P[123])$", content, re.M)
            self.assertEqual(1, len(statuses), card)
            self.assertIn(statuses[0], OPEN | CLOSED, card)
            self.assertEqual(1, len(priorities), card)
            if statuses[0] in OPEN:
                expected[card.stem] = priorities[0]
        text = index.read_text(encoding="utf-8")
        self.assertEqual([str(len(expected))], re.findall(r"открыто \*\*(\d+) ", text))
        counts = Counter(expected.values())
        groups, actual = [], {}
        for line in text.splitlines():
            if line.startswith("## P"):
                heading = re.fullmatch(r"## (P[123]) — (\d+) карточ(?:ка|ки|ек)", line)
                self.assertIsNotNone(heading, line)
                priority, total = heading.groups()
                self.assertEqual(counts[priority], int(total), line)
                groups.append(priority)
            if re.match(r"\s*\|?\s*\[?AUD-", line):
                row = re.match(r"\s*\|?\s*\[(AUD-[A-Z]\d+)\]\(backlog/\1\.md\)\s*\|", line)
                self.assertIsNotNone(row, line)
                self.assertTrue(groups)
                self.assertNotIn(row[1], actual, line)
                actual[row[1]] = groups[-1]
        self.assertEqual(["P1", "P2", "P3"], groups)
        self.assertEqual(expected, actual)
        for source in (index, *cards):
            for link in links(source):
                self.assertFalse(PureWindowsPath(link).anchor, link)
                path, _, fragment = link.partition("#")
                target = (source.parent / path).resolve()
                self.assertTrue(target.is_relative_to(root), link)
                self.assertNotIn(target.relative_to(root).parts[0], {".usw", ".codex"}, link)
                self.assertTrue(target.exists(), f"{source.name} -> {link}")
                if fragment:
                    body = target.read_text(encoding="utf-8")
                    if re.fullmatch(r"L\d+", fragment):
                        self.assertTrue(1 <= int(fragment[1:]) <= len(body.splitlines()), link)
                    else:
                        headings = re.findall(r"^#+ (.+)$", body, re.M)
                        self.assertIn(fragment, [h.lower().replace(" ", "-") for h in headings], link)

    def test_index_and_links_survive_relocation(self):
        self.check_index(ROOT)
        with tempfile.TemporaryDirectory() as raw:
            copy = Path(raw).resolve()
            for source in sources(ROOT):
                targets = [(source.parent / link.partition("#")[0]).resolve() for link in links(source)]
                for path in [source, *targets]:
                    target = copy / path.relative_to(ROOT)
                    if path.is_file():
                        target.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copyfile(path, target)
                    else:
                        target.mkdir(parents=True, exist_ok=True)
            self.check_index(copy)
            index = copy / "usw/BACKLOG.md"
            original = index.read_text(encoding="utf-8")
            row = next((line for line in original.splitlines() if line.startswith("| [AUD-")), None)
            if row is None:
                return
            bare = row.split("[", 1)[1].split("]", 1)[0]
            for defect in (original.replace(row, ""), original.replace(row, row + "\n" + row),
                           original.replace(row, row + "\n" + row[2:]),
                           original.replace(row, row + "\n|  " + row[2:]),
                           original.replace(row, row + "\n| " + bare + " | — | duplicate |"),
                           original.replace("## P1", "## P2"), original.replace("открыто **", "открыто **9"),
                           original.replace("](backlog/)", "](missing/)")):
                index.write_text(defect, encoding="utf-8")
                with self.assertRaises(AssertionError):
                    self.check_index(copy)
            index.write_text(original, encoding="utf-8")
            for card in sources(copy):
                content = card.read_text(encoding="utf-8")
                if re.search(r"#L\d+", content):
                    card.write_text(re.sub(r"#L\d+", "#L99999999", content, count=1), encoding="utf-8")
                    with self.assertRaises(AssertionError):
                        self.check_index(copy)
                    break
