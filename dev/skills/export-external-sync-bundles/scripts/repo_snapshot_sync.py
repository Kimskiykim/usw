#!/usr/bin/env python3
"""Export, plan, and explicitly apply canonical tracked-file snapshots."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import gzip
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import shlex
import stat
import subprocess
import sys
import tarfile
import tempfile
from typing import Any, Callable

import repo_sync


FORMAT = "repo-sync-snapshot-v1"
VERSION = 1
READY = "READY"
ALREADY = "ALREADY_OR_PARTIALLY_APPLIED"
UNSAFE = "UNSAFE_STOP"
PLAINTEXT_SECURITY = {
    "encrypted": False,
    "encoding": "base85+gzip+tar",
    "warning": (
        "Base85+gzip+tar is encoding/compression, not encryption. Treat this package as plaintext "
        "source content and use only a corporate-approved channel."
    ),
}
GIT_OBJECT_ID = re.compile(r"[0-9a-f]{40,64}")
WINDOWS_DRIVE = re.compile(r"^[A-Za-z]:")


class SnapshotError(Exception):
    """Expected snapshot workflow failure."""


class StalePlan(SnapshotError):
    """The reviewed package, target or operation list changed."""


class WorktreeIncompatible(SnapshotError):
    def __init__(self, paths: list[str]):
        self.paths = paths
        super().__init__(f"Canonical index leaves tracked worktree changes: {', '.join(paths)}")


class LfWorktreeUnsupported(SnapshotError):
    def __init__(self, paths: list[str]):
        self.paths = sorted(paths)
        super().__init__(f"Target cannot keep canonical text as LF: {', '.join(self.paths)}")


class RollbackIncomplete(SnapshotError):
    def __init__(self, original: Exception, rollback: Exception, original_commit: str, affected: list[str]):
        self.original = original
        self.rollback = rollback
        self.original_commit = original_commit
        self.affected = affected
        super().__init__(f"{original}; automatic rollback failed: {rollback}")

    def to_report(self) -> dict[str, Any]:
        return report(
            UNSAFE,
            "ROLLBACK_INCOMPLETE",
            real_target_modified=True,
            error=str(self),
            transaction={
                "rollback_completed": False,
                "original_commit": self.original_commit,
                "affected_paths": self.affected,
            },
        )


def output_text(result: subprocess.CompletedProcess[bytes]) -> str:
    return result.stdout.decode("utf-8", "replace").strip()


def error_text(result: subprocess.CompletedProcess[bytes]) -> str:
    return result.stderr.decode("utf-8", "replace").strip()


def report(outcome: str, classification: str, **values: Any) -> dict[str, Any]:
    return {
        "outcome": outcome,
        "classification": classification,
        "real_target_modified": False,
        "commit_performed": False,
        "push_performed": False,
        "transfer_performed": False,
        **values,
    }


def safe_path(path: str) -> str:
    pure = PurePosixPath(path)
    if (
        not path
        or "\\" in path
        or "\0" in path
        or WINDOWS_DRIVE.match(path) is not None
        or pure.is_absolute()
        or str(pure) != path
        or any(part in {"", ".", ".."} for part in pure.parts)
    ):
        raise SnapshotError(f"Unsafe snapshot path: {path!r}")
    if any(part.casefold() == ".git" for part in pure.parts):
        raise SnapshotError(f"Snapshot paths must never include .git: {path!r}")
    return path


def safe_symlink_target(path: str, content: bytes) -> str:
    try:
        target = content.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise SnapshotError(f"Symlink target must be UTF-8 at {path}") from exc
    pure = PurePosixPath(target)
    if (
        not target
        or "\\" in target
        or "\0" in target
        or WINDOWS_DRIVE.match(target) is not None
        or pure.is_absolute()
    ):
        raise SnapshotError(f"Unsafe symlink target at {path}: {target!r}")
    resolved = list(PurePosixPath(path).parent.parts)
    for part in pure.parts:
        if part in {"", "."}:
            continue
        if part == "..":
            if not resolved:
                raise SnapshotError(f"Symlink escapes repository at {path}: {target!r}")
            resolved.pop()
        else:
            resolved.append(part)
    if any(part.casefold() == ".git" for part in resolved):
        raise SnapshotError(f"Symlink targets .git at {path}: {target!r}")
    return target


def normalize_filters(values: list[str]) -> list[str]:
    return sorted({safe_path(value.rstrip("/")) for value in values})


def path_matches(path: str, pattern: str) -> bool:
    return path == pattern or path.startswith(f"{pattern}/")


def cat_blob(repo: Path, oid: str) -> bytes:
    result = repo_sync.run_git(repo, ["cat-file", "blob", oid])
    if result.returncode:
        raise SnapshotError(error_text(result) or f"Cannot read Git blob {oid}")
    return result.stdout


def cat_blobs(repo: Path, oids: list[str]) -> dict[str, bytes]:
    unique_oids = list(dict.fromkeys(oids))
    if not unique_oids:
        return {}
    process = subprocess.Popen(
        ["git", "-C", str(repo), "cat-file", "--batch"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    output, error = process.communicate(
        b"".join(oid.encode("ascii") + b"\n" for oid in unique_oids)
    )
    if process.returncode:
        raise SnapshotError(error.decode("utf-8", "replace").strip() or "git cat-file --batch failed")
    stream = io.BytesIO(output)
    blobs: dict[str, bytes] = {}
    for expected_oid in unique_oids:
        try:
            actual_oid, object_type, raw_size = stream.readline().rstrip(b"\n").split()
            size = int(raw_size)
        except (ValueError, TypeError) as exc:
            raise SnapshotError(f"Invalid git cat-file --batch response for {expected_oid}") from exc
        if actual_oid.decode("ascii") != expected_oid or object_type != b"blob":
            raise SnapshotError(f"Unexpected git object for {expected_oid}")
        content = stream.read(size)
        if len(content) != size or stream.read(1) != b"\n":
            raise SnapshotError(f"Truncated git blob response for {expected_oid}")
        blobs[expected_oid] = content
    if stream.read():
        raise SnapshotError("Unexpected trailing data from git cat-file --batch")
    return blobs


def descriptor(path: str, mode: str, oid: str, content: bytes, *, text: bool | None = None) -> dict[str, Any]:
    if text is None:
        text = repo_sync.classify_text(mode, "unspecified", content)
    return {
        "path": safe_path(path),
        "mode": mode,
        "oid": oid,
        "bytes": len(content),
        "sha256": hashlib.sha256(content).hexdigest(),
        "text": text,
    }


def tree_hash(files: list[dict[str, Any]]) -> str:
    inventory = []
    for item in files:
        entry = {key: item[key] for key in ("path", "mode", "bytes", "sha256")}
        if "text" in item:
            entry["text"] = item["text"]
        inventory.append(entry)
    encoded = json.dumps(inventory, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def canonical_files(
    repo: Path,
    revision: str,
    allow: list[str],
    deny: list[str],
) -> tuple[list[dict[str, Any]], dict[str, bytes], list[str]]:
    result = repo_sync.run_git(repo, ["ls-tree", "-r", "-z", "--full-tree", revision])
    if result.returncode:
        raise SnapshotError(error_text(result) or "git ls-tree failed")
    files: list[dict[str, Any]] = []
    blobs: dict[str, bytes] = {}
    excluded: list[str] = []
    selected: list[tuple[str, str, str]] = []
    for record in result.stdout.rstrip(b"\0").split(b"\0") if result.stdout else []:
        header, separator, raw_path = record.partition(b"\t")
        if not separator:
            raise SnapshotError("Invalid git ls-tree record")
        try:
            mode, object_type, oid = header.decode("ascii").split()
            path = raw_path.decode("utf-8")
        except (UnicodeDecodeError, ValueError) as exc:
            raise SnapshotError("Snapshot requires UTF-8 Git paths") from exc
        safe_path(path)
        keep = (not allow or any(path_matches(path, item) for item in allow)) and not any(
            path_matches(path, item) for item in deny
        )
        if not keep:
            excluded.append(path)
            continue
        if object_type != "blob" or mode not in {"100644", "100755", "120000"}:
            raise SnapshotError(f"Unsupported tracked object {object_type}/{mode} at {path}; gitlinks are not snapshot files")
        selected.append((path, mode, oid))
    contents = cat_blobs(repo, [oid for _, _, oid in selected])
    text_by_path = repo_sync.classify_tree_text(
        repo,
        revision,
        [(path, mode, contents[oid]) for path, mode, oid in selected],
    )
    for path, mode, oid in selected:
        content = contents[oid]
        if mode == "120000":
            safe_symlink_target(path, content)
        item = descriptor(path, mode, oid, content, text=text_by_path[path])
        files.append(item)
        blobs.setdefault(item["sha256"], content)
    files.sort(key=lambda item: item["path"])
    return files, blobs, sorted(excluded)


def build_payload(manifest: dict[str, Any], blobs: dict[str, bytes]) -> bytes:
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w") as archive:
        members = [("manifest.json", json.dumps(manifest, indent=2, sort_keys=True).encode("utf-8"))]
        members.extend((f"blobs/{digest}", blobs[digest]) for digest in sorted(blobs))
        for name, content in members:
            member = tarfile.TarInfo(name)
            member.size = len(content)
            member.mode = 0o600
            member.mtime = 0
            member.uid = member.gid = 0
            member.uname = member.gname = ""
            archive.addfile(member, io.BytesIO(content))
    return gzip.compress(buffer.getvalue(), compresslevel=9, mtime=0)


def snapshot_text_classification(
    files: list[dict[str, Any]],
    blobs: dict[str, bytes],
) -> dict[str, bool]:
    paths = [item["path"] for item in files]
    attribute_items = [
        item
        for item in files
        if PurePosixPath(item["path"]).name == ".gitattributes" and item["mode"] != "120000"
    ]
    if not attribute_items:
        attributes = {path: "unspecified" for path in paths}
    else:
        with tempfile.TemporaryDirectory(prefix="sync-snapshot-attributes-") as temp:
            repo = Path(temp)
            initialized = subprocess.run(
                ["git", "init", "--quiet", str(repo)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=False,
            )
            if initialized.returncode:
                raise SnapshotError(error_text(initialized) or "Cannot initialize snapshot attribute check")
            for item in attribute_items:
                target = repo / item["path"]
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(blobs[item["sha256"]])
            checked = repo_sync.run_git(
                repo,
                ["check-attr", "-z", "--stdin", "text"],
                input_data=b"".join(path.encode("utf-8") + b"\0" for path in paths),
            )
            if checked.returncode:
                raise SnapshotError(error_text(checked) or "Cannot classify snapshot text paths")
            fields = checked.stdout.rstrip(b"\0").split(b"\0") if checked.stdout else []
            if len(fields) != len(paths) * 3:
                raise SnapshotError("Invalid snapshot attribute response")
            attributes = {}
            for index in range(0, len(fields), 3):
                try:
                    path = fields[index].decode("utf-8")
                    name = fields[index + 1].decode("ascii")
                    value = fields[index + 2].decode("utf-8")
                except UnicodeDecodeError as exc:
                    raise SnapshotError("Snapshot attributes must use UTF-8 paths") from exc
                if name != "text":
                    raise SnapshotError("Unexpected snapshot attribute response")
                attributes[path] = value
    return {
        item["path"]: repo_sync.classify_text(
            item["mode"],
            attributes[item["path"]],
            blobs[item["sha256"]],
        )
        for item in files
    }


def parse_payload(payload: bytes) -> tuple[dict[str, Any], dict[str, bytes]]:
    try:
        with tarfile.open(fileobj=io.BytesIO(gzip.decompress(payload)), mode="r") as archive:
            names = archive.getnames()
            if len(names) != len(set(names)) or "manifest.json" not in names:
                raise SnapshotError("Snapshot payload has duplicate or missing members")
            manifest_file = archive.extractfile("manifest.json")
            if manifest_file is None or not archive.getmember("manifest.json").isfile():
                raise SnapshotError("Snapshot manifest is missing")
            manifest = json.loads(manifest_file.read().decode("utf-8"))
            if manifest.get("format") != FORMAT or manifest.get("version") != VERSION:
                raise SnapshotError("Unsupported snapshot format/version")
            if manifest.get("kind") != "git-tracked-snapshot" or manifest.get("direction") != "internal-to-external":
                raise SnapshotError("Snapshot direction must be immutable internal-to-external")
            canonical = manifest.get("canonical")
            if (
                not isinstance(canonical, dict)
                or not isinstance(canonical.get("source_repo"), str)
                or GIT_OBJECT_ID.fullmatch(str(canonical.get("commit", ""))) is None
                or GIT_OBJECT_ID.fullmatch(str(canonical.get("tree", ""))) is None
            ):
                raise SnapshotError("Snapshot canonical commit/tree identity is invalid")
            files = manifest.get("files")
            if not isinstance(files, list) or files != sorted(files, key=lambda item: item.get("path", "")):
                raise SnapshotError("Snapshot file inventory must be a sorted list")
            blobs: dict[str, bytes] = {}
            expected_names = {"manifest.json"}
            seen_paths: set[str] = set()
            for item in files:
                path = safe_path(item["path"])
                if path in seen_paths:
                    raise SnapshotError(f"Duplicate snapshot path: {path}")
                seen_paths.add(path)
                digest = item["sha256"]
                member_name = f"blobs/{digest}"
                expected_names.add(member_name)
                if digest not in blobs:
                    member = archive.extractfile(member_name)
                    if member is None or not archive.getmember(member_name).isfile():
                        raise SnapshotError(f"Snapshot blob is missing: {digest}")
                    content = member.read()
                    if hashlib.sha256(content).hexdigest() != digest:
                        raise SnapshotError(f"Snapshot blob checksum mismatch: {digest}")
                    blobs[digest] = content
                if len(blobs[digest]) != item["bytes"] or item["mode"] not in {"100644", "100755", "120000"}:
                    raise SnapshotError(f"Snapshot descriptor mismatch at {path}")
                text = item.get("text")
                if text is not None and not isinstance(text, bool):
                    raise SnapshotError(f"Snapshot text classification is invalid at {path}")
                if item["mode"] == "120000":
                    safe_symlink_target(path, blobs[digest])
            if set(names) != expected_names:
                raise SnapshotError("Snapshot payload contains unreferenced members")
            if manifest.get("tree_sha256") != tree_hash(files):
                raise SnapshotError("Snapshot tracked-tree checksum mismatch")
            classified = snapshot_text_classification(files, blobs)
            inferred_text = False
            violations: list[str] = []
            for item in files:
                path = item["path"]
                actual_text = classified[path]
                declared_text = item.get("text")
                if declared_text is not None and declared_text != actual_text:
                    if actual_text and b"\r" in blobs[item["sha256"]]:
                        violations.append(path)
                    else:
                        raise SnapshotError(f"Snapshot text classification mismatch at {path}")
                if actual_text and b"\r" in blobs[item["sha256"]]:
                    violations.append(path)
                if declared_text is None:
                    item["text"] = actual_text
                    inferred_text = True
            if violations:
                raise repo_sync.TextEolError(sorted(set(violations)))
            if inferred_text:
                manifest["tree_sha256"] = tree_hash(files)
            return manifest, blobs
    except (OSError, tarfile.TarError, KeyError, TypeError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        if isinstance(exc, SnapshotError):
            raise
        raise SnapshotError("Snapshot payload is invalid") from exc


def encode_snapshot(manifest: dict[str, Any], blobs: dict[str, bytes]) -> bytes:
    return repo_sync.encode_payload(build_payload(manifest, blobs)).encode("ascii")


def decode_snapshot(data: bytes) -> tuple[dict[str, Any], dict[str, bytes]]:
    try:
        text = repo_sync.decode_transport_text(data, label="Snapshot")
    except repo_sync.RepoSyncError as exc:
        raise SnapshotError(str(exc)) from exc
    return parse_payload(repo_sync.decode_payload(text))


def read_snapshot(path: Path) -> tuple[dict[str, Any], dict[str, bytes]]:
    try:
        return decode_snapshot(path.read_bytes())
    except OSError as exc:
        raise SnapshotError(f"Cannot read snapshot: {path}") from exc


def tracked_dirty(repo: Path) -> bool:
    result = repo_sync.run_git(repo, ["--no-optional-locks", "status", "--porcelain=v1", "-z", "--untracked-files=no"])
    if result.returncode:
        raise SnapshotError(error_text(result) or "git status failed")
    return bool(result.stdout)


def index_files(repo: Path) -> dict[str, dict[str, Any]]:
    result = repo_sync.run_git(repo, ["ls-files", "-s", "-v", "-z"])
    if result.returncode:
        raise SnapshotError(error_text(result) or "git ls-files failed")
    entries: list[tuple[str, str, str]] = []
    for record in result.stdout.rstrip(b"\0").split(b"\0") if result.stdout else []:
        header, separator, raw_path = record.partition(b"\t")
        if not separator:
            raise SnapshotError("Invalid git index record")
        try:
            tag, mode, oid, stage = header.decode("ascii").split()
            path = raw_path.decode("utf-8")
        except (UnicodeDecodeError, ValueError) as exc:
            raise SnapshotError("Snapshot requires UTF-8 target paths") from exc
        if stage != "0" or mode not in {"100644", "100755", "120000"}:
            raise SnapshotError(f"Unsupported target index entry at {path}")
        # With -v, S marks skip-worktree and lowercase marks assume-unchanged.
        if tag != "H":
            raise SnapshotError(f"Cannot verify {path} with skip-worktree or assume-unchanged set")
        entries.append((path, mode, oid))
    contents = cat_blobs(repo, [oid for _, _, oid in entries])
    return {
        path: descriptor(path, mode, oid, contents[oid])
        for path, mode, oid in entries
    }


def local_untracked(repo: Path) -> list[str]:
    paths: set[str] = set()
    for arguments in (
        ["ls-files", "--others", "--exclude-standard", "-z"],
        ["ls-files", "--others", "--ignored", "--exclude-standard", "-z"],
    ):
        result = repo_sync.run_git(repo, arguments)
        if result.returncode:
            raise SnapshotError(error_text(result) or "Cannot inspect untracked target paths")
        paths.update(raw.decode("utf-8") for raw in result.stdout.rstrip(b"\0").split(b"\0") if raw)
    return sorted(paths)


def collides(path: str, local_path: str) -> bool:
    return path == local_path or path.startswith(f"{local_path}/") or local_path.startswith(f"{path}/")


def untracked_collisions(repo: Path, add_paths: list[str]) -> list[str]:
    return sorted(
        {
            local
            for local in local_untracked(repo)
            if any(collides(path, local) for path in add_paths)
        }
        | {
            path
            for path in add_paths
            if (repo / path).exists() or (repo / path).is_symlink()
        }
    )


def make_plan(
    canonical: list[dict[str, Any]],
    current: dict[str, dict[str, Any]],
) -> dict[str, list[str]]:
    expected = {item["path"]: item for item in canonical}
    add = sorted(expected.keys() - current.keys())
    delete = sorted(current.keys() - expected.keys())
    replace: list[str] = []
    unchanged: list[str] = []
    for path in sorted(expected.keys() & current.keys()):
        if (expected[path]["mode"], expected[path]["sha256"]) == (current[path]["mode"], current[path]["sha256"]):
            unchanged.append(path)
        else:
            replace.append(path)
    return {"add": add, "replace": replace, "delete": delete, "unchanged": unchanged}


def ensure_safe_parents(repo: Path, path: str) -> None:
    current = repo
    for part in PurePosixPath(path).parts[:-1]:
        current = current / part
        if current.is_symlink():
            raise SnapshotError(f"Refusing to traverse symlink parent for {path}")
        if current.exists() and not current.is_dir():
            raise SnapshotError(f"Non-directory parent blocks snapshot path: {path}")
        current.mkdir(exist_ok=True)


def remove_path(repo: Path, path: str) -> None:
    target = repo / path
    if target.is_symlink() or target.exists():
        if target.is_dir() and not target.is_symlink():
            raise SnapshotError(f"Refusing to remove directory as tracked file: {path}")
        target.unlink()
    parent = target.parent
    while parent != repo:
        try:
            parent.rmdir()
        except OSError:
            break
        parent = parent.parent


def write_file(repo: Path, item: dict[str, Any], content: bytes) -> None:
    path = item["path"]
    ensure_safe_parents(repo, path)
    target = repo / path
    temporary = target.with_name(f".{target.name}.sync-tmp-{os.getpid()}")
    if temporary.is_symlink() or temporary.exists():
        raise SnapshotError(f"Temporary path collision for {path}")
    try:
        if item["mode"] == "120000":
            os.symlink(safe_symlink_target(path, content), temporary)
        else:
            temporary.write_bytes(content)
            temporary.chmod(0o755 if item["mode"] == "100755" else 0o644)
        os.replace(temporary, target)
    finally:
        if temporary.is_symlink() or temporary.exists():
            temporary.unlink()


def worktree_backup(repo: Path, paths: list[str]) -> dict[str, tuple[str, bytes] | None]:
    backup: dict[str, tuple[str, bytes] | None] = {}
    for path in paths:
        target = repo / path
        if target.is_symlink():
            backup[path] = ("120000", os.readlink(os.fsencode(target)))
        elif target.is_file():
            mode = "100755" if target.stat().st_mode & stat.S_IXUSR else "100644"
            backup[path] = (mode, target.read_bytes())
        elif target.exists():
            raise SnapshotError(f"Unsupported worktree object at {path}")
        else:
            backup[path] = None
    return backup


def restore_backup(repo: Path, backup: dict[str, tuple[str, bytes] | None], original_commit: str) -> None:
    reset = repo_sync.run_git(repo, ["reset", "--quiet", original_commit])
    for path in sorted(backup, key=lambda value: (value.count("/"), value), reverse=True):
        remove_path(repo, path)
    for path, saved in sorted(backup.items()):
        if saved is not None:
            mode, content = saved
            write_file(repo, {"path": path, "mode": mode}, content)
    if reset.returncode:
        raise SnapshotError(error_text(reset) or "Automatic index rollback failed")


def verify_index(repo: Path, canonical: list[dict[str, Any]]) -> dict[str, Any]:
    expected = {item["path"]: (item["mode"], item["sha256"]) for item in canonical}
    actual_files = index_files(repo)
    actual = {path: (item["mode"], item["sha256"]) for path, item in actual_files.items()}
    return {
        "tracked_tree_match": actual == expected,
        "expected_file_count": len(expected),
        "actual_file_count": len(actual),
        "tree_sha256": tree_hash(canonical),
    }


def verify_worktree(repo: Path) -> dict[str, Any]:
    try:
        mismatches = repo_sync.tracked_worktree_mismatches(repo)
    except repo_sync.RepoSyncError as exc:
        raise SnapshotError(str(exc)) from exc
    return {"worktree_clean": not mismatches, "worktree_mismatches": sorted(mismatches)}


def lf_worktree_mismatches(
    repo: Path,
    canonical: list[dict[str, Any]],
    blobs: dict[str, bytes],
) -> tuple[list[str], list[str]]:
    """Split EOL-policy violations from plain physical worktree mismatches.

    A path whose EOL policy already explains the failure is reported only as a
    policy violation; anything else that cannot be materialized byte-exactly
    (case collisions, unwritable paths, filesystem normalization) is a plain
    worktree incompatibility and must not be labelled an EOL problem.
    """
    policy = sorted(repo_sync.lf_worktree_violations(repo, canonical))
    explained = set(policy)
    physical = sorted(
        item["path"]
        for item in canonical
        if item.get("text") is True
        and item["path"] not in explained
        and (
            not (repo / item["path"]).is_file()
            or (repo / item["path"]).read_bytes() != blobs[item["sha256"]]
        )
    )
    return policy, physical


def stage_index(
    repo: Path,
    canonical: list[dict[str, Any]],
    blobs: dict[str, bytes],
    plan: dict[str, list[str]],
) -> None:
    expected = {item["path"]: item for item in canonical}
    for path in plan["delete"]:
        removed = repo_sync.run_git(repo, ["update-index", "--force-remove", "--", path])
        if removed.returncode:
            raise SnapshotError(error_text(removed) or f"Failed to remove {path} from index")
    for path in sorted(plan["add"] + plan["replace"]):
        item = expected[path]
        stored = repo_sync.run_git(
            repo,
            ["hash-object", "-w", "--no-filters", "--stdin"],
            input_data=blobs[item["sha256"]],
        )
        if stored.returncode:
            raise SnapshotError(error_text(stored) or f"Failed to store canonical blob for {path}")
        oid = output_text(stored)
        indexed = repo_sync.run_git(
            repo,
            ["update-index", "--add", "--cacheinfo", f'{item["mode"]},{oid},{path}'],
        )
        if indexed.returncode:
            raise SnapshotError(error_text(indexed) or f"Failed to index canonical blob for {path}")


def apply_to_repo(
    repo: Path,
    canonical: list[dict[str, Any]],
    blobs: dict[str, bytes],
    plan: dict[str, list[str]],
    *,
    reviewed_head: Callable[[], str] | None = None,
) -> dict[str, Any]:
    def check_target() -> None:
        if tracked_dirty(repo):
            raise SnapshotError("Target tracked/index state changed before apply")
        if make_plan(canonical, index_files(repo)) != plan:
            raise StalePlan("Target tracked tree changed after plan")
        collisions = untracked_collisions(repo, plan["add"])
        if collisions:
            raise SnapshotError(f"Late untracked path collision: {', '.join(collisions)}")

    check_target()
    affected = sorted(plan["add"] + plan["replace"] + plan["delete"])
    expected = {item["path"]: item for item in canonical}
    backup = worktree_backup(repo, affected)
    if reviewed_head is not None:
        check_target()
        original_commit = reviewed_head()
    else:
        original_commit = repo_sync.git_output(repo, ["rev-parse", "HEAD^{commit}"])
    try:
        for path in sorted(plan["delete"] + plan["replace"], reverse=True):
            remove_path(repo, path)
        for path in sorted(plan["add"] + plan["replace"]):
            item = expected[path]
            write_file(repo, item, blobs[item["sha256"]])
        if affected:
            stage_index(repo, canonical, blobs, plan)
        verification = verify_index(repo, canonical)
        if not verification["tracked_tree_match"]:
            raise SnapshotError("Final tracked tree does not match canonical snapshot")
        policy_violations, physical_mismatches = lf_worktree_mismatches(repo, canonical, blobs)
        if policy_violations:
            raise LfWorktreeUnsupported(policy_violations)
        if physical_mismatches:
            raise WorktreeIncompatible(physical_mismatches)
        verification.update(verify_worktree(repo))
        if not verification["worktree_clean"]:
            raise WorktreeIncompatible(verification["worktree_mismatches"])
        return verification
    except Exception as original:
        try:
            restore_backup(repo, backup, original_commit)
        except Exception as rollback:
            raise RollbackIncomplete(original, rollback, original_commit, affected) from rollback
        raise


def clone_at(
    repo: Path,
    revision: str,
    destination: Path,
    *,
    environment_source: Path | None = None,
    unchanged_paths: list[str] | None = None,
) -> None:
    result = subprocess.run(
        ["git", "clone", "--quiet", "--no-hardlinks", "--no-checkout", str(repo), str(destination)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if result.returncode:
        raise SnapshotError(error_text(result) or "Disposable target clone failed")
    if environment_source is not None:
        repo_sync.copy_checkout_environment(environment_source, destination)
    checkout = repo_sync.run_git(destination, ["checkout", "--quiet", "--detach", revision])
    if checkout.returncode:
        raise SnapshotError(error_text(checkout) or "Disposable target checkout failed")
    if environment_source is not None and unchanged_paths:
        for path, saved in worktree_backup(environment_source, unchanged_paths).items():
            if saved is None:
                remove_path(destination, path)
            else:
                mode, content = saved
                write_file(destination, {"path": path, "mode": mode}, content)


def target_identity(target_arg: Path) -> dict[str, Any]:
    target = repo_sync.require_git_repo(target_arg.resolve())
    git_dir = Path(repo_sync.git_output(target, ["rev-parse", "--absolute-git-dir"])).resolve()
    worktree, metadata = target.stat(), git_dir.stat()
    return {
        "repo": str(target),
        "worktree_id": [worktree.st_dev, worktree.st_ino],
        "git_dir": str(git_dir),
        "git_dir_id": [metadata.st_dev, metadata.st_ino],
        "head": repo_sync.git_output(target, ["rev-parse", "HEAD^{commit}"]),
    }


def plan_digest(bundle_sha256: str, target: dict[str, Any], plan: dict[str, list[str]]) -> str:
    reviewed = {"bundle_sha256": bundle_sha256, "target": target, "plan": plan}
    encoded = json.dumps(reviewed, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def analyze(
    bundle: Path,
    target_arg: Path,
    *,
    disposable: bool,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, bytes], Path]:
    data = bundle.read_bytes()
    manifest, blobs = decode_snapshot(data)
    target_info = target_identity(target_arg)
    target = Path(target_info["repo"])
    target_head = target_info["head"]
    common = {
        "bundle": str(bundle.resolve()),
        "bundle_sha256": hashlib.sha256(data).hexdigest(),
        "target": target_info,
        "canonical": manifest["canonical"],
        "transport_security": PLAINTEXT_SECURITY,
    }
    if tracked_dirty(target):
        return report(UNSAFE, "TARGET_TRACKED_DIRTY", **common), manifest, blobs, target
    current = index_files(target)
    plan = make_plan(manifest["files"], current)
    collisions = untracked_collisions(target, plan["add"])
    if collisions:
        return (
            report(UNSAFE, "UNTRACKED_PATH_COLLISION", **common, plan=plan, collisions=collisions),
            manifest,
            blobs,
            target,
        )
    changed = bool(plan["add"] or plan["replace"] or plan["delete"])
    if not changed:
        policy_violations, physical_mismatches = lf_worktree_mismatches(target, manifest["files"], blobs)
        failure: SnapshotError | None = None
        if policy_violations:
            failure = LfWorktreeUnsupported(policy_violations)
        elif physical_mismatches:
            failure = WorktreeIncompatible(physical_mismatches)
        if failure is not None:
            return (
                report(
                    UNSAFE,
                    "LF_WORKTREE_UNSUPPORTED" if policy_violations else "WORKTREE_INCOMPATIBLE",
                    **common,
                    plan=plan,
                    worktree_mismatches=failure.paths,
                    error=str(failure),
                ),
                manifest,
                blobs,
                target,
            )
    result = report(
        READY if changed else ALREADY,
        "CANONICAL_CHANGES_REQUIRED" if changed else "IN_SYNC",
        **common,
        divergence="DIVERGED" if changed else "IN_SYNC",
        plan=plan,
        deletion_review={"required": bool(plan["delete"]), "paths": plan["delete"]},
    )
    if disposable:
        if changed:
            with tempfile.TemporaryDirectory(prefix="sync-snapshot-check-") as temp:
                clone = Path(temp) / "target"
                clone_at(
                    target,
                    target_head,
                    clone,
                    environment_source=target,
                    unchanged_paths=plan["unchanged"],
                )
                clone_plan = make_plan(manifest["files"], index_files(clone))
                try:
                    validation = apply_to_repo(clone, manifest["files"], blobs, clone_plan)
                except RollbackIncomplete as exc:
                    raise SnapshotError(f"Disposable validation failed: {exc.original}") from exc
                except LfWorktreeUnsupported as exc:
                    result.update(
                        {
                            "outcome": UNSAFE,
                            "classification": "LF_WORKTREE_UNSUPPORTED",
                            "worktree_mismatches": exc.paths,
                            "error": str(exc),
                        }
                    )
                    return result, manifest, blobs, target
                except WorktreeIncompatible as exc:
                    result.update(
                        {
                            "outcome": UNSAFE,
                            "classification": "WORKTREE_INCOMPATIBLE",
                            "worktree_mismatches": exc.paths,
                            "error": str(exc),
                        }
                    )
                    return result, manifest, blobs, target
        else:
            validation = verify_index(target, manifest["files"])
        result["disposable_validation"] = validation
    return result, manifest, blobs, target


def snapshot_manifest(
    source: Path,
    direction: str,
    commit: str,
    tree: str,
    files: list[dict[str, Any]],
    excluded: list[str],
    allow: list[str],
    deny: list[str],
) -> dict[str, Any]:
    fingerprint = tree_hash(files)
    return {
        "format": FORMAT,
        "version": VERSION,
        "kind": "git-tracked-snapshot",
        "direction": direction,
        "canonical": {"source_repo": str(source), "commit": commit, "tree": tree},
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "files": files,
        "tree_sha256": fingerprint,
        "scope": {
            "default_inclusion": "all tracked files at canonical head",
            "untracked_included": False,
            "allow_paths": allow,
            "deny_paths": deny,
            "excluded_tracked_paths": excluded,
            "tracked_gitignore_included": any(item["path"] == ".gitignore" for item in files),
        },
        "authorization": {
            "export_acknowledgement_flag": "--acknowledge-full-snapshot",
            "apply_flag": "--confirm-converge",
            "plan_digest_flag": "--plan-sha256",
            "automatic_apply": False,
        },
        "handoff": {
            "security_warning": PLAINTEXT_SECURITY["warning"],
            "command_templates": {
                "inspect": "python scripts/repo_snapshot_sync.py inspect PACKAGE.sync",
                "plan": "python scripts/repo_snapshot_sync.py plan PACKAGE.sync TARGET_REPO --report plan.json",
                "apply": (
                    "python scripts/repo_snapshot_sync.py apply PACKAGE.sync TARGET_REPO "
                    "--confirm-converge --plan-sha256 PLAN_SHA256 --report apply.json"
                ),
            },
            "required_receiver_sequence": [
                "inspect",
                "capture_actual_target_head",
                "plan_add_replace_delete_unchanged",
                "disposable_validation",
                "explicit_apply_confirmation",
                "verify_final_tracked_tree",
            ],
            "stop_conditions": [
                "invalid_hash_or_format",
                "tracked_target_dirty",
                "untracked_or_ignored_path_collision",
                "unsupported_gitlink_or_platform_path",
                "missing_explicit_confirmation",
                "missing_or_stale_plan_digest",
            ],
            "receipt_template": {
                "outcome": None,
                "classification": None,
                "actual_target_head": None,
                "plan_sha256": None,
                "plan": {"add": [], "replace": [], "delete": [], "unchanged": []},
                "tracked_tree_match": None,
                "rollback_command": None,
                "commit_performed": False,
                "push_performed": False,
            },
        },
    }


def export_command(args: argparse.Namespace) -> dict[str, Any]:
    if not args.acknowledge_full_snapshot:
        return report(
            UNSAFE,
            "AUTHORIZATION_REQUIRED",
            error="Full tracked-repository transport requires --acknowledge-full-snapshot after security/scope review.",
        )
    source = repo_sync.require_git_repo(args.source_repo.resolve())
    if tracked_dirty(source):
        return report(UNSAFE, "CANONICAL_TRACKED_DIRTY", canonical={"repo": str(source)})
    output = args.output
    if output.exists():
        return report(UNSAFE, "OUTPUT_COLLISION", error=f"Output already exists: {output}")
    if output.suffix != ".sync":
        return report(UNSAFE, "INVALID_OUTPUT", error="Snapshot output must use the stable .sync extension")
    allow = normalize_filters(args.allow_path)
    deny = normalize_filters(args.deny_path)
    commit = repo_sync.git_output(source, ["rev-parse", f"{args.head}^{{commit}}"])
    tree = repo_sync.git_output(source, ["rev-parse", f"{commit}^{{tree}}"])
    try:
        files, blobs, excluded = canonical_files(source, commit, allow, deny)
    except repo_sync.TextEolError as exc:
        return report(UNSAFE, "TEXT_EOL_NOT_LF", error=str(exc), paths=exc.paths)
    if not files:
        return report(UNSAFE, "EMPTY_SCOPE", error="Snapshot scope contains no tracked files")
    manifest = snapshot_manifest(source, args.direction, commit, tree, files, excluded, allow, deny)
    plaintext = encode_snapshot(manifest, blobs)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("xb") as stream:
        stream.write(plaintext)
    script = str(Path(__file__).resolve())
    return report(
        READY,
        "SNAPSHOT_EXPORTED",
        bundle=str(output),
        bundle_sha256=hashlib.sha256(output.read_bytes()).hexdigest(),
        canonical=manifest["canonical"],
        scope=manifest["scope"],
        tree_sha256=manifest["tree_sha256"],
        file_count=len(files),
        transport_security=PLAINTEXT_SECURITY,
        usage={
            "inspect": shlex.join([sys.executable, script, "inspect", str(output)]),
            "plan": shlex.join(
                [sys.executable, script, "plan", str(output), "TARGET_REPO", "--report", "plan.json"]
            ),
        },
    )


def inspect_command(args: argparse.Namespace) -> dict[str, Any]:
    manifest, _ = read_snapshot(args.bundle.resolve())
    return manifest


def plan_command(args: argparse.Namespace) -> dict[str, Any]:
    value, _, _, _ = analyze(args.bundle, args.target_repo, disposable=True)
    if value["outcome"] == UNSAFE:
        return value
    value["plan_sha256"] = plan_digest(value["bundle_sha256"], value["target"], value["plan"])
    value["usage"] = {
        "apply": shlex.join(
            [
                sys.executable,
                str(Path(__file__).resolve()),
                "apply",
                str(args.bundle.absolute()),
                str(args.target_repo.absolute()),
                "--confirm-converge",
                "--plan-sha256",
                value["plan_sha256"],
                "--report",
                str(args.report.with_name(f"{args.report.stem}-apply.json")),
            ]
        )
    }
    return value


def apply_command(args: argparse.Namespace) -> dict[str, Any]:
    if not args.confirm_converge:
        return report(
            UNSAFE,
            "CONFIRMATION_REQUIRED",
            error="Review the plan, then pass --confirm-converge and --plan-sha256.",
        )
    value, manifest, blobs, target = analyze(args.bundle, args.target_repo, disposable=True)
    if value["outcome"] == UNSAFE:
        return value
    if not args.plan_sha256:
        return report(UNSAFE, "CONFIRMATION_REQUIRED", error="Pass --plan-sha256 from the reviewed plan.")
    plan = value["plan"]
    if args.plan_sha256 != plan_digest(value["bundle_sha256"], value["target"], plan):
        return report(UNSAFE, "STALE_PLAN", error="Run plan again and review the current changes.")
    value["plan_sha256"] = args.plan_sha256
    if value["classification"] == "IN_SYNC":
        return value

    def reviewed_head() -> str:
        digest = hashlib.sha256(args.bundle.read_bytes()).hexdigest()
        current = target_identity(args.target_repo)
        if args.plan_sha256 != plan_digest(digest, current, plan):
            raise StalePlan("Snapshot or target changed before staging. Run plan again.")
        return current["head"]

    try:
        verification = apply_to_repo(target, manifest["files"], blobs, plan, reviewed_head=reviewed_head)
    except StalePlan as exc:
        return report(UNSAFE, "STALE_PLAN", error=str(exc))
    except RollbackIncomplete as exc:
        failure = exc.to_report()
        failure.update(
            {
                "bundle": value.get("bundle"),
                "bundle_sha256": value.get("bundle_sha256"),
                "target": value.get("target"),
                "canonical": value.get("canonical"),
                "plan": plan,
            }
        )
        return failure
    affected = sorted(plan["add"] + plan["replace"] + plan["delete"])
    original_commit = value["target"]["head"]
    rollback = shlex.join(
        ["git", "restore", f"--source={original_commit}", "--staged", "--worktree", "--", *affected]
    )
    value.update(
        {
            "outcome": READY,
            "classification": "CONVERGED_STAGED",
            "real_target_modified": True,
            "verification": verification,
            "transaction": {
                "rollback_available": True,
                "rollback_command": rollback,
                "rollback_cwd": str(target),
                "failure_rollback": "automatic",
                "original_commit": original_commit,
                "commit_performed": False,
            },
        }
    )
    return value


def add_export_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("source_repo", type=Path)
    parser.add_argument("--direction", required=True, choices=["internal-to-external"])
    parser.add_argument("--head", default="HEAD")
    parser.add_argument("--allow-path", action="append", default=[])
    parser.add_argument("--deny-path", action="append", default=[])
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    parser.add_argument("--acknowledge-full-snapshot", action="store_true")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Canonical tracked-repository snapshot/converge workflow")
    commands = parser.add_subparsers(dest="command", required=True)
    export = commands.add_parser("export", help="export canonical tracked files into a self-contained snapshot")
    add_export_arguments(export)
    export.set_defaults(func=export_command)
    inspect = commands.add_parser("inspect", help="inspect and verify snapshot metadata")
    inspect.add_argument("bundle", type=Path)
    inspect.set_defaults(func=inspect_command)
    plan = commands.add_parser("plan", help="deterministic dry-run plus disposable convergence validation")
    plan.add_argument("bundle", type=Path)
    plan.add_argument("target_repo", type=Path)
    plan.add_argument("--report", required=True, type=Path)
    plan.set_defaults(func=plan_command)
    apply = commands.add_parser("apply", allow_abbrev=False, help="explicitly stage canonical tracked-tree convergence")
    apply.add_argument("bundle", type=Path)
    apply.add_argument("target_repo", type=Path)
    apply.add_argument("--confirm-converge", action="store_true")
    apply.add_argument("--plan-sha256", help="plan_sha256 from the reviewed snapshot plan")
    apply.add_argument("--report", required=True, type=Path)
    apply.set_defaults(func=apply_command)
    return parser


def execute(args: argparse.Namespace) -> dict[str, Any]:
    try:
        return args.func(args)
    except RollbackIncomplete as exc:
        return exc.to_report()
    except repo_sync.TextEolError as exc:
        return report(UNSAFE, "TEXT_EOL_NOT_LF", error=str(exc), paths=exc.paths)
    except (OSError, SnapshotError, repo_sync.RepoSyncError) as exc:
        return report(UNSAFE, "UNSAFE_ERROR", error=str(exc))


def main() -> int:
    args = build_parser().parse_args()
    value = repo_sync.run_reported(args, execute)
    if value is None:
        return 1
    print(json.dumps(value, sort_keys=True))
    if args.command == "inspect":
        return 1 if value.get("outcome") == UNSAFE else 0
    return 0 if value.get("outcome") in {READY, ALREADY} else 1


if __name__ == "__main__":
    raise SystemExit(main())
