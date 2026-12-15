#!/usr/bin/env python3
"""Samwise Rule 33. Inspect committed Git objects from a trusted checkout."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

RULE = 33
SOURCE = "dicipler-pixel/operator-first@ba30c5fe53b7fd15857e50097250b40a381b5e07"
POLICY = {
    "source": SOURCE,
    "sha256": {
        "LICENSE": "288336ce37726991c011e08e0b394ad7c98bb6f4ec9439b571ab7ab1d7211a1a",
        "LICENSES/MIT.txt": "cb61a64748ef20e175dbafec7c7909cdf9778576d565172a86a169c8e38ec4c1",
        "LICENSES/CC-BY-4.0.md": "8a4ef87f9a2842a20663b8a3aacb891a50ab4eb924088ed808f9f273378fd787",
        "CITATION.cff": "41c141ad8003cf126fceac12977f8980ea9c4e4679e508aa34876148c7eeec83",
        "README.md": "ea9b5e81b0f6676a096b4e6696d30f9353b7bb9bbd8bcaac4cbe8dcad798c5fd"
    },
    "reviewed": {}
}
CODE = set(".lean .py .js .ts .sh .bat .ps1 .c .cpp .rs .jl .r .go".split())
PROSE = set(".md .rst .tex".split())
IMPORT = re.compile(r"(?i)(?:^|[^a-z0-9])(?:vendor(?:ed)?|externals?|third[_. -]?party|"
                    r"imports?|upstream|datasets?|raw|sources?|backups?|archives?|"
                    r"licenses?|licences?|copyright|copying|notice|submodules?|"
                    r"fixtures?|dependencies|deps|media|assets)(?:$|[^a-z0-9])")
SPECIAL = re.compile(r"(?i)licen[cs]e|copying|copyright|all rights reserved|"
                     r"third[ -]?party|public domain|adapted from|reproduced from|"
                     r"imported from|copied from|taken from|derived from|based on|adapted by|"
                     r"non[ -]?commercial|proprietary|commercial use|do not distribute|"
                     r"redistribut|CC[ -]BY|CC0|\b(?:MIT|GPL|AGPL|LGPL|BSD|Apache)\b|SPDX-|\u00a9")
LIMIT = 1024 * 1024


def sha(data):
    return hashlib.sha256(data).hexdigest()


def git(repo, *args):
    env = dict(os.environ, GIT_NO_REPLACE_OBJECTS="1", GIT_TERMINAL_PROMPT="0")
    for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY"):
        env.pop(key, None)
    result = subprocess.run(["git", "-C", str(repo), *args], capture_output=True,
                            env=env, timeout=90, check=False)
    if result.returncode:
        raise ValueError(result.stderr.decode("utf-8", "replace")[:500])
    return result.stdout


def resolve(repo, ref):
    return git(repo, "rev-parse", "--verify", "--end-of-options",
               ref + "^{commit}").decode().strip()


def tree(repo, commit):
    entries = {}
    for record in git(repo, "ls-tree", "-rz", "--full-tree", commit).split(b"\0"):
        if record:
            meta, path = record.split(b"\t", 1)
            mode, kind, oid = meta.decode().split()
            entries[path.decode("utf-8")] = (mode, oid)
    return entries


def read_blob(repo, entry, limit=LIMIT):
    if entry[0] not in ("100644", "100755"):
        raise ValueError("expected a regular Git blob, saw mode " + entry[0])
    if int(git(repo, "cat-file", "-s", entry[1])) > limit:
        raise ValueError("oversized blob requires separate review")
    return git(repo, "cat-file", "blob", entry[1])


def section(readme):
    matches = re.findall(r"^## Licensing and citation\n.*?(?=^## |\Z)", readme,
                         flags=re.M | re.S)
    if len(matches) != 1:
        raise ValueError("expected exactly one Licensing and citation section")
    return matches[0].rstrip()


def unique_pairs(pairs):
    d = dict(pairs)
    if len(d) != len(pairs):
        raise ValueError("duplicate policy key")
    return d


def load_policy(path):
    if path is None:
        return POLICY
    policy = json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique_pairs)
    if not isinstance(policy, dict) or set(policy) != set(POLICY):
        raise ValueError("expected source, sha256 and reviewed")
    if not isinstance(policy["source"], str) or not policy["source"].strip():
        raise ValueError("missing approved policy source")
    pins = policy["sha256"]
    if not isinstance(pins, dict) or set(pins) != set(POLICY["sha256"]):
        raise ValueError("policy must pin all five records")
    for pin in pins.values():
        if not isinstance(pin, str) or not re.fullmatch("[0-9a-f]{64}", pin):
            raise ValueError("invalid SHA-256")
    if not isinstance(policy["reviewed"], dict):
        raise ValueError("reviewed must map paths to records")
    for item in policy["reviewed"].values():
        if not isinstance(item, dict) or set(item) != {"sha256", "terms", "evidence"}:
            raise ValueError("review needs sha256, terms and evidence")
        if (not all(isinstance(v, str) and v.strip() for v in item.values())
                or not re.fullmatch("[0-9a-f]{64}", item["sha256"])
                or not re.fullmatch(r"https://[^\s]+", item["evidence"])):
            raise ValueError("review needs a digest, terms and an HTTPS evidence URL")
    return policy


def metadata(path, data):
    text = data.decode("utf-8")
    if not text.strip() or "\0" in text:
        raise ValueError("empty or binary metadata")
    if path == "README.md":
        text = section(text)
        for dest in ("LICENSE", "LICENSES/MIT.txt", "LICENSES/CC-BY-4.0.md", "CITATION.cff"):
            if "](" + dest + ")" not in text:
                raise ValueError("missing link to " + dest)
    if path == "CITATION.cff":
        if not re.search(r'(?m)^authors:\n  - family-names: "Beasley"\n    given-names: "Jeromie"$', text):
            raise ValueError("expected current author Jeromie Beasley in approved CFF format")
        if not re.search(r"(?m)^license:\n  - MIT\n  - CC-BY-4\.0$", text):
            raise ValueError("expected both CFF licenses")
    return text.encode()


def changed_reason(path, data, old, review):
    if not data.strip():
        return "empty content needs a non-empty replacement"
    if review:
        return None if sha(data) == review["sha256"] else "reviewed file digest changed"
    if not data.strip() or b"\0" in data or IMPORT.search(path):
        return "empty, binary, imported or rights-sensitive path needs review"
    suffix = PurePosixPath(path).suffix.lower()
    if suffix not in CODE | PROSE:
        return "unclassified format needs review"
    required = "MIT" if suffix in CODE else "CC-BY-4.0"
    text = data.decode("utf-8")
    header = text.splitlines()[:12]
    def bare(s):
        return re.sub(r"^(?:<!--|--|//|#|%|/\*)\s*|\s*(?:-->|\*/)$", "", s.strip()).strip()
    owner = "SPDX-FileCopyrightText: Jeromie Beasley"
    label = "SPDX-License-Identifier: " + required
    tags = [bare(line) for line in header]
    if tags.count(owner) != 1 or tags.count(label) != 1:
        return "needs explicit Jeromie Beasley ownership and " + required + " headers or review"
    if not any(bare(line) and bare(line) not in (owner, label) for line in text.splitlines()):
        return "SPDX headers alone are not content"
    if any(SPECIAL.search(line) and not (n < 12 and bare(line) in (owner, label))
           for n, line in enumerate(text.splitlines())):
        return "additional rights or attribution text needs review"
    if old:
        before = old.decode("utf-8")
        if any(SPECIAL.search(line) and bare(line) not in (owner, label)
               for line in before.splitlines()):
            return "pre-existing rights text needs review before replacement"
    return None


def check(repo, head, base, policy):
    head = resolve(repo, head)
    files = tree(repo, head)
    errors = []
    actual = {}
    pins = policy["sha256"]
    for path, expected in pins.items():
        if path not in files:
            errors.append([path, "missing required file"])
            continue
        try:
            digest = sha(metadata(path, read_blob(repo, files[path])))
            actual[path] = digest
            if digest != expected:
                errors.append([path, "unapproved SHA-256"])
        except ValueError as exc:
            errors.append([path, str(exc)])
    changed = []
    if base:
        base = resolve(repo, base)
        old = tree(repo, base)
        changed = sorted(p for p in files.keys() | old.keys() if files.get(p) != old.get(p))
        for path in changed:
            try:
                if path in pins:
                    if path == "README.md" and path in old and path in files:
                        def extra(t):
                            doc = read_blob(repo, t[path]).decode()
                            return [s for s in doc.replace(section(doc), "").splitlines()
                                    if SPECIAL.search(s)]
                        if extra(old) != extra(files):
                            errors.append([path, "rights language outside pinned section changed"])
                    continue
                if path not in files:
                    errors.append([path, "deletion requires separate preservation review"])
                    continue
                if path not in policy["reviewed"]:
                    if files[path][0] not in ("100644", "100755"):
                        errors.append([path, "symlink or submodule requires separate review"])
                        continue
                    if IMPORT.search(path) or PurePosixPath(path).suffix.lower() not in CODE | PROSE:
                        errors.append([path, "imported, rights-sensitive or unclassified path needs review"])
                        continue
                data = read_blob(repo, files[path])
                before = read_blob(repo, old[path]) if path in old else None
                reason = changed_reason(path, data, before, policy["reviewed"].get(path))
                if reason:
                    errors.append([path, reason])
            except ValueError as exc:
                errors.append([path, str(exc)])
    return dict(rule=RULE, source=policy["source"], head=head, base=base,
                scope="metadata+changes" if base else "metadata-only",
                changed=len(changed), observed_sha256=actual, errors=errors,
                status="FAIL" if errors else "PASS")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", default=".", help="Git repository")
    p.add_argument("--head", default="HEAD", help="committed candidate")
    p.add_argument("--base", help="base commit, required for changed-path coverage")
    p.add_argument("--policy", help="independently approved external JSON pins")
    args = p.parse_args()
    try:
        if args.base == "":
            raise ValueError("empty base")
        report = check(args.repo, args.head, args.base, load_policy(args.policy))
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        print(json.dumps(dict(rule=RULE, status="ERROR", message=str(exc))))
        return 2
    print(json.dumps(report, sort_keys=True))
    return int(bool(report["errors"]))


if __name__ == "__main__":
    sys.exit(main())
