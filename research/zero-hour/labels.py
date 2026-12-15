"""Keep the measured identities, then stress test them by swapping a single output."""

from replay import read, BINS, need, limits, distance, verify_edges
from collections import Counter
import csv
import sys


def align(x, y, k):
    # Largest shared same-side count. The remaining two matching levels form intervals.
    a = min(k, x[0], y[0])
    t = k - a

    def span(h):
        return max(0, t - h[2]), min(t, h[1])

    (lo, hi), (l, r) = span(x), span(y)
    need(lo <= hi and l <= r, "equal crossing infeasible")
    b = max(lo, min(l, hi))
    f = max(l, min(b, r))
    return (a, b, t - b), (a, f, t - f)


def main():
    raw = read(BINS)
    if len(sys.argv) > 1:
        f = open(sys.argv[1], "w", newline="")
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["basis", "row", "cross", "fixed", "swapped", "either", "K"])
    else:
        f = None
    for k in (1, 1000, 3000, 5000, 6854):
        by = {}
        for (s, b, i), x in sorted(raw.items()):
            if s != "minus":
                continue
            y = raw["plus", b, i]
            # 3 and 4 exchange at one output. Edges 13,14 and 23,24 exchange.
            swap = (y[0], y[2], y[1], y[4], y[3], y[5])
            p, q = limits(x), limits(y)
            d, c, *_ = distance(p, q, k)
            v, z, *_ = distance(p, limits(swap), k)
            need(c == z, "cross count changed")
            capacity = min(p[0], q[0]) + sum(
                min(a, t) for a, t in zip(sorted(p[1:]), sorted(q[1:]))
            )
            need(min(d, v) == max(0, k - capacity), "sorting check")
            if k == 6854 and f:
                writer.writerow([b, i, c, d, v, min(d, v), k])
            if c == 0:
                u2, w2 = align(p, limits(swap), k)
                verify_edges(x, u2, k)
                verify_edges(swap, w2, k)
                need(
                    u2[0] == w2[0] and abs(u2[1] - w2[1]) == v, "swapped equal crossing"
                )
                if k == 6854 and min(d, v) > 0:
                    print(
                        "label-robust with equal crossings",
                        b,
                        i,
                        "threshold",
                        capacity,
                        "swapped",
                        u2,
                        w2,
                    )
                u, w = align(p, q, k)
                verify_edges(x, u, k)
                verify_edges(y, w, k)
                need(u[0] == w[0] and abs(u[1] - w[1]) == d, "equal crossing")
                if (b, i, k) == ("DA", 51, 6854):
                    print(
                        "DA row 51 equal-cross triples", u, w, "minimum TV numerator", d
                    )
            by.setdefault(b, Counter()).update(
                fixed=d > 0, swapped=v > 0, either=min(d, v) > 0, cross=c > 0
            )
        totals = sum(by.values(), Counter())
        print(
            "K",
            k,
            {key: totals[key] for key in ["fixed", "swapped", "either", "cross"]},
        )
        if k == 6854:
            for b, t in by.items():
                print(b, dict(t))

    if f:
        f.close()


if __name__ == "__main__":
    main()
