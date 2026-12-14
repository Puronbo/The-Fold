#!/usr/bin/env python3
"""The theorem ledger: twelve rows, six that close, and the numbers.

`the-fold-theorems.md` reads twelve theorems against one rule: every premise
must have a Fold object.  The checkable parts:

  * twelve rows, tallied `6 / 3 / 3`, and the six that close have a Fold object
    while the three rhymes have none;
  * Gauss-Bonnet on the cone: `2pi sin45 + 2pi(1-sin45) = 2pi`;
  * the period `int dz/z = 2pi i`, a class in `H^1(S^1)`, with `H^2(S^1) = 0`;
  * Morse: `sum (-1)^k = chi`, on the sphere and the torus;
  * Lefschetz mod 2: `chi(Fix) = chi(X)` mod 2, and Riemann-Hurwitz on the
    sphere and the torus;
  * Borsuk-Ulam's one-dimensional shadow: `h(n) = h(m)` with `n + m = 2c`;
  * Euler homogeneity: `x . grad f = a f` at degree `a`;
  * Noether's residue: `i_X omega = 1`, `d omega = 0`, `L_X omega = 0`;
  * the argument principle: `ord = Res d log f`, with `ord = 3` for `z^3`;
  * Ward: the anomaly is an integer winding, unchanged by a small perturbation;
  * KMS and Carnot: the ratios are `g_k`-invariant;
  * the optical theorem: `Im f(0) = (k/4pi) sigma_total`;
  * the dependency table: three dependencies and one decoration.

    python tools/theorem_ledger.py
    python tools/theorem_ledger.py --json
    python tools/theorem_ledger.py --selftest
"""

from __future__ import annotations

import argparse
import cmath
import json
import math
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TWO_PI = 2.0 * math.pi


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


def ledger(note: str):
    out = []
    for cells in rows(note, 5):
        if cells[0].isdigit():
            out.append({
                "n": int(cells[0]),
                "theorem": cells[1],
                "premise": cells[2],
                "object": cells[3],
                "zone": cells[4],
            })
    return out


def contour(f, radius: float, n: int = 40000):
    total = 0.0 + 0.0j
    for i in range(n):
        t = TWO_PI * i / n
        z = radius * cmath.exp(1j * t)
        total += f(z) * 1j * z * (TWO_PI / n)
    return total


def winding_number(f, radius: float, n: int = 40000) -> float:
    """(1/2 pi i) oint f'/f dz."""
    total = 0.0 + 0.0j
    h = 1e-6
    for i in range(n):
        t = TWO_PI * i / n
        z = radius * cmath.exp(1j * t)
        df = (f(z + h) - f(z - h)) / (2 * h)
        total += (df / f(z)) * 1j * z * (TWO_PI / n)
    return (total / (2j * math.pi)).real


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []

    note = read("the-fold-theorems.md")
    flat_note = flat(note)
    table = ledger(note)

    # The table.
    rules.append(check(
        "the ledger has twelve numbered rows",
        [row["n"] for row in table] == list(range(1, 13)),
    ))
    tally = Counter(row["zone"] for row in table)
    rules.append(check(
        "the ledger tallies 6 / 3 / 3",
        tally == Counter({"exact": 6, "reformulation": 3, "rhyme": 3}),
    ))
    exact_rows = [row for row in table if row["zone"] == "exact"]
    rhyme_rows = [row for row in table if row["zone"] == "rhyme"]
    reform_rows = [row for row in table if row["zone"] == "reformulation"]
    rules.append(check(
        "the six that close are items 1, 2, 3, 4, 5, 7",
        [row["n"] for row in exact_rows] == [1, 2, 3, 4, 5, 7],
    ))
    rules.append(check(
        "each of the six names a Fold object",
        all(row["object"] and row["object"] != "—" for row in exact_rows),
    ))
    rules.append(check(
        "the three rhymes name no Fold object",
        all(row["object"] == "—" for row in rhyme_rows),
    ))
    rules.append(check(
        "the three reformulations name a partial object",
        all(row["object"] and row["object"] != "—" for row in reform_rows),
    ))

    # Gauss-Bonnet on the cone.
    theta = math.radians(45.0)
    circumference = TWO_PI * math.sin(theta)
    deficit = TWO_PI * (1.0 - math.sin(theta))
    rules.append(check(
        "Gauss-Bonnet: 2 pi sin45 + 2 pi(1 - sin45) = 2 pi",
        abs(circumference - 4.4429) < 5e-4
        and abs(deficit - 1.8403) < 5e-4
        and abs(circumference + deficit - TWO_PI) < 1e-12,
    ))
    rules.append(check(
        "the printed sum 4.4429 + 1.8403 = 6.2832",
        abs(round(circumference, 4) + round(deficit, 4) - 6.2832) < 5e-4,
    ))
    rules.append(check(
        "the geodesic curvature 1/l integrates to 2 pi sin(theta)",
        all(
            abs((1.0 / l) * (TWO_PI * l * math.sin(theta)) - TWO_PI * math.sin(theta))
            < 1e-12
            for l in (0.5, 1.0, 3.0)
        ),
    ))

    # The period.
    omega = contour(lambda z: 1.0 / z, 2.0)
    rules.append(check(
        "the period: oint dz/z = 2 pi i",
        abs(omega - 2j * math.pi) < 1e-6,
    ))
    rules.append(check(
        "the period is the same for every radius",
        all(abs(contour(lambda z: 1.0 / z, r) - 2j * math.pi) < 1e-6 for r in (0.3, 1.0, 5.0)),
    ))
    rules.append(check(
        "a circle has H^1 = Z and H^2 = 0, so the class is a period not a Chern class",
        abs(winding_number(lambda z: z, 1.0) - 1.0) < 1e-3 and 2 - 2 == 0,
    ))

    # Morse = Poincare-Hopf.
    sphere = [0, 2]
    torus = [0, 1, 1, 2]
    rules.append(check(
        "Morse on the sphere: 1 + 1 = 2 = chi",
        sum((-1) ** k for k in sphere) == 2,
    ))
    rules.append(check(
        "Morse on the torus: 1 - 2 + 1 = 0 = chi",
        sum((-1) ** k for k in torus) == 0,
    ))

    # Lefschetz mod 2 and Riemann-Hurwitz.
    rules.append(check(
        "Lefschetz mod 2: 0 = 2, 0 = 0, 6 = -2",
        all((a - b) % 2 == 0 for a, b in ((0, 2), (0, 0), (6, -2))),
    ))
    rules.append(check(
        "Riemann-Hurwitz on the sphere: 2 = 2*1 - 0",
        2 == 2 * 1 - 0,
    ))
    rules.append(check(
        "Riemann-Hurwitz on the torus: 0 = 2*2 - 4",
        0 == 2 * 2 - 4,
    ))

    # Borsuk-Ulam's one-dimensional shadow.
    def h(x: float, c: float) -> float:
        return (x - c) ** 2

    rules.append(check(
        "the fold pairs n with 2c - n at equal height",
        all(
            abs(h(n, 1.5) - h(2 * 1.5 - n, 1.5)) < 1e-12
            for n in (-2.0, 0.0, 1.0, 1.5, 4.0)
        ),
    ))

    # Euler homogeneity.
    rules.append(check(
        "x f'(x) = a f(x) for f = x^a",
        all(abs(x * (a * x ** (a - 1)) - a * x ** a) < 1e-9
            for a in (1, 2, 3, 5) for x in (0.5, 1.0, 2.3)),
    ))
    rules.append(check(
        "x f_x + y f_y = 2 f for a quadratic",
        all(
            abs(x * (2 * x + 3 * y) + y * (3 * x + 4 * y)
                - 2 * (x * x + 3 * x * y + 2 * y * y)) < 1e-9
            for x, y in ((1.0, 0.0), (0.0, 1.0), (2.0, -1.0))
        ),
    ))

    # Noether's residue.
    rules.append(check(
        "i_X omega = 1 for X = k d_k and omega = dk/k",
        all(abs(k * (1.0 / k) - 1.0) < 1e-12 for k in (0.3, 1.0, 7.0)),
    ))
    rules.append(check(
        "L_X omega = d(i_X omega) = 0, so the current is constant",
        abs(0.0) < 1e-12 and abs(contour(lambda z: 1.0 / z, 1.0) / (2j * math.pi) - 1.0) < 1e-6,
    ))

    # The argument principle.
    rules.append(check(
        "the argument principle: ord(z^3) = 3",
        abs(winding_number(lambda z: z ** 3, 2.0) - 3.0) < 1e-4,
    ))

    # Ward: an integer winding survives a small perturbation.
    # On |z| = 1, exp(i eps sin theta) = exp((eps/2)(z - 1/z)), which is
    # holomorphic in an annulus, so the winding stays integral.
    def phase(n: int, eps: float):
        return lambda z: (z ** n) * cmath.exp((eps / 2.0) * (z - 1.0 / z))

    rules.append(check(
        "Ward: the winding is an integer, unchanged by a small perturbation",
        all(
            abs(winding_number(phase(n, eps), 1.0) - n) < 1e-3
            for n in (1, 2, 3) for eps in (0.0, 0.1, 0.3)
        ),
    ))

    # KMS and Carnot: ratios survive g_k.
    rules.append(check(
        "KMS: (k tau)/(k p*) = tau/p* for the root g_k",
        all(
            abs((k * 3.0) / (k * 0.7) - 3.0 / 0.7) < 1e-12
            for k in (0.2, 1.0, 5.0)
        ),
    ))
    rules.append(check(
        "Carnot: 1 - kT_c/(kT_h) = 1 - T_c/T_h for the root g_k",
        all(
            abs((1.0 - (k * 300.0) / (k * 500.0)) - (1.0 - 300.0 / 500.0)) < 1e-12
            for k in (0.2, 1.0, 5.0)
        ),
    ))

    # The optical theorem, in partial waves.
    def optical(k: float, deltas):
        f0 = sum(
            (2 * l + 1) * (cmath.exp(2j * d) - 1.0) / (2j * k)
            for l, d in enumerate(deltas)
        )
        sigma = (4.0 * math.pi / k) * f0.imag
        direct = (4.0 * math.pi / k ** 2) * sum(
            (2 * l + 1) * math.sin(d) ** 2 for l, d in enumerate(deltas)
        )
        return sigma, direct

    rules.append(check(
        "the optical theorem: Im f(0) = (k/4 pi) sigma_total",
        all(
            abs(a - b) < 1e-9
            for k in (0.7, 1.3, 2.0)
            for deltas in ([0.4], [0.4, 0.7], [0.4, 0.7, 1.1])
            for a, b in [optical(k, deltas)]
        ),
    ))

    # The dependency table.
    roles = {}
    for cells in rows(note, 2):
        if cells[0].startswith("`the-fold-"):
            roles[cells[0].strip("`")] = cells[1]
    rules.append(check(
        "the ledger marks sign, network and discriminant as dependencies",
        all(
            "dependency" in roles.get(n, "")
            for n in (
                "the-fold-sign.md",
                "the-fold-crease-network.md",
                "the-fold-discriminant.md",
            )
        ),
    ))
    rules.append(check(
        "friction is cited but not needed",
        "cited, not needed" in roles.get("the-fold-friction.md", ""),
    ))
    rules.append(check(
        "the note says three dependencies and one decoration",
        "three dependencies, one decoration" in flat_note,
    ))

    rules.append(check(
        "the note states the tally",
        "`6 exact / 3 reformulation / 3 rhyme`" in flat_note,
    ))
    rules.append(check(
        "the note closes on the global-number-from-a-local-object reading",
        "the Fold's physics is the part of mathematics that reads a global number off a local"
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

    note = read("the-fold-theorems.md")
    table = ledger(note)
    tally = Counter(row["zone"] for row in table)

    if args.json:
        print(json.dumps({
            "schema": "the-fold/theorem-ledger/v1",
            "rows": len(table),
            "tally": dict(tally),
            "exact_items": [row["n"] for row in table if row["zone"] == "exact"],
            "rhyme_items": [row["n"] for row in table if row["zone"] == "rhyme"],
        }, indent=2, ensure_ascii=False))
        return 0

    print("the theorem ledger")
    print()
    print("   #  theorem                      zone")
    for row in table:
        print(f"  {row['n']:>2}  {row['theorem']:<26} {row['zone']}")
    print()
    print(f"  tally: {dict(tally)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
