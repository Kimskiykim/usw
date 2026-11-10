"""Read-only проверка ссылок назначения; не песочница и не валидатор receipts."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path


ROLES = {"orchestrator", "analyst", "developer", "tester", "critic", "observer", "committer"}
REQUIRED = {"intent", "contract", "environment", "authority"}


class Rejected(ValueError):
    def __init__(self, code, detail):
        super().__init__(detail)
        self.code = code


def contained(root, raw):
    if (not isinstance(raw, str) or not raw or "\\" in raw or ":" in raw
            or any(p in ("", ".", "..", ".git") for p in raw.split("/"))):
        raise Rejected("unsafe_path", str(raw))
    path = root
    parts = raw.split("/")
    for index, part in enumerate(parts):
        path = path / part
        if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
            raise Rejected("unsafe_path", raw)
        if path.exists() and not (path.is_file() or path.is_dir()):
            raise Rejected("unsafe_path", raw)
        if index < len(parts) - 1 and path.exists() and not path.is_dir():
            raise Rejected("unsafe_path", raw)
    if not path.resolve().is_relative_to(root):
        raise Rejected("unsafe_path", raw)
    return path


def check(root, manifest, role, targets):
    if not root.is_dir():
        raise Rejected("invalid_project", str(root))
    if not isinstance(manifest, dict) or set(manifest) != {"role", "scope", "references"}:
        raise Rejected("invalid_context", "Нужны role, scope, references")
    if not isinstance(manifest["role"], str) or manifest["role"] not in ROLES:
        raise Rejected("invalid_context", "Неизвестная роль")
    if manifest["role"] != role:
        raise Rejected("role_mismatch", role)
    scopes = manifest["scope"]
    refs = manifest["references"]
    if not isinstance(scopes, list) or not scopes or not isinstance(refs, list):
        raise Rejected("invalid_context", "Пустой scope или неверные references")
    allowed = [contained(root, scope) for scope in scopes]
    kinds = set()
    for ref in refs:
        if (not isinstance(ref, dict) or set(ref) != {"kind", "path", "sha256"}
                or not isinstance(ref["kind"], str) or not ref["kind"]
                or not isinstance(ref["sha256"], str)
                or not re.fullmatch(r"[0-9a-f]{64}", ref["sha256"])):
            raise Rejected("invalid_context", "Неверная ссылка")
        path = contained(root, ref["path"])
        if not path.is_file():
            raise Rejected("missing_reference", ref["path"])
        if hashlib.sha256(path.read_bytes()).hexdigest() != ref["sha256"]:
            raise Rejected("stale_reference", ref["path"])
        kinds.add(ref["kind"])
    if not REQUIRED.issubset(kinds):
        raise Rejected("invalid_context", "Нужны intent, contract, environment, authority")
    for target in targets:
        path = contained(root, target)
        if not any(path == scope or path.is_relative_to(scope) for scope in allowed):
            raise Rejected("outside_scope", target)
    return {"ok": True, "role": role, "checked_references": len(refs), "targets": targets}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("project")
    parser.add_argument("--role", required=True, choices=sorted(ROLES))
    parser.add_argument("--target", action="append", default=[])
    args = parser.parse_args()
    try:
        result = check(Path(args.project).resolve(), json.load(sys.stdin), args.role, args.target)
    except Rejected as error:
        result = {"ok": False, "error": error.code, "detail": str(error)}
    except (ValueError, OSError, RuntimeError) as error:
        result = {"ok": False, "error": "invalid_context", "detail": str(error)}
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
