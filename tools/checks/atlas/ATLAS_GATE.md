# Atlas gate v1

For a new result, put one `atlas.json` beside its README, code and committed receipt. Keep separate contributions in separate folders. This intake record is a proposed crossing. It grants no publication number or proof status. Use public sources only in a public PR.

## Example

The example is a finite control for the loss of sign. Create the three files in a new packet. The example code also performs the negative control. Replace it with evidence for the actual result.

```json
{
  "schema_version": 1,
  "id": "sign-collision-v1",
  "origin": "L2 Spectrum, signed trace at p = 5",
  "destination": "L4 Census, point count at the same prime",
  "operator": "Keep the square of the trace and try to recover 6 minus the trace.",
  "preserved": "Absolute value of the trace",
  "lost": "The sign of a nonzero trace",
  "conditions": "This control uses only the two integers -2 and 2.",
  "failure": "Both squares equal 4. The candidate counts differ.",
  "evidence": "Run python3 replay.py and compare stdout to replay.out. Exit 0 required.",
  "grade": "exhaustively replayed",
  "references": ["Continuous Atlas v6 B198, sign control only"],
  "novelty": "Independent two-input illustration of an existing identity",
  "next_question": "When can a second observation determine the sign?",
  "replay": "replay.py",
  "control": "replay.py",
  "receipt": "replay.out"
}
```

Save this as replay.py and regenerate replay.out with the command in the record.

```python
# SCRIPT: replay.py
a, b = -2, 2
if a*a != b*b or 6-a == 6-b:
    raise SystemExit(1)
print(6-a, 6-b)
```

Expected stdout is `8 4` and a newline. The test does not count points on the curve. Name the author and the unchecked scope in README.md. Use the repository's manifest convention.

## Policy beyond the schema (v1.2, review of 2026-12-13)

`atlas_gate.py` checks one record. `preflight.py` checks a pull request, and these rules apply to it:

- **Grade.** README.md must carry exactly one `Grade:` declaration (a plain line, or bold/heading around
  it). Its value must be one of the four labels and must equal `atlas.json`'s `grade`. Prose never declares a
  grade: "This is not proved." leaves the declaration count at zero, which fails. Duplicates and retired words
  fail. Write `Grade: measured` on its own line outside examples. Fenced code, indented code,
  block quotes and HTML comments cannot declare the grade. The shared function
  `atlas_gate.packet_grade(readme, expected)` returns the matching label or raises `ValueError`.
  Only a line-leading HTML opener can start a multiline block. Mid-line
  examples such as `<!--` and `<pre>` cannot hide later declarations, even
  without backticks. A complete inline comment hides only its own contents.
  Visible inline qualifiers (including HTML code) invalidate a bare grade.
  Only call it for registered packets. Legacy multi-claim paragraphs have their own review rule.
- **Identity.** Every changed packet needs an `id` distinct from other changed packets and from
  unchanged registrations at the trusted base, including the other Operator First root.
  Use lowercase ASCII letters and digits with single dots, hyphens or underscores
  between groups. Do not trim or fold identifiers. Preserve previous spellings as
  documented aliases when migrating to a canonical identifier.
  A folder may keep its own ID. Removing its registration fails even with a migration entry.
- **Legacy folders.** A folder that exists at the base without an `atlas.json` is *legacy*.
  - **Upgrading it is the normal path.** Adding `atlas.json` (with its replay, receipt and control) puts the
    folder on the packet path, and that record is then **fully validated** like any other: schema, one exact
    `Grade:` equal to the record, manifest coverage, id uniqueness. A migration entry never substitutes for
    that validation — a packet at HEAD is checked even when an entry also covers the folder.
  - **Without a packet**, only one change may pass: an exact correction of a `SHA256SUMS` file that already
    exists at the base (path modified, basename exactly `SHA256SUMS`). That prints LEGACY and exits 0.
    Everything else — a new file, a `SHA256SUMS-notes.md`, an edit to the README, an edit to a source file, a
    deletion — fails unless a migration entry covers the folder.
- **Migration entries** live at `tools/checks/atlas/migrations.json` and are read **only from the trusted base
  ref**, so a pull request cannot exempt itself. Each entry needs `path` (the exact folder), `reviewed_tree`
  (the 40-hex tree hash the reviewer examined), `expires` (YYYY-MM-DD), `reviewer` and `reviewed_on`. An expired
  entry grants no exemption. It does not block unrelated packets or a full upgrade. An entry applies to **any** folder without a packet at HEAD —
  a legacy folder that is being changed, **and a folder that is new in this pull request** — and only while the
  folder's tree at HEAD equals `reviewed_tree` exactly.
- **Roots.** A changed path outside a named folder is a NOTE when it is an existing file (maintenance edits such
  as `submissions/README.md`), and a failure when it is a **new** file: a result cannot be added directly under
  a root.

Run the policy tests with `python3 -m unittest discover -s tools/checks/atlas`.

## Preflight

Run from the repository root. The first command reads the working folder. The second compares committed HEAD with the merge base. Fetch origin/main first.

```sh
python3 tools/checks/atlas/atlas_gate.py PATH/TO/atlas.json
python3 tools/checks/atlas/preflight.py PROFILE origin/main
python3 -m unittest discover -s tools/checks/atlas -v
```

Use profile `erdos` for submissions/<result>. The packet must cover the record, replay, control and receipt in its own SHA256SUMS with folder-relative paths. Existing layout and manifest checks still apply. A manifest-only correction in an older unregistered folder remains eligible for manual review.

Use profile `operator` for new research/<project> and papers/<project> folders or updates to registered packets. A SHA256SUMS is optional here. If present it must cover the same files. Unregistered projects follow the same legacy rules as above. Keep original grades, sources and credits. Nothing here regenerates catalog files or assigns a grade to earlier work.

Origin and destination may use L0 calibration, L1 subspace, L2 spectrum, L3 wall, L4 census, L5 memory, L6 volume or L7 realizations. Define a new region if needed. Qualify references by edition or source. Record losses and misses even when the claim survives.

The base version of the preflight reads committed blobs only. The tests use synthetic data. CI does not execute arbitrary research scripts, verify the truth of a citation or grant READY. For independent review follow TASTE.md. Changes to checks need independent review before activation.
