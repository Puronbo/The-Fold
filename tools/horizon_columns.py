#!/usr/bin/env python3
"""The two horizon columns: exponents and fixed-mass values.

`the-fold-horizon.md` separates one letter doing two jobs.  In the homothetic
family the mass scales with the body, `M ~ k`, so the horizon ratio
`r_H/R = 2GM/(c^2 R)` is constant; in the fixed-mass collapse only `R` falls,
so the ratio grows as `1/k` and a horizon appears at `k* = r_s/R`.

This script checks the table twice:

  * exactly, as exponent pairs `(homothetic, fixed)` in `k`, including the
    first law `T dS = dM`;
  * numerically, from `r_s = 2GM/c^2`, `S/k_B = pi r_s^2 / l_P^2`, and
    `T_H = hbar c^3 / (8 pi G M k_B)`, against the values printed in the note.

    python tools/horizon_columns.py
    python tools/horizon_columns.py --json
    python tools/horizon_columns.py --selftest
"""

from __future__ import annotations

import argparse
import json
import math
import sys

# CODATA 2018, the constants behind the note's table.
G = 6.67430e-11
C = 299792458.0
HBAR = 1.054571817e-34
K_B = 1.380649e-23
L_P = math.sqrt(HBAR * G / C**3)

M_SUN = 1.98847e30
R_SUN = 6.957e8
M_EARTH = 5.9722e24
R_EARTH = 6.371e6
M_WATER = 70.0
RHO_WATER = 1000.0

# Exponents of k in the two columns.  The pair is (homothetic, fixed mass).
EXPONENTS: dict[str, tuple[int, int]] = {
    "r_H": (1, 0),
    "A_H": (2, 0),
    "S": (2, 0),
    "T": (-1, 0),
    "M": (1, 0),
    "R": (1, 1),
    "r_H/R": (0, -1),
    "V": (3, 3),
    "V/A_H": (1, 3),
    "S*T": (1, 0),
}

QUOTED = {
    "Earth": {"k*": 1.392e-9, "r_s": 8.870e-3, "S": 9.462e65, "T": 2.054e-2},
    "Sun": {"k*": 4.245e-6, "r_s": 2.953e3, "S": 1.049e77, "T": 6.170e-8},
    "water": {"k*": 4.067e-25, "r_s": 1.040e-25, "S": 1.300e20, "T": 1.753e21},
}


def water_radius(mass: float = M_WATER) -> float:
    return (3.0 * mass / (4.0 * math.pi * RHO_WATER)) ** (1.0 / 3.0)


def values(mass: float, radius: float) -> dict[str, float]:
    r_s = 2.0 * G * mass / C**2
    area = 4.0 * math.pi * r_s**2
    entropy = area / (4.0 * L_P**2)
    temperature = HBAR * C**3 / (8.0 * math.pi * G * mass * K_B)
    return {
        "M": mass,
        "R": radius,
        "r_s": r_s,
        "k*": r_s / radius,
        "A_H": area,
        "S": entropy,
        "T": temperature,
        "r_H/R": r_s / radius,
        "V/A_H": radius**3 / (3.0 * r_s**2),
    }


BODIES = {
    "Earth": (M_EARTH, R_EARTH),
    "Sun": (M_SUN, R_SUN),
    "water": (M_WATER, water_radius()),
}


def homothetic(mass: float, radius: float, k: float) -> dict[str, float]:
    return values(k * mass, k * radius)


def fixed_mass(mass: float, radius: float, k: float) -> dict[str, float]:
    return values(mass, k * radius)


def relation_errors() -> list[str]:
    errors: list[str] = []

    def same(name: str, left: tuple[int, int], right: tuple[int, int]) -> None:
        if left != right:
            errors.append(f"{name}: {left} != {right}")

    for column in (0, 1):
        def e(name: str) -> int:
            return EXPONENTS[name][column]

        same("r_H = 2GM/c^2", (e("r_H"),), (e("M"),))
        same("A_H = 4 pi r_H^2", (e("A_H"),), (2 * e("r_H"),))
        same("S = A_H/(4 l_P^2)", (e("S"),), (e("A_H"),))
        same("T ~ 1/M", (e("T"),), (-e("M"),))
        same("r_H/R = r_H - R", (e("r_H/R"),), (e("r_H") - e("R"),))
        same("V = 4 pi R^3/3", (e("V"),), (3 * e("R"),))
        same("V/A_H = V - A_H", (e("V/A_H"),), (e("V") - e("A_H"),))
        same("S*T = S + T", (e("S*T"),), (e("S") + e("T"),))
        same("T dS = dM", (e("T") + e("S"),), (e("M"),))
    return errors


def relative_error(value: float, quoted: float) -> float:
    return abs(value - quoted) / abs(quoted)


def numeric_errors() -> list[str]:
    errors: list[str] = []
    for name, (mass, radius) in BODIES.items():
        row = values(mass, radius)
        for key, quoted in QUOTED[name].items():
            if key == "r_s":
                actual = row["r_s"]
            elif key == "S":
                actual = row["S"]
            elif key == "T":
                actual = row["T"]
            else:
                actual = row["k*"]
            if relative_error(actual, quoted) > 5e-4:
                errors.append(
                    f"{name} {key}: computed {actual:.6e}, quoted {quoted:.6e}"
                )
        if abs(row["k*"] - row["r_s"] / radius) > 1e-15:
            errors.append(f"{name}: k* is not r_s/R")
    return errors


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []

    rules.append(check(
        "the exponent relations hold in both columns",
        not relation_errors(),
    ))
    rules.append(check(
        "the homothetic ratio is constant; the fixed-mass ratio falls as 1/k",
        EXPONENTS["r_H/R"] == (0, -1),
    ))
    rules.append(check(
        "the columns differ exactly where the mass is held fixed",
        EXPONENTS["r_H"] == (1, 0)
        and EXPONENTS["A_H"] == (2, 0)
        and EXPONENTS["S"] == (2, 0)
        and EXPONENTS["T"] == (-1, 0)
        and EXPONENTS["M"] == (1, 0)
        and EXPONENTS["R"] == (1, 1)
        and EXPONENTS["V"] == (3, 3),
    ))
    rules.append(check(
        "V/A_H is k in the family and k^3 in the collapse",
        EXPONENTS["V/A_H"] == (1, 3),
    ))
    rules.append(check(
        "S*T is k in the family and constant in the collapse",
        EXPONENTS["S*T"] == (1, 0),
    ))

    sun = values(M_SUN, R_SUN)
    rules.append(check(
        "the Sun's printed values reproduce",
        not [error for error in numeric_errors() if error.startswith("Sun")],
    ))
    rules.append(check(
        "the Earth's and water sphere's printed values reproduce",
        not [error for error in numeric_errors() if not error.startswith("Sun")],
    ))
    rules.append(check(
        "formation is r_H/R = 1 at k = k*",
        abs(fixed_mass(M_SUN, R_SUN, sun["k*"])["r_H/R"] - 1.0) < 1e-15,
    ))
    rules.append(check(
        "V/A_H at formation is r_s/3",
        abs(fixed_mass(M_SUN, R_SUN, sun["k*"])["V/A_H"] - sun["r_s"] / 3.0) < 1e-6,
    ))

    ratios = [homothetic(1.0, 1.0, k)["r_H/R"] for k in (1.0, 0.5, 0.1)]
    rules.append(check(
        "the homothetic r_H/R does not move with k",
        max(ratios) - min(ratios) < 1e-15,
    ))
    products = [homothetic(M_SUN, R_SUN, k)["S"] * homothetic(M_SUN, R_SUN, k)["T"] / k
                for k in (1.0, 0.5, 0.1)]
    rules.append(check(
        "the Sun's S*T/k is constant in the family",
        max(products) - min(products) < 1e-6 * products[0],
    ))
    fixed = [fixed_mass(M_SUN, R_SUN, k) for k in (1.0, 0.5, 0.1)]
    rules.append(check(
        "in the collapse S and T are constant while R falls",
        len({round(row["S"], 6) for row in fixed}) == 1
        and len({round(row["T"], 12) for row in fixed}) == 1
        and fixed[0]["R"] == 2 * fixed[1]["R"] == 10 * fixed[2]["R"],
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
            "schema": "the-fold/horizon-columns/v1",
            "exponents": {name: {"homothetic": pair[0], "fixed": pair[1]}
                          for name, pair in EXPONENTS.items()},
            "bodies": {
                name: {
                    "values": values(mass, radius),
                    "formation": fixed_mass(mass, radius, values(mass, radius)["k*"]),
                }
                for name, (mass, radius) in BODIES.items()
            },
            "errors": relation_errors() + numeric_errors(),
        }, indent=2, ensure_ascii=False))
        return 0

    print("exponents of k")
    print("  quantity      homothetic   fixed mass")
    for name, (family, fixed) in EXPONENTS.items():
        print(f"  {name:<12} {family:>10}   {fixed:>10}")
    print()
    print("fixed-mass values at formation")
    print("  body      k*          r_s (m)     S/k_B       T_H (K)     V/A_H (m)")
    for name, (mass, radius) in BODIES.items():
        row = values(mass, radius)
        formation = fixed_mass(mass, radius, row["k*"])
        print(f"  {name:<8} {row['k*']:.3e}  {row['r_s']:.3e}  {row['S']:.3e}  "
              f"{row['T']:.3e}  {formation['V/A_H']:.3e}")
    print()
    print(f"  l_P = {L_P:.6e} m")
    return 0


if __name__ == "__main__":
    sys.exit(main())
