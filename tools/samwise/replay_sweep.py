#!/usr/bin/env python3
"""Replay the pinned Operator First CSV in a trusted local Git clone. No remote writes."""
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
CHECKER = HERE / "check_rule29.py"
META = {"LICENSE", "LICENSES/MIT.txt", "LICENSES/CC-BY-4.0.md", "README.md", "CITATION.cff"}
ENV = dict(os.environ, GIT_NO_REPLACE_OBJECTS="1", GIT_TERMINAL_PROMPT="0",
           GIT_AUTHOR_NAME="Temporary comparison", GIT_COMMITTER_NAME="Temporary comparison",
           GIT_AUTHOR_EMAIL="local@example.invalid", GIT_COMMITTER_EMAIL="local@example.invalid",
           GIT_AUTHOR_DATE="2026-12-13T00:00:00Z", GIT_COMMITTER_DATE="2026-12-13T00:00:00Z")


def git(repo, *args, codes=(0,)):
    p = subprocess.run(["git", "-C", repo, *args], env=ENV, text=True, capture_output=True)
    if p.returncode not in codes:
        raise RuntimeError(p.stderr[:400])
    return p.stdout.strip() if p.returncode == 0 else None


def check(repo, head, base):
    p = subprocess.run([sys.executable, str(CHECKER), "--repo", repo, "--head", head, "--base", base],
                       env=ENV, text=True, capture_output=True)
    if p.returncode not in (0, 1):
        raise RuntimeError("Rule 29 could not inspect the candidate")
    doc = json.loads(p.stdout)
    failures = {x for x, msg in doc["errors"]}
    if any("fatal:" in msg or "error:" in msg for x, msg in doc["errors"]):
        raise RuntimeError("Git could not read all required files")
    return doc["status"], len(failures & META), len(failures - META)


def main(repo):
    print("Rule 29", hashlib.sha256(CHECKER.read_bytes()).hexdigest())
    with open(HERE / "Sweep.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    drift = 0
    for r in rows:
        h, target = r["head_sha"], r["target"]
        if any(len(x) != 40 or any(c not in "0123456789abcdef" for c in x) for x in (h, target)):
            raise ValueError("Expected full Git SHAs")
        common = git(repo, "merge-base", h, target)
        actual = check(repo, h, common)
        dry = actual
        if common != target:
            tree = git(repo, "merge-tree", "--write-tree", "--no-messages", target, h, codes=(0, 1))
            if tree is None:
                dry = ("CONFLICT", 0, 0)
            else:
                obj = git(repo, "commit-tree", tree, "-p", target, "-p", h, "-m", "Rule 29 dry run")
                dry = check(repo, obj, target)
        expected = (r["status"], int(r["inherited_metadata"]) + int(r["changed_metadata"]),
                    int(r["nonmetadata_flagged"]))
        expected_dry = (r["dry_merge"], int(r["dry_metadata"] or 0), int(r["dry_other"] or 0))
        ok = actual == expected and dry == expected_dry and common == r["common"]
        drift += int(not ok)
        print("#" + r["number"], actual, dry, "MATCH" if ok else "DIFFERENT")
    print(f"{len(rows)} tested, {drift} differences")
    return int(bool(drift))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 replay_sweep.py PATH_TO_LOCAL_GIT_CLONE")
    sys.exit(main(sys.argv[1]))
