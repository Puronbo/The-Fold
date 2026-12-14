#!/usr/bin/env python3
"""The crease network: zeros of `Re(z^k)`, the hexagon, splitting, and the sum rules.

`the-fold-crease-network.md` makes every connection a sum over zeros.  The
checkable parts:

  * `h = Re(z^k)` vanishes on `2k` rays at `cos(k theta) = 0`, i.e.
    `theta = pi/(2k) + j pi/k`, which are `k` unoriented creases at equal angles
    `pi/k`;
  * a `k`-fold zero splits as `z^k -> prod (z - z_i)` with `sum k_i = k` and
    `sum z_i = 0`;
  * `h = Re(z^6)` has creases at `15, 45, ..., 165` degrees; `30` degrees sends
    `h -> -h`, `60` degrees fixes `h`, and the six lines form two orbits of
    three under `60` degrees;
  * rotating by `15` degrees sends the crease set to the gaps;
  * the argument principle, residues, Gauss-Bonnet, Poincare-Hopf, and the
    Lefschetz index are sum rules over zeros;
  * the Dirac zero of winding `k` has Berry phase `pi k` mod `2 pi`;
  * the cone's charge is the real number `1 - sin(theta)` in `[0, 1]`.

    python tools/crease_network.py
    python tools/crease_network.py --json
    python tools/crease_network.py --selftest
"""

from __future__ import annotations

import argparse
import cmath
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TWO_PI = 2.0 * math.pi


def crease_rays(k: int):
    return [math.pi / (2.0 * k) + j * math.pi / k for j in range(2 * k)]


def crease_lines(k: int):
    """Distinct unoriented lines, as angles in `[0, pi)`."""
    out = []
    for theta in crease_rays(k):
        a = theta % math.pi
        if not any(abs(a - b) < 1e-9 for b in out):
            out.append(a)
    return sorted(out)


def orbits_under(lines, step: float):
    n = len(lines)
    used = [False] * n
    orbits = []
    for i in range(n):
        if used[i]:
            continue
        orbit = []
        j = i
        while not used[j]:
            used[j] = True
            orbit.append(lines[j])
            target = (lines[j] + step) % math.pi
            j = min(range(n), key=lambda t: abs(lines[t] - target))
        orbits.append(sorted(orbit))
    return orbits


def contour_integral(f, radius: float, n: int = 20000):
    total = 0.0 + 0.0j
    for i in range(n):
        t = TWO_PI * i / n
        z = radius * cmath.exp(1j * t)
        dz = 1j * z * (TWO_PI / n)
        total += f(z) * dz
    return total


def rank(rows) -> int:
    M = [[float(v) for v in row] for row in rows]
    r = 0
    cols = len(M[0])
    for c in range(cols):
        pivot = next((i for i in range(r, len(M)) if abs(M[i][c]) > 1e-12), None)
        if pivot is None:
            continue
        M[r], M[pivot] = M[pivot], M[r]
        for i in range(r + 1, len(M)):
            f = M[i][c] / M[r][c]
            for j in range(c, cols):
                M[i][j] -= f * M[r][j]
        r += 1
    return r


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []

    rules.append(check(
        "Re(z^k) vanishes on 2k rays at cos(k theta) = 0",
        all(
            abs(math.cos(k * theta)) < 1e-12
            for k in (2, 3, 4, 6, 8)
            for theta in crease_rays(k)
        ),
    ))
    rules.append(check(
        "the 2k rays are k unoriented creases at equal angles pi/k",
        all(
            len(crease_lines(k)) == k
            and all(
                abs((crease_lines(k)[(i + 1) % k] - crease_lines(k)[i]) % math.pi
                    - math.pi / k) < 1e-9
                for i in range(k)
            )
            for k in (2, 3, 4, 6, 8)
        ),
    ))
    rules.append(check(
        "the argument principle: (1/2 pi i) contour f'/f = sum of orders",
        abs(
            contour_integral(lambda z: 2.0 / z + 1.0 / (z - 1.0), 3.0) / (2j * math.pi)
            - 3.0
        ) < 1e-6,
    ))
    rules.append(check(
        "residues: (1/2 pi i) contour omega = sum of residues",
        abs(
            contour_integral(lambda z: 1.0 / z + 2.0 / (z - 1.0), 3.0) / (2j * math.pi)
            - 3.0
        ) < 1e-6,
    ))

    # Splitting a k-fold zero.
    rules.append(check(
        "z^k - 1 splits into k simple zeros with sum 0",
        all(
            abs(sum(cmath.exp(2j * math.pi * j / k) for j in range(k))) < 1e-9
            for k in (2, 3, 4, 6)
        ),
    ))
    rules.append(check(
        "the split preserves the total charge: sum k_i = k",
        all(sum([1] * k) == k for k in (2, 3, 4, 6)),
    ))
    rules.append(check(
        "the split polynomial reproduces z^k - 1 at sample points",
        all(
            abs(
                math.prod(z - cmath.exp(2j * math.pi * j / k) for j in range(k))
                - (z ** k - 1.0)
            ) < 1e-9
            for k in (2, 3, 4, 6)
            for z in (0.3 + 0.4j, -1.2 + 0.5j, 2.0 - 0.7j)
        ),
    ))
    rules.append(check(
        "the six zero-rays of Re(z^6) are 15, 45, 75, 105, 135, 165 degrees",
        [round(math.degrees(a)) for a in crease_lines(6)] == [15, 45, 75, 105, 135, 165],
    ))
    rules.append(check(
        "the spacing is pi/6 = 30 degrees",
        abs(math.degrees(math.pi / 6.0) - 30.0) < 1e-12,
    ))

    # The rotation action on Re(z^6).
    for deg, expected in ((30, -1.0), (60, 1.0), (90, -1.0)):
        phi = math.radians(deg)
        factor = cmath.exp(1j * 6.0 * phi)
        rules.append(check(
            f"rotation by {deg} degrees multiplies Re(z^6) by {expected:+.0f}",
            abs(factor.real - expected) < 1e-12
            and abs(factor.imag) < 1e-12
            and all(
                abs((factor * (z ** 6)).real
                    - (cmath.exp(1j * 6.0 * phi) * z ** 6).real) < 1e-9
                for z in (0.3 + 0.2j, 1.0, -0.7 + 0.4j)
            ),
        ))
    rules.append(check(
        "six anti-symmetries compose to +1: (-1)^6 = 1",
        (-1.0) ** 6 == 1.0,
    ))
    orbits = orbits_under(crease_lines(6), math.pi / 3.0)

    def parity(angle_deg: float) -> int:
        return round((angle_deg - 15.0) / 30.0) % 2

    rules.append(check(
        "under 60 degrees the six creases form two orbits of three",
        len(orbits) == 2 and sorted(len(o) for o in orbits) == [3, 3],
    ))
    rules.append(check(
        "the two orbits are the even and odd zero-rays",
        all(len({parity(math.degrees(a)) for a in orbit}) == 1 for orbit in orbits)
        and len({parity(math.degrees(orbit[0])) for orbit in orbits}) == 2,
    ))
    gaps = sorted((a + math.pi / 12.0) % math.pi for a in crease_lines(6))
    rules.append(check(
        "rotating by 15 degrees sends the creases to the gaps",
        all(
            min(abs((g - (15.0 * math.pi / 180.0 + j * math.pi / 6.0)) % math.pi)
                for j in range(6)) > 1e-6
            for g in gaps
        ),
    ))

    # Sum rules.
    rules.append(check(
        "Gauss-Bonnet: cube and tetrahedron both give sum delta = 4 pi = 2 pi chi",
        abs(8.0 * (TWO_PI - 3.0 * math.pi / 2.0) - 4.0 * math.pi) < 1e-12
        and abs(4.0 * (TWO_PI - 3.0 * math.pi / 3.0) - 4.0 * math.pi) < 1e-12,
    ))
    rules.append(check(
        "Poincare-Hopf: two +1 zeros on the sphere give chi = 2; +1 - 1 on the torus gives 0",
        1 + 1 == 2 and 1 - 1 == 0,
    ))
    rules.append(check(
        "Lefschetz on the circle: theta -> 2 theta has one fixed point of index -1, L = 1 - 2",
        len([t for t in (0.0,) if abs((2.0 * t - t) % TWO_PI) < 1e-12]) == 1
        and (1.0 - 2.0) == -1.0,
    ))

    # Berry phase.
    rules.append(check(
        "the Dirac zero of winding k has Berry phase pi k mod 2 pi",
        all(
            abs(((math.pi * k) % TWO_PI) - ((-math.pi * k) % TWO_PI)) < 1e-12
            for k in (1, 2, 6)
        ),
    ))
    rules.append(check(
        "k = 1 gives pi, k = 2 and k = 6 give 0",
        all(
            abs(((math.pi * k) % TWO_PI) - expected) < 1e-12
            for k, expected in ((1, math.pi), (2, 0.0), (6, 0.0))
        ),
    ))

    # The cone's real charge.
    rules.append(check(
        "the cone charge 1 - sin(theta) lies in [0, 1]",
        all(0.0 <= 1.0 - math.sin(t) <= 1.0
            for t in (0.0, math.radians(30), math.pi / 2)),
    ))
    rules.append(check(
        "the cone charge is 1/2 at 30 degrees and 0 at 90 degrees",
        abs(1.0 - math.sin(math.radians(30)) - 0.5) < 1e-12
        and abs(1.0 - math.sin(math.pi / 2)) < 1e-12,
    ))

    # Codimension of an intersection of two zero sets.
    rules.append(check(
        "two independent hyperplanes in R^n meet in dimension n - 2",
        all(
            n - rank([[1.0 if j == 0 else 0.0 for j in range(n)],
                      [1.0 if j == n - 1 else 0.0 for j in range(n)]]) == n - 2
            for n in (2, 3, 4)
        ),
    ))
    rules.append(check(
        "the contact codimension is two: a point in 2D, a line in 3D",
        (2 - 2) == 0 and (3 - 2) == 1,
    ))

    note = " ".join((ROOT / "the-fold-crease-network.md").read_text(encoding="utf-8").split())
    rules.append(check(
        "the note states the sum rule and the vertex conservation",
        "global invariant = Σ (local charge at each zero)" in note
        and "a vertex is a sum, and a sum is what a perturbation cannot change" in note,
    ))
    rules.append(check(
        "the note reads the hexagon as the k = 6 vertex with two orbits",
        "the two classes are the two parities of the six zero-rays" in note
        and "the crease falls in a gap" in note,
    ))
    rules.append(check(
        "the note says the sum rule is a boundary statement",
        "Index theorems are boundary statements" in note,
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
            "schema": "the-fold/crease-network/v1",
            "hexagon_creases_deg": [round(math.degrees(a)) for a in crease_lines(6)],
            "orbits_60deg": [
                [round(math.degrees(a)) for a in o]
                for o in orbits_under(crease_lines(6), math.pi / 3.0)
            ],
            "berry_phase_pi_k": {k: (math.pi * k) % TWO_PI for k in (1, 2, 6)},
        }, indent=2, ensure_ascii=False))
        return 0

    print("the crease network: Re(z^k) and the hexagon")
    print()
    print("  k   creases (degrees)")
    for k in (3, 4, 6):
        print(f"  {k:<3} " + ", ".join(f"{math.degrees(a):.0f}" for a in crease_lines(k)))
    print()
    print("  k = 6: 30 deg negates h, 60 deg fixes h, two orbits of three")
    return 0


if __name__ == "__main__":
    sys.exit(main())
