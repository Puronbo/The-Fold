#!/usr/bin/env python3
"""Exact exponents of the height law.

`the-fold-matter.md` states that every dimensional quantity is a power of the
height, `O ~ h^p`, with the exponents fixed by the determinant's degree.  This
script keeps the table in one place and checks its arithmetic:

    p_A = 2 p_h      p_V = 3 p_h      p_M = p_h
    p_S = p_A        p_T = -p_h       p_rho = p_M - p_V
    p_k* = p_M - p_h

It also evaluates the homothetic ratios `O(k)/O(1) = k^p` exactly, the limit
`k -> 0` (positive exponents vanish, negative ones diverge, zero survives), and
the cone at `theta = 60`, where `Omega = pi`, `V = pi h^3 / 3` and
`A = pi h^2 (1 + sqrt(3)/2)`.

    python tools/height_law.py
    python tools/height_law.py --json
    python tools/height_law.py --selftest
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from fractions import Fraction

EXPONENTS = {
    "height": 1,
    "area": 2,
    "volume": 3,
    "mass": 1,
    "entropy": 2,
    "temperature": -1,
    "density": -2,
    "horizon ratio": 0,
}

RELATIONS = [
    ("area", 2, "height"),
    ("volume", 3, "height"),
    ("mass", 1, "height"),
    ("entropy", 1, "area"),
    ("temperature", -1, "height"),
    ("horizon ratio", 0, "height"),
]


def ratio(k: Fraction, exponent: int) -> Fraction:
    """`O(k)/O(1) = k^p`, exact for negative exponents too."""
    return k ** exponent


def at_zero(exponent: int) -> str:
    if exponent > 0:
        return "0"
    if exponent < 0:
        return "diverges"
    return "1"


def cone_at_60() -> dict:
    """The cone formulas at `theta = 60`, where `cos theta = 1/2` exactly."""
    cosine = Fraction(1, 2)
    omega_over_pi = 2 * (1 - cosine)          # Omega = 2 pi (1 - cos)
    volume_over_pi_h3 = omega_over_pi / 3     # V = h^3 Omega / 3
    area_over_pi_h2 = omega_over_pi * (1 + math.sqrt(3) / 2)  # A = h^2 (Omega + pi sin)
    return {
        "omega_over_pi": omega_over_pi,
        "volume_over_pi_h3": volume_over_pi_h3,
        "area_over_pi_h2": area_over_pi_h2,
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
        "the exponent relations hold",
        all(EXPONENTS[child] == factor * EXPONENTS[parent]
            for child, factor, parent in RELATIONS)
        and EXPONENTS["density"] == EXPONENTS["mass"] - EXPONENTS["volume"],
    ))

    rules.append(check(
        "at k = 0 the positive exponents vanish, the negative diverge, zero survives",
        all(at_zero(p) == ("0" if p > 0 else "diverges" if p < 0 else "1")
            for p in EXPONENTS.values()),
    ))

    rules.append(check(
        "M/h is constant: the mass and height exponents agree",
        EXPONENTS["mass"] - EXPONENTS["height"] == 0
        and all(Fraction(k) ** (EXPONENTS["mass"] - EXPONENTS["height"]) == 1
                for k in (Fraction(1, 2), 2, 3)),
    ))

    rules.append(check(
        "temperature is inverse in the height",
        EXPONENTS["temperature"] == -EXPONENTS["height"]
        and Fraction(2) ** EXPONENTS["temperature"] == Fraction(1, 2),
    ))

    rules.append(check(
        "density is mass minus volume: p = -2",
        EXPONENTS["density"] == EXPONENTS["mass"] - EXPONENTS["volume"] == -2
        and Fraction(2) ** EXPONENTS["density"] == Fraction(1, 4),
    ))

    rules.append(check(
        "S/h^2 is constant: the entropy and area exponents agree",
        EXPONENTS["entropy"] - EXPONENTS["area"] == 0,
    ))

    cone = cone_at_60()
    rules.append(check(
        "the 60-degree cone has Omega = pi, V = pi h^3/3, A = pi h^2 (1+sqrt3/2)",
        cone["omega_over_pi"] == 1
        and cone["volume_over_pi_h3"] == Fraction(1, 3)
        and abs(cone["area_over_pi_h2"] - (1 + math.sqrt(3) / 2)) < 1e-15,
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
            "schema": "the-fold/height-law/v1",
            "exponents": EXPONENTS,
            "ratios": {
                name: {str(k): str(ratio(Fraction(k), p)) for k in (Fraction(1, 2), 2, 3)}
                for name, p in EXPONENTS.items()
            },
            "zero": {name: at_zero(p) for name, p in EXPONENTS.items()},
            "cone_60": {key: str(value) for key, value in cone_at_60().items()},
        }, indent=2, ensure_ascii=False))
        return 0

    print("quantity        p    k=1/2     k=2       k=3       k->0")
    for name, p in EXPONENTS.items():
        cells = [str(ratio(Fraction(k), p)) for k in (Fraction(1, 2), 2, 3)]
        print(f"  {name:<12} {p:>3}  {cells[0]:>8}  {cells[1]:>8}  {cells[2]:>8}  {at_zero(p):>9}")
    cone = cone_at_60()
    print()
    print(f"  cone at 60 degrees: Omega = {cone['omega_over_pi']} pi, "
          f"V = {cone['volume_over_pi_h3']} pi h^3, "
          f"A = {cone['area_over_pi_h2']:.6f} pi h^2")
    return 0


if __name__ == "__main__":
    sys.exit(main())
