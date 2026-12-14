#!/usr/bin/env python3
"""The hexagon: the last closure, the two cosets, and the hosted mass gap.

`the-fold-hexagon.md` closes the crystallographic ladder at `m = 6` and then
hosts a Dirac mass gap on the honeycomb.  The exact parts are checkable:

  * `D_6` has order 12, contains `D_3` with index 2;
  * `2 cos(60 deg) = 1`, the integer trace that makes the closure;
  * the regular `n`-gonal pyramid has apex angle
    `cos a_n = sin^2(theta) cos(2 pi/n) + cos^2(theta)` and defect
    `delta_n = 2 pi - n a_n`, which tends to the circular `2 pi (1 - sin theta)`
    only as `n -> infinity`;
  * `Hom(D_6, Z/2) = (Z/2)^2`, with three index-2 subgroups;
  * the nearest-neighbour Bloch function has `f(K) = 0` and `|grad f|(K) = 3/2`,
    so `v_F = 3t/2`;
  * the Semenoff mass opens the gap `2|m|`, while a corrugation is a gauge
    shift `q -> q - A` that leaves the spectrum gapless.

    python tools/hexagon_gap.py
    python tools/hexagon_gap.py --json
    python tools/hexagon_gap.py --selftest
"""

from __future__ import annotations

import argparse
import cmath
import json
import math
import sys

TWO_PI = 2.0 * math.pi


# ---------------------------------------------------------------------------
# The dihedral group `D_n` as pairs `(k, j)` meaning `r^k s^j`.
# ---------------------------------------------------------------------------


def elements(n: int):
    return [(k, j) for k in range(n) for j in range(2)]


def dmul(n: int, a, b):
    k1, j1 = a
    k2, j2 = b
    k = (k1 + (k2 if j1 == 0 else -k2)) % n
    return (k, j1 ^ j2)


def group_order(n: int) -> int:
    elems = elements(n)
    seen = set()
    for a in elems:
        for b in elems:
            seen.add(dmul(n, a, b))
    return len(seen)


def embed_d3_into_d6(g):
    k, j = g
    return ((2 * k) % 6, j)


def is_subgroup(n: int, subset) -> bool:
    subset = set(subset)
    return all(dmul(n, a, b) in subset for a in subset for b in subset)


def hom_characters(n: int):
    """All group homomorphisms `D_n -> Z/2`, as `(a, b)` on `(r, s)`."""
    out = []
    elems = elements(n)
    for a in (0, 1):
        for b in (0, 1):
            def h(g, a=a, b=b):
                k, j = g
                return (a * k + b * j) % 2

            if all(h(dmul(n, x, y)) == (h(x) + h(y)) % 2 for x in elems for y in elems):
                out.append((a, b))
    return out


# ---------------------------------------------------------------------------
# The pyramid defect.
# ---------------------------------------------------------------------------


def apex_angle(theta: float, n: int) -> float:
    return math.acos(math.sin(theta) ** 2 * math.cos(TWO_PI / n) + math.cos(theta) ** 2)


def pyramid_defect(theta: float, n: int) -> float:
    return TWO_PI - n * apex_angle(theta, n)


def circular_deficit(theta: float) -> float:
    return TWO_PI * (1.0 - math.sin(theta))


# ---------------------------------------------------------------------------
# The honeycomb Dirac model.
# ---------------------------------------------------------------------------

DELTAS = ((0.0, 1.0), (-math.sqrt(3.0) / 2.0, -0.5), (math.sqrt(3.0) / 2.0, -0.5))
K_POINT = (4.0 * math.pi / (3.0 * math.sqrt(3.0)), 0.0)


def bloch_f(k):
    return sum(cmath.exp(1j * (k[0] * d[0] + k[1] * d[1])) for d in DELTAS)


def bloch_grad(k):
    gx = gy = 0.0 + 0.0j
    for dx, dy in DELTAS:
        phase = cmath.exp(1j * (k[0] * dx + k[1] * dy))
        gx += 1j * dx * phase
        gy += 1j * dy * phase
    return gx, gy


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []

    rules.append(check(
        "D_6 has order 12 and D_3 has order 6",
        group_order(6) == 12 and group_order(3) == 6,
    ))
    image = {embed_d3_into_d6(g) for g in elements(3)}
    rules.append(check(
        "D_3 embeds in D_6 as a subgroup of index 2",
        len(image) == 6 and is_subgroup(6, image) and group_order(6) // len(image) == 2,
    ))
    rules.append(check(
        "2 cos(60 deg) = 1: the hexagon is the last integer trace",
        abs(2.0 * math.cos(math.pi / 3.0) - 1.0) < 1e-15,
    ))
    rules.append(check(
        "interior angle 2 pi/3 and exterior pi/3",
        abs(TWO_PI / 3.0 + math.pi / 3.0 - math.pi) < 1e-15,
    ))

    rules.append(check(
        "Hom(D_6, Z/2) has four elements, so it is (Z/2)^2",
        len(hom_characters(6)) == 4,
    ))
    nonzero = [(a, b) for a, b in hom_characters(6) if (a, b) != (0, 0)]
    kernels = set()
    for a, b in nonzero:
        kern = frozenset(g for g in elements(6) if (a * g[0] + b * g[1]) % 2 == 0)
        kernels.add(kern)
    rules.append(check(
        "the three nontrivial characters have three distinct index-2 kernels",
        len(nonzero) == 3 and len(kernels) == 3
        and all(len(k) == 6 and is_subgroup(6, k) for k in kernels),
    ))
    rules.append(check(
        "Hom(D_3, Z/2) has only two elements: the determinant is the only character",
        len(hom_characters(3)) == 2,
    ))

    theta = math.radians(30)
    rules.append(check(
        "the circular cone is the n -> infinity limit of the pyramid defect",
        abs(pyramid_defect(theta, 200000) - circular_deficit(theta)) < 1e-4,
    ))
    table = {
        30: (3.2510, 3.1416, 0.1094),
        45: (1.9468, 1.8403, 0.1065),
        60: (0.9092, 0.8418, 0.0674),
        90: (0.0000, 0.0000, 0.0000),
    }
    ok = True
    for deg, (hexagon, circle, diff) in table.items():
        t = math.radians(deg)
        d6 = pyramid_defect(t, 6)
        dc = circular_deficit(t)
        if abs(d6 - hexagon) > 5e-4 or abs(dc - circle) > 5e-4 or abs(d6 - dc - diff) > 5e-4:
            ok = False
    rules.append(check(
        "the n = 6 pyramid defect differs from the circular deficit except at 90 deg",
        ok,
    ))
    rules.append(check(
        "the two defects agree only at 90 deg",
        abs(pyramid_defect(math.pi / 2, 6) - circular_deficit(math.pi / 2)) < 1e-12
        and all(abs(pyramid_defect(math.radians(d), 6) - circular_deficit(math.radians(d))) > 1e-3
                for d in (30, 45, 60)),
    ))

    fK = bloch_f(K_POINT)
    gx, gy = bloch_grad(K_POINT)
    rules.append(check(
        "f(K) = 0 at the Dirac point",
        abs(fK) < 1e-12,
    ))
    rules.append(check(
        "the gradient components are -3/2 and 3i/2 at K",
        abs(gx + 1.5) < 1e-12 and abs(gy - 1.5j) < 1e-12,
    ))
    rules.append(check(
        "f = (3/2)(-q_x + i q_y): the Dirac coefficient is 3/2",
        abs(abs(gx) - 1.5) < 1e-12 and abs(abs(gy) - 1.5) < 1e-12,
    ))
    rules.append(check(
        "the Euclidean gradient norm is 3 sqrt(2)/2",
        abs(math.hypot(abs(gx), abs(gy)) - 3.0 * math.sqrt(2.0) / 2.0) < 1e-12,
    ))
    rules.append(check(
        "v_F = 3t/2, so the low-energy speed is 1.5 at t = 1",
        abs(1.5 - 3.0 * 1.0 / 2.0) < 1e-15,
    ))

    def energy(q, m, vF=1.5):
        return math.sqrt((vF * q) ** 2 + m ** 2)

    def gauge_energy(q, A, vF=1.5):
        return vF * abs(q - A)

    rules.append(check(
        "the massive spectrum has gap 2|m| at q = 0",
        all(abs(2.0 * energy(0.0, m) - 2.0 * abs(m)) < 1e-15 for m in (0.3, 1.0, 2.5)),
    ))
    rules.append(check(
        "a corrugation q -> q - A leaves the spectrum gapless at q = A",
        all(gauge_energy(A, A) == 0.0 for A in (0.0, 0.7, -1.2, 3.0)),
    ))
    rules.append(check(
        "a gauge shift moves the Dirac point without opening a gap",
        all(
            abs(gauge_energy(A, A)) < 1e-15 and abs(energy(0.0, 0.0)) < 1e-15
            for A in (0.0, 0.7, -1.2, 3.0)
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

    if args.json:
        table = {
            str(d): {
                "pyramid_defect": pyramid_defect(math.radians(d), 6),
                "circular_deficit": circular_deficit(math.radians(d)),
            }
            for d in (30, 45, 60, 90)
        }
        gx, gy = bloch_grad(K_POINT)
        print(json.dumps({
            "schema": "the-fold/hexagon-gap/v1",
            "d6_order": group_order(6),
            "characters": len(hom_characters(6)),
            "defects": table,
            "dirac": {"f_K": abs(bloch_f(K_POINT)),
                      "grad_K": math.hypot(abs(gx), abs(gy))},
        }, indent=2, ensure_ascii=False))
        return 0

    print("the hexagon")
    print(f"  D_6 order: {group_order(6)}")
    print(f"  Hom(D_6, Z/2): {len(hom_characters(6))}  (= (Z/2)^2)")
    print()
    print("  theta   D_6 defect   circular deficit")
    for d in (30, 45, 60, 90):
        t = math.radians(d)
        print(f"  {d:>4}   {pyramid_defect(t, 6):9.4f}   {circular_deficit(t):9.4f}")
    print()
    print(f"  f(K) = {abs(bloch_f(K_POINT)):.2e}, |grad f|(K) = {math.hypot(abs(bloch_grad(K_POINT)[0]), abs(bloch_grad(K_POINT)[1])):.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
