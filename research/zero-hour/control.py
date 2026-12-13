"""Run positive and negative controls without changing inputs."""

from pathlib import Path
from tempfile import TemporaryDirectory
from replay import read, BINS, distance, need, verify_edges
from labels import align


def reject(fn, reason):
    try:
        fn()
    except ValueError as err:
        if str(err) != reason:
            raise
        print("REJECT", reason)
        return
    raise RuntimeError("invalid test accepted")


def main():
    need(len(read(BINS)) == 1188, "input coverage")
    with TemporaryDirectory() as folder:
        changed = Path(folder) / "bins.csv"
        changed.write_bytes(BINS.read_bytes() + b"\n")
        reject(lambda: read(changed), "unexpected input")
    reject(lambda: distance((0, 1, 1), (0, 0, 0), 1), "infeasible incidence")
    reject(lambda: verify_edges((1, 1, 1, 1, 1, 1), (1, 0, 0), 2), "unbalanced witness")
    reject(lambda: verify_edges((1, 1, 1, 1, 1, 0), (1, 0, 0), 1), "excess deletion")
    reject(lambda: align((1, 0, 0), (0, 1, 0), 1), "equal crossing infeasible")
    x = (58774, 1560, 4564)
    y = (1203, 654, 48716)
    need(distance(x, y, 6421)[:2] == (0, 0), "boundary tie")
    need(distance(x, y, 6422)[:2] == (1, 0), "one unit above")
    need(distance(x, y, 6854)[:2] == (433, 0), "reported gap")
    print("PASS")


if __name__ == "__main__":
    main()
