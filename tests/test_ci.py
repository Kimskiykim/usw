import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).parents[1]
CHECK = ROOT / "dev/check_whitespace.py"


class CIContractTests(unittest.TestCase):
    def test_platform_and_sync_jobs(self):
        ci = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        header, _, jobs = ci.partition("\njobs:\n")
        self.assertIn("on:\n  push:\n    branches: [main, dev, 'dev/**']\n", header)
        self.assertIn("  pull_request:", header.splitlines())

        def job(name):
            marker = f"  {name}:\n"
            self.assertIn(marker, jobs)
            body = re.split(r"(?m)^  \S", jobs.partition(marker)[2], maxsplit=1)[0]
            self.assertNotIn("continue-on-error:", body)
            return body.splitlines()

        tests = job("tests")
        self.assertIn("    runs-on: ${{ matrix.os }}", tests)
        self.assertIn("      matrix:", tests)
        self.assertFalse(any(line.strip().startswith("exclude:") for line in tests))
        self.assertIn("        os: [ubuntu-latest, macos-latest, windows-latest]", tests)
        self.assertIn("        python-version: ['3.10', '3.13']", tests)
        self.assertIn("          python-version: ${{ matrix.python-version }}", tests)
        self.assertIn("          fetch-depth: 0", tests)
        self.assertIn("        run: python -m unittest discover -s tests -v", tests)
        condition = ("        if: github.event_name == 'pull_request' && "
                     "matrix.os == 'ubuntu-latest' && matrix.python-version == '3.13'")
        self.assertEqual([condition], [line for line in tests if "if:" in line])
        self.assertEqual("        run: python dev/check_whitespace.py "
                         "${{ github.event.pull_request.base.sha }} HEAD",
                         tests[tests.index(condition) + 1])

        sync = job("sync-tools")
        self.assertIn("    runs-on: ubuntu-latest", sync)
        self.assertFalse(any("if:" in line for line in sync))
        self.assertIn("      - run: python -m unittest discover -s "
                      "dev/skills/export-external-sync-bundles/scripts -v", sync)
        specs = job("openspec")
        self.assertIn("        run: npm install -g @fission-ai/openspec@1.6.0", specs)
        self.assertIn("        run: openspec validate --all --strict", specs)

    def test_only_exact_history_is_exempt_and_a_new_error_still_fails(self):
        receipt = Path("usw/reviews/change/fix-literal-run-flow-input/s08-c2-internal-planning-critic-20261110T222306Z.md")
        with tempfile.TemporaryDirectory() as raw:
            cwd = Path(raw)
            env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
            env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
            def git(*args):
                return subprocess.check_output(["git", "-c", "user.name=CI", "-c", "user.email=ci@example.invalid",
                                                "-c", "core.autocrlf=false", *args], cwd=cwd, env=env)
            git("init", "-q")
            git("commit", "-qm", "base", "--allow-empty")
            base = git("rev-parse", "HEAD").decode().strip()
            def check(expected):
                git("add", ".")
                git("commit", "-qm", "fixture")
                report = subprocess.run([sys.executable, CHECK, base, "HEAD"], cwd=cwd, env=env, capture_output=True)
                self.assertEqual(expected, report.returncode, report.stdout + report.stderr)
                return report.stdout + report.stderr
            path = cwd / receipt
            path.parent.mkdir(parents=True)
            original = (ROOT / receipt).read_bytes().replace(b"\r\n", b"\n")
            path.write_bytes(original)
            check(0)
            path.write_bytes(original + b"bad  \n")
            self.assertIn(receipt.as_posix().encode(), check(2))
            path.write_bytes(original)
            (cwd / "copy.md").write_bytes(original)
            self.assertIn(b"copy.md", check(2))
            (cwd / "copy.md").write_bytes(b"clean\n")
            check(0)
