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

## Preflight

Run from the repository root. The first command reads the working folder. The second compares committed HEAD with the merge base. Fetch origin/main first.

```sh
python3 tools/checks/atlas/atlas_gate.py PATH/TO/atlas.json
python3 tools/checks/atlas/preflight.py PROFILE origin/main
python3 -m unittest discover -s tools/checks/atlas -v
```

Use profile `erdos` for submissions/<result>. The packet must cover the record, replay, control and receipt in its own SHA256SUMS with folder-relative paths. Existing layout and manifest checks still apply. A manifest-only correction in an older unregistered folder remains eligible for manual review.

Use profile `operator` for new research/<project> and papers/<project> folders or updates to registered packets. Legacy folders are reported for review. Changes inside unregistered existing projects still need manual classification. Keep original grades, sources and credits. Nothing here regenerates catalog files or assigns a grade to earlier work.

Origin and destination may use L0 calibration, L1 subspace, L2 spectrum, L3 wall, L4 census, L5 memory, L6 volume or L7 realizations. Define a new region if needed. Qualify references by edition or source. Record losses and misses even when the claim survives.

The base version of the preflight reads committed blobs only. The tests use synthetic data. CI does not execute arbitrary research scripts, verify the truth of a citation or grant READY. For independent review follow TASTE.md. Changes to checks need independent review before activation.
