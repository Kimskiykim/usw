#!/usr/bin/env python3
"""Validate and atomically persist optional routed USW handoff state."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import runpy
import secrets
import stat
import subprocess
import sys
import time
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

try:  # POSIX only: absent on Windows, where msvcrt provides locking instead.
    import fcntl
except ImportError:  # pragma: no cover - selected by platform
    fcntl = None

try:  # Windows only.
    import msvcrt
except ImportError:  # pragma: no cover - selected by platform
    msvcrt = None
from types import SimpleNamespace


NON_IDLE_STATUSES = {
    "in_progress",
    "paused",
    "blocked",
    "decision_required",
    "failed",
    "completed",
}
RECOVERABLE_STATUSES = {
    "in_progress",
    "paused",
    "blocked",
    "decision_required",
}
TERMINAL_STATUSES = {"failed", "completed"}
OUTCOME_STATUSES = NON_IDLE_STATUSES - {"in_progress"}
SECTIONS = (
    "Input",
    "Done",
    "Current position",
    "Next action",
    "Blocker",
    "Checks",
    "References",
    "Workspace",
)
METADATA_FIELDS = {
    "Summary",
    "Started",
    "Updated",
    "Status",
    "Operation",
    "Invocation",
    "Flow",
    "Origin",
    "Flow identity",
    "Input digest",
}
MAX_SUMMARY_LENGTH = 120
MAX_WORKSPACE_ITEMS = 32
MAX_WORKSPACE_ITEM_LENGTH = 240
FLOW_NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
DIGEST = re.compile(r"^sha256:[0-9a-f]{64}$")
FLOW_IDENTITY = re.compile(r"^usw-markdown:(local|shared):[0-9a-f]{64}$")
INVOCATION = re.compile(r"^[0-9a-f]{32}$")
OPERATION_ID = re.compile(r"^usw-operation:([0-9a-f]{64})$")
REVISION = re.compile(r"^[0-9a-f]{40}(?:[0-9a-f]{24})?$")
ROUTER_HEADER = "# Developer Handoff Router"
ROUTER_EMPTY = "No registered operations."
ROUTER_CLEANUP = (
    "Completed and failed operations remain visible until explicit cleanup."
)
ROUTER_CLEANUP_ALL = "`/usw-handoff cleanup`"
ROUTER_CLEANUP_ONE = "`/usw-handoff finish <operation-id>`"
ROUTER_DATA_START = "<!-- usw-routes"
ROUTER_DATA_END = "-->"
ROUTER_ENTRY = re.compile(
    r"^- `(usw-operation:([0-9a-f]{64}))` -> `handoffs/([0-9a-f]{64})\.md`$"
)
ROUTER_TABLE_HEADER = "| Task | Flow | Status | Operation | Updated |"
ROUTER_TABLE_SEPARATOR = "|---|---|---|---|---|"
ROUTER_TABLE_EMPTY = "| No registered operations | — | — | — | — |"
ROUTER_TABLE_ENTRY = re.compile(
    r"^\| .+ \| `[a-z0-9]+(?:-[a-z0-9]+)*` \| "
    r"`(?:in_progress|paused|blocked|decision_required|failed|completed)` \| "
    r"\[`([0-9a-f]{8})…`\]\(handoffs/([0-9a-f]{64})\.md\) \| "
    r"`[^`\r\n]+` \|$"
)
SKILLS_ROOT = Path(__file__).parents[2]
CONFIG = SimpleNamespace(
    **runpy.run_path(
        str(SKILLS_ROOT / "usw-initialize-project" / "scripts" / "init_usw.py")
    )
)


class HandoffError(ValueError):
    def __init__(self, code: str, detail: str) -> None:
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail


@dataclass(frozen=True)
class Handoff:
    status: str
    metadata: dict[str, str]
    sections: dict[str, str]


@dataclass(frozen=True)
class Router:
    operations: tuple[str, ...]


def find_project_root(start: Path) -> Path:
    """Return the exact supplied project directory."""
    start = start.expanduser().resolve()
    if not start.is_dir():
        raise HandoffError("invalid_project", f"project is not a directory: {start}")
    return start


def _enabled_root(project: Path) -> Path:
    root = find_project_root(project)
    if not CONFIG.load_config(root).handoff:
        raise HandoffError(
            "handoff_disabled",
            "handoff capability is disabled by usw.yaml; no HANDOFF.md was read or changed",
        )
    return root


LOCK_RETRY_LIMIT = 100
LOCK_RETRY_DELAY = 0.05

def load_safe_access(skills_root: Path):
    """Load the one shared safe-access module, shared across skills.

    Cached under a stable name so every skill in a process gets the same module
    object: patching or probing it in one place then holds everywhere.
    """

    name = "usw_safe_access"
    cached = sys.modules.get(name)
    if cached is not None:
        return cached
    path = skills_root / "usw-initialize-project" / "scripts" / "safe_access.py"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


SAFE_ACCESS = load_safe_access(SKILLS_ROOT)
# Names are re-exported for annotations and isinstance checks only. Behavior is
# always reached through SAFE_ACCESS so that patching it takes effect everywhere.
_SafeDirectory = SAFE_ACCESS.SafeDirectory
_DescriptorDirectory = SAFE_ACCESS.DescriptorDirectory
_PathnameDirectory = SAFE_ACCESS.PathnameDirectory


def _open_lock_file(lock_path: Path) -> int:
    flags = os.O_RDWR | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    # On Windows even exclusive creation can follow a dangling symlink.
    try:
        entry = SAFE_ACCESS.reject_link(lock_path)
    except FileNotFoundError:
        try:
            return os.open(lock_path, flags | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            # A concurrent creator won. Validate its entry before reopening.
            entry = SAFE_ACCESS.reject_link(lock_path)
    if not stat.S_ISREG(entry.st_mode):
        raise OSError("lock must be a regular file")
    return os.open(lock_path, flags)


@contextmanager
def _exclusive_lock_file(path: Path):
    """Serialize transitions where flock is unavailable.

    Locks a dedicated file rather than the state directory, which Windows cannot
    open. Retries with a bound so a stuck holder surfaces as a handoff error
    instead of hanging.
    """

    lock_path = path / ".lock"
    try:
        descriptor = _open_lock_file(lock_path)
    except OSError as error:
        raise HandoffError(
            "unsafe_handoff", f"cannot open handoff lock: {lock_path}"
        ) from error

    try:
        try:
            held = os.fstat(descriptor)
            if not stat.S_ISREG(held.st_mode) or not os.path.samestat(held, SAFE_ACCESS.reject_link(lock_path)):
                raise OSError("lock file changed")
        except OSError as error:
            raise HandoffError("unsafe_handoff", f"invalid handoff lock: {lock_path}") from error
        for attempt in range(LOCK_RETRY_LIMIT):
            try:
                msvcrt.locking(descriptor, msvcrt.LK_NBLCK, 1)
                break
            except OSError:
                if attempt == LOCK_RETRY_LIMIT - 1:
                    raise HandoffError(
                        "handoff_locked",
                        f"another process holds the handoff lock: {lock_path}",
                    )
                time.sleep(LOCK_RETRY_DELAY)
        try:
            yield
        finally:
            os.lseek(descriptor, 0, os.SEEK_SET)
            msvcrt.locking(descriptor, msvcrt.LK_UNLCK, 1)
    finally:
        os.close(descriptor)


@contextmanager
def _locked_local_directory(root: Path):
    path = root / ".usw"
    try:
        directory = SAFE_ACCESS.open_safe_directory(path)
    except FileNotFoundError as error:
        raise HandoffError(
            "missing_handoff", "run /usw-init before using handoff"
        ) from error
    except OSError as error:
        raise HandoffError(
            "unsafe_handoff", f"unsafe local state directory: {path}"
        ) from error

    try:
        if not SAFE_ACCESS.supports_descriptor_relative_access():
            with _exclusive_lock_file(path):
                yield path, directory
            return
        try:
            fcntl.flock(directory.descriptor, fcntl.LOCK_EX)
            yield path, directory
        finally:
            fcntl.flock(directory.descriptor, fcntl.LOCK_UN)
    finally:
        directory.close()


def _handoff_path(root: Path) -> Path:
    return root / ".usw" / "HANDOFF.md"


def _operation_path(root: Path, operation: str) -> Path:
    return root / ".usw" / operation_relative_path(operation)


def _operation_candidate_path(root: Path, operation: str) -> Path:
    return root / ".usw" / operation_candidate_relative_path(operation)


@contextmanager
def _opened_operation_directory(
    root: Path,
    local_directory: _SafeDirectory,
    *,
    create: bool = False,
):
    local_path = root / ".usw"
    path = local_path / "handoffs"
    try:
        directory = local_directory.child_directory("handoffs")
    except FileNotFoundError as error:
        if not create:
            raise HandoffError(
                "missing_operation_state",
                f"operation state directory is missing: {path}",
            ) from error
        try:
            local_directory.make_directory("handoffs", 0o700)
        except FileExistsError:
            pass
        try:
            directory = local_directory.child_directory("handoffs")
        except OSError as open_error:
            raise HandoffError(
                "unsafe_handoff", f"unsafe operation state directory: {path}"
            ) from open_error
    except OSError as error:
        raise HandoffError(
            "unsafe_handoff", f"unsafe operation state directory: {path}"
        ) from error
    try:
        yield path, directory
    finally:
        directory.close()


def _read_regular_at(
    directory: _SafeDirectory,
    name: str,
    path: Path,
    *,
    missing_code: str,
    missing_detail: str,
    candidate_sha256: str | None = None,
) -> str:
    try:
        if candidate_sha256 is None:
            return directory.read_text(name)
        raw = directory.read_bytes(name)
        if hashlib.sha256(raw).hexdigest() != candidate_sha256:
            raise HandoffError("stale_candidate", "candidate changed since preparation")
        return raw.decode("utf-8")
    except UnicodeDecodeError as error:
        raise HandoffError("invalid_handoff", f"invalid UTF-8: {path}") from error
    except FileNotFoundError as error:
        raise HandoffError(missing_code, missing_detail) from error
    except OSError as error:
        raise HandoffError("unsafe_handoff", f"unsafe file: {path}") from error


def _read_operation_at(
    root: Path,
    local_directory: int,
    operation: str,
) -> tuple[Path, str, Handoff]:
    path = _operation_path(root, operation)
    try:
        with _opened_operation_directory(
            root, local_directory
        ) as (_, operation_directory):
            content = _read_regular_at(
                operation_directory,
                operation_filename(operation),
                path,
                missing_code="missing_operation",
                missing_detail="registered operation document is missing",
            )
        parsed = parse_handoff(content)
        if parsed.status == "idle" or parsed.metadata.get("Operation") != operation:
            raise HandoffError(
                "invalid_operation_state",
                "operation document identity does not match its route",
            )
    except HandoffError as error:
        raise HandoffError(error.code, f"{operation} ({path}): {error.detail}") from error
    except (UnicodeError, RecursionError) as error:
        raise HandoffError("invalid_handoff", f"{operation} ({path}): invalid encoded value") from error
    return path, content, parsed


def _timestamp(value: datetime | None = None) -> str:
    return (value or datetime.now(timezone.utc)).isoformat(timespec="seconds")


def _validate_timestamp(value: str, field_name: str) -> None:
    try:
        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}"
                            r"(?:\.[0-9]{1,6})?(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])?", value):
            raise ValueError("unsupported timestamp format")
        # Python 3.10 accepts only three or six fractional digits.
        normalized = re.sub(r"\.[0-9]+", lambda part: part[0].ljust(7, "0"), value)
        parsed = datetime.fromisoformat(normalized.replace("Z", "+00:00"))
    except ValueError as error:
        raise HandoffError(
            "invalid_handoff", f"{field_name} must be ISO 8601"
        ) from error
    if parsed.tzinfo is None:
        raise HandoffError(
            "invalid_handoff", f"{field_name} must include a timezone"
        )


def _summary(value: str) -> str:
    normalized = " ".join(value.split())
    if not normalized:
        raise HandoffError("invalid_summary", "Summary must be non-empty")
    if len(normalized) <= MAX_SUMMARY_LENGTH:
        return normalized
    return normalized[: MAX_SUMMARY_LENGTH - 3].rstrip() + "..."


def _workspace_items(values: tuple[str, ...] | list[str], name: str) -> tuple[str, ...]:
    if len(values) > MAX_WORKSPACE_ITEMS:
        raise HandoffError(
            "invalid_workspace",
            f"{name} supports at most {MAX_WORKSPACE_ITEMS} values",
        )
    normalized = []
    for value in values:
        item = value.strip() if isinstance(value, str) else ""
        if (
            not item
            or len(item) > MAX_WORKSPACE_ITEM_LENGTH
            or "\n" in item
            or "\r" in item
        ):
            raise HandoffError(
                "invalid_workspace",
                f"{name} values must be non-empty bounded lines",
            )
        normalized.append(item)
    return tuple(normalized)


def _json_line(value: object) -> str:
    # Markdown is parsed with splitlines(), which also treats these as boundaries.
    return json.dumps(value, ensure_ascii=False).translate({
        0x85: r"\u0085", 0x2028: r"\u2028", 0x2029: r"\u2029",
    })


def _render_workspace(
    base_revision: str,
    expected_writes: tuple[str, ...] | list[str] = (),
    observed_changes: tuple[str, ...] | list[str] = (),
) -> str:
    if base_revision not in {"unknown", "unborn", "not-git"} and not REVISION.fullmatch(
        base_revision
    ):
        raise HandoffError("invalid_workspace", "invalid base revision")
    expected = _workspace_items(expected_writes, "Expected writes")
    observed = _workspace_items(observed_changes, "Observed changes")
    return "\n".join(
        (
            f"- Base revision: {base_revision}",
            "- Expected writes: "
            + _json_line(expected),
            "- Observed changes: "
            + _json_line(observed),
        )
    )


def _parse_workspace(content: str) -> tuple[str, tuple[str, ...], tuple[str, ...]]:
    prefixes = (
        "- Base revision: ",
        "- Expected writes: ",
        "- Observed changes: ",
    )
    lines = content.splitlines()
    if len(lines) != len(prefixes) or any(
        not line.startswith(prefix) for line, prefix in zip(lines, prefixes)
    ):
        raise HandoffError("invalid_workspace", "invalid Workspace structure")
    base_revision = lines[0][len(prefixes[0]) :]
    try:
        expected = json.loads(lines[1][len(prefixes[1]) :])
        observed = json.loads(lines[2][len(prefixes[2]) :])
    except (ValueError, RecursionError) as error:
        raise HandoffError(
            "invalid_workspace", "workspace values must be JSON arrays"
        ) from error
    if not isinstance(expected, list) or not isinstance(observed, list):
        raise HandoffError(
            "invalid_workspace", "workspace values must be JSON arrays"
        )
    rendered = _render_workspace(base_revision, expected, observed)
    if rendered != content:
        raise HandoffError("invalid_workspace", "Workspace must be canonical")
    return base_revision, tuple(expected), tuple(observed)


def _workspace_base(root: Path) -> str:
    if not (root / ".git").exists():
        return "not-git"
    environment = os.environ.copy()
    for name in (
        "GIT_DIR",
        "GIT_WORK_TREE",
        "GIT_COMMON_DIR",
        "GIT_OBJECT_DIRECTORY",
        "GIT_ALTERNATE_OBJECT_DIRECTORIES",
        "GIT_INDEX_FILE",
    ):
        environment.pop(name, None)
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "--verify", "HEAD"],
            capture_output=True,
            text=True,
            check=False,
            env=environment,
        )
    except OSError:
        return "unknown"
    revision = result.stdout.strip().lower()
    if result.returncode == 0 and REVISION.fullmatch(revision):
        return revision
    if result.returncode == 0:
        return "unknown"
    try:
        symbolic = subprocess.run(
            ["git", "-C", str(root), "symbolic-ref", "-q", "HEAD"],
            capture_output=True,
            text=True,
            check=False,
            env=environment,
        )
    except OSError:
        return "unknown"
    head = symbolic.stdout.strip()
    if symbolic.returncode != 0 or not head.startswith("refs/heads/"):
        return "unknown"
    try:
        reference = subprocess.run(
            ["git", "-C", str(root), "show-ref", "--verify", "--quiet", head],
            capture_output=True,
            text=True,
            check=False,
            env=environment,
        )
    except OSError:
        return "unknown"
    if reference.returncode == 1 and not reference.stderr.strip():
        return "unborn"
    return "unknown"


def _operation_suffix(operation: str) -> str:
    matched = OPERATION_ID.fullmatch(operation)
    if matched is None:
        raise HandoffError("invalid_operation", "invalid operation identity")
    return matched.group(1)


def operation_filename(operation: str) -> str:
    return f"{_operation_suffix(operation)}.md"


def operation_relative_path(operation: str) -> str:
    return f"handoffs/{operation_filename(operation)}"


def operation_candidate_filename(operation: str) -> str:
    return f"{_operation_suffix(operation)}.next.md"


def operation_candidate_relative_path(operation: str) -> str:
    return f"handoffs/{operation_candidate_filename(operation)}"


def render_router(operations: tuple[str, ...] | list[str] = ()) -> str:
    normalized = tuple(sorted(operations))
    if len(normalized) != len(set(normalized)):
        raise HandoffError("invalid_router", "duplicate operation identity")
    for operation in normalized:
        _operation_suffix(operation)
    body = (
        [ROUTER_EMPTY]
        if not normalized
        else [
            f"- `{operation}` -> `{operation_relative_path(operation)}`"
            for operation in normalized
        ]
    )
    return "\n".join((ROUTER_HEADER, "", "## Operations", "", *body, ""))


def render_readable_router(
    operations: tuple[dict[str, str], ...] | list[dict[str, str]] = (),
) -> str:
    normalized = tuple(sorted(operations, key=lambda item: item["operation"]))
    identities = tuple(item["operation"] for item in normalized)
    if len(identities) != len(set(identities)):
        raise HandoffError("invalid_router", "duplicate operation identity")
    body = [
        ROUTER_TABLE_HEADER,
        ROUTER_TABLE_SEPARATOR,
    ]
    if not normalized:
        body.append(ROUTER_TABLE_EMPTY)
    for item in normalized:
        operation = item["operation"]
        suffix = _operation_suffix(operation)
        summary = item["summary"].replace("\\", "\\\\").replace("|", "\\|")
        path = operation_relative_path(operation)
        body.append(
            f"| {summary} | `{item['flow']}` | `{item['status']}` | "
            f"[`{suffix[:8]}…`]({path}) | `{item['updated']}` |"
        )
    return "\n".join(
        (
            ROUTER_HEADER,
            "",
            "## Operations",
            "",
            *body,
            "",
            "## Cleanup",
            "",
            ROUTER_CLEANUP,
            "",
            f"Remove all terminal operations: {ROUTER_CLEANUP_ALL}",
            "",
            f"Remove one operation: {ROUTER_CLEANUP_ONE}",
            "",
        )
    )


def _parse_route_entries(entries: list[str]) -> Router:
    if entries == [ROUTER_EMPTY]:
        return Router(())
    if not entries or ROUTER_EMPTY in entries:
        raise HandoffError("invalid_router", "invalid HANDOFF router entries")
    operations: list[str] = []
    for line in entries:
        matched = ROUTER_ENTRY.fullmatch(line)
        if matched is None or matched.group(2) != matched.group(3):
            raise HandoffError("invalid_router", "invalid HANDOFF router entry")
        operations.append(matched.group(1))
    if operations != sorted(operations):
        raise HandoffError("invalid_router", "router entries must be sorted")
    if len(operations) != len(set(operations)):
        raise HandoffError("invalid_router", "duplicate operation identity")
    return Router(tuple(operations))


def _parse_table_entries(entries: list[str]) -> Router:
    if entries == [ROUTER_TABLE_EMPTY]:
        return Router(())
    operations = []
    for line in entries:
        matched = ROUTER_TABLE_ENTRY.fullmatch(line)
        if matched is None or matched.group(1) != matched.group(2)[:8]:
            raise HandoffError("invalid_router", "invalid HANDOFF table row")
        operations.append(f"usw-operation:{matched.group(2)}")
    if not operations or operations != sorted(operations):
        raise HandoffError("invalid_router", "router rows must be non-empty and sorted")
    if len(operations) != len(set(operations)):
        raise HandoffError("invalid_router", "duplicate operation identity")
    return Router(tuple(operations))


def parse_router(content: str) -> Router:
    lines = content.splitlines()
    if len(lines) < 5 or lines[:4] != [ROUTER_HEADER, "", "## Operations", ""]:
        raise HandoffError("invalid_router", "invalid HANDOFF router structure")
    if lines[4] == ROUTER_TABLE_HEADER and ROUTER_DATA_START not in lines:
        try:
            cleanup_index = lines.index("## Cleanup")
        except ValueError as error:
            raise HandoffError(
                "invalid_router", "invalid HANDOFF router structure"
            ) from error
        expected_cleanup = [
            "## Cleanup",
            "",
            ROUTER_CLEANUP,
            "",
            f"Remove all terminal operations: {ROUTER_CLEANUP_ALL}",
            "",
            f"Remove one operation: {ROUTER_CLEANUP_ONE}",
        ]
        if (
            len(lines) < 13
            or lines[5] != ROUTER_TABLE_SEPARATOR
            or lines[cleanup_index - 1] != ""
            or lines[cleanup_index:] != expected_cleanup
        ):
            raise HandoffError("invalid_router", "invalid HANDOFF router structure")
        return _parse_table_entries(lines[6 : cleanup_index - 1])
    if ROUTER_DATA_START not in lines:
        if "## Routes" in lines and "## Cleanup" in lines:
            routes_index = lines.index("## Routes")
            cleanup_index = lines.index("## Cleanup")
            if (
                cleanup_index <= routes_index + 2
                or lines[routes_index + 1] != ""
                or lines[cleanup_index - 1] != ""
            ):
                raise HandoffError(
                    "invalid_router", "invalid HANDOFF router structure"
                )
            return _parse_route_entries(
                lines[routes_index + 2 : cleanup_index - 1]
            )
        if any(line.startswith(("# ", "## ")) for line in lines[4:]):
            raise HandoffError("invalid_router", "invalid HANDOFF router structure")
        return _parse_route_entries(lines[4:])

    try:
        routes_index = lines.index(ROUTER_DATA_START)
        routes_end = lines.index(ROUTER_DATA_END)
        cleanup_index = lines.index("## Cleanup")
    except ValueError as error:
        raise HandoffError(
            "invalid_router", "invalid HANDOFF router structure"
        ) from error
    cleanup = lines[cleanup_index:]
    expected_cleanup = [
        "## Cleanup",
        "",
        ROUTER_CLEANUP,
        "",
        f"Remove all terminal operations: {ROUTER_CLEANUP_ALL}",
        "",
        f"Remove one operation: {ROUTER_CLEANUP_ONE}",
    ]
    if (
        routes_index < 5
        or routes_end <= routes_index + 1
        or cleanup_index != routes_end + 1
        or lines[routes_index - 1] != ""
        or cleanup != expected_cleanup
    ):
        raise HandoffError("invalid_router", "invalid HANDOFF router structure")
    return _parse_route_entries(lines[routes_index + 1 : routes_end])


def validate_router(content: str) -> tuple[str, ...]:
    return parse_router(content).operations


def _metadata(lines: list[str]) -> dict[str, str]:
    result: dict[str, str] = {}
    for line in lines[1:]:
        if line.startswith("## "):
            break
        if not line.strip():
            continue
        if not line.startswith("- ") or ": " not in line:
            raise HandoffError("invalid_handoff", "invalid metadata line")
        key, value = line[2:].split(": ", 1)
        if key in result or not value.strip():
            raise HandoffError("invalid_handoff", f"invalid metadata field: {key}")
        result[key] = value.strip()
    return result


def _sections(lines: list[str]) -> tuple[list[str], dict[str, str]]:
    order: list[str] = []
    values: dict[str, list[str]] = {}
    current: str | None = None
    for line in lines:
        if line.startswith("## "):
            current = line[3:].strip()
            if current in values:
                raise HandoffError("invalid_handoff", f"duplicate section: {current}")
            order.append(current)
            values[current] = []
        elif current is not None:
            values[current].append(line)
    return order, {
        name: "\n".join(content).strip() for name, content in values.items()
    }


def _operation_id(
    origin: str, flow_identity: str, input_digest: str, invocation: str
) -> str:
    source = "\0".join(
        (origin, flow_identity, input_digest, invocation)
    ).encode("utf-8")
    return f"usw-operation:{hashlib.sha256(source).hexdigest()}"


def parse_handoff(content: str) -> Handoff:
    lines = content.splitlines()
    if not lines or lines[0] != "# Developer Handoff":
        raise HandoffError(
            "invalid_handoff", "expected '# Developer Handoff' as first line"
        )
    if any(line.startswith("# ") for line in lines[1:]):
        raise HandoffError("invalid_handoff", "multiple top-level headings")

    metadata = _metadata(lines)
    if not {"Updated", "Status"} <= set(metadata):
        raise HandoffError("invalid_handoff", "missing Updated or Status")
    _validate_timestamp(metadata["Updated"], "Updated")
    status = metadata["Status"]
    order, sections = _sections(lines)

    if status not in NON_IDLE_STATUSES:
        raise HandoffError("invalid_handoff", f"unsupported status: {status}")
    if set(metadata) != METADATA_FIELDS:
        raise HandoffError("invalid_handoff", "invalid active metadata fields")
    if metadata["Summary"] != _summary(metadata["Summary"]):
        raise HandoffError("invalid_handoff", "Summary must be canonical")
    if metadata["Started"] != "unknown":
        _validate_timestamp(metadata["Started"], "Started")
    if not FLOW_NAME.fullmatch(metadata["Flow"]):
        raise HandoffError("invalid_handoff", "unsafe flow name")
    if metadata["Origin"] not in {"local", "shared"}:
        raise HandoffError("invalid_handoff", "invalid flow origin")
    identity = FLOW_IDENTITY.fullmatch(metadata["Flow identity"])
    if identity is None or identity.group(1) != metadata["Origin"]:
        raise HandoffError("invalid_handoff", "invalid flow identity")
    if not DIGEST.fullmatch(metadata["Input digest"]):
        raise HandoffError("invalid_handoff", "invalid input digest")
    if not INVOCATION.fullmatch(metadata["Invocation"]):
        raise HandoffError("invalid_handoff", "invalid invocation token")
    expected_operation = _operation_id(
        metadata["Origin"],
        metadata["Flow identity"],
        metadata["Input digest"],
        metadata["Invocation"],
    )
    if metadata["Operation"] != expected_operation:
        raise HandoffError("invalid_handoff", "operation identity does not match")
    expected_sections = SECTIONS
    if order != list(expected_sections) or any(
        not sections[name] for name in expected_sections
    ):
        raise HandoffError("invalid_handoff", "invalid active sections")
    try:
        exact_input = json.loads(sections["Input"])
    except (ValueError, RecursionError) as error:
        raise HandoffError(
            "invalid_handoff", "Input must be one JSON string"
        ) from error
    if not isinstance(exact_input, str) or not exact_input.strip():
        raise HandoffError("invalid_handoff", "Input must be a non-empty JSON string")
    exact_input_digest = (
        f"sha256:{hashlib.sha256(exact_input.encode('utf-8')).hexdigest()}"
    )
    if metadata["Input digest"] != exact_input_digest:
        raise HandoffError("invalid_handoff", "Input does not match input digest")
    if len(sections["Next action"].splitlines()) != 1:
        raise HandoffError("invalid_handoff", "Next action must be one line")
    _parse_workspace(sections["Workspace"])
    return Handoff(status, metadata, sections)


def validate_handoff(content: str) -> str:
    return parse_handoff(content).status


def _render_active(
    *,
    metadata: dict[str, str],
    sections: dict[str, str],
) -> str:
    for name, value in sections.items():
        if any(line.startswith(("# ", "## ")) for line in value.splitlines()):
            raise HandoffError(
                "invalid_handoff", f"{name} contains a reserved Markdown heading"
            )
    lines = ["# Developer Handoff", ""]
    for key in (
        "Summary",
        "Started",
        "Updated",
        "Status",
        "Operation",
        "Invocation",
        "Flow",
        "Origin",
        "Flow identity",
        "Input digest",
    ):
        lines.append(f"- {key}: {metadata[key]}")
    for name in SECTIONS:
        lines.extend(("", f"## {name}", "", sections[name]))
    return "\n".join(lines) + "\n"


def render_begin(
    flow_name: str,
    origin: str,
    flow_identity: str,
    user_input: str,
    *,
    summary: str | None = None,
    base_revision: str = "not-git",
    expected_writes: tuple[str, ...] = (),
    updated_at: datetime | None = None,
) -> str:
    if not user_input.strip():
        raise HandoffError("invalid_input", "input must be non-empty")
    input_digest = f"sha256:{hashlib.sha256(user_input.encode('utf-8')).hexdigest()}"
    invocation = secrets.token_hex(16)
    timestamp = _timestamp(updated_at)
    metadata = {
        "Summary": _summary(summary if summary is not None else user_input),
        "Started": timestamp,
        "Updated": timestamp,
        "Status": "in_progress",
        "Operation": _operation_id(
            origin, flow_identity, input_digest, invocation
        ),
        "Invocation": invocation,
        "Flow": flow_name,
        "Origin": origin,
        "Flow identity": flow_identity,
        "Input digest": input_digest,
    }
    sections = {
        "Input": _json_line(user_input),
        "Done": "Nothing yet.",
        "Current position": "Before model execution.",
        "Next action": "Execute the loaded Markdown flow.",
        "Blocker": "None.",
        "Checks": "- not-run",
        "References": "- None.",
        "Workspace": _render_workspace(base_revision, expected_writes),
    }
    content = _render_active(metadata=metadata, sections=sections)
    parse_handoff(content)
    return content


def _discard_unpublished(directory, name: str, owned: os.stat_result, cause: BaseException) -> None:
    try:
        if not os.path.samestat(owned, directory.entry_info(name)):
            raise OSError("file was replaced")
        directory.unlink(name)
    except FileNotFoundError:
        pass
    except OSError as cleanup:
        raise OSError(f"{cause}. Cannot remove unpublished file {directory.path / name}: {cleanup}") from cause


def _atomic_write(
    directory: _SafeDirectory,
    path: Path,
    content: str,
    *,
    validator=parse_handoff,
) -> None:
    validator(content)
    temporary = f".{path.name}.{secrets.token_hex(8)}.tmp"
    owned = directory.write_exclusive(temporary, content, 0o600)
    try:
        if not os.path.samestat(owned, directory.entry_info(temporary)):
            raise HandoffError("write_verification", f"staging file changed: {directory.path / temporary}")
        directory.replace(temporary, path.name)
    except BaseException as error:
        _discard_unpublished(directory, temporary, owned, error)
        raise
    directory.sync()
    saved = _read_regular_at(
        directory,
        path.name,
        path,
        missing_code="missing_handoff",
        missing_detail="HANDOFF disappeared after write",
    )
    validator(saved)
    if saved != content:
        raise HandoffError(
            "write_verification",
            "HANDOFF changed before exact readback verification",
        )


def _read_handoff_content_locked(
    root: Path, state_directory: int
) -> tuple[Path, str]:
    path = _handoff_path(root)
    content = _read_regular_at(
        state_directory,
        path.name,
        path,
        missing_code="missing_handoff",
        missing_detail="run /usw-init before using handoff",
    )
    return path, content


def _install_operation_document(
    operation_directory: _SafeDirectory,
    path: Path,
    content: str,
) -> os.stat_result:
    name = path.name
    try:
        owned = operation_directory.write_exclusive(name, content, 0o600)
    except FileExistsError as error:
        raise HandoffError(
            "operation_collision",
            f"operation document already exists: {path}",
        ) from error
    try:
        operation_directory.sync()
        saved = _read_regular_at(
            operation_directory,
            name,
            path,
            missing_code="missing_operation",
            missing_detail=f"operation document disappeared: {path}",
        )
        parse_handoff(saved)
        if saved != content or not os.path.samestat(owned, operation_directory.entry_info(name)):
            raise HandoffError(
                "write_verification",
                "operation document changed before exact readback verification",
            )
        return owned
    except BaseException as error:
        _discard_unpublished(operation_directory, name, owned, error)
        raise


def _read_router_locked(
    root: Path, state_directory: int
) -> tuple[Path, Router, str]:
    path, content = _read_handoff_content_locked(root, state_directory)
    return path, parse_router(content), content


def _registered_operation_locked(
    root: Path,
    state_directory: int,
    operation: str,
) -> tuple[Path, Router, Path, str, Handoff]:
    _operation_suffix(operation)
    router_path, router, _ = _read_router_locked(root, state_directory)
    if operation not in router.operations:
        raise HandoffError(
            "stale_operation",
            f"operation is not registered: {operation}",
        )
    operation_path, content, current = _read_operation_at(
        root, state_directory, operation
    )
    return router_path, router, operation_path, content, current


def _write_operation_at(
    root: Path,
    state_directory: int,
    operation: str,
    content: str,
) -> Path:
    path = _operation_path(root, operation)
    parsed = parse_handoff(content)
    if parsed.status == "idle" or parsed.metadata.get("Operation") != operation:
        raise HandoffError(
            "invalid_operation_state",
            "operation document identity does not match its route",
        )
    with _opened_operation_directory(
        root, state_directory
    ) as (_, operation_directory):
        _atomic_write(
            operation_directory,
            path,
            content,
            validator=parse_handoff,
        )
    return path


def _operation_summaries_locked(
    root: Path,
    state_directory: int,
    router: Router,
    *,
    replacement: Handoff | None = None,
) -> tuple[dict[str, str], ...]:
    summaries = []
    for operation in router.operations:
        if replacement is not None and replacement.metadata["Operation"] == operation:
            path, current = _operation_path(root, operation), replacement
        else:
            path, _, current = _read_operation_at(root, state_directory, operation)
        summaries.append(
            {
                "operation": operation,
                "flow": current.metadata["Flow"],
                "status": current.status,
                "summary": current.metadata["Summary"],
                "started": current.metadata["Started"],
                "updated": current.metadata["Updated"],
                "path": str(path),
            }
        )
    return tuple(summaries)


def _write_readable_router_locked(
    root: Path,
    state_directory: int,
    path: Path,
    router: Router,
    *,
    summaries: tuple[dict[str, str], ...] | None = None,
) -> str:
    if summaries is None:
        summaries = _operation_summaries_locked(root, state_directory, router)
    candidate = render_readable_router(summaries)
    _atomic_write(
        state_directory,
        path,
        candidate,
        validator=parse_router,
    )
    return candidate


def discover_handoffs(
    project: Path,
) -> tuple[Path, str, tuple[dict[str, str], ...]]:
    root = _enabled_root(project)
    with _locked_local_directory(root) as (_, directory):
        path, router, content = _read_router_locked(root, directory)
        summaries = _operation_summaries_locked(root, directory, router)
        readable = render_readable_router(summaries)
        if content != readable:
            _atomic_write(
                directory,
                path,
                readable,
                validator=parse_router,
            )
            content = readable
        return path, content, summaries


def assert_current_handoff(project: Path, operation: str) -> Path:
    root = _enabled_root(project)
    _operation_suffix(operation)
    with _locked_local_directory(root) as (_, directory):
        router_path, content = _read_handoff_content_locked(root, directory)
        router = parse_router(content)
        if operation not in router.operations:
            raise HandoffError(
                "inactive_parent",
                f"parent operation is not registered: {operation}",
            )
        operation_path, _, current = _read_operation_at(
            root, directory, operation
        )
        if current.status not in RECOVERABLE_STATUSES:
            raise HandoffError(
                "inactive_parent",
                f"parent operation is not recoverable: {current.status}",
            )
        if not router_path.is_file():
            raise HandoffError(
                "inactive_parent", "HANDOFF router disappeared during verification"
            )
        return operation_path


def read_handoff(
    project: Path,
    operation: str | None = None,
) -> tuple[Path, str, str]:
    root = _enabled_root(project)
    with _locked_local_directory(root) as (_, directory):
        path, router, content = _read_router_locked(root, directory)
        if operation is not None:
            _, _, operation_path, operation_content, current = (
                _registered_operation_locked(root, directory, operation)
            )
            return operation_path, operation_content, current.status
        if not router.operations:
            return path, content, "idle"
        if len(router.operations) > 1:
            raise HandoffError(
                "operation_selection_required",
                "multiple operations are registered; select one from Show",
            )
        operation = router.operations[0]
        operation_path, operation_content, current = _read_operation_at(
            root, directory, operation
        )
        return operation_path, operation_content, current.status


def begin_handoff(
    project: Path,
    flow_name: str,
    origin: str,
    flow_identity: str,
    user_input: str,
    *,
    summary: str | None = None,
    expected_writes: tuple[str, ...] = (),
) -> tuple[Path, str]:
    root = _enabled_root(project)
    with _locked_local_directory(root) as (_, directory):
        router_path, router, _ = _read_router_locked(root, directory)
        candidate = render_begin(
            flow_name,
            origin,
            flow_identity,
            user_input,
            summary=summary,
            base_revision=_workspace_base(root),
            expected_writes=expected_writes,
        )
        operation = parse_handoff(candidate).metadata["Operation"]
        if operation in router.operations:
            raise HandoffError(
                "operation_collision", "operation identity is already registered"
            )
        operation_path = _operation_path(root, operation)
        created = None
        try:
            with _opened_operation_directory(
                root, directory, create=True
            ) as (_, operation_directory):
                created = _install_operation_document(
                    operation_directory,
                    operation_path,
                    candidate,
                )
            _write_readable_router_locked(
                root,
                directory,
                router_path,
                Router(tuple(sorted((*router.operations, operation)))),
            )
        except BaseException as error:
            if created is not None:
                try:
                    _, actual_router, _ = _read_router_locked(root, directory)
                except Exception as check_error:
                    # A failed check cannot rule out an already published route.
                    raise OSError(
                        f"{error}. Publication unknown, preserved {operation_path}: {check_error}"
                    ) from error
                if operation not in actual_router.operations:
                    try:
                        with _opened_operation_directory(
                            root, directory
                        ) as (_, operation_directory):
                            _discard_unpublished(operation_directory, operation_path.name, created, error)
                            operation_directory.sync()
                    except (HandoffError, OSError) as cleanup:
                        raise OSError(
                            f"{error}. Cannot confirm cleanup of {operation_path}: {cleanup}"
                        ) from error
            raise
        return operation_path, operation


def outcome_handoff(
    project: Path,
    status: str,
    *,
    operation: str,
    done: str,
    position: str,
    next_action: str,
    blocker: str,
    checks: tuple[str, ...] = (),
    references: tuple[str, ...] = (),
    observed_changes: tuple[str, ...] = (),
) -> Path:
    if status not in OUTCOME_STATUSES:
        raise HandoffError("invalid_transition", f"invalid outcome status: {status}")
    root = _enabled_root(project)
    with _locked_local_directory(root) as (_, directory):
        router_path, router, path, _, current = _registered_operation_locked(
            root, directory, operation
        )
        if current.status not in RECOVERABLE_STATUSES:
            raise HandoffError(
                "invalid_transition", f"cannot update terminal status: {current.status}"
            )
        values = (done, position, next_action, blocker)
        if any(not value.strip() for value in values) or len(next_action.splitlines()) != 1:
            raise HandoffError("invalid_outcome", "outcome fields must be non-empty")
        metadata = dict(current.metadata)
        metadata["Updated"] = _timestamp()
        metadata["Status"] = status
        sections = dict(current.sections)
        base_revision, expected_writes, _ = _parse_workspace(
            sections["Workspace"]
        )
        sections.update(
            {
                "Done": done.strip(),
                "Current position": position.strip(),
                "Next action": next_action.strip(),
                "Blocker": blocker.strip(),
                "Checks": "\n".join(f"- {value}" for value in checks) or "- not-run",
                "References": (
                    "\n".join(f"- {value}" for value in references) or "- None."
                ),
                "Workspace": _render_workspace(
                    base_revision,
                    expected_writes,
                    observed_changes,
                ),
            }
        )
        candidate = _render_active(metadata=metadata, sections=sections)
        summaries = _operation_summaries_locked(
            root, directory, router, replacement=parse_handoff(candidate)
        )
        result = _write_operation_at(
            root, directory, operation, candidate
        )
        _write_readable_router_locked(
            root, directory, router_path, router, summaries=summaries
        )
        return result


def _document_sha256(content: str) -> str:
    # SafeDirectory decodes UTF-8 bytes directly, without newline conversion.
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def save_handoff(
    project: Path,
    operation: str,
    candidate: Path,
    *,
    base_sha256: str | None = None,
    candidate_sha256: str | None = None,
) -> tuple[Path, str]:
    root = _enabled_root(project)
    _operation_suffix(operation)
    candidate = Path(os.path.abspath(candidate))
    candidate = Path(os.path.realpath(candidate.parent)) / candidate.name
    expected = _operation_candidate_path(root, operation)
    if candidate != expected:
        raise HandoffError(
            "invalid_candidate", f"candidate must be {expected}"
        )
    with _locked_local_directory(root) as (_, directory):
        router_path, router, target, base, current = _registered_operation_locked(
            root, directory, operation
        )
        if not base_sha256 or not candidate_sha256:
            raise HandoffError("missing_save_version", "save requires both SHA-256 digests")
        if _document_sha256(base) != base_sha256:
            raise HandoffError("stale_operation", "operation changed since Show")
        with _opened_operation_directory(
            root, directory
        ) as (_, operation_directory):
            content = _read_regular_at(
                operation_directory,
                candidate.name,
                candidate,
                missing_code="missing_candidate",
                missing_detail=f"candidate is missing: {candidate}",
                candidate_sha256=candidate_sha256,
            )
        parsed = parse_handoff(content)
        if current.status not in RECOVERABLE_STATUSES:
            raise HandoffError(
                "invalid_transition", "terminal HANDOFF is inspect-or-finish only"
            )
        if parsed.metadata["Operation"] != current.metadata["Operation"]:
            raise HandoffError(
                "stale_operation", "save cannot change operation identity"
            )
        immutable = (
            "Invocation",
            "Flow",
            "Origin",
            "Flow identity",
            "Input digest",
        )
        if any(
            parsed.metadata[name] != current.metadata[name] for name in immutable
        ):
            raise HandoffError(
                "invalid_transition",
                "save cannot change immutable operation context",
            )
        parsed_base, parsed_expected, _ = _parse_workspace(
            parsed.sections["Workspace"]
        )
        current_base, current_expected, _ = _parse_workspace(
            current.sections["Workspace"]
        )
        immutable_recovery_changed = (
            parsed.metadata["Started"] != current.metadata["Started"]
            or parsed_base != current_base
            or parsed_expected != current_expected
        )
        if immutable_recovery_changed:
            raise HandoffError(
                "invalid_transition",
                "save cannot change or invent immutable recovery context",
            )
        metadata = dict(parsed.metadata)
        metadata["Updated"] = _timestamp()
        content = _render_active(metadata=metadata, sections=parsed.sections)
        summaries = _operation_summaries_locked(
            root, directory, router, replacement=parse_handoff(content)
        )
        _write_operation_at(root, directory, operation, content)
        _write_readable_router_locked(
            root, directory, router_path, router, summaries=summaries
        )
        with _opened_operation_directory(
            root, directory
        ) as (_, operation_directory):
            # A different client may have prepared another draft during publication.
            try:
                pending = operation_directory.read_bytes(candidate.name)
            except FileNotFoundError:
                return target, parsed.status
            if hashlib.sha256(pending).hexdigest() == candidate_sha256:
                operation_directory.unlink(candidate.name)
                operation_directory.sync()
        return target, parsed.status


class PartialCleanup(OSError):
    """The routes were removed, but some files may still exist."""

    def __init__(self, error: Exception, selected: tuple[str, ...], confirmed: int):
        super().__init__(str(error))
        self.report = {
            "unregistered_operations": selected,
            "removed_operations": selected[:confirmed],
            "unconfirmed_operations": selected[confirmed:],
        }


def _unregister_and_remove(root: Path, directory, path: Path, router: Router, selected: tuple[str, ...]) -> None:
    remaining = Router(tuple(op for op in router.operations if op not in selected))
    try:
        _write_readable_router_locked(root, directory, path, remaining)
    except (OSError, HandoffError) as error:
        try:
            _, actual, _ = _read_router_locked(root, directory)
        except (OSError, HandoffError) as check_error:
            raise OSError(f"{error}. Unregistration unknown for {selected}: {check_error}") from error
        if actual == remaining:
            raise PartialCleanup(error, selected, 0) from error
        raise
    confirmed = 0
    try:
        with _opened_operation_directory(root, directory) as (_, documents):
            for operation in selected:
                for name in (operation_candidate_filename(operation), operation_filename(operation)):
                    try:
                        documents.unlink(name)
                    except FileNotFoundError:
                        pass
                documents.sync()
                confirmed += 1
    except (OSError, HandoffError) as error:
        raise PartialCleanup(error, selected, confirmed) from error


def finish_handoff(
    project: Path,
    operation: str | None = None,
) -> Path:
    return _finish_operation(project, operation)[0]


def _finish_operation(project: Path, operation: str | None) -> tuple[Path, tuple[str, ...]]:
    root = _enabled_root(project)
    with _locked_local_directory(root) as (_, directory):
        path, router, _ = _read_router_locked(root, directory)
        if operation is None:
            if not router.operations:
                return path, ()
            if len(router.operations) > 1:
                raise HandoffError(
                    "operation_selection_required",
                    "multiple operations are registered; select one from Show",
                )
            operation = router.operations[0]
        _registered_operation_locked(root, directory, operation)

        _unregister_and_remove(root, directory, path, router, (operation,))
        return path, (operation,)


def cleanup_handoffs(
    project: Path, *, all_operations: bool = False
) -> tuple[Path, tuple[str, ...]]:
    root = _enabled_root(project)
    with _locked_local_directory(root) as (_, directory):
        path, router, _ = _read_router_locked(root, directory)
        selected: list[str] = []
        for operation in router.operations:
            _, _, current = _read_operation_at(root, directory, operation)
            if all_operations or current.status in TERMINAL_STATUSES:
                selected.append(operation)
        if not selected:
            _write_readable_router_locked(
                root, directory, path, router
            )
            return path, ()

        removed = tuple(selected)
        _unregister_and_remove(root, directory, path, router, removed)
        return path, removed


def _print(value: object) -> None:
    print(json.dumps(value, sort_keys=True))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Manage routed USW handoff")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("show", "resume"):
        command = commands.add_parser(name)
        command.add_argument("project", nargs="?", default=".", type=Path)
        command.add_argument("operation", nargs="?")
    finish = commands.add_parser("finish")
    finish.add_argument("project", nargs="?", default=".", type=Path)
    finish.add_argument("operation", nargs="?")
    cleanup = commands.add_parser("cleanup", allow_abbrev=False)
    cleanup.add_argument("project", nargs="?", default=".", type=Path)
    cleanup.add_argument("--all", dest="all_operations", action="store_true")
    save = commands.add_parser("save", allow_abbrev=False)
    save.add_argument("project", type=Path)
    save.add_argument("operation")
    save.add_argument("candidate", type=Path)
    save.add_argument("--base-sha256", required=True)
    save.add_argument("--candidate-sha256", required=True)
    begin = commands.add_parser("begin", allow_abbrev=False)
    begin.add_argument("project", type=Path)
    begin.add_argument("flow")
    begin.add_argument("origin", choices=("local", "shared"))
    begin.add_argument("flow_identity")
    begin.add_argument("input", nargs="?")
    begin.add_argument("--input-stdin", action="store_true")
    begin.add_argument("--summary")
    begin.add_argument("--expected-write", action="append", default=[])
    outcome = commands.add_parser("outcome")
    outcome.add_argument("project", type=Path)
    outcome.add_argument("status", choices=sorted(OUTCOME_STATUSES))
    outcome.add_argument("--operation", required=True)
    outcome.add_argument("--done", action="append", required=True)
    outcome.add_argument("--position", required=True)
    outcome.add_argument("--next-action", required=True)
    outcome.add_argument("--blocker", required=True)
    outcome.add_argument("--check", action="append", default=[])
    outcome.add_argument("--reference", action="append", default=[])
    outcome.add_argument("--observed-change", action="append", default=[])
    assert_current = commands.add_parser("assert-current")
    assert_current.add_argument("project", type=Path)
    assert_current.add_argument("operation")
    args = parser.parse_args(argv)

    try:
        if args.command in {"show", "resume"}:
            if args.operation is None:
                router_path, router_content, operations = (
                    discover_handoffs(args.project)
                )
                if len(operations) != 1:
                    _print(
                        {
                            "path": str(router_path),
                            "status": (
                                "idle"
                                if not operations
                                else "selection_required"
                            ),
                            "recovery_only": bool(operations),
                            "operations": operations,
                            "content": router_content,
                        }
                    )
                    return 0
                selected = (
                    operations[0]["operation"] if operations else None
                )
            else:
                selected = args.operation
            path, content, status = read_handoff(
                args.project, selected
            )
            _print(
                {
                    "path": str(path),
                    "status": status,
                    "recovery_only": status != "idle",
                    "content": content,
                    "document_sha256": _document_sha256(content),
                }
            )
        elif args.command == "finish":
            path, removed = _finish_operation(args.project, args.operation)
            _print({"path": str(path), "status": "finished", "removed_operations": removed})
        elif args.command == "cleanup":
            path, removed = cleanup_handoffs(
                args.project, all_operations=args.all_operations
            )
            _print(
                {
                    "path": str(path),
                    "status": "cleaned",
                    "removed_operations": removed,
                }
            )
        elif args.command == "save":
            path, status = save_handoff(
                args.project, args.operation, args.candidate,
                base_sha256=args.base_sha256, candidate_sha256=args.candidate_sha256,
            )
            _print({"path": str(path), "status": status})
        elif args.command == "begin":
            if args.input_stdin == (args.input is not None):
                raise HandoffError("invalid_input", "provide either input or --input-stdin")
            value = args.input
            if args.input_stdin:
                try:
                    value = sys.stdin.buffer.read().decode("utf-8")
                except UnicodeDecodeError as error:
                    raise HandoffError("invalid_input", "input must be valid UTF-8") from error
            if not value.strip():
                raise HandoffError("empty_input", "input must not be empty")
            path, operation = begin_handoff(
                args.project,
                args.flow,
                args.origin,
                args.flow_identity,
                value,
                summary=args.summary,
                expected_writes=tuple(args.expected_write),
            )
            _print(
                {
                    "path": str(path),
                    "status": "in_progress",
                    "operation": operation,
                }
            )
        elif args.command == "assert-current":
            _print(
                {
                    "path": str(
                        assert_current_handoff(
                            args.project, args.operation
                        )
                    ),
                    "status": "current",
                    "operation": args.operation,
                }
            )
        else:
            if any(not fact.strip() for fact in args.done):
                raise HandoffError("invalid_outcome", "outcome fields must be non-empty")
            path = outcome_handoff(
                args.project,
                args.status,
                operation=args.operation,
                done="\n\n".join(args.done),
                position=args.position,
                next_action=args.next_action,
                blocker=args.blocker,
                checks=tuple(args.check),
                references=tuple(args.reference),
                observed_changes=tuple(args.observed_change),
            )
            _print({"path": str(path), "status": args.status})
        return 0
    except PartialCleanup as error:
        print(json.dumps({"error": "partial_cleanup", "detail": str(error), **error.report}), file=sys.stderr)
        return 2
    except (HandoffError, OSError) as error:
        code = error.code if isinstance(error, (HandoffError, CONFIG.ConfigError)) else "handoff_io_error"
        detail = error.detail if isinstance(error, HandoffError) else str(error)
        print(
            json.dumps({"error": code, "detail": detail}),
            file=sys.stderr,
        )
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
