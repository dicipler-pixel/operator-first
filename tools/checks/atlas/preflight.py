# SCRIPT: preflight.py
"""Inspect committed result packets without executing code from a contribution.

Policy added in v1.1 (review of 2026-12-13):
  * one exact `Grade:` field in README.md, whose value equals atlas.json `grade`; prose never satisfies it;
  * packet ids are unique across everything the pull request changes and everything already on the base;
  * a new file in ANY legacy folder fails unless a migration entry issued from the BASE revision covers
    that exact folder and reviewed tree, so `SHA256SUMS-notes.md` is no longer a free pass and an operator
    project is not a blanket exemption;
  * a changed path outside a named folder is a NOTE when it is an existing file (maintenance), and a FAIL
    when it is a new file (a result cannot be dumped at a root);
  * migration entries are read from the base only, so a pull request cannot exempt itself, and each needs an
    exact path, a reviewed tree hash, an expiry date, a reviewer and a date.
"""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from atlas_gate import canonical_id, packet_grade, validate, _object

MIGRATIONS = "tools/checks/atlas/migrations.json"


def git(*args):
    return subprocess.check_output(["git", *args])


def changes(base, roots):
    """[(status, Path)] for the diff base..HEAD under the profile's roots, no renames."""
    out = git("diff", "--no-renames", "--name-status", "-z", base, "HEAD", "--", *roots)
    fields = out.split(b"\0")[:-1]
    return [(fields[i].decode().strip(), Path(fields[i + 1].decode()))
            for i in range(0, len(fields) - 1, 2)]


def tree_of(ref, path):
    try:
        out = subprocess.run(["git", "rev-parse", f"{ref}:{path}"],
                             capture_output=True, check=True)
        return out.stdout.decode().strip()
    except subprocess.CalledProcessError:
        return None


def registered_ids(ref, roots, changed_folders):
    """Reserve IDs on the trusted target even if HEAD is behind that target."""
    result = {}
    for item in git("ls-tree", "-r", "-z", ref, "--", *roots).split(b"\0"):
        if not item:
            continue
        meta, raw = item.split(b"\t", 1)
        if not raw.endswith(b"/atlas.json") or raw.count(b"/") != 2:
            continue
        path = Path(raw.decode())
        if path.parent in changed_folders:
            continue  # validated with the other changed packets in the resulting tree
        mode, kind, oid = meta.split()
        if kind != b"blob" or mode not in (b"100644", b"100755"):
            raise ValueError(f"{path}: expected a tracked regular record at base")
        record = json.loads(git("cat-file", "blob", oid.decode()), object_pairs_hook=_object)
        if not isinstance(record, dict) or not canonical_id(record.get("id")):
            raise ValueError(f"{path}: cannot determine the registered id at base")
        if record["id"] in result:
            raise ValueError(f"{path}: duplicate id at base")
        result[record["id"]] = str(path.parent)
    return result


def migrations(base, folders):
    """Migration entries issued at the trusted base revision, validated."""
    shown = subprocess.run(["git", "show", f"{base}:{MIGRATIONS}"], capture_output=True)
    if shown.returncode:
        return []
    raw = shown.stdout
    try:
        data = json.loads(raw, object_pairs_hook=_object)
    except ValueError:
        raise ValueError(f"{MIGRATIONS} at the base is not valid JSON")
    if not isinstance(data, dict) or not isinstance(data.get("entries"), list):
        raise ValueError(f"{MIGRATIONS} needs an entries array")
    entries = data["entries"]
    good = []
    for i, e in enumerate(entries):
        if not isinstance(e, dict):
            raise ValueError(f"{MIGRATIONS} entry {i} is not an object")
        for key in ("path", "reviewed_tree", "expires", "reviewer", "reviewed_on"):
            if not isinstance(e.get(key), str) or not e[key].strip():
                raise ValueError(f"{MIGRATIONS} entry {i} needs a nonempty {key}")
        if not re.fullmatch(r"[0-9a-f]{40}", e["reviewed_tree"]):
            raise ValueError(f"{MIGRATIONS} entry {i} reviewed_tree is not a 40-hex tree hash")
        try:
            expires = datetime.date.fromisoformat(e["expires"])
            reviewed = datetime.date.fromisoformat(e["reviewed_on"])
        except ValueError:
            raise ValueError(f"{MIGRATIONS} entry {i} has a date that is not YYYY-MM-DD")
        if e["path"] not in folders:
            continue
        if expires < datetime.date.today():
            print(f"NOTE {MIGRATIONS} entry {i} for {e['path']} expired on {e['expires']}")
            continue
        if reviewed > datetime.date.today() or expires < reviewed:
            raise ValueError(f"{MIGRATIONS} entry {i} has invalid review dates")
        good.append(e)
    return good


def migration_for(entries, folder, tree_hash):
    for e in entries:
        if e["path"] == folder and e["reviewed_tree"] == tree_hash:
            return e
    return None


def inspect(profile, base):
    roots = ["submissions"] if profile == "erdos" else ["research", "papers"]
    trusted = base                     # migration entries are read at the trusted base ref, never at the head
    base = git("merge-base", base, "HEAD").decode().strip()   # but judge only this branch's own delta
    delta = changes(base, roots)
    paths = [p for _, p in delta]

    problems = []
    shallow = [p for p in paths if len(p.parts) < 3]
    for p in shallow:
        status = next(s for s, q in delta if q == p)
        if status == "A":
            problems.append(f"{str(p)!r}: a result cannot be added directly under a root; "
                            "put it inside a named project folder")
        else:
            print(f"NOTE {str(p)!r}: outside a named folder; not judged")
    folders = sorted({Path(*p.parts[:2]) for p in paths if len(p.parts) >= 3})
    if not folders and not problems:
        print("No research folders changed")
        return problems

    entries = migrations(trusted, {str(f) for f in folders})
    ids = registered_ids(trusted, roots, set(folders))

    for folder in folders:
        name = str(folder)
        record = folder / "atlas.json"
        had_folder = git("ls-tree", "-r", "--name-only", "-z", base, "--", name).split(b"\0")[0] != b""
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
                record_at_head = record in index
                changed_here = [(st, str(q)) for st, q in delta if q == folder or folder in q.parents]
                if not record_at_head:
                    if any(tree_of(ref, str(record)) is not None for ref in (base, trusted, "HEAD")):
                        problems.append(f"{name!r}: cannot remove or replace a registered atlas.json "
                                        "with a non-regular file. Restore the packet or update from its base.")
                        continue
                    # No packet at HEAD. Only an exact correction of a SHA256SUMS that already exists at
                    # the base may take the manual path; everything else needs a packet or a base entry.
                    def manifest_correction(st, path):
                        return (st == "M" and Path(path).name == "SHA256SUMS" and Path(path) in index
                                and tree_of(base, path) is not None)
                    blocked = [q for st, q in changed_here if not manifest_correction(st, q)]
                    if blocked:
                        entry = migration_for(entries, name, tree_of("HEAD", name))
                        if entry is not None:
                            print(f"MIGRATED {name!r}: {len(blocked)} changed path(s) covered by the base entry "
                                  f"reviewed by {entry['reviewer']} on {entry['reviewed_on']}, "
                                  f"expires {entry['expires']}")
                            continue
                        if not had_folder:
                            problems.append(
                                f"{name!r}: a new folder needs atlas.json. Fix: add the record and its three "
                                f"local files, or obtain a migration entry at the base naming this folder and "
                                f"the exact tree the PR produces")
                        else:
                            problems.append(
                                f"{name!r}: changes a legacy folder without a packet: {sorted(blocked)}. "
                                f"Fix: add atlas.json, or obtain a migration entry at the base for this exact "
                                f"folder and reviewed tree; only a correction to an existing SHA256SUMS may "
                                f"pass without one")
                        continue
                    print(f"LEGACY {name!r}: SHA256SUMS correction only; review scope manually")
                    continue

                target = extract(record)
                data = json.loads(target.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    for key in ("replay", "receipt", "control"):
                        value = data.get(key)
                        if isinstance(value, str) and not Path(value).is_absolute() and ".." not in Path(value).parts:
                            extract(folder / value)
                errors = validate(target)
                if not errors:
                    readme = extract(folder / "README.md").read_text(encoding="utf-8")
                    packet_grade(readme, data["grade"])
                    manifest_path = folder / "SHA256SUMS"
                    if profile == "erdos" or tree_of("HEAD", str(manifest_path)) is not None:
                        manifest = extract(manifest_path).read_text(encoding="utf-8")
                        for path in (record, *(folder / data[k] for k in ("replay", "receipt", "control"))):
                            digest = hashlib.sha256((root / path).read_bytes()).hexdigest()
                            rel = path.relative_to(folder).as_posix()
                            if not any(line in (digest + "  " + rel, digest + " *" + rel)
                                       for line in manifest.splitlines()):
                                errors.append(f"missing or stale SHA256SUMS entry for {rel!r}")
                    seen = ids.get(data.get("id"))
                    if seen:
                        errors.append(f"id {data.get('id')!r} is also used by {seen}")
                    else:
                        ids[data.get("id")] = name
                if errors:
                    problems.extend(f"{name!r}: {error}" for error in errors)
                else:
                    print(f"PASS {name!r}: {data['id']!r} ({data['grade']})")
            except (OSError, ValueError, RecursionError) as error:
                problems.append(f"{name!r}: {error}")
    return problems


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=["erdos", "operator"])
    parser.add_argument("base", help="trusted base ref, e.g. origin/main")
    args = parser.parse_args()
    try:
        errors = inspect(args.profile, args.base)
    except (OSError, ValueError, RecursionError, subprocess.CalledProcessError) as error:
        errors = [str(error)]
    for message in errors:
        print("FAIL", message, file=sys.stderr)
    sys.exit(int(bool(errors)))
