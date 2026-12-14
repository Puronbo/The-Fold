#!/usr/bin/env python3
"""Realization: the three classes, the four ceilings, and the measured table.

`the-fold-realization.md` asks what "mathematics is physical" can mean, then
separates finite, limit-realized, and host-required structures.  The checkable
parts:

  * the nine-row measured table: each fraction is the count over the total, the
    count rises, the mean is `0.692 +- 0.011`, the slope is `-0.002`, the first
    seven give `0.693 +- 0.010`, and rows 8 and 9 add `7/13` and `18/19`;
  * the cardinality ceiling: finitely describable strings are countable, and
    Cantor's diagonal subset is missing from any list;
  * the finiteness ceiling: no map from `n + 1` into `n` is injective;
  * the compactness ceiling: the sentences "at least n elements" are finitely
    satisfiable but have no finite model of the whole set;
  * the undecidability ceiling: the diagonal function differs from every listed
    function;
  * every finite group acts faithfully on itself (Cayley), so finite structures
    are realizable as permutations.

    python tools/realization_limits.py
    python tools/realization_limits.py --json
    python tools/realization_limits.py --selftest
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROW_RE = re.compile(r"\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*([0-9.]+)\s*\|")


def parse_table(note: str):
    rows = [
        (int(a), int(b), int(c), float(d))
        for a, b, c, d in ROW_RE.findall(note)
    ]
    return [(reading, count, total, quoted) for reading, count, total, quoted in rows]


def mean(values):
    return sum(values) / len(values)


def pop_std(values):
    mu = mean(values)
    return math.sqrt(sum((v - mu) ** 2 for v in values) / len(values))


def slope(points):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    xbar, ybar = mean(xs), mean(ys)
    return sum((x - xbar) * (y - ybar) for x, y in points) / sum(
        (x - xbar) ** 2 for x in xs
    )


def strings(limit: int, alphabet: str = "ab"):
    out = []
    length = 0
    while len(out) < limit:
        for word in product(alphabet, repeat=length):
            if len(out) >= limit:
                break
            out.append("".join(word))
        length += 1
    return out


def cantor_diagonal(subset_list, m: int):
    return frozenset(i for i in range(m) if i not in subset_list[i])


def power_set(m: int):
    return [frozenset(i for i in range(m) if mask >> i & 1) for mask in range(1 << m)]


def d3_mul(a, b):
    k1, j1 = a
    k2, j2 = b
    return ((k1 + (k2 if j1 == 0 else -k2)) % 3, j1 ^ j2)


def d3_elements():
    return [(k, j) for k in range(3) for j in range(2)]


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []

    note = " ".join((ROOT / "the-fold-realization.md").read_text(encoding="utf-8").split())
    table = parse_table(note)
    rules.append(check(
        "the measured table has nine rows, readings 1 through 9",
        len(table) == 9 and [row[0] for row in table] == list(range(1, 10)),
    ))
    rules.append(check(
        "each quoted fraction is its count over its total",
        all(abs(count / total - quoted) < 5e-4 for _, count, total, quoted in table),
    ))
    rules.append(check(
        "the count rises monotonically from 105 to 154",
        all(table[i][1] < table[i + 1][1] for i in range(len(table) - 1))
        and table[0][1] == 105 and table[-1][1] == 154,
    ))
    rules.append(check(
        "the eight intervals add 49: 154 - 105 = 49",
        table[-1][1] - table[0][1] == 49,
    ))
    fractions = [count / total for _, count, total, _ in table]
    rules.append(check(
        "the mean is 0.692 and the population standard deviation is 0.011",
        abs(mean(fractions) - 0.692) < 5e-4
        and abs(pop_std(fractions) - 0.011) < 5e-4,
    ))
    rules.append(check(
        "the slope is -0.002 per reading, inside the noise",
        abs(slope([(row[0], f) for row, f in zip(table, fractions)]) + 0.002) < 5e-4
        and abs(slope([(row[0], f) for row, f in zip(table, fractions)])) < pop_std(fractions),
    ))
    first7 = fractions[:7]
    rules.append(check(
        "the first seven readings give 0.693 +- 0.010",
        abs(mean(first7) - 0.693) < 5e-4 and abs(pop_std(first7) - 0.010) < 5e-4,
    ))
    rules.append(check(
        "row 8 adds 7/13 and row 9 adds 18/19",
        table[7][1] - table[6][1] == 7 and table[7][2] - table[6][2] == 13
        and table[8][1] - table[7][1] == 18 and table[8][2] - table[7][2] == 19
        and abs(7 / 13 - 0.538) < 5e-4 and abs(18 / 19 - 0.947) < 5e-4,
    ))
    rules.append(check(
        "the complement of the mean is the quoted 31 percent",
        abs((1.0 - mean(fractions)) - 0.31) < 5e-3,
    ))

    # The finiteness ceiling.
    def every_map_collides(n: int) -> bool:
        return all(
            len(set(values)) < n + 1
            for values in product(range(n), repeat=n + 1)
        )

    rules.append(check(
        "no map from n + 1 into n is injective, for n = 1..5",
        all(every_map_collides(n) for n in range(1, 6)),
    ))

    # The cardinality ceiling: strings are countable, power sets are not.
    words = strings(600)
    rules.append(check(
        "the first 600 strings over two letters are distinct, so finite descriptions are countable",
        len(words) == 600 and len(set(words)) == 600,
    ))
    rules.append(check(
        "Cantor: for every list of subsets of {0,1,2}, the diagonal subset is missing",
        all(
            cantor_diagonal(f, 3) not in f
            for f in product(power_set(3), repeat=3)
        ),
    ))

    # The compactness ceiling: "at least n" is finitely satisfiable, not finitely modelable.
    def satisfies(size: int, sentence: int) -> bool:
        return size >= sentence

    rules.append(check(
        "every finite subset of the at-least sentences has a finite model",
        all(
            all(satisfies(k, s) for s in range(1, k + 1))
            and k >= max(range(1, k + 1))
            for k in range(1, 8)
        ),
    ))
    rules.append(check(
        "no finite model satisfies all at-least sentences",
        all(not satisfies(N, N + 1) for N in range(1, 20)),
    ))

    # The undecidability ceiling: the diagonal function escapes every list.
    def diagonal_differs(fs, m: int) -> bool:
        g = [(fs[i](i) + 1) % m for i in range(m)]
        return all(g[j] != fs[j](j) for j in range(m))

    functions2 = [lambda x, c=c: c for c in range(2)]
    rules.append(check(
        "the diagonal function g(i) = f_i(i) + 1 differs from every listed function",
        all(diagonal_differs(f, 2) for f in product(functions2, repeat=2)),
    ))

    # Cayley: every finite group acts faithfully on itself.
    rules.append(check(
        "Z/n acts on itself without a nonzero fixed point, for n = 2..12",
        all(
            all((x + g) % n != x for g in range(1, n) for x in range(n))
            for n in range(2, 13)
        ),
    ))
    elems = d3_elements()
    rules.append(check(
        "D_3 acts faithfully on itself: every nonidentity left action has no fixed point",
        all(
            all(d3_mul(g, x) != x for x in elems)
            for g in elems if g != (0, 0)
        )
        and all(
            any(d3_mul(g, x) != d3_mul(h, x) for x in elems) or g == h
            for g in elems for h in elems
        ),
    ))
    def bijection(n: int) -> bool:
        letters = "abcdefgh"[:n]
        f = dict(zip(letters, range(n)))
        return set(f) == set(letters) and set(f.values()) == set(range(n))

    rules.append(check(
        "a finite set of size n is isomorphic to {0,...,n-1}, n = 1..8",
        all(bijection(n) for n in range(1, 9)),
    ))

    rules.append(check(
        "the note states the three readings and the middle path",
        "Simulating `ℤFC` does not explain `ℤFC`" in note
        and "Realization is the middle path" in note,
    ))
    rules.append(check(
        "the note states the compactness ceiling and the measured asymptote",
        "models never determine theories" in note
        and "a corpus whose exact column grows without bound, and whose ratio does not" in note,
    ))
    rules.append(check(
        "the note closes on the price list",
        "every structure has a price" in note,
    ))

    say(f"selftest: {len(rules)} checks")
    return 0 if all(rules) else 1


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, OSError):
        pass

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args(argv)

    if args.selftest:
        return selftest()

    note = (ROOT / "the-fold-realization.md").read_text(encoding="utf-8")
    table = parse_table(note)
    fractions = [count / total for _, count, total, _ in table]

    if args.json:
        print(json.dumps({
            "schema": "the-fold/realization-limits/v1",
            "rows": len(table),
            "mean": mean(fractions),
            "std": pop_std(fractions),
            "slope": slope([(row[0], f) for row, f in zip(table, fractions)]),
        }, indent=2, ensure_ascii=False))
        return 0

    print("realization: the measured table")
    print()
    print("  reading   count   total   fraction")
    for reading, count, total, quoted in table:
        print(f"  {reading:<9} {count:<7} {total:<7} {quoted:.3f}")
    print()
    print(f"  mean {mean(fractions):.3f}, std {pop_std(fractions):.3f}, "
          f"slope {slope([(row[0], f) for row, f in zip(table, fractions)]):.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
