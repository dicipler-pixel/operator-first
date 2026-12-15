"""How much pairing disagreement is forced after allowing every balanced deletion?"""

import csv
import hashlib
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
BINS = HERE / "bins.csv"
EXPECTED = "d17cda943d39dbbd57a3f755968910f266ab32584f0b9fa62d5dc50878a89a06"


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def read(path):
    need(hashlib.sha256(path.read_bytes()).hexdigest() == EXPECTED, "unexpected input")
    rows = {}
    with path.open() as f:
        for r in csv.DictReader(f):
            key = r["sign"], r["basis"], int(r["row"])
            counts = tuple(int(r[p]) for p in ("12", "13", "14", "23", "24", "34"))
            need(min(counts) >= 0 and key not in rows, "duplicate or negative")
            rows[key] = counts
    need(
        set(rows)
        == set(
            product(("minus", "plus"), ("AA", "DA", "DD", "HH", "HV", "VV"), range(99))
        ),
        "coverage",
    )
    return rows


def limits(edges):
    return tuple(min(a, b) for a, b in zip(edges[:3], edges[::-1]))


def fill(budget, h):
    result = []
    for v in h:
        result.append(min(v, budget))
        budget -= result[-1]
    need(budget == 0, "insufficient capacity")
    return tuple(result)


def distance(x, y, k):
    need(0 < k <= min(sum(x), sum(y)), "infeasible incidence")
    common = tuple(min(a, b) for a, b in zip(x, y))
    lower = max(0, k - sum(common))
    base = fill(k - lower, common)

    def witness(cap):
        spare = tuple(a - b for a, b in zip(cap, base))
        return tuple(a + b for a, b in zip(base, fill(lower, spare)))

    a, b = witness(x), witness(y)
    need(sum(abs(u - v) for u, v in zip(a, b)) == 2 * lower, "distance certificate")
    lo1, hi1 = max(0, k - x[0]), min(k, x[1] + x[2])
    lo2, hi2 = max(0, k - y[0]), min(k, y[1] + y[2])
    reduced = max(0, lo1 - hi2, lo2 - hi1)
    need(0 <= reduced <= lower <= k, "coarse distance")
    return lower, reduced, a, b


def verify_edges(raw, retained, k):
    e = retained + retained[::-1]
    need(all(0 <= q <= p for p, q in zip(raw, e)), "excess deletion")
    a, b, c, d, g, f = e
    need(a + b + c == a + d + g == b + d + f == c + g + f == k, "unbalanced witness")


def exhaustive():
    # Independent enumeration of entire attainable sets for small inputs.
    books = {}
    for h in product(range(4), repeat=3):
        for a in product(*(range(v + 1) for v in h)):
            if sum(a) > 0:
                books.setdefault((h, sum(a)), []).append(a)
    checked = 0
    for x, y in product(product(range(4), repeat=3), repeat=2):
        for k in range(1, min(sum(x), sum(y)) + 1):
            choices = list(product(books[x, k], books[y, k]))
            p = min(sum(abs(u - v) for u, v in zip(a, b)) for a, b in choices)
            q = min(abs(a[0] - b[0]) for a, b in choices)
            d, c, *_ = distance(x, y, k)
            need((2 * d, c) == (p, q), "enumeration disagreement")
            checked += 1
    need(distance((0, 1, 0), (0, 0, 1), 1)[:2] == (1, 0), "partner-only change")
    need(distance((1, 1, 1), (1, 1, 1), 2)[:2] == (0, 0), "identical control")
    print("small exhaustive comparisons", checked)


def main():
    exhaustive()
    raw = read(BINS)
    caps = {key: limits(v) for key, v in raw.items()}
    signs = ("minus", "plus")
    bases = sorted({k[1] for k in caps})
    pooled = min(map(sum, caps.values()))

    def compare(pairs, k):
        n = zero = improved = rescued = 0
        best = coarse = k + 1
        example = None
        for i, j in pairs:
            d, c, a, b = distance(caps[i], caps[j], k)
            verify_edges(raw[i], a, k)
            verify_edges(raw[j], b, k)
            best = min(best, d)
            coarse = min(coarse, c)
            zero += d == 0
            improved += d > c
            rescued += d > 0 == c
            n += 1
            if d > c and (example is None or d - c > example[0]):
                example = (d - c, i, j, d, c, a, b)
        need(n > 0, "empty comparison")
        return [n, best, coarse, zero, improved, rescued], example

    print("scope sign basis radius K pairs minTV*K minCross*K TVties improved rescued")
    for scope in ("within", "pooled"):
        for sign in signs:
            k = (
                min(sum(v) for i, v in caps.items() if i[0] == sign)
                if scope == "within"
                else pooled
            )
            for mode in ("same", "all"):
                for r in range(13):
                    edges = list(range(r + 1)) + list(range(98 - r, 99))
                    pairs = (
                        ((sign, b, i), (sign, c, j))
                        for b in bases
                        for c in bases
                        if b == c or mode == "all"
                        for i in range(49 - r, 50 + r)
                        for j in edges
                    )
                    values, ex = compare(pairs, k)
                    print(scope, sign, mode, r, k, *values)
                    if r in (0, 12):
                        print("best improvement", ex)
    values, ex = compare(
        ((("minus", b, i), ("plus", b, i)) for b in bases for i in range(99)), pooled
    )
    print("across preparations same basis and row", pooled, *values)
    print("best improvement", ex)
    print("PASS")


if __name__ == "__main__":
    main()
