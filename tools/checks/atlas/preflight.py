# SCRIPT: preflight.py
"""Inspect committed result packets without executing code from a contribution."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from atlas_gate import validate


def git(*args):
    return subprocess.check_output(["git", *args])


def inspect(profile, base):
    roots = ["submissions"] if profile == "erdos" else ["research", "papers"]
    base = git("merge-base", base, "HEAD").decode().strip()
    changes = git("diff", "--no-renames", "--name-only", "-z", base, "HEAD", "--", *roots)
    paths = [Path(s.decode()) for s in changes.split(b"\0") if s]
    if any(len(p.parts) < 3 for p in paths):
        raise ValueError("place results inside a named project folder")
    folders = sorted({Path(*p.parts[:2]) for p in paths})
    problems = []
    for folder in folders:
        name = str(folder)
        record = folder / "atlas.json"
        old = git("ls-tree", "-r", "--name-only", "-z", base, "--", name).split(b"\0")
        if old[0] and str(record).encode() not in old and record not in paths:
            if profile == "operator" or all(p.name.startswith("SHA256SUMS")
                                             for p in paths if folder in p.parents):
                print(f"LEGACY {name!r}: review scope manually")
                continue
        # The checkout may contain untracked files. Use only the Git snapshot.
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            tree = git("ls-tree", "-r", "-z", "HEAD", "--", name)
            index = {}
            for entry in tree.split(b"\0"):
                if entry:
                    meta, path = entry.split(b"\t", 1)
                    mode, kind, oid = meta.split()
                    if kind == b"blob" and mode in (b"100644", b"100755"):
                        index[Path(path.decode())] = oid.decode()

            def extract(path):
                if path not in index:
                    raise ValueError(f"missing tracked regular file {str(path)!r}")
                target = root / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(git("cat-file", "blob", index[path]))
                return target

            try:
                target = extract(record)
                data = json.loads(target.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    for key in ("replay", "receipt", "control"):
                        value = data.get(key)
                        if isinstance(value, str) and not Path(value).is_absolute() and ".." not in Path(value).parts:
                            extract(folder / value)
                errors = validate(target)
                if profile == "erdos" and not errors:
                    readme = extract(folder / "README.md").read_text(encoding="utf-8")
                    if data["grade"] not in readme.lower():
                        errors.append("record grade absent from README")
                    manifest = extract(folder / "SHA256SUMS").read_text(encoding="utf-8")
                    for path in (record, *(folder / data[k] for k in ("replay", "receipt", "control"))):
                        digest = hashlib.sha256((root / path).read_bytes()).hexdigest()
                        rel = path.relative_to(folder).as_posix()
                        if not any(line in (digest+"  "+rel, digest+" *"+rel) for line in manifest.splitlines()):
                            errors.append(f"missing or stale SHA256SUMS entry for {rel!r}")
                if errors:
                    problems.extend(f"{name!r}: {error}" for error in errors)
                else:
                    print(f"PASS {name!r}: {data['id']!r} ({data['grade']})")
            except (OSError, ValueError, RecursionError) as error:
                problems.append(f"{name!r}: {error}")
    if not folders:
        print("No research folders changed")
    return problems


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=["erdos", "operator"])
    parser.add_argument("base", help="trusted base ref, e.g. origin/main")
    args = parser.parse_args()
    try:
        errors = inspect(args.profile, args.base)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        errors = [str(error)]
    for message in errors:
        print("FAIL", message, file=sys.stderr)
    sys.exit(int(bool(errors)))
