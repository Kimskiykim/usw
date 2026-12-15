#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


SCRIPTS = Path(__file__).resolve().parent
SNAPSHOT = SCRIPTS / "repo_snapshot_sync.py"
SKILL = SCRIPTS.parent / "SKILL.md"
SNAPSHOT_GUIDE = SCRIPTS.parent / "references" / "snapshot-converge.md"
sys.path.insert(0, str(SCRIPTS))
import repo_snapshot_sync as snapshot_sync  # noqa: E402
import repo_sync  # noqa: E402


def setUpModule():
    # Keep temporary repositories independent of a calling Git hook or work tree.
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_ALLOW_PROTOCOL="file")
    isolated = mock.patch.dict(os.environ, env, clear=True)
    isolated.start()
    unittest.addModuleCleanup(isolated.stop)


def run(*args: str, cwd: Path | None = None, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        args,
        cwd=cwd,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=check,
    )


def tracked(repo: Path) -> list[str]:
    result = run("git", "ls-files", "-z", cwd=repo)
    return sorted(path for path in result.stdout.split("\0") if path)


def worktree_bytes(repo: Path) -> dict[Path, bytes]:
    return {
        path: path.read_bytes() for path in repo.rglob("*")
        if path.is_file() and (".git" not in path.parts or path == repo / ".git/index")
    }


def make_canonical(root: Path) -> tuple[Path, str, str]:
    repo = root / "canonical"
    repo.mkdir()
    run("git", "init", "-q", str(repo))
    run("git", "config", "user.email", "test@example.invalid", cwd=repo)
    run("git", "config", "user.name", "Snapshot Test", cwd=repo)
    (repo / ".gitignore").write_text(".env\n.usw/\ncache/\ngenerated/\n", encoding="utf-8")
    (repo / "unchanged.txt").write_text("same\n", encoding="utf-8")
    (repo / "replace.txt").write_text("old\n", encoding="utf-8")
    (repo / "delete.txt").write_text("remove me\n", encoding="utf-8")
    (repo / "old-name.txt").write_text("renamed bytes\n", encoding="utf-8")
    scripts = repo / "bin"
    scripts.mkdir()
    runner = scripts / "run.sh"
    runner.write_text("#!/bin/sh\necho old\n", encoding="utf-8")
    runner.chmod(0o755)
    run("git", "add", ".", cwd=repo)
    run("git", "commit", "-qm", "canonical base", cwd=repo)
    base = run("git", "rev-parse", "HEAD", cwd=repo).stdout.strip()

    (repo / "replace.txt").write_text("canonical replacement\n", encoding="utf-8")
    (repo / "delete.txt").unlink()
    run("git", "mv", "old-name.txt", "new-name.txt", cwd=repo)
    (repo / "add.txt").write_text("canonical addition\n", encoding="utf-8")
    runner.write_text("#!/bin/sh\necho canonical\n", encoding="utf-8")
    (repo / ".env").write_text("SOURCE_SECRET=never-package\n", encoding="utf-8")
    (repo / ".usw").mkdir()
    (repo / ".usw" / "HANDOFF.md").write_text("local source state\n", encoding="utf-8")
    (repo / "cache").mkdir()
    (repo / "cache" / "run.log").write_text("cache\n", encoding="utf-8")
    run("git", "add", "-A", cwd=repo)
    run("git", "commit", "-qm", "canonical head", cwd=repo)
    head = run("git", "rev-parse", "HEAD", cwd=repo).stdout.strip()
    return repo, base, head


def clone_at(source: Path, target: Path, revision: str) -> None:
    run("git", "clone", "--quiet", "--no-hardlinks", str(source), str(target))
    run("git", "checkout", "--quiet", "--detach", revision, cwd=target)
    run("git", "config", "user.email", "test@example.invalid", cwd=target)
    run("git", "config", "user.name", "Snapshot Test", cwd=target)


def export_snapshot(
    source: Path,
    head: str,
    bundle: Path,
    report: Path,
    *extra: str,
) -> subprocess.CompletedProcess[str]:
    return run(
        sys.executable,
        str(SNAPSHOT),
        "export",
        str(source),
        "--direction",
        "internal-to-external",
        "--head",
        head,
        "--output",
        str(bundle),
        "--report",
        str(report),
        "--acknowledge-full-snapshot",
        *extra,
        check=False,
    )


class SnapshotSyncTest(unittest.TestCase):
    def test_report_rejects_external_git_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, base, head = make_canonical(root)
            bundle, meta, target, linked = (root / name for name in ("in.sync", "meta", "target", "linked"))
            self.assertEqual(export_snapshot(source, head, bundle, root / "export.json").returncode, 0)
            run("git", "clone", "--no-hardlinks", "--separate-git-dir", str(meta), str(source), str(target))
            run("git", "worktree", "add", "--detach", str(linked), base, cwd=target)
            for repo, report in ((target, meta / "index.lock"), (linked, meta / "common.json")):
                with self.subTest(repo=repo):
                    index = meta / "index" if repo == target else meta / "worktrees/linked/index"
                    before = worktree_bytes(repo), index.read_bytes(), bundle.read_bytes()
                    result = run(sys.executable, str(SNAPSHOT), "plan", str(bundle), str(repo),
                                 "--report", str(report), check=False)
                    self.assertFalse(report.exists())
                    self.assertEqual((worktree_bytes(repo), index.read_bytes(), bundle.read_bytes()), before)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn("--report", result.stderr)

    def test_report_rejects_missing_parent_of_tracked_path(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, _, head = make_canonical(root)
            (source / "bin/run.sh").unlink()
            (source / "bin").rmdir()
            before = worktree_bytes(source)
            result = export_snapshot(source, head, root / "out.sync", source / "bin")
            self.assertFalse((source / "bin").exists())
            self.assertEqual(worktree_bytes(source), before)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("--report", result.stderr)

    def test_report_not_created_for_normalized_output_collision(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, _, head = make_canonical(root)
            output, report = root / "existing.sync", root / "fresh.json"
            output.write_bytes(b"keep")
            result = export_snapshot(source, head, root / "absent/../existing.sync", report)
            self.assertFalse(report.exists())
            self.assertFalse((root / "absent").exists())
            self.assertEqual(output.read_bytes(), b"keep")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("--output", result.stderr)

    def test_reviewed_apply_distinguishes_target_with_trailing_space(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            _, target, reviewed = self.reviewed_plan(root)
            other = root / "target "
            if other.exists():
                self.skipTest("volume aliases paths with trailing spaces")
            clone_at(target, other, "HEAD")
            before = worktree_bytes(target), worktree_bytes(other)
            command = shlex.split(reviewed["usage"]["apply"])
            command[command.index("apply") + 2] = str(other)
            result = run(*command, check=False)
            self.assertEqual((worktree_bytes(target), worktree_bytes(other)), before)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(json.loads(result.stdout)["classification"], "STALE_PLAN")
            self.assertEqual(repo_sync.require_git_repo(other), other.resolve())

    def test_reviewed_apply_preserves_changes_hidden_from_status(self) -> None:
        for flag in ("--skip-worktree", "--assume-unchanged"):
            with self.subTest(flag=flag), tempfile.TemporaryDirectory() as temp:
                _, target, reviewed = self.reviewed_plan(Path(temp))
                run("git", "update-index", flag, "replace.txt", cwd=target)
                (target / "replace.txt").write_bytes(b"local edit\n")
                self.assertEqual(run("git", "--no-optional-locks", "status", "--porcelain", cwd=target).stdout, "")
                before = worktree_bytes(target)
                result = run(*shlex.split(reviewed["usage"]["apply"]), check=False)
                self.assertEqual(worktree_bytes(target), before)
                self.assertNotEqual(result.returncode, 0)
                receipt = json.loads(result.stdout)
                self.assertEqual(receipt["outcome"], "UNSAFE_STOP")
                self.assertIn("replace.txt", receipt["error"])
                self.assertIn(flag.removeprefix("--"), receipt["error"])

    def reviewed_plan(self, root: Path) -> tuple[Path, Path, dict]:
        source, base, head = make_canonical(root)
        target, bundle = root / "target", root / "package.sync"
        clone_at(source, target, base)
        self.assertEqual(export_snapshot(source, head, bundle, root / "export.json").returncode, 0)
        result = run(sys.executable, str(SNAPSHOT), "plan", str(bundle), str(target),
                     "--report", str(root / "plan.json"))
        reviewed = json.loads(result.stdout)
        self.assertIn("plan_sha256", reviewed)
        return bundle, target, reviewed

    def test_apply_requires_reviewed_digest_even_with_confirmation(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, base, head = make_canonical(root)
            target, bundle = root / "target", root / "package.sync"
            clone_at(source, target, base)
            self.assertEqual(export_snapshot(source, head, bundle, root / "export.json").returncode, 0)
            before = worktree_bytes(target)
            result = run(sys.executable, str(SNAPSHOT), "apply", str(bundle), str(target),
                         "--confirm-converge", "--report", str(root / "apply.json"), check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(json.loads(result.stdout)["classification"], "CONFIRMATION_REQUIRED")
            self.assertEqual(worktree_bytes(target), before)

    def test_reviewed_apply_rejects_report_conflict_before_staging(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            bundle, target, reviewed = self.reviewed_plan(root)
            before = worktree_bytes(target), bundle.read_bytes()
            for path in (target / "delete.txt", target / "add.txt", bundle):
                with self.subTest(path=path):
                    command = shlex.split(reviewed["usage"]["apply"])
                    command[command.index("--report") + 1] = str(path)
                    result = run(*command, check=False)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn("--report", result.stderr)
                    self.assertNotIn("READY", result.stdout)
                    self.assertEqual((worktree_bytes(target), bundle.read_bytes()), before)

    def test_reviewed_apply_stops_on_drift(self) -> None:
        for change in ("fresh.txt", "head", "package", "other-target", "same-path", "plan"):
            with self.subTest(change=change), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                bundle, target, reviewed = self.reviewed_plan(root)
                command = shlex.split(reviewed["usage"]["apply"])
                if change == "fresh.txt":
                    (target / change).write_bytes(b"keep")
                    run("git", "add", change, cwd=target)
                    run("git", "commit", "-qm", "fresh", cwd=target)
                elif change == "head":
                    run("git", "commit", "--allow-empty", "-qm", "same tree", cwd=target)
                elif change == "package":
                    bundle.write_bytes(bundle.read_bytes() + b"\n")
                elif change in ("other-target", "same-path"):
                    clone_at(target, root / "other", "HEAD")
                    if change == "same-path":
                        target.rename(root / "moved")
                        (root / "other").rename(target)
                    else:
                        target = root / "other"
                        command[command.index("apply") + 2] = str(target)
                else:
                    reviewed["plan"]["delete"].clear()
                    command[command.index("--plan-sha256") + 1] = snapshot_sync.plan_digest(
                        reviewed["bundle_sha256"], reviewed["target"], reviewed["plan"]
                    )
                before = worktree_bytes(target), bundle.read_bytes()
                result = run(*command, check=False)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(json.loads(result.stdout)["classification"], "STALE_PLAN")
                self.assertEqual((worktree_bytes(target), bundle.read_bytes()), before)
                if change == "fresh.txt":
                    fresh = run(sys.executable, str(SNAPSHOT), "plan", str(bundle), str(target),
                                "--report", str(root / "again.json"))
                    updated = json.loads(fresh.stdout)
                    self.assertIn("fresh.txt", updated["plan"]["delete"])
                    run(*shlex.split(updated["usage"]["apply"]))
                    self.assertEqual(run("git", "rev-parse", "HEAD", cwd=target).stdout.strip(),
                                     updated["target"]["head"])
                    staged = run("git", "diff", "--cached", "--no-renames", "--name-only", cwd=target)
                    self.assertEqual(sorted(staged.stdout.splitlines()), sorted(
                        path for kind in ("add", "replace", "delete") for path in updated["plan"][kind]
                    ))

    def test_reviewed_apply_rechecks_after_backup_before_real_write(self) -> None:
        for change in ("head", "package", "target"):
            with self.subTest(change=change), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                bundle, target, reviewed = self.reviewed_plan(root)
                command = shlex.split(reviewed["usage"]["apply"])
                original = snapshot_sync.worktree_backup
                before = []

                def after_backup(repo, paths):
                    backup = original(repo, paths)
                    if repo == target.resolve() and "replace.txt" in paths:
                        if change == "head":
                            run("git", "commit", "--allow-empty", "-qm", "late", cwd=target)
                        elif change == "package":
                            bundle.write_bytes(bundle.read_bytes() + b"\n")
                        else:
                            target.rename(root / "moved")
                            clone_at(root / "moved", target, "HEAD")
                        before.append((worktree_bytes(target), bundle.read_bytes()))
                    return backup

                with mock.patch.object(snapshot_sync, "worktree_backup", side_effect=after_backup), \
                        mock.patch.object(sys, "argv", command[1:]), mock.patch.object(sys, "stdout"):
                    self.assertEqual(snapshot_sync.main(), 1)
                self.assertEqual(before, [(worktree_bytes(target), bundle.read_bytes())])
                self.assertEqual(json.loads((root / "plan-apply.json").read_bytes())["classification"], "STALE_PLAN")

    def test_snapshot_report_never_recreates_a_missing_tracked_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, _, head = make_canonical(root)
            removed = source / "replace.txt"
            removed.unlink()
            before = worktree_bytes(source)
            result = export_snapshot(source, head, root / "out.sync", removed)
            self.assertEqual(worktree_bytes(source), before)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("--report", result.stderr)

    def test_late_report_collision_prevents_command(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, _, _ = make_canonical(root)
            report, output = root / "late.json", root / "out.sync"
            original = repo_sync.check_output_paths

            def occupy(args):
                original(args)
                report.write_bytes(b"other writer")

            argv = [str(SNAPSHOT), "export", str(source), "--direction", "internal-to-external",
                    "--output", str(output), "--report", str(report)]
            with mock.patch.object(sys, "argv", argv), mock.patch.object(sys, "stderr"), \
                    mock.patch.object(repo_sync, "check_output_paths", occupy), \
                    mock.patch.object(snapshot_sync, "export_command") as export:
                self.assertEqual(snapshot_sync.main(), 1)
            export.assert_not_called()
            self.assertEqual(report.read_bytes(), b"other writer")

    def test_snapshot_report_collision_preserves_bundle_worktree_and_index(self) -> None:
        for invalid in (False, True):
            for name in ("package.sync", "target/replace.txt", "target/.env", "target/add.txt"):
                with self.subTest(invalid=invalid, name=name), tempfile.TemporaryDirectory() as temp:
                    root = Path(temp)
                    source, base, head = make_canonical(root)
                    target, bundle = root / "target", root / "package.sync"
                    clone_at(source, target, base)
                    (target / ".env").write_bytes(b"private")
                    if invalid:
                        bundle.write_bytes(b"broken")
                    else:
                        self.assertEqual(export_snapshot(source, head, bundle, root / "export.json").returncode, 0)
                    before = bundle.read_bytes(), worktree_bytes(target)
                    result = run(sys.executable, str(SNAPSHOT), "plan", str(bundle), str(target),
                                 "--report", str(root / name), check=False)
                    self.assertEqual((bundle.read_bytes(), worktree_bytes(target)), before)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn("--report", result.stderr)
                    self.assertNotIn("READY", result.stdout)

    def test_snapshot_export_report_collision_stops_before_output(self) -> None:
        for head in ("HEAD", "missing"):
            for name in ("out.sync", "occupied", "link"):
                with self.subTest(head=head, name=name), tempfile.TemporaryDirectory() as temp:
                    root = Path(temp)
                    source, _, _ = make_canonical(root)
                    output = root / "out.sync"
                    (root / "occupied").write_bytes(b"keep")
                    (root / "link").symlink_to(output)
                    before = worktree_bytes(source)
                    result = export_snapshot(source, head, output, root / name)
                    self.assertFalse(output.exists())
                    self.assertEqual((root / "occupied").read_bytes(), b"keep")
                    self.assertEqual(worktree_bytes(source), before)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn("--report", result.stderr)
                    self.assertNotIn("READY", result.stdout)

    def test_stage_index_preserves_canonical_bytes_modes_and_symlink_blob(self) -> None:
        cases = (
            ("add-lf", b"", b"new\n", "100644", {"core.autocrlf": "false"}),
            ("replace-lf", b"old\n", b"new\n", "100644", {"core.autocrlf": "false"}),
            ("safecrlf", b"", b"new\n", "100644", {"core.autocrlf": "true", "core.safecrlf": "true"}),
            ("executable", b"", b"#!/bin/sh\n", "100755", {"core.filemode": "false"}),
        )
        for name, old, new, mode, config in cases:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as temp:
                repo = Path(temp) / "target"
                repo.mkdir()
                run("git", "init", "-q", str(repo))
                run("git", "config", "user.email", "test@example.invalid", cwd=repo)
                run("git", "config", "user.name", "Snapshot Test", cwd=repo)
                for key, value in config.items():
                    run("git", "config", key, value, cwd=repo)
                if old:
                    (repo / "file.txt").write_bytes(old)
                    run("git", "-c", "core.autocrlf=false", "add", "file.txt", cwd=repo)
                run("git", "commit", "-qm", "base", "--allow-empty", cwd=repo)
                item = snapshot_sync.descriptor("file.txt", mode, "unused", new)
                plan = snapshot_sync.make_plan([item], snapshot_sync.index_files(repo))

                snapshot_sync.stage_index(repo, [item], {item["sha256"]: new}, plan)

                indexed = snapshot_sync.index_files(repo)["file.txt"]
                self.assertEqual(indexed["sha256"], item["sha256"])
                self.assertEqual(indexed["mode"], mode)

        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp) / "target"
            repo.mkdir()
            run("git", "init", "-q", str(repo))
            run("git", "config", "user.email", "test@example.invalid", cwd=repo)
            run("git", "config", "user.name", "Snapshot Test", cwd=repo)
            run("git", "commit", "-qm", "base", "--allow-empty", cwd=repo)
            (repo / "destination.txt").write_bytes(b"destination bytes\n")
            (repo / "link").symlink_to("destination.txt")
            content = b"canonical-target.txt"
            item = snapshot_sync.descriptor("link", "120000", "unused", content)

            snapshot_sync.stage_index(
                repo,
                [item],
                {item["sha256"]: content},
                {"add": ["link"], "replace": [], "delete": [], "unchanged": []},
            )

            self.assertEqual(run("git", "show", ":link", cwd=repo).stdout.encode(), content)

    def test_snapshot_rejects_text_crlf_but_accepts_explicit_binary(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "canonical"
            source.mkdir()
            run("git", "init", "-q", str(source))
            run("git", "config", "user.email", "test@example.invalid", cwd=source)
            run("git", "config", "user.name", "Snapshot Test", cwd=source)
            (source / ".gitattributes").write_text("*.txt text\n*.bin -text\n", encoding="utf-8")
            (source / "bad.txt").write_bytes(b"bad\r\n")
            (source / "opaque.bin").write_bytes(b"opaque\r\nbytes")
            run("git", "add", ".gitattributes", cwd=source)
            for path in ("bad.txt", "opaque.bin"):
                oid = run("git", "hash-object", "-w", "--no-filters", path, cwd=source).stdout.strip()
                run("git", "update-index", "--add", "--cacheinfo", f"100644,{oid},{path}", cwd=source)
            run("git", "commit", "-qm", "raw canonical blobs", cwd=source)
            head = run("git", "rev-parse", "HEAD", cwd=source).stdout.strip()
            (source / ".gitattributes").write_text("bad.txt -text\n*.bin -text\n", encoding="utf-8")
            run("git", "add", ".gitattributes", cwd=source)
            run("git", "commit", "-qm", "make current checkout representable", cwd=source)
            run("git", "reset", "--hard", "-q", "HEAD", cwd=source)
            refused = root / "refused.sync"
            refused_report = root / "refused.json"

            result = export_snapshot(source, head, refused, refused_report)

            self.assertNotEqual(result.returncode, 0)
            data = json.loads(refused_report.read_text(encoding="utf-8"))
            self.assertEqual(data["classification"], "TEXT_EOL_NOT_LF")
            self.assertEqual(data["paths"], ["bad.txt"])
            self.assertFalse(refused.exists())

            (source / ".gitattributes").write_text("*.txt text\n*.bin -text\n", encoding="utf-8")
            (source / "bad.txt").write_bytes(b"good\n")
            run("git", "add", ".gitattributes", "bad.txt", cwd=source)
            run("git", "commit", "-qm", "use LF", cwd=source)
            head = run("git", "rev-parse", "HEAD", cwd=source).stdout.strip()
            bundle = root / "accepted.sync"
            self.assertEqual(export_snapshot(source, head, bundle, root / "accepted.json").returncode, 0)
            manifest, blobs = snapshot_sync.read_snapshot(bundle)
            by_path = {item["path"]: item for item in manifest["files"]}
            self.assertTrue(by_path["bad.txt"]["text"])
            self.assertFalse(by_path["opaque.bin"]["text"])
            self.assertEqual(blobs[by_path["opaque.bin"]["sha256"]], b"opaque\r\nbytes")

            text_item = by_path["bad.txt"]
            old_digest = text_item["sha256"]
            tampered = b"bad again\r\n"
            new_digest = hashlib.sha256(tampered).hexdigest()
            text_item.update({"bytes": len(tampered), "sha256": new_digest})
            manifest["tree_sha256"] = snapshot_sync.tree_hash(manifest["files"])
            blobs.pop(old_digest)
            blobs[new_digest] = tampered
            bundle.write_bytes(snapshot_sync.encode_snapshot(manifest, blobs))
            inspected = run(sys.executable, str(SNAPSHOT), "inspect", str(bundle), check=False)
            self.assertNotEqual(inspected.returncode, 0)
            self.assertEqual(json.loads(inspected.stdout)["classification"], "TEXT_EOL_NOT_LF")

    def test_snapshot_rejects_forged_binary_classification_for_crlf_text(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "canonical"
            source.mkdir()
            run("git", "init", "-q", str(source))
            run("git", "config", "user.email", "test@example.invalid", cwd=source)
            run("git", "config", "user.name", "Snapshot Test", cwd=source)
            (source / "data.csv").write_bytes(b"a,b\n")
            run("git", "add", "data.csv", cwd=source)
            run("git", "commit", "-qm", "canonical", cwd=source)
            head = run("git", "rev-parse", "HEAD", cwd=source).stdout.strip()
            bundle = root / "forged.sync"
            self.assertEqual(export_snapshot(source, head, bundle, root / "export.json").returncode, 0)
            manifest, blobs = snapshot_sync.read_snapshot(bundle)
            item = next(value for value in manifest["files"] if value["path"] == "data.csv")
            old_digest = item["sha256"]
            forged = b"a,b\r\n"
            digest = hashlib.sha256(forged).hexdigest()
            item.update({"bytes": len(forged), "sha256": digest, "text": False})
            blobs.pop(old_digest)
            blobs[digest] = forged
            manifest["tree_sha256"] = snapshot_sync.tree_hash(manifest["files"])
            bundle.write_bytes(snapshot_sync.encode_snapshot(manifest, blobs))

            inspected = run(sys.executable, str(SNAPSHOT), "inspect", str(bundle), check=False)

            self.assertNotEqual(inspected.returncode, 0)
            data = json.loads(inspected.stdout)
            self.assertEqual(data["classification"], "TEXT_EOL_NOT_LF")
            self.assertEqual(data["paths"], ["data.csv"])

    def test_export_batch_reads_unique_blob_oids_with_one_process(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp) / "canonical"
            repo.mkdir()
            run("git", "init", "-q", str(repo))
            run("git", "config", "user.email", "test@example.invalid", cwd=repo)
            run("git", "config", "user.name", "Snapshot Test", cwd=repo)
            for index in range(75):
                (repo / f"file-{index:03}.txt").write_bytes(b"shared blob bytes\n")
            run("git", "add", ".", cwd=repo)
            run("git", "commit", "-qm", "many files", cwd=repo)

            real_popen = subprocess.Popen
            commands: list[list[str]] = []
            batch_inputs: list[bytes] = []

            class RecordingProcess:
                def __init__(self, *args, **kwargs):
                    self.command = args[0]
                    commands.append(self.command)
                    self.process = real_popen(*args, **kwargs)

                def __enter__(self):
                    return self

                def __exit__(self, *args):
                    return self.process.__exit__(*args)

                def __getattr__(self, name):
                    return getattr(self.process, name)

                def communicate(self, input=None, timeout=None):
                    if "--batch" in self.command:
                        batch_inputs.append(input)
                    return self.process.communicate(input=input, timeout=timeout)

            with mock.patch.object(snapshot_sync.subprocess, "Popen", RecordingProcess):
                files, blobs, excluded = snapshot_sync.canonical_files(repo, "HEAD", [], [])

            cat_file_commands = [command for command in commands if "cat-file" in command]
            self.assertEqual(len(files), 75)
            self.assertEqual(len(blobs), 1)
            self.assertEqual(excluded, [])
            self.assertEqual(len(cat_file_commands), 1)
            self.assertIn("--batch", cat_file_commands[0])
            self.assertNotIn("blob", cat_file_commands[0])
            self.assertEqual(batch_inputs[0].count(b"\n"), 1)

    def test_index_inventory_batch_reads_unique_blob_oids(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp) / "target"
            repo.mkdir()
            run("git", "init", "-q", str(repo))
            for index in range(75):
                (repo / f"file-{index:03}.txt").write_bytes(b"shared blob bytes\n")
            run("git", "add", ".", cwd=repo)
            real_popen = subprocess.Popen
            commands: list[list[str]] = []
            batch_inputs: list[bytes] = []

            class RecordingProcess:
                def __init__(self, *args, **kwargs):
                    self.command = args[0]
                    commands.append(self.command)
                    self.process = real_popen(*args, **kwargs)

                def __getattr__(self, name):
                    return getattr(self.process, name)

                def communicate(self, input=None, timeout=None):
                    if "--batch" in self.command:
                        batch_inputs.append(input)
                    return self.process.communicate(input=input, timeout=timeout)

                def __enter__(self):
                    return self

                def __exit__(self, *args):
                    return self.process.__exit__(*args)

            with mock.patch.object(snapshot_sync.subprocess, "Popen", RecordingProcess):
                files = snapshot_sync.index_files(repo)

            cat_commands = [command for command in commands if "cat-file" in command]
            self.assertEqual(len(files), 75)
            self.assertEqual(len(cat_commands), 1)
            self.assertIn("--batch", cat_commands[0])
            self.assertEqual(batch_inputs[0].count(b"\n"), 1)

    def test_export_is_self_contained_and_contains_exact_tracked_scope(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, _, head = make_canonical(root)
            bundle = root / "canonical.sync"
            report = root / "export.json"
            result = export_snapshot(source, head, bundle, report)
            self.assertEqual(result.returncode, 0, result.stderr)
            exported = json.loads(report.read_text(encoding="utf-8"))
            self.assertEqual((exported["outcome"], exported["classification"]), ("READY", "SNAPSHOT_EXPORTED"))
            self.assertEqual(exported["bundle_sha256"], hashlib.sha256(bundle.read_bytes()).hexdigest())

            inspected = run(sys.executable, str(SNAPSHOT), "inspect", str(bundle))
            manifest = json.loads(inspected.stdout)
            self.assertEqual(manifest["format"], "repo-sync-snapshot-v1")
            self.assertEqual(manifest["kind"], "git-tracked-snapshot")
            self.assertEqual(manifest["direction"], "internal-to-external")
            self.assertEqual(manifest["canonical"]["commit"], head)
            self.assertEqual(
                manifest["canonical"]["tree"],
                run("git", "rev-parse", f"{head}^{{tree}}", cwd=source).stdout.strip(),
            )
            paths = [entry["path"] for entry in manifest["files"]]
            self.assertEqual(paths, sorted(tracked(source)))
            self.assertIn(".gitignore", paths)
            self.assertNotIn(".env", paths)
            self.assertFalse(any(path == ".git" or path.startswith(".git/") for path in paths))
            self.assertFalse(any("content_b85" in entry for entry in manifest["files"]))
            self.assertEqual(manifest["scope"]["untracked_included"], False)
            self.assertEqual(manifest["authorization"]["apply_flag"], "--confirm-converge")
            self.assertIn("security_warning", manifest["handoff"])
            self.assertIn("receipt_template", manifest["handoff"])
            self.assertFalse(exported["transport_security"]["encrypted"])
            self.assertIn("not encryption", exported["transport_security"]["warning"].lower())
            self.assertEqual(exported["transport_security"]["encoding"], "base85+gzip+tar")
            self.assertIn("repo_snapshot_sync.py", exported["usage"]["inspect"])
            self.assertIn(" plan ", exported["usage"]["plan"])
            self.assertIn("--confirm-converge", manifest["handoff"]["command_templates"]["apply"])
            self.assertIn("--plan-sha256 PLAN_SHA256", manifest["handoff"]["command_templates"]["apply"])

    def test_plan_is_deterministic_and_classifies_add_replace_delete_unchanged(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, base, head = make_canonical(root)
            target = root / "mirror"
            clone_at(source, target, base)
            target_head = run("git", "rev-parse", "HEAD", cwd=target).stdout.strip()
            bundle = root / "canonical.sync"
            self.assertEqual(export_snapshot(source, head, bundle, root / "export.json").returncode, 0)

            reports: list[dict[str, object]] = []
            for name in ("first", "second"):
                report = root / f"plan-{name}.json"
                result = run(
                    sys.executable,
                    str(SNAPSHOT),
                    "plan",
                    str(bundle),
                    str(target),
                    "--report",
                    str(report),
                    check=False,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                reports.append(json.loads(report.read_text(encoding="utf-8")))
            first, second = reports
            self.assertEqual(first["plan"], second["plan"])
            self.assertEqual(first["plan_sha256"], second["plan_sha256"])
            self.assertRegex(first["plan_sha256"], "^[a-f0-9]{64}$")
            self.assertIn("--plan-sha256 " + first["plan_sha256"], first["usage"]["apply"])
            self.assertEqual((first["outcome"], first["classification"]), ("READY", "CANONICAL_CHANGES_REQUIRED"))
            self.assertEqual(first["target"]["head"], target_head)
            self.assertEqual(first["plan"]["add"], ["add.txt", "new-name.txt"])
            self.assertEqual(first["plan"]["replace"], ["bin/run.sh", "replace.txt"])
            self.assertEqual(first["plan"]["delete"], ["delete.txt", "old-name.txt"])
            self.assertEqual(first["plan"]["unchanged"], [".gitignore", "unchanged.txt"])
            self.assertEqual(first["disposable_validation"]["tracked_tree_match"], True)
            self.assertIn("--confirm-converge", first["usage"]["apply"])
            self.assertEqual(run("git", "rev-parse", "HEAD", cwd=target).stdout.strip(), target_head)
            self.assertEqual(run("git", "status", "--porcelain", cwd=target).stdout, "")

    def test_plan_stops_before_target_mutation_for_info_attributes_conflict(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "canonical"
            source.mkdir()
            run("git", "init", "-q", str(source))
            run("git", "config", "user.email", "test@example.invalid", cwd=source)
            run("git", "config", "user.name", "Snapshot Test", cwd=source)
            (source / "f.txt").write_bytes(b"canonical\n")
            run("git", "add", "f.txt", cwd=source)
            run("git", "commit", "-qm", "canonical", cwd=source)
            head = run("git", "rev-parse", "HEAD", cwd=source).stdout.strip()
            target = root / "target"
            target.mkdir()
            run("git", "init", "-q", str(target))
            run("git", "config", "user.email", "test@example.invalid", cwd=target)
            run("git", "config", "user.name", "Snapshot Test", cwd=target)
            run("git", "commit", "-qm", "empty target", "--allow-empty", cwd=target)
            info_attributes = Path(run("git", "rev-parse", "--git-path", "info/attributes", cwd=target).stdout.strip())
            if not info_attributes.is_absolute():
                info_attributes = target / info_attributes
            info_attributes.parent.mkdir(parents=True, exist_ok=True)
            info_attributes.write_text("f.txt text eol=crlf\n", encoding="utf-8")
            bundle = root / "canonical.sync"
            self.assertEqual(export_snapshot(source, head, bundle, root / "export.json").returncode, 0)
            report = root / "plan.json"

            result = run(
                sys.executable,
                str(SNAPSHOT),
                "plan",
                str(bundle),
                str(target),
                "--report",
                str(report),
                check=False,
            )

            self.assertNotEqual(result.returncode, 0)
            data = json.loads(report.read_text(encoding="utf-8"))
            self.assertEqual((data["outcome"], data["classification"]), ("UNSAFE_STOP", "LF_WORKTREE_UNSUPPORTED"))
            self.assertIn("f.txt", data["worktree_mismatches"])
            self.assertFalse((target / "f.txt").exists())
            self.assertEqual(run("git", "status", "--porcelain", cwd=target).stdout, "")

    def test_plan_checks_unchanged_worktree_bytes_after_attributes_change(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "canonical"
            source.mkdir()
            run("git", "init", "-q", str(source))
            run("git", "config", "user.email", "test@example.invalid", cwd=source)
            run("git", "config", "user.name", "Snapshot Test", cwd=source)
            (source / ".gitattributes").write_text("* -text\n", encoding="utf-8")
            (source / "f.txt").write_bytes(b"same\n")
            run("git", "add", ".gitattributes", "f.txt", cwd=source)
            run("git", "commit", "-qm", "base", cwd=source)
            base = run("git", "rev-parse", "HEAD", cwd=source).stdout.strip()
            (source / ".gitattributes").write_text("*.txt text eol=crlf\n", encoding="utf-8")
            run("git", "add", ".gitattributes", cwd=source)
            run("git", "commit", "-qm", "change attributes", cwd=source)
            head = run("git", "rev-parse", "HEAD", cwd=source).stdout.strip()
            target = root / "target"
            run("git", "clone", "--quiet", "--no-checkout", str(source), str(target))
            run("git", "checkout", "--quiet", "--detach", base, cwd=target)
            self.assertEqual((target / "f.txt").read_bytes(), b"same\n")
            self.assertEqual(run("git", "status", "--porcelain", cwd=target).stdout, "")
            bundle = root / "canonical.sync"
            self.assertEqual(export_snapshot(source, head, bundle, root / "export.json").returncode, 0)
            report = root / "plan.json"

            result = run(
                sys.executable,
                str(SNAPSHOT),
                "plan",
                str(bundle),
                str(target),
                "--report",
                str(report),
                check=False,
            )

            self.assertNotEqual(result.returncode, 0)
            data = json.loads(report.read_text(encoding="utf-8"))
            self.assertEqual(data["classification"], "LF_WORKTREE_UNSUPPORTED")
            self.assertNotIn("usage", data)
            self.assertNotIn("plan_sha256", data)
            self.assertIn("f.txt", data["worktree_mismatches"])
            self.assertEqual((target / ".gitattributes").read_text(), "* -text\n")
            self.assertEqual((target / "f.txt").read_bytes(), b"same\n")

    def test_non_eol_worktree_failure_is_not_labelled_an_lf_problem(self) -> None:
        """A path the filesystem cannot materialize is WORKTREE_INCOMPATIBLE, not an EOL fault."""
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            target = root / "mirror"
            target.mkdir()
            run("git", "init", "-q", str(target))
            run("git", "config", "user.email", "test@example.invalid", cwd=target)
            run("git", "config", "user.name", "Snapshot Test", cwd=target)
            (target / "x.txt").write_text("seed\n", encoding="utf-8")
            run("git", "add", ".", cwd=target)
            run("git", "commit", "-qm", "seed", cwd=target)
            if run("git", "config", "--bool", "core.ignorecase", cwd=target, check=False).stdout.strip() != "true":
                self.skipTest("case-insensitive filesystem required")

            upper, lower, seed = b"AAA\n", b"bbb\n", b"seed\n"
            files = sorted(
                (
                    {"path": name, "mode": "100644", "oid": "0" * 40, "bytes": len(content),
                     "sha256": hashlib.sha256(content).hexdigest(), "text": True}
                    for name, content in (("Foo.txt", upper), ("foo.txt", lower), ("x.txt", seed))
                ),
                key=lambda item: item["path"],
            )
            manifest = {
                "format": "repo-sync-snapshot-v1", "version": 1, "kind": "git-tracked-snapshot",
                "direction": "internal-to-external",
                "canonical": {"source_repo": "/canonical", "commit": "a" * 40, "tree": "b" * 40},
                "generated_at": "2025-01-01T00:00:00+00:00", "files": files,
                "tree_sha256": snapshot_sync.tree_hash(files),
                "scope": {}, "authorization": {}, "handoff": {},
            }
            bundle = root / "case.sync"
            bundle.write_bytes(
                snapshot_sync.encode_snapshot(
                    manifest,
                    {hashlib.sha256(c).hexdigest(): c for c in (upper, lower, seed)},
                )
            )

            report = root / "apply.json"
            result = run(
                sys.executable, str(SNAPSHOT), "apply", str(bundle), str(target),
                "--confirm-converge", "--report", str(report), check=False,
            )
            self.assertNotEqual(result.returncode, 0)
            data = json.loads(report.read_text(encoding="utf-8"))
            self.assertEqual(data["outcome"], "UNSAFE_STOP")
            self.assertEqual(data["classification"], "WORKTREE_INCOMPATIBLE")
            self.assertNotIn("LF", data["error"])
            self.assertFalse(data["real_target_modified"])
            self.assertEqual(tracked(target), ["x.txt"])
            self.assertEqual(run("git", "status", "--porcelain", cwd=target).stdout, "")

    def test_plan_rejects_autocrlf_true_even_when_index_is_in_sync(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "canonical"
            source.mkdir()
            run("git", "init", "-q", str(source))
            run("git", "config", "user.email", "test@example.invalid", cwd=source)
            run("git", "config", "user.name", "Snapshot Test", cwd=source)
            (source / "f.txt").write_bytes(b"canonical\n")
            run("git", "add", "f.txt", cwd=source)
            run("git", "commit", "-qm", "canonical LF", cwd=source)
            head = run("git", "rev-parse", "HEAD", cwd=source).stdout.strip()
            target = root / "target"
            run("git", "clone", "--quiet", "-c", "core.autocrlf=true", str(source), str(target))
            self.assertEqual((target / "f.txt").read_bytes(), b"canonical\r\n")
            bundle = root / "canonical.sync"
            self.assertEqual(export_snapshot(source, head, bundle, root / "export.json").returncode, 0)
            report = root / "plan.json"

            result = run(
                sys.executable,
                str(SNAPSHOT),
                "plan",
                str(bundle),
                str(target),
                "--report",
                str(report),
                check=False,
            )

            self.assertNotEqual(result.returncode, 0)
            data = json.loads(report.read_text(encoding="utf-8"))
            self.assertEqual(data["classification"], "LF_WORKTREE_UNSUPPORTED")
            self.assertIn("f.txt", data["worktree_mismatches"])
            self.assertEqual(run("git", "status", "--porcelain", cwd=target).stdout, "")

            info_attributes = Path(run("git", "rev-parse", "--git-path", "info/attributes", cwd=target).stdout.strip())
            if not info_attributes.is_absolute():
                info_attributes = target / info_attributes
            info_attributes.parent.mkdir(parents=True, exist_ok=True)
            info_attributes.write_text("f.txt -text\n", encoding="utf-8")
            (target / "f.txt").unlink()
            run("git", "reset", "--hard", "-q", "HEAD", cwd=target)
            self.assertEqual((target / "f.txt").read_bytes(), b"canonical\n")
            self.assertEqual(run("git", "status", "--porcelain", cwd=target).stdout, "")
            allowed_report = root / "allowed.json"
            allowed = run(
                sys.executable,
                str(SNAPSHOT),
                "plan",
                str(bundle),
                str(target),
                "--report",
                str(allowed_report),
                check=False,
            )
            self.assertEqual(allowed.returncode, 0, allowed.stdout)
            self.assertEqual(json.loads(allowed_report.read_text())["classification"], "IN_SYNC")

    def test_apply_requires_confirmation_and_preserves_untracked_local_state(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, base, head = make_canonical(root)
            target = root / "mirror"
            clone_at(source, target, base)
            target_head = run("git", "rev-parse", "HEAD", cwd=target).stdout.strip()
            (target / ".env").write_text("TARGET_SECRET=preserve\n", encoding="utf-8")
            (target / ".usw").mkdir()
            (target / ".usw" / "HANDOFF.md").write_text("target local state\n", encoding="utf-8")
            (target / "cache").mkdir()
            (target / "cache" / "run.log").write_text("target cache\n", encoding="utf-8")
            bundle = root / "canonical.sync"
            self.assertEqual(export_snapshot(source, head, bundle, root / "export.json").returncode, 0)

            denied_report = root / "denied.json"
            denied = run(
                sys.executable,
                str(SNAPSHOT),
                "apply",
                str(bundle),
                str(target),
                "--report",
                str(denied_report),
                check=False,
            )
            self.assertNotEqual(denied.returncode, 0)
            self.assertEqual(json.loads(denied_report.read_text())["classification"], "CONFIRMATION_REQUIRED")
            self.assertEqual((target / "replace.txt").read_text(), "old\n")

            receipt = root / "apply.json"
            planned = run(sys.executable, str(SNAPSHOT), "plan", str(bundle), str(target),
                          "--report", str(root / "review.json"))
            applied = run(
                sys.executable,
                str(SNAPSHOT),
                "apply",
                str(bundle),
                str(target),
                "--confirm-converge",
                "--plan-sha256",
                json.loads(planned.stdout)["plan_sha256"],
                "--report",
                str(receipt),
                check=False,
            )
            self.assertEqual(applied.returncode, 0, applied.stderr)
            data = json.loads(receipt.read_text(encoding="utf-8"))
            self.assertEqual((data["outcome"], data["classification"]), ("READY", "CONVERGED_STAGED"))
            self.assertEqual(data["verification"]["tracked_tree_match"], True)
            self.assertTrue(data["transaction"]["rollback_available"])
            self.assertIn("git restore", data["transaction"]["rollback_command"])
            self.assertIn(target_head, data["transaction"]["rollback_command"])
            self.assertNotIn("--source=HEAD", data["transaction"]["rollback_command"])
            self.assertEqual(run("git", "rev-parse", "HEAD", cwd=target).stdout.strip(), target_head)
            self.assertEqual(tracked(target), sorted(tracked(source)))
            self.assertEqual((target / "replace.txt").read_text(), "canonical replacement\n")
            self.assertFalse((target / "old-name.txt").exists())
            self.assertEqual((target / "new-name.txt").read_text(), "renamed bytes\n")
            self.assertEqual((target / ".env").read_text(), "TARGET_SECRET=preserve\n")
            self.assertEqual((target / ".usw" / "HANDOFF.md").read_text(), "target local state\n")
            self.assertEqual((target / "cache" / "run.log").read_text(), "target cache\n")
            self.assertFalse(data["commit_performed"])
            self.assertFalse(data["push_performed"])

    def test_apply_stops_on_dirty_tracked_file_and_untracked_or_ignored_collision(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, base, head = make_canonical(root)
            bundle = root / "canonical.sync"
            self.assertEqual(export_snapshot(source, head, bundle, root / "export.json").returncode, 0)

            dirty = root / "dirty"
            clone_at(source, dirty, base)
            (dirty / "replace.txt").write_text("local dirty edit\n", encoding="utf-8")
            dirty_report = root / "dirty.json"
            dirty_result = run(
                sys.executable,
                str(SNAPSHOT),
                "plan",
                str(bundle),
                str(dirty),
                "--report",
                str(dirty_report),
                check=False,
            )
            self.assertNotEqual(dirty_result.returncode, 0)
            self.assertEqual(json.loads(dirty_report.read_text())["classification"], "TARGET_TRACKED_DIRTY")

            collision = root / "collision"
            clone_at(source, collision, base)
            (collision / "add.txt").write_text("user local file\n", encoding="utf-8")
            collision_report = root / "collision.json"
            collision_result = run(
                sys.executable,
                str(SNAPSHOT),
                "apply",
                str(bundle),
                str(collision),
                "--confirm-converge",
                "--report",
                str(collision_report),
                check=False,
            )
            self.assertNotEqual(collision_result.returncode, 0)
            collision_data = json.loads(collision_report.read_text())
            self.assertEqual(collision_data["classification"], "UNTRACKED_PATH_COLLISION")
            self.assertEqual((collision / "add.txt").read_text(), "user local file\n")

    def test_allow_and_deny_paths_are_explicit_manifest_deviations(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, _, head = make_canonical(root)
            bundle = root / "scoped.sync"
            result = export_snapshot(
                source,
                head,
                bundle,
                root / "scoped.json",
                "--allow-path",
                "bin",
                "--allow-path",
                ".gitignore",
                "--deny-path",
                ".gitignore",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            inspected = run(sys.executable, str(SNAPSHOT), "inspect", str(bundle))
            manifest = json.loads(inspected.stdout)
            self.assertEqual([entry["path"] for entry in manifest["files"]], ["bin/run.sh"])
            self.assertEqual(manifest["scope"]["allow_paths"], [".gitignore", "bin"])
            self.assertEqual(manifest["scope"]["deny_paths"], [".gitignore"])
            self.assertEqual(manifest["scope"]["default_inclusion"], "all tracked files at canonical head")

    def test_cli_has_only_plain_transport_export_inspect_plan_apply(self) -> None:
        result = run(sys.executable, str(SNAPSHOT), "--help")
        for command in ("export", "inspect", "plan", "apply"):
            self.assertIn(command, result.stdout)
        self.assertNotIn("--encrypt", result.stdout)
        self.assertNotIn("decrypt", result.stdout)

    def test_export_requires_explicit_immutable_direction(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, _, head = make_canonical(root)
            output = root / "missing-direction.sync"
            result = run(
                sys.executable,
                str(SNAPSHOT),
                "export",
                str(source),
                "--head",
                head,
                "--output",
                str(output),
                "--report",
                str(root / "missing-direction.json"),
                "--acknowledge-full-snapshot",
                check=False,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("--direction", result.stderr)
            self.assertFalse(output.exists())

            bundle = root / "canonical.sync"
            self.assertEqual(export_snapshot(source, head, bundle, root / "export.json").returncode, 0)
            manifest, blobs = snapshot_sync.read_snapshot(bundle)
            manifest["direction"] = "external-to-internal"
            bundle.write_text(
                repo_sync.encode_payload(snapshot_sync.build_payload(manifest, blobs)),
                encoding="ascii",
            )
            inspected = run(sys.executable, str(SNAPSHOT), "inspect", str(bundle), check=False)
            self.assertNotEqual(inspected.returncode, 0)
            self.assertIn("direction", json.loads(inspected.stdout)["error"].lower())

    def test_docs_forbid_dlp_evasion_and_plaintext_encoding_claims(self) -> None:
        text = (SKILL.read_text(encoding="utf-8") + SNAPSHOT_GUIDE.read_text(encoding="utf-8")).lower()
        for phrase in (
            "not encryption",
            "no stealth",
            "dlp",
            "does not mean approval",
            "corporate-approved channel",
            "no automatic network",
            "--confirm-converge",
            "--direction internal-to-external",
            "canonical commit",
            "canonical tree",
            "tracked .gitignore",
        ):
            self.assertIn(phrase, text)

    def test_snapshot_apply_examples_require_plan_digest(self) -> None:
        for guide in (SKILL, SNAPSHOT_GUIDE):
            with self.subTest(guide=guide):
                text = guide.read_text(encoding="utf-8").replace("\\\n", " ")
                examples = [shlex.split(line)[2:] for line in text.splitlines()
                            if line.startswith("python scripts/repo_snapshot_sync.py apply ")]
                self.assertTrue(examples)
                self.assertIn("`plan_sha256`", text)
                for example in examples:
                    args = snapshot_sync.build_parser().parse_args(example)
                    self.assertTrue(args.confirm_converge)
                    self.assertEqual(args.plan_sha256, "PLAN_SHA256")

    def test_snapshot_tracked_env_is_included_even_if_ignored(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, _, _ = make_canonical(root)
            (source / ".env").write_bytes(b"FIXTURE=tracked\n")
            run("git", "add", "-f", ".env", cwd=source)
            run("git", "commit", "-qm", "track fixture", cwd=source)
            bundle = root / "snapshot.sync"
            self.assertEqual(export_snapshot(source, "HEAD", bundle, root / "report.json").returncode, 0)
            manifest, blobs = snapshot_sync.read_snapshot(bundle)
            env = next(item for item in manifest["files"] if item["path"] == ".env")
            self.assertEqual(blobs[env["sha256"]], b"FIXTURE=tracked\n")

    def test_inspect_rejects_tampered_snapshot_blob(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, _, head = make_canonical(root)
            bundle = root / "canonical.sync"
            self.assertEqual(export_snapshot(source, head, bundle, root / "export.json").returncode, 0)
            manifest, blobs = snapshot_sync.read_snapshot(bundle)
            digest = manifest["files"][0]["sha256"]
            tampered = dict(blobs)
            tampered[digest] = b"tampered bytes\n"
            bundle.write_text(
                repo_sync.encode_payload(snapshot_sync.build_payload(manifest, tampered)),
                encoding="ascii",
            )
            inspected = run(sys.executable, str(SNAPSHOT), "inspect", str(bundle), check=False)
            self.assertNotEqual(inspected.returncode, 0)
            data = json.loads(inspected.stdout)
            self.assertEqual((data["outcome"], data["classification"]), ("UNSAFE_STOP", "UNSAFE_ERROR"))
            self.assertIn("checksum mismatch", data["error"].lower())

    def test_snapshot_transport_accepts_utf8_bom_and_explains_utf16(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, base, head = make_canonical(root)
            bundle = root / "canonical.sync"
            self.assertEqual(export_snapshot(source, head, bundle, root / "export.json").returncode, 0)
            original = bundle.read_bytes()
            bundle.write_bytes(b"\xef\xbb\xbf" + original)

            inspected = run(sys.executable, str(SNAPSHOT), "inspect", str(bundle), check=False)

            self.assertEqual(inspected.returncode, 0, inspected.stdout)
            target = root / "target"
            clone_at(source, target, base)
            plan_report = root / "plan.json"
            planned = run(
                sys.executable,
                str(SNAPSHOT),
                "plan",
                str(bundle),
                str(target),
                "--report",
                str(plan_report),
                check=False,
            )
            self.assertEqual(planned.returncode, 0, planned.stdout)
            self.assertEqual(
                json.loads(plan_report.read_text(encoding="utf-8"))["bundle_sha256"],
                hashlib.sha256(bundle.read_bytes()).hexdigest(),
            )

            bundle.write_bytes(original.decode("ascii").encode("utf-16"))
            refused = run(sys.executable, str(SNAPSHOT), "inspect", str(bundle), check=False)
            self.assertNotEqual(refused.returncode, 0)
            error = json.loads(refused.stdout)["error"]
            self.assertIn("UTF-16", error)
            self.assertIn("UTF-8/ASCII", error)

    def test_legacy_snapshot_infers_text_for_lf_preflight(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, _, head = make_canonical(root)
            bundle = root / "legacy.sync"
            self.assertEqual(export_snapshot(source, head, bundle, root / "export.json").returncode, 0)
            manifest, blobs = snapshot_sync.read_snapshot(bundle)
            for item in manifest["files"]:
                item.pop("text")
            manifest["tree_sha256"] = snapshot_sync.tree_hash(manifest["files"])
            bundle.write_text(
                repo_sync.encode_payload(snapshot_sync.build_payload(manifest, blobs)),
                encoding="ascii",
            )
            target = root / "target"
            clone_at(source, target, head)
            run("git", "config", "core.autocrlf", "true", cwd=target)
            report = root / "plan.json"

            planned = run(
                sys.executable,
                str(SNAPSHOT),
                "plan",
                str(bundle),
                str(target),
                "--report",
                str(report),
                check=False,
            )

            self.assertNotEqual(planned.returncode, 0)
            data = json.loads(report.read_text(encoding="utf-8"))
            self.assertEqual(data["classification"], "LF_WORKTREE_UNSUPPORTED")
            self.assertIn("unchanged.txt", data["worktree_mismatches"])
            normalized, normalized_blobs = snapshot_sync.read_snapshot(bundle)
            self.assertEqual(
                normalized["tree_sha256"],
                snapshot_sync.tree_hash(normalized["files"]),
            )
            snapshot_sync.decode_snapshot(snapshot_sync.encode_snapshot(normalized, normalized_blobs))

    def test_failed_apply_transaction_restores_original_index_and_worktree(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, base, head = make_canonical(root)
            target = root / "mirror"
            clone_at(source, target, base)
            bundle = root / "canonical.sync"
            self.assertEqual(export_snapshot(source, head, bundle, root / "export.json").returncode, 0)
            manifest, blobs = snapshot_sync.read_snapshot(bundle)
            plan = snapshot_sync.make_plan(manifest["files"], snapshot_sync.index_files(target))
            original_write = snapshot_sync.write_file
            calls = 0
            failed = False

            def fail_once(repo: Path, item: dict[str, object], content: bytes) -> None:
                nonlocal calls, failed
                calls += 1
                if calls == 2 and not failed:
                    failed = True
                    raise snapshot_sync.SnapshotError("injected transaction failure")
                original_write(repo, item, content)

            with mock.patch.object(snapshot_sync, "write_file", side_effect=fail_once):
                with self.assertRaisesRegex(snapshot_sync.SnapshotError, "injected transaction failure"):
                    snapshot_sync.apply_to_repo(target, manifest["files"], blobs, plan)
            self.assertEqual(run("git", "status", "--porcelain", cwd=target).stdout, "")
            self.assertEqual((target / "replace.txt").read_text(), "old\n")
            self.assertTrue((target / "delete.txt").exists())
            self.assertTrue((target / "old-name.txt").exists())
            self.assertFalse((target / "add.txt").exists())

    def test_failed_rollback_reports_possible_target_mutation(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, base, head = make_canonical(root)
            target = root / "mirror"
            clone_at(source, target, base)
            bundle = root / "canonical.sync"
            self.assertEqual(export_snapshot(source, head, bundle, root / "export.json").returncode, 0)
            manifest, blobs = snapshot_sync.read_snapshot(bundle)
            plan = snapshot_sync.make_plan(manifest["files"], snapshot_sync.index_files(target))
            original_commit = run("git", "rev-parse", "HEAD", cwd=target).stdout.strip()

            with mock.patch.object(
                snapshot_sync,
                "write_file",
                side_effect=snapshot_sync.SnapshotError("injected apply failure"),
            ), mock.patch.object(
                snapshot_sync,
                "restore_backup",
                side_effect=snapshot_sync.SnapshotError("injected rollback failure"),
            ):
                with self.assertRaises(snapshot_sync.RollbackIncomplete) as raised:
                    snapshot_sync.apply_to_repo(target, manifest["files"], blobs, plan)

            failure = raised.exception.to_report()
            self.assertEqual(failure["classification"], "ROLLBACK_INCOMPLETE")
            self.assertTrue(failure["real_target_modified"])
            self.assertFalse(failure["transaction"]["rollback_completed"])
            self.assertEqual(failure["transaction"]["original_commit"], original_commit)
            self.assertEqual(failure["transaction"]["affected_paths"], sorted(plan["add"] + plan["replace"] + plan["delete"]))

    def test_apply_rollback_failure_receipt_keeps_bundle_target_and_plan(self) -> None:
        plan = {"add": ["a.txt"], "replace": [], "delete": [], "unchanged": []}
        analyzed = snapshot_sync.report(
            snapshot_sync.READY,
            "CANONICAL_CHANGES_REQUIRED",
            bundle="/tmp/input.sync",
            bundle_sha256="bundle-digest",
            target={"repo": "/tmp/target", "head": "a" * 40},
            canonical={"commit": "b" * 40, "tree": "c" * 40},
            plan=plan,
        )
        failure = snapshot_sync.RollbackIncomplete(
            snapshot_sync.SnapshotError("apply failed"),
            snapshot_sync.SnapshotError("rollback failed"),
            "a" * 40,
            ["a.txt"],
        )
        args = mock.Mock(confirm_converge=True, bundle=Path("input.sync"), target_repo=Path("target"),
                         plan_sha256=snapshot_sync.plan_digest(analyzed["bundle_sha256"], analyzed["target"], plan))
        with mock.patch.object(
            snapshot_sync,
            "analyze",
            return_value=(analyzed, {"files": []}, {}, Path("target")),
        ), mock.patch.object(snapshot_sync, "apply_to_repo", side_effect=failure):
            receipt = snapshot_sync.apply_command(args)

        self.assertEqual(receipt["classification"], "ROLLBACK_INCOMPLETE")
        self.assertEqual(receipt["bundle"], "/tmp/input.sync")
        self.assertEqual(receipt["target"]["repo"], "/tmp/target")
        self.assertEqual(receipt["plan"], plan)
        self.assertTrue(receipt["real_target_modified"])

    def test_non_eol_worktree_failure_has_separate_classification(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, base, head = make_canonical(root)
            target = root / "target"
            clone_at(source, target, base)
            bundle = root / "canonical.sync"
            self.assertEqual(export_snapshot(source, head, bundle, root / "export.json").returncode, 0)
            with mock.patch.object(
                snapshot_sync,
                "apply_to_repo",
                side_effect=snapshot_sync.WorktreeIncompatible(["Foo.txt"]),
            ):
                value, _, _, _ = snapshot_sync.analyze(bundle, target, disposable=True)

            self.assertEqual(value["classification"], "WORKTREE_INCOMPATIBLE")
            self.assertEqual(value["worktree_mismatches"], ["Foo.txt"])

    def test_export_rejects_symlink_targeting_git_or_outside_repository(self) -> None:
        for target_value in (".git/config", "../../outside", "/tmp/outside", "C:outside"):
            with self.subTest(target=target_value), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                source = root / "canonical"
                source.mkdir()
                run("git", "init", "-q", str(source))
                run("git", "config", "user.email", "test@example.invalid", cwd=source)
                run("git", "config", "user.name", "Snapshot Test", cwd=source)
                (source / "unsafe-link").symlink_to(target_value)
                run("git", "add", "unsafe-link", cwd=source)
                run("git", "commit", "-qm", "unsafe symlink", cwd=source)
                head = run("git", "rev-parse", "HEAD", cwd=source).stdout.strip()
                result = export_snapshot(source, head, root / "unsafe.sync", root / "unsafe.json")
                self.assertNotEqual(result.returncode, 0)
                data = json.loads((root / "unsafe.json").read_text())
                self.assertEqual(data["outcome"], "UNSAFE_STOP")
                self.assertIn("symlink", data["error"].lower())

    def test_snapshot_paths_reject_git_traversal_and_cross_platform_drive_forms(self) -> None:
        for path in (".git/config", "../outside", "dir\\outside", "C:outside"):
            with self.subTest(path=path), self.assertRaises(snapshot_sync.SnapshotError):
                snapshot_sync.safe_path(path)

    def test_empty_untracked_directory_blocks_canonical_file_add(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, base, head = make_canonical(root)
            target = root / "mirror"
            clone_at(source, target, base)
            (target / "add.txt").mkdir()
            bundle = root / "canonical.sync"
            self.assertEqual(export_snapshot(source, head, bundle, root / "export.json").returncode, 0)
            result = run(
                sys.executable,
                str(SNAPSHOT),
                "plan",
                str(bundle),
                str(target),
                "--report",
                str(root / "plan.json"),
                check=False,
            )
            self.assertNotEqual(result.returncode, 0)
            data = json.loads((root / "plan.json").read_text())
            self.assertEqual(data["classification"], "UNTRACKED_PATH_COLLISION")
            self.assertTrue((target / "add.txt").is_dir())

    def test_apply_rechecks_late_untracked_collision_after_plan(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, base, head = make_canonical(root)
            target = root / "mirror"
            clone_at(source, target, base)
            bundle = root / "canonical.sync"
            self.assertEqual(export_snapshot(source, head, bundle, root / "export.json").returncode, 0)
            manifest, blobs = snapshot_sync.read_snapshot(bundle)
            plan = snapshot_sync.make_plan(manifest["files"], snapshot_sync.index_files(target))
            (target / "add.txt").write_text("appeared after plan\n", encoding="utf-8")
            with self.assertRaisesRegex(snapshot_sync.SnapshotError, "untracked path collision"):
                snapshot_sync.apply_to_repo(target, manifest["files"], blobs, plan)
            self.assertEqual((target / "add.txt").read_text(), "appeared after plan\n")
            self.assertEqual(run("git", "diff", "--cached", "--name-only", cwd=target).stdout, "")


if __name__ == "__main__":
    unittest.main()
