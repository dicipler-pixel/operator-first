"""Extract the original six pair counts in a declared order. No network calls."""

import csv
from decimal import Decimal
import hashlib
import io
from pathlib import Path
import sys
import zipfile


def integer(s):
    d = Decimal(s)
    if not d.is_finite() or d < 0 or d != int(d):
        raise ValueError(s)
    return int(d)


def extract(archive):
    payload = Path(archive).read_bytes()
    if (
        hashlib.sha256(payload).hexdigest()
        != "a521b5d28653b50565900138201a3f3e93d42b853850c053a1351eb9909e0952"
    ):
        raise ValueError("wrong archive")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["sign", "basis", "row", "mm", "12", "13", "14", "23", "24", "34"])
    with zipfile.ZipFile(io.BytesIO(payload)) as z:
        for name in sorted(z.namelist()):
            if not Path(name).name.startswith("Data_Measurement_Basis_"):
                continue
            (sign,) = [s for s in ("minus", "plus") if "_" + s + "_" in name]
            basis = Path(name).stem.split("_")[-1]
            rows = list(csv.DictReader(io.StringIO(z.read(name).decode())))
            if len(rows) != 99:
                raise ValueError(name)
            for i, r in enumerate(rows):
                counts = [
                    integer(r["Coinc_" + p])
                    for p in ("T1_R1", "T1_T2", "T1_R2", "R1_T2", "R1_R2", "T2_R2")
                ]
                writer.writerow([sign, basis, i, r["Position_mm"], *counts])


if __name__ == "__main__":
    extract(sys.argv[1])
