"""Read-only comparison for install.sh --check, using the installer's own inventory."""

import hashlib
import json
import os
from pathlib import Path
import stat
import sys


def digest(component: Path) -> str:
    """Hash names, types and bytes in a stable order, without following symlinks."""
    result = hashlib.sha256()

    def visit(path: Path) -> bool:
        mode = path.lstat().st_mode
        if stat.S_ISDIR(mode):
            empty = True
            for entry in sorted(path.iterdir()):
                if visit(entry):
                    empty = False
            if empty and path.name == "__pycache__":
                return False
            kind, data = b"d", b""
        elif stat.S_ISLNK(mode):
            kind, data = b"l", os.fsencode(os.readlink(path))
        elif stat.S_ISREG(mode):
            if path.name.endswith((".pyc", ".pyo")):
                return False
            kind, data = b"f", path.read_bytes()
        else:
            raise OSError(f"unexpected file type: {path}")
        name = os.fsencode(path.relative_to(component).as_posix())
        result.update(kind + len(name).to_bytes(4, "big") + name + hashlib.sha256(data).digest())
        return True

    visit(component)
    return result.hexdigest()


def main(args: list[str]) -> int:
    source_root, mode, skills, commands, old_skills, old_commands, *roots = args
    report = []
    for i, agent in enumerate(("qwen", "codex", "claude")):
        if mode not in {"all", agent}:
            continue
        for area, names, obsolete, destination in (
            ("skills", skills, old_skills, roots[i * 2]),
            ("commands", commands, old_commands, roots[i * 2 + 1]),
        ):
            for name in names.split() + obsolete.split():
                target = Path(destination) / name
                source = digest(Path(source_root) / area / name) if name in names.split() else None
                try:
                    target.lstat()
                except FileNotFoundError:
                    if source is None:
                        continue
                    actual, status = None, "missing"
                else:
                    actual = digest(target) if source is not None else None
                    status = "obsolete" if source is None else "match" if actual == source else "different"
                report.append({"agent": agent, "component": name, "path": str(target),
                               "source_sha256": source, "installed_sha256": actual, "status": status})
    print(json.dumps(report, indent=2))
    return int(any(entry["status"] != "match" for entry in report))


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv[1:]))
    except OSError as error:
        print(json.dumps({"error": "cannot_compare", "detail": str(error)}), file=sys.stderr)
        raise SystemExit(2)
