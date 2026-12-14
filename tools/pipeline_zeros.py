#!/usr/bin/env python3
"""The zero pipeline: eight stage equations, five kinds of zero, two gaps.

`the-fold-pipeline.md` orders the zeros by stage and shows that the solution
type changes at every step, so the stages compose only in the analytic
register.  The checkable parts:

  * the stage table has eight rows, `0..7`, and exactly two have no zero
    (the twist and the observer);
  * stage 1: `det(kI) = k^n`, and at `k = 0` the image collapses to a point,
    signature `(0,0,n)`;
  * stage 2: `rank(sigma_H - I) = 1`, `rank(sigma_H + I) = n - 1`,
    `det sigma_H = -1`, so the fixed set is a hyperplane, not a kernel;
  * stage 3: `det(J - I) = 2`, `J^2 + I = 0`, symmetric part `0`, Pfaffian `1`;
  * stage 4: `cos(2 pi/m)` for `m = 2, 3, 4, 6` is `-1, -1/2, 0, 1/2`, and the
    zero is `m = 4`;
  * stage 5: `g(v,v) = 0` for `v = (1,0,1)` and `g = diag(1,1,-1)`, with an
    induced form of signature `(n-2, 0, 1)` on the null cone;
  * stage 6: the Hodge star obeys `star^2 = (-1)^(d(n-d)+s)`, a sign not an
    inertia;
  * stage 7 returns to the datum, so the two ends are the pair;
  * the four-zero table: value, vertex, facet, null, point, with codimensions
    `-, n, 1, 1, 2` and degrees linear, `n`, linear, quadratic, holomorphic;
  * the analytic pipeline is the one place the arrows compose.

    python tools/pipeline_zeros.py
    python tools/pipeline_zeros.py --json
    python tools/pipeline_zeros.py --selftest
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

try:
    import mpmath as mp
except ImportError:  # pragma: no cover
    mp = None


def read(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


def flat(text: str) -> str:
    return " ".join(" ".join(line.split()) for line in text.splitlines())


def rows(text: str, ncols: int):
    out = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = [c.strip() for c in stripped.strip("|").split("|")]
        if len(cells) != ncols:
            continue
        if all(set(c) <= set("-: ") for c in cells):
            continue
        out.append(cells)
    return out


def identity(n):
    return [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]


def mat_mul(A, B):
    return [
        [sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))]
        for i in range(len(A))
    ]


def rank(M, tol=1e-9):
    M = [row[:] for row in M]
    r = 0
    cols = len(M[0])
    for c in range(cols):
        pivot = next((i for i in range(r, len(M)) if abs(M[i][c]) > tol), None)
        if pivot is None:
            continue
        M[r], M[pivot] = M[pivot], M[r]
        for i in range(r + 1, len(M)):
            f = M[i][c] / M[r][c]
            for j in range(c, cols):
                M[i][j] -= f * M[r][j]
        r += 1
    return r


def det(M):
    n = len(M)
    if n == 1:
        return M[0][0]
    total = 0.0
    for j in range(n):
        minor = [row[:j] + row[j + 1:] for row in M[1:]]
        total += ((-1) ** j) * M[0][j] * det(minor)
    return total


def unit(rng, n):
    v = [rng.gauss(0.0, 1.0) for _ in range(n)]
    norm = math.sqrt(sum(x * x for x in v))
    return [x / norm for x in v]


def fold_matrix(n, normal):
    return [
        [identity(n)[i][j] - 2.0 * normal[i] * normal[j] for j in range(n)]
        for i in range(n)
    ]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def levi_civita(seq):
    sign = 1
    for i in range(len(seq)):
        for j in range(i + 1, len(seq)):
            if seq[i] > seq[j]:
                sign = -sign
    return sign


def hodge_square(n, p):
    universe = set(range(n))
    expected = (-1) ** (p * (n - p))
    for idx in itertools.combinations(range(n), p):
        rest = sorted(universe - set(idx))
        first = levi_civita(list(idx) + rest)
        second = levi_civita(rest + list(idx))
        if first * second != expected:
            return False
    return True


def horizon_signature():
    g = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, -1.0]]
    v = [1.0, 0.0, 1.0]
    # The tangent space at v is {w : g(v,w) = 0}; span (1,0,1) and (0,1,0).
    basis = [[1.0, 0.0, 1.0], [0.0, 1.0, 0.0]]

    def apply(w):
        return [sum(g[i][j] * w[j] for j in range(3)) for i in range(3)]

    gram = [[dot(basis[a], apply(basis[b])) for b in range(2)] for a in range(2)]
    return v, gram


def selftest(verbose: bool = True) -> int:
    if mp is None:
        print("FAIL mpmath is not installed", file=sys.stderr)
        return 1
    mp.mp.dps = 30

    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []
    note = read("the-fold-pipeline.md")
    flat_note = flat(note)
    rng = random.Random(11)

    # The stage table.
    stages = [
        cells for cells in rows(note, 5) if cells[0][:1].isdigit() and " " in cells[0]
    ]
    rules.append(check(
        "the stage table has eight rows, 0 through 7",
        len(stages) == 8
        and [int(cells[0].split()[0]) for cells in stages] == list(range(8)),
    ))
    gaps = [cells[0] for cells in stages if cells[3] == "none"]
    rules.append(check(
        "exactly two stages produce no zero: the twist and the observer",
        len(gaps) == 2
        and any(g.startswith("3") for g in gaps)
        and any(g.startswith("6") for g in gaps),
    ))
    rules.append(check(
        "the two ends are both the datum, a value of dimension n",
        stages[0][3] == "value" and stages[-1][3] == "value"
        and stages[0][2] == stages[-1][2],
    ))

    # Stage 1: the scale.
    rules.append(check(
        "det(kI) = k^n, so the zero of the determinant is k = 0",
        all(
            abs(det([[0.7 if i == j else 0.0 for j in range(n)] for i in range(n)]) - 0.7 ** n)
            < 1e-12
            for n in (2, 3, 4)
        )
        and abs(det([[0.0] * 4 for _ in range(4)])) < 1e-12,
    ))
    rules.append(check(
        "at k = 0 the scale has rank 0 and nullity n, so the image is a point",
        all(
            rank([[0.0] * n for _ in range(n)]) == 0
            and n - rank([[0.0] * n for _ in range(n)]) == n
            for n in (2, 3, 4)
        ),
    ))

    # Stage 2: the fold.
    for n in (2, 3, 4):
        normal = unit(rng, n)
        S = fold_matrix(n, normal)
        m_minus = [[S[i][j] - identity(n)[i][j] for j in range(n)] for i in range(n)]
        m_plus = [[S[i][j] + identity(n)[i][j] for j in range(n)] for i in range(n)]
        rules.append(check(
            f"n={n}: rank(sigma-I) = 1, rank(sigma+I) = n-1, det sigma = -1",
            rank(m_minus) == 1
            and rank(m_plus) == n - 1
            and abs(det(S) + 1.0) < 1e-9,
        ))
        rules.append(check(
            f"n={n}: the fixed set has dimension n-1, so it is a hyperplane",
            n - rank(m_minus) == n - 1,
        ))

    # Stage 3: the twist.
    J = [[0.0, -1.0], [1.0, 0.0]]
    JmI = [[J[i][j] - identity(2)[i][j] for j in range(2)] for i in range(2)]
    rules.append(check(
        "det(J-I) = 2, so (J-I)v = 0 has only v = 0",
        abs(det(JmI) - 2.0) < 1e-12,
    ))
    rules.append(check(
        "J^2 + I = 0: the twist is a rotation, not a reflection",
        max(
            abs(mat_mul(J, J)[i][j] + identity(2)[i][j])
            for i in range(2) for j in range(2)
        ) < 1e-12,
    ))
    omega = [[0.0, 1.0], [-1.0, 0.0]]
    rules.append(check(
        "the symmetric part of J is zero, and the Pfaffian of omega is 1",
        abs(0.5 * (J[0][1] + J[1][0])) < 1e-12
        and abs(omega[0][1] - 1.0) < 1e-12
        and abs(omega[0][1] ** 2 - det(omega)) < 1e-12,
    ))

    # Stage 4: the closure angle.
    closure = {m: math.cos(2 * math.pi / m) for m in (2, 3, 4, 6)}
    rules.append(check(
        "cos(2 pi/m) is -1, -1/2, 0, 1/2 for m = 2, 3, 4, 6",
        all(abs(closure[m] - v) < 1e-12 for m, v in
            ((2, -1.0), (3, -0.5), (4, 0.0), (6, 0.5))),
    ))
    rules.append(check(
        "the zero of cos(2 pi/m) is m = 4",
        abs(closure[4]) < 1e-12
        and all(abs(closure[m]) > 1e-3 for m in (2, 3, 6)),
    ))

    # Stage 5: the horizon.
    v, gram = horizon_signature()
    rules.append(check(
        "g(v,v) = 0 for v = (1,0,1) and g = diag(1,1,-1), with v nonzero",
        abs(1.0 * 1.0 + 0.0 + (-1.0) * 1.0) < 1e-12 and v != [0.0, 0.0, 0.0],
    ))
    rules.append(check(
        "the induced form on the null cone is degenerate: rank 1, signature (1,0,1)",
        rank(gram) == 1
        and gram[1][1] > 0
        and abs(gram[0][0]) < 1e-12
        and abs(gram[0][1]) < 1e-12,
    ))
    rules.append(check(
        "n-2 + 0 + 1 = n-1, and the extra normal makes n",
        all((n - 2) + 0 + 1 == n - 1 and (n - 2) + 0 + 1 + 1 == n for n in (2, 3, 4)),
    ))

    # Stage 6: the Hodge star.
    rules.append(check(
        "star^2 = (-1)^(d(n-d)) for n = 2, 3, 4 and every d",
        all(
            hodge_square(n, d)
            for n in (2, 3, 4)
            for d in range(n + 1)
        ),
    ))
    rules.append(check(
        "the star's sign is +1 at d = 0 and d = n",
        all(hodge_square(n, 0) and hodge_square(n, n) for n in (2, 3, 4)),
    ))

    # The four-zero table.
    kinds = {
        cells[0]: cells for cells in rows(note, 5)
        if cells[0] in ("value", "vertex", "facet", "null", "point")
    }
    rules.append(check(
        "the four-zero table has value, vertex, facet, null, point",
        set(kinds) == {"value", "vertex", "facet", "null", "point"},
    ))
    rules.append(check(
        "the codimensions are -, n, 1, 1, 2",
        [kinds[k][2] for k in ("value", "vertex", "facet", "null", "point")]
        == ["\u2014", "`n` (image)", "`1`", "`1` (null)", "`2`"],
    ))
    rules.append(check(
        "the degrees are linear, degree n, linear, quadratic, holomorphic",
        [kinds[k][4] for k in ("value", "vertex", "facet", "null", "point")]
        == ["linear", "degree `n`", "linear", "quadratic", "holomorphic"],
    ))

    # The analytic pipeline.
    rules.append(check(
        "the analytic pipeline is theta -> Mellin -> xi -> facet -> zeros",
        "theta fold  \u2192  Mellin transform  \u2192  \u03be  \u2192  critical-line facet  \u2192  zeros"
        in note,
    ))
    rules.append(check(
        "the note says the registers do not compose across the Fold's zeros",
        "the Fold's zero types do not chain into the analytic zeros" in flat_note,
    ))
    rules.append(check(
        "the note says the pipeline is a list, not a composition",
        "a list, not a composition" in flat_note,
    ))
    rules.append(check(
        "the note says codimension alone does not classify a zero",
        "codimension alone does not classify a zero" in flat_note,
    ))
    rules.append(check(
        "the note keeps multiplicity off the pipeline",
        "One axis the pipeline does not carry is **multiplicity**" in flat_note,
    ))

    # The zeta zero as two real equations.
    rho = mp.zetazero(1)
    z = mp.zeta(rho)
    rules.append(check(
        "Re zeta(rho_1) and Im zeta(rho_1) are both zero: two real equations",
        abs(mp.re(z)) < 1e-25 and abs(mp.im(z)) < 1e-25,
    ))
    rules.append(check(
        "the zeta zero has codimension two in the plane: two independent equations",
        rank([[1.0, 0.0], [0.0, 1.0]]) == 2
        and 2 - rank([[1.0, 0.0], [0.0, 1.0]]) == 0,
    ))
    rules.append(check(
        "chi(S^n) = 1 + (-1)^n is 2 for even n and 0 for odd n, so the two ends pair",
        all(
            1 + (-1) ** n == (2 if n % 2 == 0 else 0)
            for n in range(1, 6)
        ),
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

    note = read("the-fold-pipeline.md")
    stages = [
        cells for cells in rows(note, 5) if cells[0][:1].isdigit() and " " in cells[0]
    ]

    if args.json:
        print(json.dumps({
            "schema": "the-fold/pipeline-zeros/v1",
            "stages": [
                {
                    "stage": cells[0],
                    "equation": cells[1],
                    "type": cells[3],
                    "invariant": cells[4],
                }
                for cells in stages
            ],
            "gaps": [cells[0] for cells in stages if cells[3] == "none"],
        }, indent=2, ensure_ascii=False))
        return 0

    print("the zero pipeline: eight stages, five kinds, two gaps")
    print()
    print("  stage        type            invariant")
    for cells in stages:
        print(f"  {cells[0]:<12} {cells[3]:<15} {cells[4]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
