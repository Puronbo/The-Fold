#!/usr/bin/env python3
"""The horizon's measure: null rank, area exponent, mode count, and saturation.

`the-fold-area.md` makes four claims:

  * the induced form on a null hypersurface is degenerate with signature
    `(n-2, 0, 1)`, so volume is gauge and cross-section area is not;
  * the area exponent `n-2` is also the mode-count exponent;
  * uniform angle is area-fair only on a circle; the sphere octant ratio is
    `1 + sqrt(2)`, and a spheroid with `a=1, b=2` gives `3.391933`;
  * at `R = r_s` the static Bekenstein bound is saturated exactly.

The first two are checked with integers and finite differences, the third
with the stated integrals, and the fourth with the SI identities.

    python tools/area_measure.py
    python tools/area_measure.py --json
    python tools/area_measure.py --selftest
"""

from __future__ import annotations

import argparse
import json
import math
import sys

try:
    from horizon_columns import (
        C, G, HBAR, K_B, L_P, M_EARTH, M_SUN, M_WATER, R_EARTH, R_SUN,
        water_radius,
    )
except ImportError:  # pragma: no cover - only when run outside tools/
    C = 299792458.0
    G = 6.67430e-11
    HBAR = 1.054571817e-34
    K_B = 1.380649e-23
    L_P = math.sqrt(HBAR * G / C**3)
    M_SUN, R_SUN = 1.98847e30, 6.957e8
    M_EARTH, R_EARTH = 5.9722e24, 6.371e6
    M_WATER = 70.0

    def water_radius(mass: float = M_WATER) -> float:
        return (3.0 * mass / (4.0 * math.pi * 1000.0)) ** (1.0 / 3.0)


def null_form(n: int) -> list[list[int]]:
    """The induced form on `x0 = x1` in n-dimensional Minkowski space.

    The tangent basis is `e0 + e1, e2, ..., e_{n-1}`.  The first vector is
    null and orthogonal to the rest, so the Gram matrix is `diag(0, 1, ..., 1)`.
    """
    size = n - 1
    q = [[0] * size for _ in range(size)]
    for i in range(1, size):
        q[i][i] = 1
    return q


def inertia(q: list[list[int]]) -> tuple[int, int, int]:
    """Inertia of a diagonal integer form."""
    positive = sum(1 for i, row in enumerate(q) if row[i] > 0)
    negative = sum(1 for i, row in enumerate(q) if row[i] < 0)
    null = len(q) - positive - negative
    return positive, negative, null


def rank(q: list[list[int]]) -> int:
    return inertia(q)[0] + inertia(q)[1]


def area_exponent(n: int) -> int:
    return n - 2


def modes(n: int, m: int) -> int:
    """Harmonics of degree at most m on S^{n-2}."""
    d = n - 2
    return math.comb(m + d, d) + math.comb(m + d - 1, d)


def finite_differences(seq: list[int]) -> list[list[int]]:
    out: list[list[int]] = []
    current = seq
    while len(current) > 1:
        current = [b - a for a, b in zip(current, current[1:])]
        out.append(current)
    return out


def polynomial_degree(seq: list[int]) -> int | None:
    """Degree of a polynomial sampled at consecutive integers, or None."""
    diffs = finite_differences(seq)
    for degree, row in enumerate(diffs, start=1):
        if all(value == 0 for value in row):
            return degree - 1
        if len(set(row)) == 1 and row[0] != 0:
            return degree
    return None


def simpson(f, a: float, b: float, n: int = 20000) -> float:
    if n % 2:
        n += 1
    h = (b - a) / n
    total = f(a) + f(b)
    for i in range(1, n, 2):
        total += 4.0 * f(a + i * h)
    for i in range(2, n, 2):
        total += 2.0 * f(a + i * h)
    return total * h / 3.0


def spheroid_band_ratio(a: float = 1.0, b: float = 2.0) -> float:
    """Area of the [pi/4, pi/2] band over the [0, pi/4] band."""
    def integrand(theta: float) -> float:
        return a * math.sin(theta) * math.sqrt(
            a * a * math.cos(theta) ** 2 + b * b * math.sin(theta) ** 2
        )

    first = simpson(integrand, 0.0, math.pi / 4.0)
    second = simpson(integrand, math.pi / 4.0, math.pi / 2.0)
    return second / first


def sphere_octant_ratio() -> float:
    return math.cos(math.pi / 4.0) / (1.0 - math.cos(math.pi / 4.0))


def solid_angle_ratio(distance_over_radius: float) -> float:
    sine = 1.0 / distance_over_radius
    cosine = math.sqrt(max(0.0, 1.0 - sine * sine))
    return (1.0 - cosine) / 2.0


def bekenstein(mass: float, radius: float) -> dict[str, float]:
    r_s = 2.0 * G * mass / C**2
    entropy = math.pi * r_s**2 / L_P**2
    bound = 2.0 * math.pi * r_s * mass * C / HBAR
    return {
        "r_s": r_s,
        "S": entropy,
        "S_B": bound,
        "ratio": entropy / bound,
        "outside": 2.0 * math.pi * radius * mass * C / HBAR / entropy,
    }


BODIES = {
    "Earth": (M_EARTH, R_EARTH),
    "Sun": (M_SUN, R_SUN),
    "water": (M_WATER, water_radius()),
}


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []

    rules.append(check(
        "the null form has rank n-2 and signature (n-2,0,1) for n = 3..7",
        all(rank(null_form(n)) == n - 2 and inertia(null_form(n)) == (n - 2, 0, 1)
            for n in range(3, 8)),
    ))
    rules.append(check(
        "the null form has a zero determinant: no volume form",
        all(null_form(n)[0][0] == 0 for n in range(3, 8)),
    ))
    rules.append(check(
        "the area exponent is n-2",
        all(area_exponent(n) == n - 2 for n in range(3, 8)),
    ))
    rules.append(check(
        "the mode count on S^2 gives 4,9,36,121 at m=1,2,5,10",
        [modes(4, m) for m in (1, 2, 5, 10)] == [4, 9, 36, 121],
    ))
    rules.append(check(
        "the mode count has polynomial degree n-2",
        all(polynomial_degree([modes(n, m) for m in range(0, 16)]) == n - 2
            for n in range(3, 7)),
    ))
    rules.append(check(
        "the area and mode exponents agree for n = 3,4,5,6",
        all(area_exponent(n) == polynomial_degree([modes(n, m) for m in range(0, 16)])
            for n in range(3, 7)),
    ))
    rules.append(check(
        "the sphere octant ratio is 1 + sqrt(2)",
        abs(sphere_octant_ratio() - (1.0 + math.sqrt(2.0))) < 1e-15,
    ))
    rules.append(check(
        "the a=1,b=2 spheroid band ratio is 3.391933",
        abs(spheroid_band_ratio() - 3.391933) < 5e-6,
    ))
    rules.append(check(
        "the exterior solid angle is 5.061% at D = 2.281 r",
        abs(solid_angle_ratio(2.281) - 0.05061) < 5e-6,
    ))
    rules.append(check(
        "the limb solid angle is 1/2 at D = r",
        abs(solid_angle_ratio(1.0) - 0.5) < 1e-15,
    ))
    rules.append(check(
        "S = S_B at the Schwarzschild radius for all three bodies",
        all(abs(bekenstein(mass, radius)["ratio"] - 1.0) < 1e-12
            for mass, radius in BODIES.values()),
    ))
    rules.append(check(
        "S = 4 pi G M^2/(hbar c) and S_B = 2 pi r_s M c/hbar agree",
        all(
            abs(
                math.pi * bekenstein(mass, radius)["r_s"] ** 2 / L_P**2
                - 4.0 * math.pi * G * mass**2 / (HBAR * C)
            )
            < 1e-12 * (4.0 * math.pi * G * mass**2 / (HBAR * C))
            for mass, radius in BODIES.values()
        ),
    ))
    rules.append(check(
        "the bound is slack outside the horizon: S_B(2 r_s) = 2 S",
        abs(bekenstein(M_SUN, 2.0 * bekenstein(M_SUN, R_SUN)["r_s"])["outside"] - 2.0) < 1e-12,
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
            "schema": "the-fold/area-measure/v1",
            "null_forms": {
                str(n): {
                    "matrix": null_form(n),
                    "rank": rank(null_form(n)),
                    "inertia": inertia(null_form(n)),
                }
                for n in range(3, 8)
            },
            "area_exponents": {str(n): area_exponent(n) for n in range(3, 7)},
            "modes": {str(n): [modes(n, m) for m in (1, 2, 5, 10)] for n in range(3, 7)},
            "sphere_octant": sphere_octant_ratio(),
            "spheroid_band": spheroid_band_ratio(),
            "solid_angle": solid_angle_ratio(2.281),
            "bekenstein": {name: bekenstein(mass, radius)
                           for name, (mass, radius) in BODIES.items()},
        }, indent=2, ensure_ascii=False))
        return 0

    print("null induced form on x0 = x1")
    print("  n   rank   inertia")
    for n in range(3, 8):
        print(f"  {n:<3} {rank(null_form(n)):>4}   {inertia(null_form(n))}")
    print()
    print("area and modes on S^(n-2)")
    print("  n   area exponent   modes at m=1,2,5,10")
    for n in range(3, 7):
        print(f"  {n:<3} {area_exponent(n):>13}   {[modes(n, m) for m in (1, 2, 5, 10)]}")
    print()
    print(f"sphere octant ratio: {sphere_octant_ratio():.6f}  (1 + sqrt(2) = {1 + math.sqrt(2):.6f})")
    print(f"spheroid a=1,b=2 band ratio: {spheroid_band_ratio():.6f}")
    print(f"solid angle at D=2.281r: {solid_angle_ratio(2.281):.5%}")
    print()
    print("Bekenstein saturation at R = r_s")
    print("  body      r_s (m)      S/k_B       S_B/k_B     S/S_B")
    for name, (mass, radius) in BODIES.items():
        row = bekenstein(mass, radius)
        print(f"  {name:<8} {row['r_s']:.3e}  {row['S']:.3e}  {row['S_B']:.3e}  "
              f"{row['ratio']:.12f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
