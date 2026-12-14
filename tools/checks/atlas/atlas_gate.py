#!/usr/bin/env python3
# SCRIPT: atlas_gate.py
"""Check the shape and local evidence of Atlas records without running submissions."""
import argparse
import json
from pathlib import Path, PureWindowsPath
import re
import stat

TEXT = ("id", "origin", "destination", "operator", "preserved", "lost",
        "conditions", "failure", "evidence", "novelty", "next_question")
GRADES = ("proved", "exhaustively replayed", "measured", "open")
FILES = ("replay", "receipt", "control")
PLACEHOLDER = re.compile(
    r"(?:to[ -]?do|tbd|tbc|fixme|n/?a|none|null|unknown|placeholder|dummy|"
    r"fill (?:this )?in|to be (?:determined|completed)|x{2,}|<[^>]*>|\[[^]]*\])",
    re.I,
)


# End assertion also rejects a final newline in JSON Schema implementations
# where "$" alone can match just before it.
ID_PATTERN = r"^[a-z0-9]+(?:[._-][a-z0-9]+)*(?![\s\S])"


def canonical_id(value):
    return isinstance(value, str) and bool(re.fullmatch(ID_PATTERN, value))


def _after_span(ticks, tail, lines, index):
    """Consume a matched inline span, which can cross soft line breaks."""
    closer = re.compile(r"(?<!`)" + ticks + r"(?!`)")
    cursor = index
    while True:
        match = closer.search(tail)
        if match:
            return tail[match.end():], cursor
        if cursor == len(lines):
            return None
        tail = lines[cursor]
        if not tail.strip() or re.match(r" {0,3}(?:`{3,}|~{3,}|>|#{1,6}\s)", tail):
            return None
        cursor += 1


def packet_grade(readme, expected):
    """Strict field for registered packets. Leave legacy multi-claim prose to its own rule."""
    values = []
    fence = None
    hidden_until = None
    lines = readme.splitlines()
    index = 0
    while index < len(lines):
        line = lines[index]
        index += 1
        if fence:
            if re.fullmatch(r" {0,3}" + fence[0] + "{%d,}" % len(fence) + r"[ \t]*", line):
                fence = None
            continue
        if not hidden_until:
            marker = re.match(r" {0,3}(`{3,}|~{3,})", line)
            if marker:
                fence = marker[1]
                continue
            if line.startswith(("    ", "\t", ">")):
                continue
        # Only a physical line opener can begin a multiline HTML block.
        # Track this before consuming spans, escapes or an earlier comment.
        block_start = not hidden_until and re.match(
            r" {0,3}(?=<!--|<(?:pre|code|script|style|textarea)\b[^>]*>)", line, re.I)

        visible = ""
        while line:
            if hidden_until:
                end = line.lower().find(hidden_until)
                if end < 0:
                    break
                line = line[end + len(hidden_until):]
                hidden_until = None
                continue
            tag = re.search(r"\\[\\<`]|`+|<!--|<(pre|code|script|style|textarea)\b[^>]*>", line, re.I)
            if not tag:
                visible += line
                break
            visible += line[:tag.start()]
            if tag[0].startswith("\\"):
                # An escaped opener is visible text, not a hidden block.
                visible += tag[0]
                line = line[tag.end():]
                continue
            if tag[0].startswith("`"):
                # Keep a visible marker even when the example spans lines.
                visible += tag[0]
                line = line[tag.end():]
                after = _after_span(tag[0], line, lines, index)
                if after is not None:
                    line, index = after
                continue
            if not block_start:
                # A complete inline comment hides only its own contents.
                # An example in prose must never swallow the next field.
                end = line.find("-->", tag.end()) if not tag[1] else -1
                if end >= 0:
                    line = line[end + 3:]
                else:
                    visible += tag[0]
                    line = line[tag.end():]
                continue
            block_start = False
            if tag[1] and tag[1].lower() in ("pre", "code", "textarea"):
                # The rendered content is visible. Retain a marker so a
                # qualifier after a declaration cannot silently disappear.
                visible += tag[0]
            hidden_until = f"</{tag[1].lower()}>" if tag[1] else "-->"
            line = line[tag.end():]
        line = visible
        # Only a top-level declaration counts, never indented code or a quoted example.
        field = re.fullmatch(r" {0,3}(?:#{1,6}[ \t]+)?(?:\*\*)?grade(?:\*\*)?[ \t]*:"
                             r"(?:\*\*)?[ \t]*(.*?)[ \t]*", line, re.I)
        if field:
            values.append(field[1].removeprefix("**").removesuffix("**"))
    if len(values) != 1:
        raise ValueError(f"README.md must carry exactly one 'Grade:' declaration, found {len(values)}")
    if values[0] not in GRADES:
        raise ValueError(f"README.md Grade {values[0]!r} is not one of " + ", ".join(GRADES))
    if values[0] != expected:
        raise ValueError(f"README.md Grade {values[0]!r} contradicts atlas.json grade {expected!r}")
    return values[0]


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key {key!r}")
        result[key] = value
    return result


def _invalid_number(value):
    raise ValueError(f"invalid JSON number {value}")


def _text(value):
    if not isinstance(value, str):
        return False
    core = value.strip().strip(" .:?!-")
    return (any(ch.isalnum() for ch in core)
            and not PLACEHOLDER.fullmatch(core)
            and not re.search(r"[\ud800-\udfff]", value))


def _file(path):
    # Check each component before descending, including the record's parents.
    for part in (*reversed(path.parents), path):
        if part.is_symlink():
            raise ValueError("symlinks are forbidden")
    if not stat.S_ISREG(path.stat().st_mode):
        raise ValueError("expected a regular file")
    with path.open("rb") as f:
        if not any(chunk.strip() for chunk in iter(lambda: f.read(65536), b"")):
            raise ValueError("empty or whitespace-only file")


def validate(path):
    """Return all detected errors for one JSON record, or an empty list."""
    path = Path(path)
    try:
        _file(path)
        data = json.loads(path.read_text(encoding="utf-8"),
                          object_pairs_hook=_object, parse_constant=_invalid_number)
    except (ValueError, OSError, RecursionError) as exc:
        return [f"cannot read record: {exc}"]
    if not isinstance(data, dict):
        return ["expected a JSON object"]
    errors = []
    version = data.get("schema_version")
    if type(version) is not int or version != 1:
        errors.append("schema_version must be the integer 1")
    for key in TEXT:
        if not _text(data.get(key)):
            errors.append(f"{key}: missing text or placeholder")
    if not canonical_id(data.get("id")):
        errors.append("id: use lowercase ASCII letters and digits separated by single dots, underscores or hyphens")
    if data.get("grade") not in GRADES:
        errors.append("grade must be one of " + ", ".join(GRADES))
    refs = data.get("references")
    if not isinstance(refs, list) or not refs:
        errors.append("references must be a nonempty array")
    else:
        for i, ref in enumerate(refs):
            if (not _text(ref) or re.fullmatch(r"\s*#?B\d+\s*", ref, re.I)
                    or not re.search(r"\w.{2,}\w", ref)):
                errors.append(f"references[{i}]: name an edition or source")
    for key in FILES:
        name = data.get(key)
        if (not isinstance(name, str) or not name or PureWindowsPath(name).anchor
                or "\\" in name or any(c in name for c in "\0\r\n")
                or any(p in ("", ".", "..") for p in name.split("/"))):
            errors.append(f"{key}: expected a local relative file path")
            continue
        target = path.parent / name
        if target == path or (key == "receipt" and name in (data.get("replay"), data.get("control"))):
            errors.append(f"{key}: record and receipt require separate files")
            continue
        try:
            _file(target)
        except (OSError, ValueError) as exc:
            errors.append(f"{key}: {exc}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("records", nargs="+", type=Path)
    failed = False
    for path in parser.parse_args().records:
        errors = validate(path)
        failed |= bool(errors)
        print(f"{'FAIL' if errors else 'PASS'} {str(path)!r}")
        for error in errors:
            print(f"  {error}")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
