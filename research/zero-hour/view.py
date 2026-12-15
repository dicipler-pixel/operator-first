"""Bundle the 594 matched records in an offline page. Run in this folder."""

import csv
import json
from decimal import Decimal
from pathlib import Path
from replay import BINS, read, need

raw = read(BINS)
with BINS.open() as f:
    positions = {
        (r["sign"], r["basis"], int(r["row"])): Decimal(r["mm"])
        for r in csv.DictReader(f)
    }
data = {}
for (s, b, i), x in sorted(raw.items()):
    if s != "minus":
        continue
    need(positions[s, b, i] == positions["plus", b, i], "stage mismatch")
    data.setdefault(b, []).append([float(positions[s, b, i]), x, raw["plus", b, i]])
template = Path("pairs.template").read_text()
need(template.count("__BINS__") == 1, "template marker")
print(template.replace("__BINS__", json.dumps(data, separators=(",", ":"))), end="")
