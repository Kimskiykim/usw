#!/usr/bin/env python3
"""Initialize the configured USW workspace without overwriting project files."""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import stat
import sys
import unicodedata
from contextlib import ExitStack, closing, contextmanager
from pathlib import Path, PureWindowsPath
from typing import NamedTuple


LOCAL_STATE_IGNORE_CONTENT = "*\n"
TEMPLATE_ROOT = Path(__file__).parents[1] / "templates"
CONFIG_FILE_NAME = "usw.yaml"
SUPPORTED_SCHEMA_VERSION = 1
DEFAULT_SPECIALIZED_ROOTS = {
    "flows": "usw/flows",
    "reviews": "usw/reviews",
}
FLOW_EXAMPLE_PATHS = (
    "chat-review.md",
    "dev-test.md",
    "plan-small-steps.md",
    "refine-intent.md",
)
FLOW_EXAMPLE_README = "README.md"


def _load_safe_access():
    """Share the packaged module with the runner and handoff helper."""
    name = "usw_safe_access"
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name("safe_access.py"))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        sys.modules[name] = module
    return sys.modules[name]


SAFE_ACCESS = _load_safe_access()


class ConfigError(OSError):
    """A configuration error with a stable machine-readable code."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(f"{code}: {message}")
        self.code = code


class WorkspaceConfig(NamedTuple):
    """Resolved v1 workspace configuration."""

    schema_version: int
    artifact_root: str
    flow_root: str
    review_root: str
    handoff: bool
    raw_content: str | None = None

    @property
    def managed_roots(self) -> dict[str, str]:
        return {
            "artifacts": self.artifact_root,
            "flows": self.flow_root,
            "reviews": self.review_root,
        }


def default_config() -> WorkspaceConfig:
    """Return deterministic v1 defaults."""
    return WorkspaceConfig(
        schema_version=SUPPORTED_SCHEMA_VERSION,
        artifact_root="usw",
        flow_root=DEFAULT_SPECIALIZED_ROOTS["flows"],
        review_root=DEFAULT_SPECIALIZED_ROOTS["reviews"],
        handoff=True,
    )


def render_default_config() -> str:
    """Render the canonical standalone v1 configuration."""
    return read_template("usw.yaml")


def _quoted_token(text: str, line: int) -> tuple[str, str]:
    """Decode one quoted key or value and return the unconsumed suffix."""
    error = ConfigError("invalid_config", f"invalid quoted string at line {line}")
    if text.startswith("'"):
        match = re.match(r"'((?:[^']|'')*)'", text)
        if not match:
            raise error
        token, end = match[1].replace("''", "'"), match.end()
    else:
        try:
            token, end = json.JSONDecoder().raw_decode(text)
        except json.JSONDecodeError as cause:
            raise error from cause
    if re.search(r"[\x00-\x1f\ud800-\udfff]", token):
        raise error
    return token, text[end:]


def _parse_yaml_mapping(content: str) -> dict[str, object]:
    """Parse the small mapping-only YAML subset used by usw.yaml v1."""
    root: dict[str, object] = {}
    stack: list[tuple[int, dict[str, object]]] = [(-1, root)]
    scalar_indent: int | None = None
    lines = re.split(r"\r\n?|\n", content.removeprefix("\ufeff"))
    for line_number, source_line in enumerate(lines, start=1):
        if re.search(r"[\x00-\x08\x0b-\x1f\x7f-\x9f\u2028\u2029\ufeff]", source_line):
            raise ConfigError("invalid_config", f"unsupported character at line {line_number}")
        stripped = source_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if "\t" in source_line[: len(source_line) - len(source_line.lstrip())]:
            raise ConfigError("invalid_config", f"tabs are not allowed at line {line_number}")
        indent = len(source_line) - len(source_line.lstrip(" "))
        if scalar_indent is not None and indent > scalar_indent:
            raise ConfigError("invalid_config", f"nested value below scalar at line {line_number}")
        scalar_indent = None
        if stripped.startswith(("'", '"')):
            key, suffix = _quoted_token(stripped, line_number)
            suffix = suffix.lstrip()
            separator, raw_value = suffix[:1], suffix[1:]
        else:
            key, separator, raw_value = stripped.partition(":")
            key = key.strip()
            if key.startswith(("!", "&", "*", "?")):
                raise ConfigError("invalid_config", f"unsupported key at line {line_number}")
        if separator != ":":
            raise ConfigError("invalid_config", f"expected mapping at line {line_number}")
        if not key:
            raise ConfigError("invalid_config", f"empty key at line {line_number}")
        while stack[-1][0] >= indent:
            stack.pop()
        parent = stack[-1][1]
        if key in parent:
            raise ConfigError("invalid_config", f"duplicate key {key!r} at line {line_number}")
        value = raw_value.strip()
        if value.startswith(("!", "&", "*")):
            raise ConfigError("invalid_config", f"unsupported value at line {line_number}")
        if value.startswith(("'", '"')):
            token, suffix = _quoted_token(value, line_number)
            if suffix and not re.match(r"[ \t]+#", suffix):
                raise ConfigError("invalid_config", f"text after quoted value at line {line_number}")
            parent[key] = token
            scalar_indent = indent
            continue
        value = re.split(r"(?<!\S)#", value, maxsplit=1)[0].rstrip()
        if not value:
            child: dict[str, object] = {}
            parent[key] = child
            stack.append((indent, child))
            continue
        if value.startswith(("|", ">")):
            raise ConfigError("invalid_config", f"block scalar is not supported at line {line_number}")
        if value == "true":
            scalar: object = True
        elif value == "false":
            scalar = False
        else:
            try:
                scalar = int(value) if value.isdecimal() else value
            except ValueError as error:
                raise ConfigError("invalid_config", f"invalid number at line {line_number}") from error
        parent[key] = scalar
        scalar_indent = indent
    return root


def parse_config(content: str) -> WorkspaceConfig:
    """Parse supported fields while retaining the original bytes for consumers."""
    data = _parse_yaml_mapping(content)
    schema_version = data.get("schema_version")
    if type(schema_version) is not int or schema_version != SUPPORTED_SCHEMA_VERSION:
        raise ConfigError(
            "unsupported_schema_version",
            f"expected {SUPPORTED_SCHEMA_VERSION}, got {schema_version!r}",
        )
    artifacts = data.get("artifacts", {})
    flows = data.get("flows", {})
    reviews = data.get("reviews", {})
    for name, section in (
        ("artifacts", artifacts),
        ("flows", flows),
        ("reviews", reviews),
    ):
        if not isinstance(section, dict):
            raise ConfigError("invalid_config", f"{name} must be a mapping")
    if "provider" in artifacts:
        raise ConfigError(
            "invalid_config",
            "artifacts.provider is no longer supported; remove it",
        )
    defaults = default_config()
    handoff = data.get("handoff", defaults.handoff)
    if type(handoff) is not bool:
        raise ConfigError("invalid_config", "handoff must be a boolean")

    def root_value(section: dict[str, object], default: str, name: str) -> str:
        value = section.get("root", default)
        if not isinstance(value, str):
            raise ConfigError("invalid_root", f"{name}.root must be a string")
        return value

    return WorkspaceConfig(
        schema_version=SUPPORTED_SCHEMA_VERSION,
        artifact_root=root_value(artifacts, defaults.artifact_root, "artifacts"),
        flow_root=root_value(flows, defaults.flow_root, "flows"),
        review_root=root_value(reviews, defaults.review_root, "reviews"),
        handoff=handoff,
        raw_content=content,
    )


def _root_parts(value: str, name: str) -> tuple[str, ...]:
    # Both separators are supported. Joining a single component must never reset the drive.
    path = PureWindowsPath(value)
    if not value or path.anchor or any(
        part == ".." or PureWindowsPath(part).drive for part in path.parts
    ):
        raise ConfigError("invalid_root", f"{name}.root must be a safe project-relative path: {value!r}")
    return path.parts


def _ignores_case(project_root: Path) -> bool:
    """Probe an existing name without creating a test file."""
    probe = project_root / CONFIG_FILE_NAME
    try:
        original = os.lstat(probe)
    except FileNotFoundError:
        probe = project_root
        original = os.lstat(probe)
    if probe.name.swapcase() == probe.name:
        return True  # No cased name to probe. Treat possible collisions as conflicts.
    try:
        alternate = os.lstat(probe.with_name(probe.name.swapcase()))
    except FileNotFoundError:
        return False
    return os.path.samestat(original, alternate)


class _RootLocation(NamedTuple):
    directories: tuple[tuple[int, int], ...]
    missing: tuple[str, ...]

    def contains(self, other: _RootLocation) -> bool:
        """Include equality, even if an existing directory has another name."""
        if not self.missing:
            return self.directories[-1] in other.directories
        return (
            self.directories[-1] == other.directories[-1]
            and self.missing == other.missing[:len(self.missing)]
        )


def _is_link(info: os.stat_result) -> bool:
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
    )


def _root_location(
    project_root: Path, parts: tuple[str, ...], ignore_case: bool, name: str | None = None,
) -> _RootLocation:
    """Compare existing directories by identity and future children by name."""
    current = project_root
    root = os.lstat(current)
    directories = [(root.st_dev, root.st_ino)]
    for index, part in enumerate(parts):
        current /= part
        try:
            info = os.lstat(current)
        except FileNotFoundError:
            missing = parts[index:]
            if sys.platform == "darwin":
                missing = tuple(unicodedata.normalize("NFC", item) for item in missing)
            if ignore_case:
                missing = tuple(item.casefold() for item in missing)
            return _RootLocation(tuple(directories), missing)
        if name and _is_link(info):
            raise ConfigError("symlinked_root", f"{name}.root traverses symbolic link or reparse point: {current}")
        if name and not stat.S_ISDIR(info.st_mode):
            raise ConfigError("invalid_root", f"{name}.root traverses non-directory: {current}")
        directories.append((info.st_dev, info.st_ino))
    return _RootLocation(tuple(directories), ())


def validate_config(project_root: Path, config: WorkspaceConfig) -> WorkspaceConfig:
    """Validate all managed roots without mutating the project."""
    project_root = project_root.resolve()
    parsed = {
        name: _root_parts(value, name)
        for name, value in config.managed_roots.items()
    }
    ignore_case = _ignores_case(project_root)
    reserved = {
        area: _root_location(project_root, (area,), ignore_case)
        for area in (".git", ".usw")
    }
    roots = {
        name: _root_location(project_root, parts, ignore_case, name)
        for name, parts in parsed.items()
    }
    for name, location in roots.items():
        for area, protected in reserved.items():
            if protected.contains(location) or location.contains(protected):
                raise ConfigError(
                    "conflicting_roots",
                    f"{name}.root overlaps reserved {area} area",
                )

    # Only artifacts.root may contain another root. Equality conflicts either way.
    for name in ("flows", "reviews"):
        for other, location in roots.items():
            if name != other and roots[name].contains(location):
                raise ConfigError(
                    "conflicting_roots",
                    f"{name}.root overlaps {other}.root",
                )
    return config._replace(
        artifact_root="/".join(parsed["artifacts"]),
        flow_root="/".join(parsed["flows"]),
        review_root="/".join(parsed["reviews"]),
    )


def load_config(project_root: Path) -> WorkspaceConfig:
    """Load and validate usw.yaml, or resolve standalone defaults when absent."""
    with closing(SAFE_ACCESS.open_safe_directory(project_root)) as root:
        if _existing_path_kind(root, CONFIG_FILE_NAME, "file"):
            try:
                content = root.read_text(CONFIG_FILE_NAME)
            except UnicodeDecodeError as error:
                raise ConfigError("invalid_config", "usw.yaml must be valid UTF-8") from error
            config = parse_config(content.replace("\r\n", "\n").replace("\r", "\n"))
        else:
            config = default_config()
    return validate_config(project_root, config)


def render_handoff() -> str:
    """Return the initial empty developer-local handoff router."""
    return read_template("local/HANDOFF.md")


def find_project_root(start: Path) -> Path:
    """Return the exact supplied project directory."""
    start = start.expanduser().resolve()
    if not start.is_dir():
        raise NotADirectoryError(f"Project path is not a directory: {start}")
    return start


def _relative_to_project(project_root: Path, path: Path) -> tuple[str, ...]:
    """Return a project-local path, rejecting paths that escape the project."""
    try:
        relative = path.relative_to(project_root)
    except ValueError as error:
        raise OSError(f"USW path escapes the project root: {path}") from error
    if not relative.parts or ".." in relative.parts:
        raise OSError(f"USW path must be inside the project root: {path}")
    return relative.parts


def _existing_path_kind(directory, name: str, expected: str) -> str | None:
    """Reject links and unexpected types before using an existing entry."""
    try:
        info = directory.entry_info(name)
    except FileNotFoundError:
        return None
    path = directory.path / name
    if _is_link(info):
        raise OSError(f"USW refuses symbolic links and reparse points inside the project: {path}")
    if stat.S_ISDIR(info.st_mode):
        if expected != "directory":
            raise IsADirectoryError(f"Project path is a directory, not a file: {path}")
        return "directory"
    if stat.S_ISREG(info.st_mode):
        if expected != "file":
            raise NotADirectoryError(f"Project path is not a directory: {path}")
        return "file"
    raise OSError(f"Unsupported project filesystem object: {path}")


def _create_if_missing(directory, name: str, content: str | None = None, *, project_root: Path) -> bool:
    expected = "directory" if content is None else "file"
    if _existing_path_kind(directory, name, expected):
        return False
    with _managed_parent(project_root, directory.path / name, create=False) as current:
        if not os.path.samestat(directory.identity, current.identity):
            raise OSError(f"USW parent directory changed: {directory.path}")
    try:
        if content is None:
            directory.make_directory(name, 0o777)
        else:
            directory.write_exclusive(name, content, 0o600)
    except FileExistsError:
        if _existing_path_kind(directory, name, expected):
            return False
        raise
    return True


@contextmanager
def _managed_parent(project_root: Path, path: Path, *, create: bool):
    """Keep the checked parent open across the final entry check and creation."""
    parts = _relative_to_project(project_root, path)
    with ExitStack() as stack:
        parent = stack.enter_context(closing(SAFE_ACCESS.open_safe_directory(project_root)))
        for component in parts[:-1]:
            if create:
                _create_if_missing(parent, component, project_root=project_root)
            parent = stack.enter_context(closing(parent.child_directory(component)))
        yield parent


def create_file(project_root: Path, path: Path, content: str) -> bool:
    """Safely create a project-local file without following symbolic links."""
    with _managed_parent(project_root, path, create=True) as parent:
        return _create_if_missing(parent, path.name, content, project_root=project_root)


def create_directory(project_root: Path, path: Path) -> bool:
    """Safely create a project-local directory without following symbolic links."""
    with _managed_parent(project_root, path, create=True) as parent:
        return _create_if_missing(parent, path.name, project_root=project_root)


def read_template(relative_path: str) -> str:
    """Read a template distributed with the initialization skill."""
    return (TEMPLATE_ROOT / relative_path).read_text(encoding="utf-8")


def validate_workspace_paths(project_root: Path, config: WorkspaceConfig) -> None:
    """Reject existing managed paths that are symlinks or have the wrong type."""
    expected_paths = [
        (CONFIG_FILE_NAME, "file"),
        (config.flow_root, "directory"),
        (f"{config.flow_root}/examples", "directory"),
        (".usw", "directory"),
        (".usw/.gitignore", "file"),
    ]
    if config.handoff:
        expected_paths.append((".usw/HANDOFF.md", "file"))
    expected_paths.extend(
        (
            f"{config.flow_root}/examples/{example}",
            "file",
        )
        for example in FLOW_EXAMPLE_PATHS
    )
    expected_paths.append(
        (f"{config.flow_root}/examples/{FLOW_EXAMPLE_README}", "file")
    )
    for rendered_path, expected_kind in expected_paths:
        path = project_root / rendered_path
        try:
            with _managed_parent(project_root, path, create=False) as parent:
                _existing_path_kind(parent, path.name, expected_kind)
        except FileNotFoundError:
            continue  # Missing parents are created only after all paths pass preflight.


def initialize_usw(project: Path) -> list[tuple[Path, bool]]:
    """Create configured USW workspace state without overwriting project files."""
    project_root = find_project_root(project)
    config_file = project_root / CONFIG_FILE_NAME
    config = load_config(project_root)
    flow_directory = project_root / config.flow_root
    flow_example_directory = flow_directory / "examples"
    local_state_ignore_file = project_root / ".usw" / ".gitignore"
    handoff_file = project_root / ".usw" / "HANDOFF.md"

    validate_workspace_paths(project_root, config)

    results = [
        (
            config_file,
            create_file(project_root, config_file, render_default_config()),
        ),
    ]
    results.extend(
        [
            (flow_directory, create_directory(project_root, flow_directory)),
            (
                flow_example_directory,
                create_directory(project_root, flow_example_directory),
            ),
        ]
    )
    results.extend(
        (
            flow_example_directory / example,
            create_file(
                project_root,
                flow_example_directory / example,
                read_template(f"flows/examples/{example}"),
            ),
        )
        for example in FLOW_EXAMPLE_PATHS
    )
    results.append(
        (
            flow_example_directory / FLOW_EXAMPLE_README,
            create_file(
                project_root,
                flow_example_directory / FLOW_EXAMPLE_README,
                read_template(f"flows/examples/{FLOW_EXAMPLE_README}"),
            ),
        )
    )
    results.append(
        (
            local_state_ignore_file,
            create_file(project_root, local_state_ignore_file, LOCAL_STATE_IGNORE_CONTENT),
        )
    )
    if config.handoff:
        results.append(
            (handoff_file, create_file(project_root, handoff_file, render_handoff()))
        )
    return results


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Create the configured USW workspace and developer-local state "
            "without overwriting existing files."
        )
    )
    parser.add_argument(
        "project",
        nargs="?",
        default=".",
        type=Path,
        help="Project directory (defaults to the current directory).",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        results = initialize_usw(args.project)
    except OSError as error:
        print(f"USW initialization failed: {error}", file=sys.stderr)
        print(
            "The workspace may be partially initialized. Fix the cause and rerun "
            "/usw-init; existing files will be preserved.",
            file=sys.stderr,
        )
        return 1

    for path, created in results:
        status = "Created" if created else "Already exists"
        print(f"{status}: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
