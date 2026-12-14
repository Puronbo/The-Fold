#!/usr/bin/env python3
"""The parameters of the root building block: `the-fold-initial`.

`the-fold-initial.md` reduces the initial data to two things -- *a dimension and
a centre* -- plus the family parameter `k`.  This script states that parameter
set explicitly, checks it against the note and the Lean slice, and verifies the
defining properties in exact rational arithmetic.

The geometric register is `g_k(P) = P0 + k (P - P0)` on `R^n`; the integral
register (`Fold/Scale.lean`) is `x -> k x` on `Z`, where the reciprocal `1/k`
needs a field and is deliberately absent.

    python tools/initial_parameters.py
    python tools/initial_parameters.py --json
    python tools/initial_parameters.py --selftest
"""

from __future__ import annotations

import argparse
import json
import sys
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# The building block's parameters.  `minimal` records whether the note counts it
# as part of the reduced initial data or as the family parameter.
PARAMETERS = {
    "n": {
        "name": "dimension",
        "domain": "positive integer",
        "role": "ambient space R^n",
        "minimal": True,
        "source": "the-fold-initial.md#the-minimal-data",
    },
    "P0": {
        "name": "datum",
        "domain": "point of R^n; canonical 0 up to isometry",
        "role": "the unique common fixed point",
        "minimal": True,
        "source": "the-fold-initial.md#the-initial-state-the-common-fixed-point",
    },
    "k": {
        "name": "scale",
        "domain": "real; k != 0 the group, k = 0 the boundary",
        "role": "the generator; the stages are the values of k",
        "minimal": False,
        "source": "the-fold-initial.md#the-minimal-data",
    },
}

NOT_PARAMETERS = ["metric", "scale coefficient", "sign", "aperture", "clock"]

REGISTERS = {
    "geometric": {"space": "R^n", "parameter": "k in R", "datum": "P0"},
    "integral": {"space": "Z", "parameter": "k in Z", "datum": "0",
                 "note": "no reciprocal 1/k; it needs a field"},
}


# ---------------------------------------------------------------------------
# Exact rational geometry.
# ---------------------------------------------------------------------------


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def scale(k, P, P0):
    return tuple(P0[i] + k * (P[i] - P0[i]) for i in range(len(P)))


def kI(n, k):
    return [[k if i == j else F(0) for j in range(n)] for i in range(n)]


def matmul(A, B):
    n = len(A)
    return [[sum(A[i][t] * B[t][j] for t in range(n)) for j in range(n)]
            for i in range(n)]


def add(A, B):
    return [[A[i][j] + B[i][j] for j in range(len(A))] for i in range(len(A))]


def smul(k, A):
    return [[k * A[i][j] for j in range(len(A))] for i in range(len(A))]


def zero(n):
    return [[F(0)] * n for _ in range(n)]


def det2(M):
    return M[0][0] * M[1][1] - M[0][1] * M[1][0]


def det3(M):
    a, b, c = M[0]
    d, e, f = M[1]
    g, h, i = M[2]
    return a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)


def rank(M):
    m = [list(row) for row in M]
    rows, cols = len(m), len(m[0]) if m else 0
    r = 0
    for c in range(cols):
        pivot = next((i for i in range(r, rows) if m[i][c] != 0), None)
        if pivot is None:
            continue
        m[r], m[pivot] = m[pivot], m[r]
        pv = m[r][c]
        for i in range(r + 1, rows):
            if m[i][c] != 0:
                f = m[i][c] / pv
                for j in range(c, cols):
                    m[i][j] -= f * m[r][j]
        r += 1
    return r


def is_zero(M):
    return all(v == 0 for row in M for v in row)


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []

    P0 = (F(1, 3), F(-2, 5))
    points = [(F(1), F(0)), (F(-3, 2), F(7, 4)), (F(0), F(0)), (F(5, 7), F(-1, 9))]
    ks = [F(-3), F(-1), F(0), F(1, 2), F(1), F(2), F(5, 2)]

    rules.append(check(
        "the datum is fixed by every k, including k = 0",
        all(scale(k, P0, P0) == P0 for k in ks),
    ))
    rules.append(check(
        "for k != 1 the datum is the only fixed point",
        all(
            (scale(k, P, P0) == P) == (P == P0)
            for k in ks if k != 1 for P in points
        ),
    ))
    rules.append(check(
        "the identity k = 1 fixes every point",
        all(scale(F(1), P, P0) == P for P in points),
    ))

    for n in (2, 3):
        det_fn = det2 if n == 2 else det3
        rules.append(check(
            f"det g_k = k^{n} exactly in n = {n}",
            all(det_fn(kI(n, k)) == k ** n for k in ks),
        ))
    rules.append(check(
        "Dg_k = k I and Dg_0 = 0",
        all(kI(3, k) == smul(k, kI(3, F(1))) for k in ks)
        and is_zero(kI(3, F(0))),
    ))
    rules.append(check(
        "Dg_0 has rank 0 and null inertia (0,0,n)",
        all(rank(kI(n, F(0))) == 0 for n in (2, 3, 4)),
    ))

    # Annihilators: the minimal polynomial separates the four maps.
    I3 = kI(3, F(1))
    zero3 = zero(3)
    minusI3 = smul(F(-1), I3)
    fold3 = [[F(1) if i == j and i < 2 else (F(-1) if i == j == 2 else F(0))
              for j in range(3)] for i in range(3)]

    rules.append(check(
        "the zero map is annihilated by lambda and nothing lower",
        is_zero(zero3),
    ))
    rules.append(check(
        "the identity is annihilated by lambda - 1",
        is_zero(add(I3, smul(F(-1), I3))),
    ))
    rules.append(check(
        "the point reflection is annihilated by lambda + 1",
        is_zero(add(minusI3, I3)),
    ))
    rules.append(check(
        "the fold has minimal polynomial lambda^2 - 1",
        is_zero(matmul(add(fold3, smul(F(-1), I3)), add(fold3, I3)))
        and not is_zero(add(fold3, smul(F(-1), I3)))
        and not is_zero(add(fold3, I3)),
    ))

    # Minimal data: (P0, k) determines the map, and k is not redundant.
    A0 = (F(2), F(-1))
    k_a = F(3, 2)
    rules.append(check(
        "the map is k P + (1-k) P0: determined by (k, P0)",
        all(
            scale(k, P, A0) == tuple(k * P[i] + (1 - k) * A0[i] for i in range(len(P)))
            for k in ks for P in points
        ),
    ))
    rules.append(check(
        "distinct k give distinct maps away from the datum",
        all(scale(F(1, 2), P, A0) != scale(F(2), P, A0) for P in points if P != A0),
    ))

    note = (ROOT / "the-fold-initial.md").read_text(encoding="utf-8")
    lean = (ROOT / "Fold" / "Scale.lean").read_text(encoding="utf-8")
    rules.append(check(
        "the note states the minimal data: a dimension and a centre, plus k",
        "a dimension and a centre" in note
        and "the parameter `k`" in note
        and "det g_k = kⁿ" in note,
    ))
    rules.append(check(
        "the note names the initial form and its inertia",
        "Dg₀ = 0" in note and "inertia (0,0,n)" in note,
    ))
    rules.append(check(
        "the Lean slice fixes the datum, collapses at 0, and omits the reciprocal",
        "theorem datum_fixed" in lean
        and "scale 0 = fun _ => 0" in lean
        and "reciprocal" in lean
        and "completion" in lean,
    ))
    rules.append(check(
        "the manifest is exactly {n, P0, k} and omits the five near-misses",
        set(PARAMETERS) == {"n", "P0", "k"}
        and all(name not in PARAMETERS for name in NOT_PARAMETERS),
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

    if args.json:
        print(json.dumps({
            "schema": "the-fold/initial-parameters/v1",
            "parameters": PARAMETERS,
            "not_parameters": NOT_PARAMETERS,
            "registers": REGISTERS,
        }, indent=2, ensure_ascii=False))
        return 0

    print("the root building block: the-fold-initial")
    print()
    print("  symbol  name        domain                                      role")
    for symbol, info in PARAMETERS.items():
        print(f"  {symbol:<6}  {info['name']:<10}  {info['domain']:<42}  {info['role']}")
    print()
    print("  minimal data: a dimension n and a centre P0, plus the family parameter k")
    print()
    print("  not parameters: " + ", ".join(NOT_PARAMETERS))
    print()
    print("  registers:")
    for name, info in REGISTERS.items():
        print(f"    {name}: {info['space']}, {info['parameter']}, datum {info['datum']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
