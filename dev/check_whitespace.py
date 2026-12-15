"""Run git diff --check, preserving five reviewed evidence blobs from AUD-I25."""

import argparse
import hashlib
import subprocess


# Rewriting these bytes would invalidate immutable receipts or their linked hashes.
HISTORY = {
    "openspec/changes/archive/2026-11-11-add-human-and-autonomous-work-flows/tasks/3.1/development-checks-r2/usw-process-candidate-full-unittest.log":
        "244ef1908e1f3db6bcf75dc875841cd89010f4a1af0f728f46af1c2458a3c6dc",
    "openspec/changes/archive/2026-11-30-allow-linked-review-evidence/tasks/1.1-linked-evidence/development-evidence.md":
        "36e946ab1dbf46c0706045ec5aee1a636e58bef279066d8f45a450a679a9c3e8",
    "usw/reviews/change/add-human-and-autonomous-work-flows/work-flows-c3-internal-critic-agentmiracle-20261110T222056Z.md":
        "6fe7399dad2ebe9faf9f2892d7fc39c2f6c7f1146a3a8cb9fb2aec9f29ebffb1",
    "usw/reviews/change/add-human-and-autonomous-work-flows/work-flows-c5-internal-critic-agentmiracle-20261110T223342Z.md":
        "96498446a693ea43c93084751420d6cd48c0784ff19d9d7a39004b3c32b01956",
    "usw/reviews/change/fix-literal-run-flow-input/s08-c2-internal-planning-critic-20261110T222306Z.md":
        "c894febdd8b2ab90c61450ca9e1b580db641f41649ab4b5f7252a864d098aa59",
}


def commit(revision: str) -> str:
    return subprocess.check_output(
        ["git", "rev-parse", "--verify", "--end-of-options", revision + "^{commit}"],
        text=True,
    ).strip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base")
    parser.add_argument("head", nargs="?", default="HEAD")
    args = parser.parse_args()
    base, head = commit(args.base), commit(args.head)
    exclusions = []
    for path, digest in HISTORY.items():
        blob = subprocess.run(["git", "cat-file", "blob", f"{head}:{path}"], capture_output=True)
        if blob.returncode == 0 and hashlib.sha256(blob.stdout).hexdigest() == digest:
            exclusions.append(f":(top,exclude,literal){path}")
    return subprocess.run(["git", "diff", "--check", base, head, "--", ":/", *exclusions]).returncode


if __name__ == "__main__":
    raise SystemExit(main())
