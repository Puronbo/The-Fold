#!/usr/bin/env python3
"""The midpoint law, checked in exact rational arithmetic.

`the-fold-midpoint.md` makes one algebraic claim and reads several consequences
off it:

    m_k(P) = (P + g_k(P)) / 2 = g_((1+k)/2)(P)

so the midpoint of a point and its image under the scale `g_k` is the same scale
with the factor `(1+k)/2`.  Everything else follows: the determinant is
`((1+k)/2)^n`; it vanishes only at `k = -1`, where the map is constant; for a
reflection the midpoint map is the projection onto the crease; the midpoint of
any antipodal pair is the centre; and `k = 1/2`, `k = 2` are the same segment
read from either end.

All of this is rational, so the tool uses `fractions.Fraction` and exact
equality.  The `k = i` case is done with a tiny Gaussian-rational pair, so the
imaginary diameter is exact too.

    python tools/midpoint_law.py
    python tools/midpoint_law.py --json
    python tools/midpoint_law.py --selftest
"""

from __future__ import annotations

import argparse
import json
import sys
from fractions import Fraction as F

# ---------------------------------------------------------------------------
# Real affine geometry over the rationals.
# ---------------------------------------------------------------------------


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def dot(a, b):
    return sum((x * y for x, y in zip(a, b)), F(0))


def scale(k, P, P0):
    """`g_k(P) = P0 + k (P - P0)`."""
    return tuple(P0[i] + k * (P[i] - P0[i]) for i in range(len(P)))


def midpoint(k, P, P0):
    """`m_k(P) = (P + g_k(P)) / 2`."""
    q = scale(k, P, P0)
    return tuple((P[i] + q[i]) / 2 for i in range(len(P)))


def det(matrix):
    n = len(matrix)
    if n == 1:
        return matrix[0][0]
    if n == 2:
        return matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0]
    if n == 3:
        a, b, c = matrix[0]
        d, e, f = matrix[1]
        g, h, i = matrix[2]
        return a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
    raise ValueError("det only for n <= 3")


def linear_matrix(fn, n, P0):
    """Matrix of the linear part of an affine map at `P0`.

    Apply the map to `P0 + e_j` and subtract the image of `P0`; the columns are
    the images of the basis vectors.
    """
    base = fn(P0, P0)
    columns = []
    for j in range(n):
        e = [F(0)] * n
        e[j] = F(1)
        probe = tuple(P0[i] + e[i] for i in range(n))
        image = fn(probe, P0)
        columns.append(tuple(image[i] - base[i] for i in range(n)))
    # columns -> rows
    return [[columns[j][i] for j in range(n)] for i in range(n)]


def rank(matrix):
    """Exact rank by fraction-free Gaussian elimination."""
    m = [list(row) for row in matrix]
    rows, cols = len(m), len(m[0]) if m else 0
    r = 0
    for c in range(cols):
        pivot = None
        for i in range(r, rows):
            if m[i][c] != 0:
                pivot = i
                break
        if pivot is None:
            continue
        m[r], m[pivot] = m[pivot], m[r]
        pv = m[r][c]
        for i in range(r + 1, rows):
            if m[i][c] != 0:
                factor = m[i][c] / pv
                for j in range(c, cols):
                    m[i][j] -= factor * m[r][j]
        r += 1
    return r


def reflect(P, P0, u):
    """Reflection across the hyperplane through `P0` with normal `u`."""
    w = sub(P, P0)
    s = dot(w, u)
    return tuple(P[i] - 2 * s * u[i] for i in range(len(P)))


# ---------------------------------------------------------------------------
# Gaussian rationals, for the imaginary diameter.
# ---------------------------------------------------------------------------


class Gauss:
    """A complex number `re + im i` with rational parts."""

    __slots__ = ("re", "im")

    def __init__(self, re, im=F(0)):
        self.re = F(re)
        self.im = F(im)

    def __add__(self, other):
        other = other if isinstance(other, Gauss) else Gauss(other)
        return Gauss(self.re + other.re, self.im + other.im)

    __radd__ = __add__

    def __sub__(self, other):
        other = other if isinstance(other, Gauss) else Gauss(other)
        return Gauss(self.re - other.re, self.im - other.im)

    def __mul__(self, other):
        other = other if isinstance(other, Gauss) else Gauss(other)
        return Gauss(self.re * other.re - self.im * other.im,
                     self.re * other.im + self.im * other.re)

    __rmul__ = __mul__

    def __neg__(self):
        return Gauss(-self.re, -self.im)

    def __truediv__(self, other):
        other = other if isinstance(other, Gauss) else Gauss(other)
        denom = other.re * other.re + other.im * other.im
        return Gauss((self.re * other.re + self.im * other.im) / denom,
                     (self.im * other.re - self.re * other.im) / denom)

    def __eq__(self, other):
        other = other if isinstance(other, Gauss) else Gauss(other)
        return self.re == other.re and self.im == other.im

    def __hash__(self):
        return hash((self.re, self.im))

    def abs2(self):
        return self.re * self.re + self.im * self.im

    def __repr__(self):
        return f"Gauss({self.re}, {self.im})"


def gauss_scale(k, P, P0):
    return tuple(P0[i] + k * (P[i] - P0[i]) for i in range(len(P)))


# ---------------------------------------------------------------------------
# The checks.
# ---------------------------------------------------------------------------


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []

    P0 = (F(1, 3), F(-2, 5))
    points = [
        (F(1, 1), F(0, 1)),
        (F(-3, 2), F(7, 4)),
        (F(0), F(0)),
        (F(5, 7), F(-1, 9)),
    ]
    ks = [F(-3, 2), F(-1), F(-1, 2), F(0), F(3, 10), F(1, 2), F(1), F(2), F(5, 2)]

    rules.append(check(
        "m_k(P) = g_((1+k)/2)(P) exactly on a rational grid",
        all(
            midpoint(k, P, P0) == scale((1 + k) / 2, P, P0)
            for k in ks for P in points
        ),
    ))

    for n in (2, 3):
        base = tuple(F(1, 2) for _ in range(n))
        dets_ok = True
        for k in ks:
            M = linear_matrix(lambda P, Q: midpoint(k, P, Q), n, base)
            factor = (1 + k) / 2
            if det(M) != factor ** n:
                dets_ok = False
        rules.append(check(
            f"det m_k = ((1+k)/2)^{n} exactly in n = {n}",
            dets_ok,
        ))

    n = 3
    base = (F(0), F(0), F(0))
    collapse = []
    for k in ks:
        M = linear_matrix(lambda P, Q: midpoint(k, P, Q), n, base)
        collapse.append((k, det(M) == 0))
    rules.append(check(
        "det m_k vanishes at k = -1 and at no other probe",
        [k for k, z in collapse if z] == [F(-1)],
    ))
    rules.append(check(
        "at k = -1 the midpoint map is the constant P0",
        all(midpoint(F(-1), P, P0) == P0 for P in points),
    ))

    # Reflection: the midpoint map is the projection onto the crease.
    P0r = (F(1, 3), F(-2, 5), F(1, 2))
    u = (F(3, 5), F(4, 5), F(0))
    points3 = [
        (F(1), F(2), F(3)),
        (F(-1, 2), F(4, 3), F(-5, 6)),
        (F(7, 5), F(-2), F(1, 4)),
    ]

    def mid_reflect(P, Q):
        return tuple((P[i] + reflect(P, Q, u)[i]) / 2 for i in range(3))

    in_crease = all(dot(sub(mid_reflect(P, P0r), P0r), u) == 0 for P in points3)

    def normal_ok(P):
        w = sub(P, reflect(P, P0r, u))
        s = dot(sub(P, P0r), u)
        return w == tuple(2 * s * u[i] for i in range(3))

    distance_ok = all(
        sum((x * x for x in sub(P, reflect(P, P0r, u))), F(0))
        == 4 * dot(sub(P, P0r), u) ** 2
        for P in points3
    )
    rules.append(check(
        "the reflection midpoint lies in the crease H",
        in_crease,
    ))
    rules.append(check(
        "P - sigma_H(P) is twice the normal component",
        all(normal_ok(P) for P in points3),
    ))
    rules.append(check(
        "|P - sigma_H(P)| / 2 = dist(P, H)",
        distance_ok,
    ))
    Mproj = linear_matrix(mid_reflect, 3, P0r)
    rules.append(check(
        "the projection has rank n-1 and zero determinant",
        rank(Mproj) == 2 and det(Mproj) == 0,
    ))

    # The antipodal midpoint is the datum, for real and imaginary k alike.
    Pc = (Gauss(F(1, 3), F(-2, 5)),)
    P0c = (Gauss(F(1, 3), F(-2, 5)),)
    probes = [Gauss(F(1)), Gauss(F(-1)), Gauss(F(0), F(1)), Gauss(F(0), F(-1)),
              Gauss(F(3, 5), F(4, 5))]
    antipodal_ok = True
    for k in probes:
        # midpoint of g_k and g_{-k} applied to a point offset from P0
        offset = (Gauss(F(1), F(0)),)
        X = (P0c[0] + offset[0],)
        a = gauss_scale(k, X, P0c)
        b = gauss_scale(-k, X, P0c)
        half = (Gauss((a[0].re + b[0].re) / 2, (a[0].im + b[0].im) / 2),)
        if half != P0c:
            antipodal_ok = False
    rules.append(check(
        "the midpoint of any antipodal pair is the datum (real and imaginary)",
        antipodal_ok,
    ))
    rules.append(check(
        "the isometry pairs have |k| = 1",
        all(k.abs2() == 1 for k in probes),
    ))

    # The reciprocal pair: k = 1/2 and k = 2 read the same segment from each end.
    P0b = (F(1, 3), F(-2, 5))
    Pb = (F(6, 5), F(9, 10))
    image_half = scale(F(1, 2), Pb, P0b)
    rules.append(check(
        "at k = 1/2 the image is the midpoint of datum and point",
        image_half == tuple((P0b[i] + Pb[i]) / 2 for i in range(2)),
    ))
    image_two = scale(F(2), Pb, P0b)
    rules.append(check(
        "at k = 2 the point is the midpoint of datum and image",
        Pb == tuple((P0b[i] + image_two[i]) / 2 for i in range(2)),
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
        P0 = (F(1, 3), F(-2, 5))
        pts = [(F(1), F(0)), (F(-3, 2), F(7, 4)), (F(5, 7), F(-1, 9))]
        rows = []
        for k in (F(-1), F(0), F(1, 2), F(2)):
            rows.append({
                "k": str(k),
                "midpoints": [[str(x) for x in midpoint(k, P, P0)] for P in pts],
            })
        print(json.dumps({
            "schema": "the-fold/midpoint-law/v1",
            "identity": "m_k(P) = g_((1+k)/2)(P)",
            "rows": rows,
        }, indent=2, ensure_ascii=False))
        return 0

    print("m_k(P) = (P + g_k(P))/2 = g_((1+k)/2)(P)")
    print("  k        factor (1+k)/2   deterministic")
    for k in (F(-1), F(0), F(1, 2), F(2)):
        factor = (1 + k) / 2
        marker = "constant (rank 0)" if factor == 0 else "scale"
        print(f"  {str(k):<8} {str(factor):>14}   {marker}")
    print()
    print("the crease is the fixed set of the midpoint map:")
    print("  reflection midpoint lies in H, and its rank is n-1")
    return 0


if __name__ == "__main__":
    sys.exit(main())
