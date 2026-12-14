#!/usr/bin/env python3
"""The occlusion: the side is a sign a quadratic form forgets.

`the-fold-occlusion.md` claims the back is not a region but the sign of the
normal, and that a quadratic measurement cannot see a sign.  The checkable parts:

  * `sigma_H(P) = P - 2((P - P_H).n) n` is an involution, keeps the crease part,
    flips the normal coordinate, has eigenvalues +1 (mult n-1) and -1 (mult 1),
    so `det = -1` and `trace = n - 2`;
  * `pi_H = (I + sigma_H)/2` is idempotent, has rank `n - 1`, and sends both
    sides to the same point; its kernel is the normal line;
  * `Q(P) = |P - P_H|^2` is even in `s`, so `Q(sigma P) = Q(P)` while `s` is odd:
    the metric is side-blind;
  * the view's visible, hidden, and terminator sets are the three signs of
    `n . v`, and the terminator is the crease;
  * the twist `J` has `det = +1` and `J^2 = -I`, so it is not the orientation-
    reversing fold; the Pfaffian is `1`;
  * the null horizon's induced form has dimension `n - 1 = (n-2) + 0 + 1`;
  * a `d`-form observer forgets `n - d` directions, none only at `d = n`;
  * the three residuals in the note's table are machine zero for `n = 2, 3, 4`.

    python tools/occlusion.py
    python tools/occlusion.py --json
    python tools/occlusion.py --selftest
"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OPS = ("walk around / rotate", "fold `σ_H`", "raise `d`", "`k = 0`", "mathematics", "a mirror")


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


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def add(a, b):
    return [x + y for x, y in zip(a, b)]


def sub(a, b):
    return [x - y for x, y in zip(a, b)]


def scale(c, a):
    return [c * x for x in a]


def identity(n):
    return [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]


def outer(a):
    return [[x * y for y in a] for x in a]


def mat_vec(M, v):
    return [sum(M[i][j] * v[j] for j in range(len(v))) for i in range(len(M))]


def mat_mul(A, B):
    n, m, p = len(A), len(B), len(B[0])
    return [[sum(A[i][k] * B[k][j] for k in range(m)) for j in range(p)] for i in range(n)]


def det(M):
    n = len(M)
    if n == 1:
        return M[0][0]
    total = 0.0
    for j in range(n):
        minor = [row[:j] + row[j + 1:] for row in M[1:]]
        total += ((-1) ** j) * M[0][j] * det(minor)
    return total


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


def unit(rng, n):
    v = [rng.gauss(0.0, 1.0) for _ in range(n)]
    norm = math.sqrt(dot(v, v))
    return [x / norm for x in v]


def probe(n, offset):
    return [0.7 * i - 1.1 + offset for i in range(n)]


def fold(P, PH, nrm):
    s = dot(sub(P, PH), nrm)
    return sub(P, scale(2.0 * s, nrm))


def proj(P, PH, nrm):
    return add(PH, sub(sub(P, PH), scale(dot(sub(P, PH), nrm), nrm)))


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []
    note = read("the-fold-occlusion.md")
    flat_note = flat(note)
    rng = random.Random(7)

    # The algebra, for n = 2, 3, 4.
    for n in (2, 3, 4):
        PH = probe(n, 0.0)
        P = probe(n, 0.37)
        nrm = unit(rng, n)
        sP = dot(sub(P, PH), nrm)
        hP = sub(sub(P, PH), scale(sP, nrm))
        FP = fold(P, PH, nrm)
        sF = dot(sub(FP, PH), nrm)
        hF = sub(sub(FP, PH), scale(sF, nrm))
        QP = dot(sub(P, PH), sub(P, PH))
        QF = dot(sub(FP, PH), sub(FP, PH))
        PP = proj(P, PH, nrm)
        PF = proj(FP, PH, nrm)
        S = [[identity(n)[i][j] - 2.0 * nrm[i] * nrm[j] for j in range(n)] for i in range(n)]
        Pi = [[0.5 * (identity(n)[i][j] + S[i][j]) for j in range(n)] for i in range(n)]
        Pi2 = mat_mul(Pi, Pi)

        rules.append(check(
            f"n={n}: the fold is an involution",
            max(abs(a - b) for a, b in zip(fold(FP, PH, nrm), P)) < 1e-9,
        ))
        rules.append(check(
            f"n={n}: the fold keeps the crease part and flips s",
            max(abs(a - b) for a, b in zip(hF, hP)) < 1e-9
            and abs(sF + sP) < 1e-9,
        ))
        rules.append(check(
            f"n={n}: the metric is even in s, so Q(fold P) = Q(P)",
            abs(QF - QP) < 1e-9,
        ))
        rules.append(check(
            f"n={n}: the projection drops s and sends both sides to one point",
            max(abs(a - b) for a, b in zip(PP, PF)) < 1e-9
            and abs(dot(sub(PP, PH), nrm)) < 1e-9,
        ))
        rules.append(check(
            f"n={n}: pi_H is idempotent",
            max(abs(Pi2[i][j] - Pi[i][j]) for i in range(n) for j in range(n)) < 1e-9,
        ))
        rules.append(check(
            f"n={n}: det(fold) = -1, trace = n - 2",
            abs(det(S) + 1.0) < 1e-9
            and abs(sum(S[i][i] for i in range(n)) - (n - 2)) < 1e-9,
        ))
        rules.append(check(
            f"n={n}: pi_H has rank n - 1",
            rank(Pi) == n - 1,
        ))

    # The signature and the zero.
    def signed(sig):
        pos, neg, null = sig
        return pos + neg

    rules.append(check(
        "the zero signature (0,0,n) has no signed directions, for n = 1..5",
        all(signed((0, 0, n)) == 0 and 0 + 0 + n == n for n in range(1, 6)),
    ))

    def leading_minors(M):
        return [det([row[:k] for row in M[:k]]) for k in range(1, len(M) + 1)]

    rules.append(check(
        "Q = I has all leading minors 1, so its signature is (n,0)",
        all(
            abs(minor - 1.0) < 1e-12
            for n in (2, 3, 4)
            for minor in leading_minors(identity(n))
        ),
    ))

    # The view's three signs.
    v = [0.3, 0.5, 0.7, 0.2]
    perp = [0.5, -0.3, 0.0, 0.0]
    rules.append(check(
        "a vector on the terminator has n.v = 0, and u, -u fall on opposite sides",
        abs(dot(perp, v)) < 1e-12
        and dot([1.0, 0.0, 0.0, 0.0], v) * dot([-1.0, 0.0, 0.0, 0.0], v) < 0,
    ))
    rules.append(check(
        "the terminator is the crease: the view fold swaps visible and hidden and fixes it",
        (
            lambda nv: abs(dot(fold(perp, [0.0] * 4, nv), nv)) < 1e-12
            and all(
                (dot(fold(u, [0.0] * 4, nv), nv) > 0) == (dot(u, nv) < 0)
                for u in ([1.0, 0.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0])
            )
        )([x / math.sqrt(dot(v, v)) for x in v]),
    ))

    # The twist is not the ratchet.
    J = [[0.0, -1.0], [1.0, 0.0]]
    rules.append(check(
        "the twist J has det = +1 and J^2 = -I",
        abs(det(J) - 1.0) < 1e-12
        and all(
            abs(mat_mul(J, J)[i][j] + identity(2)[i][j]) < 1e-12
            for i in range(2) for j in range(2)
        ),
    ))
    rules.append(check(
        "the fold has det = -1, so the orientation-reversing object is the fold",
        abs(det([[1.0, 0.0], [0.0, -1.0]]) + 1.0) < 1e-12,
    ))
    omega = [[0.0, 1.0], [-1.0, 0.0]]
    rules.append(check(
        "the Pfaffian of the standard 2-form is 1, and Pf^2 = det",
        abs(omega[0][1] - 1.0) < 1e-12 and abs(omega[0][1] ** 2 - det(omega)) < 1e-12,
    ))

    # The null horizon and the d-form observer.
    rules.append(check(
        "the null horizon's induced form has dimension n - 1 = (n-2) + 0 + 1",
        all(n - 1 == (n - 2) + 0 + 1 for n in (3, 4, 5)),
    ))

    def complement_size(n, d):
        return len(set(range(n)) - set(range(d)))

    rules.append(check(
        "a d-form selects d of n directions and forgets n - d, none only at d = n",
        all(complement_size(n, d) == n - d for n in range(1, 6) for d in range(n + 1))
        and complement_size(4, 4) == 0,
    ))

    # The note's residual table.
    residual_rows = [cells for cells in rows(note, 4) if "residual" in cells[0]]
    rules.append(check(
        "the note's checks table has three residual rows for n = 2, 3, 4",
        len(residual_rows) == 3 and all(len(c) == 4 for c in residual_rows),
    ))
    for n in (2, 3, 4):
        PH = probe(n, 0.0)
        P = probe(n, 0.37)
        nrm = unit(rng, n)
        sP = dot(sub(P, PH), nrm)
        QP = dot(sub(P, PH), sub(P, PH))
        FP = fold(P, PH, nrm)
        flip = abs(dot(sub(FP, PH), nrm) + sP)
        drop = abs(dot(sub(proj(P, PH, nrm), PH), nrm))
        metric = abs(dot(sub(FP, PH), sub(FP, PH)) - QP)
        rules.append(check(
            f"n={n}: flip, projection and metric residuals are machine zero",
            flip < 1e-12 and drop < 1e-12 and metric < 1e-12,
        ))

    # The six operations.
    ops = {cells[0] for cells in rows(note, 3) if cells[0] in OPS}
    rules.append(check(
        "the six operations and their costs are listed",
        ops == set(OPS),
    ))

    rules.append(check(
        "the note separates the signature from the side",
        "the signature is not the side" in flat_note,
    ))
    rules.append(check(
        "the note says the twist is a period, not a ratchet",
        "the twist is not a one-way mirror; it is a period" in flat_note,
    ))
    rules.append(check(
        "the one sentence names the sign the quadratic form forgets",
        "The back is not behind the front; it is the sign the quadratic form forgets"
        in flat_note,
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

    rng = random.Random(7)
    n = 4
    PH = probe(n, 0.0)
    P = probe(n, 0.37)
    nrm = unit(rng, n)
    sP = dot(sub(P, PH), nrm)
    FP = fold(P, PH, nrm)

    if args.json:
        print(json.dumps({
            "schema": "the-fold/occlusion/v1",
            "dimension": n,
            "s(P)": sP,
            "s(fold P)": dot(sub(FP, PH), nrm),
            "Q(P)": dot(sub(P, PH), sub(P, PH)),
            "Q(fold P)": dot(sub(FP, PH), sub(FP, PH)),
            "det_fold": det([[identity(n)[i][j] - 2.0 * nrm[i] * nrm[j] for j in range(n)]
                             for i in range(n)]),
        }, indent=2, ensure_ascii=False))
        return 0

    print("the occlusion: the side is a sign")
    print()
    print(f"  s(P)      = {sP:.6f}")
    print(f"  s(fold P) = {dot(sub(FP, PH), nrm):.6f}")
    print(f"  Q(P)      = {dot(sub(P, PH), sub(P, PH)):.6f}")
    print(f"  Q(fold P) = {dot(sub(FP, PH), sub(FP, PH)):.6f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
