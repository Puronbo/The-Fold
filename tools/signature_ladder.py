#!/usr/bin/env python3
"""Exact inertia of the signature ladder, by rational congruence.

`the-fold-signature.md` states the ladder:

    zero g_0        inertia (0, 0, n)      scalar signature 0
    fold J_H        inertia (n-1, 1, 0)    scalar signature n-2
    identity g_1    inertia (n, 0, 0)      scalar signature n
    point g_{-1}    inertia (0, n, 0)      scalar signature -n

This script builds each symmetric form as an integer or rational matrix and
diagonalizes it by congruence (Sylvester's law), so the inertia is computed
rather than restated.  The point reflection and the identity are diagonal; the
fold is `I - 2 u u^T` with `u` the unit normal `(1,...,1)/sqrt(n)`, which is
rational.  The zero is the zero matrix.

    python tools/signature_ladder.py              # the ladder for n = 2..5
    python tools/signature_ladder.py --n 6        # one dimension
    python tools/signature_ladder.py --json
    python tools/signature_ladder.py --selftest
"""

from __future__ import annotations

import argparse
import json
import sys
from fractions import Fraction


def matmul(left: list[list[Fraction]], right: list[list[Fraction]]) -> list[list[Fraction]]:
    rows = len(left)
    cols = len(right[0])
    inner = len(right)
    return [
        [sum((left[r][k] * right[k][c] for k in range(inner)), Fraction(0)) for c in range(cols)]
        for r in range(rows)
    ]


def transpose(matrix: list[list[Fraction]]) -> list[list[Fraction]]:
    return [list(row) for row in zip(*matrix)]


def identity(n: int) -> list[list[Fraction]]:
    return [[Fraction(int(r == c)) for c in range(n)] for r in range(n)]


def zero_matrix(n: int) -> list[list[Fraction]]:
    return [[Fraction(0) for _ in range(n)] for _ in range(n)]


def point_reflection(n: int) -> list[list[Fraction]]:
    return [[Fraction(-int(r == c)) for c in range(n)] for r in range(n)]


def fold(n: int) -> list[list[Fraction]]:
    """`I - 2 u u^T` for the unit normal `u = (1,...,1)/sqrt(n)`."""
    return [
        [Fraction(int(r == c)) - Fraction(2, n) for c in range(n)]
        for r in range(n)
    ]


def scale_family(k: int, n: int) -> list[list[Fraction]]:
    """The homothety `k I`."""
    return [[Fraction(k * int(r == c)) for c in range(n)] for r in range(n)]


def inertia(matrix: list[list[Fraction]]) -> tuple[int, int, int]:
    """Inertia `(positive, negative, zero)` by exact congruence.

    Sylvester's law: the counts are invariant under the congruence
    `A -> E^T A E`.  A zero diagonal entry with a nonzero off-diagonal is
    repaired by the congruence that adds that row and column to the pivot.
    """
    a = [[Fraction(x) for x in row] for row in matrix]
    n = len(a)
    positive = negative = null = 0

    for i in range(n):
        if a[i][i] == 0:
            j = next((j for j in range(i + 1, n) if a[j][i] != 0), None)
            if j is not None:
                e = identity(n)
                e[j][i] = Fraction(1)
                a = matmul(matmul(transpose(e), a), e)

        pivot = a[i][i]
        if pivot == 0:
            null += 1
            continue
        if pivot > 0:
            positive += 1
        else:
            negative += 1

        for r in range(i + 1, n):
            if a[r][i] == 0:
                continue
            factor = a[r][i] / pivot
            for c in range(i, n):
                a[r][c] -= factor * a[i][c]
            for c in range(i, n):
                a[c][r] = a[r][c]

    return positive, negative, null


def rank(matrix: list[list[Fraction]]) -> int:
    a = [[Fraction(x) for x in row] for row in matrix]
    n = len(a)
    m = len(a[0])
    r = 0
    for c in range(m):
        pivot = next((i for i in range(r, n) if a[i][c] != 0), None)
        if pivot is None:
            continue
        a[r], a[pivot] = a[pivot], a[r]
        scale = a[r][c]
        a[r] = [x / scale for x in a[r]]
        for i in range(n):
            if i != r and a[i][c] != 0:
                factor = a[i][c]
                a[i] = [x - factor * y for x, y in zip(a[i], a[r])]
        r += 1
        if r == n:
            break
    return r


def ladder(n: int) -> list[dict]:
    operators = [
        ("zero g_0", zero_matrix(n)),
        ("fold J_H", fold(n)),
        ("identity g_1", identity(n)),
        ("point reflection g_{-1}", point_reflection(n)),
    ]
    rows = []
    for name, matrix in operators:
        positive, negative, null = inertia(matrix)
        rows.append({
            "operator": name,
            "inertia": [positive, negative, null],
            "scalar_signature": positive - negative,
            "rank": rank(matrix),
        })
    return rows


def scalar_collision(n: int) -> tuple[dict, dict]:
    return ladder(n)[0], ladder(n)[1]


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []

    rules.append(check(
        "the zero is totally null: (0, 0, n) for n = 2..7",
        all(inertia(zero_matrix(n)) == (0, 0, n) for n in range(2, 8)),
    ))
    rules.append(check(
        "the identity and point reflection are the two full-rank ends",
        all(inertia(identity(n)) == (n, 0, 0) and inertia(point_reflection(n)) == (0, n, 0)
            for n in range(1, 8)),
    ))
    rules.append(check(
        "the fold has one negative direction: (n-1, 1, 0)",
        all(inertia(fold(n)) == (n - 1, 1, 0) for n in range(1, 8)),
    ))
    rules.append(check(
        "the homothety k I has inertia (n,0,0), (0,0,n), (0,n,0) by sign of k",
        all(
            inertia(scale_family(k, n))
            == ((n, 0, 0) if k > 0 else (0, n, 0) if k < 0 else (0, 0, n))
            for n in range(1, 7) for k in (-2, -1, 0, 1, 2)
        ),
    ))
    rules.append(check(
        "the scalar signature cannot separate the zero from the planar fold",
        inertia(zero_matrix(2))[0] - inertia(zero_matrix(2))[1] == 0
        and inertia(fold(2))[0] - inertia(fold(2))[1] == 0
        and inertia(zero_matrix(2)) != inertia(fold(2)),
    ))
    rules.append(check(
        "in one dimension the fold is the point reflection",
        fold(1) == point_reflection(1) and inertia(fold(1)) == (0, 1, 0),
    ))
    rules.append(check(
        "a matrix with a zero pivot is still read exactly",
        inertia([[Fraction(0), Fraction(1)], [Fraction(1), Fraction(0)]]) == (1, 1, 0)
        and inertia([[Fraction(1), Fraction(0), Fraction(0)],
                     [Fraction(0), Fraction(-2), Fraction(0)],
                     [Fraction(0), Fraction(0), Fraction(0)]]) == (1, 1, 1),
    ))

    say(f"selftest: {len(rules)} checks")
    return 0 if all(rules) else 1


def print_ladder(n: int) -> None:
    print(f"n = {n}")
    print("  operator                   inertia    scalar  rank")
    for row in ladder(n):
        p, q, z = row["inertia"]
        print(f"  {row['operator']:<24} ({p},{q},{z})".ljust(44)
              + f" {row['scalar_signature']:>4}   {row['rank']:>4}")
    print()


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, OSError):
        pass

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, default=0, help="one dimension (default: 2..5)")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args(argv)

    if args.selftest:
        return selftest()
    if args.n and args.n < 1:
        parser.error("--n must be positive")

    dimensions = [args.n] if args.n else [2, 3, 4, 5]
    if args.json:
        print(json.dumps({
            "schema": "the-fold/signature-ladder/v1",
            "ladder": [{"n": n, "rows": ladder(n)} for n in dimensions],
        }, indent=2, ensure_ascii=False))
    else:
        for n in dimensions:
            print_ladder(n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
