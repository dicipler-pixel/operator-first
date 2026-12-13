"""Optimize directly over the 12 retained bins, without first imposing opposite-edge equality."""

import csv
import itertools
import io
import zipfile
import hashlib
from decimal import Decimal
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linprog

from replay import read, BINS, distance, limits, need


def independent_parse(archive):
    # Read the original field order using positional indexing, then permute columns.
    need(
        hashlib.sha256(archive.read_bytes()).hexdigest()
        == "a521b5d28653b50565900138201a3f3e93d42b853850c053a1351eb9909e0952",
        "archive",
    )
    data = {}
    with zipfile.ZipFile(archive) as z:
        for name in z.namelist():
            base = Path(name).name
            if not base.startswith("Data_Measurement_Basis_"):
                continue
            basis = base[-6:-4]
            sign = "minus" if "_minus_" in name else "plus"
            r = csv.reader(io.StringIO(z.read(name).decode()))
            columns = next(r)
            selection = [6, 5, 7, 8, 9, 10]
            need(
                [columns[i] for i in selection]
                == [
                    "Coinc_" + p
                    for p in ("T1_R1", "T1_T2", "T1_R2", "R1_T2", "R1_R2", "T2_R2")
                ],
                "columns",
            )
            for j, row in enumerate(r):
                key = (sign, basis, j)
                need(key not in data, "duplicate source")
                data[key] = (Decimal(row[0]), tuple(Decimal(row[i]) for i in selection))
    return data


def lp(x, y, k, full, equal_cross=False):
    e = list(itertools.combinations(range(4), 2))
    incidence = np.array([[float(i in pair) for pair in e] for i in range(4)])
    # Bounds on 12 retained counts and unbounded nonnegative slack for absolute differences.
    cross = np.array([[0.0, 1.0, 1.0, 1.0, 1.0, 0.0]])
    P = np.eye(6) if full else cross
    size = P.shape[0]
    E = np.zeros((8 + int(equal_cross), 12 + size))
    E[:4, :6] = incidence
    E[4:8, 6:12] = incidence
    if equal_cross:
        E[8, :12] = np.hstack([cross, -cross])[0]
    A = np.block([[P, -P, -np.eye(size)], [-P, P, -np.eye(size)]])
    b = np.zeros(size * 2)
    target = np.r_[np.full(8, k), np.zeros(int(equal_cross))]
    sol = linprog(
        np.r_[np.zeros(12), np.ones(size)],
        A,
        b,
        E,
        target,
        bounds=[(0, v) for v in (*x, *y)] + [(0, None)] * size,
        method="highs",
    )
    need(sol.success, sol.message)
    need(
        max(abs(E @ sol.x - target)) < 1e-7 and max(A @ sol.x - b) < 1e-7, "LP residual"
    )
    need(max(abs(sol.x[:12] - np.rint(sol.x[:12]))) < 1e-6, "fractional optimizer")
    return sol.fun / (4 if full else 2)


def main(archive):
    bins = read(BINS)
    data = independent_parse(archive)
    need({k: v for k, (mm, v) in data.items()} == bins, "unmatched data")
    with BINS.open() as f:
        for r in csv.DictReader(f):
            need(
                Decimal(r["mm"]) == data[r["sign"], r["basis"], int(r["row"])][0], "mm"
            )
    k = 6854
    rows = []
    for (s, b, i), x in sorted(bins.items()):
        if s != "minus":
            continue
        y = bins["plus", b, i]
        need(data["minus", b, i][0] == data["plus", b, i][0], "stage mismatch")
        full = lp(x, y, k, True)
        coarse = lp(x, y, k, False)
        d, c, *_ = distance(limits(x), limits(y), k)
        need(abs(full - d) < 1e-6 and abs(coarse - c) < 1e-6, "LP disagreement")
        if not c:
            need(abs(lp(x, y, k, True, True) - d) < 1e-6, "equal-cross LP")
        swapped = (y[0], y[2], y[1], y[4], y[3], y[5])
        alt = lp(x, swapped, k, True, not c)
        need(abs(alt - distance(limits(x), limits(swapped), k)[0]) < 1e-6, "label swap")
        rows.append((b, i, d, c))
    need(
        abs(lp(bins["minus", "DA", 51], bins["plus", "DA", 51], k, True, True) - 4117)
        < 1e-6,
        "DA equal-cross witness",
    )
    print(
        "All 1,188 input rows and 594 stage matches checked. 2,367 linear programs passed."
    )
    for basis in sorted({b for b, i, d, c in rows}) + ["all"]:
        t = [(d, c) for b, i, d, c in rows if b == basis or basis == "all"]
        print(
            basis,
            len(t),
            "coarse positive",
            sum(c > 0 for d, c in t),
            "full positive",
            sum(d > 0 for d, c in t),
            "full only",
            sum(d > 0 == c for d, c in t),
            "ties",
            sum(d == 0 for d, c in t),
        )
    print("PASS")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
