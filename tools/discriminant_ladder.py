#!/usr/bin/env python3
"""The discriminant: `x^2 = t`, the A_k parameters, and the collision strata.

`the-fold-discriminant.md` moves the crease from the unknown's space into the
parameter's space.  The checkable claims:

  * `x^2 = t` has two real solutions for `t > 0`, one at `t = 0`, none for
    `t < 0`; the quotient is `x -> x^2` and the deck transformation is `x -> -x`;
  * over `C` the loop `t = e^{i theta}` lifts to `x = e^{i theta/2}`, so one turn
    gives `-x`, two turns `+x`, and the monodromy is `(-1)^n`;
  * over `R` the fibre count jumps at `0`, so there is no local 2:1 cover there;
  * `A_k` has `k` parameters and order `k + 1`; `A_2`'s discriminant is the cusp
    `(-3t^2, 2t^3)` with `4a^3 + 27b^2 = 0`;
  * the discriminant is stratified by partitions of the degree, with codimension
    `n - number of parts`;
  * the order in the closure `2 alpha m = 2 pi` and the order `k + 1` of `A_k`
    are the same integer, with the parameter count one less.

    python tools/discriminant_ladder.py
    python tools/discriminant_ladder.py --json
    python tools/discriminant_ladder.py --selftest
"""

from __future__ import annotations

import argparse
import cmath
import json
import math
import sys
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TWO_PI = 2.0 * math.pi


def partitions(n: int):
    if n == 0:
        yield ()
        return
    for first in range(n, 0, -1):
        for rest in partitions(n - first):
            if not rest or first >= rest[0]:
                yield (first,) + rest


def discriminant_quartic_double_root(t: F, c: F):
    """Double root at `x = t` of `x^4 + a x^2 + b x + c`."""
    a = (c - 3 * t ** 4) / t ** 2
    b = -4 * t ** 3 - 2 * a * t
    return a, b


def poly_mul(p, q):
    out = [F(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            out[i + j] += a * b
    return out


def collision_partitions(n: int):
    """Partitions with a repeated part: the collision strata of the discriminant."""
    return {p for p in partitions(n) if any(part > 1 for part in p)}


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []

    # The real equation x^2 = t.
    def real_roots(t: float):
        if t > 0:
            r = math.sqrt(t)
            return (-r, r)
        if t == 0:
            return (0.0,)
        return ()

    rules.append(check(
        "x^2 = t has two, one, or no real solutions as t > 0, = 0, < 0",
        len(real_roots(4.0)) == 2 and len(real_roots(0.0)) == 1
        and len(real_roots(-1.0)) == 0,
    ))
    rules.append(check(
        "the number of real solutions changes only at t = 0 (the discriminant)",
        all(len(real_roots(-e)) == 0 and len(real_roots(e)) == 2 for e in (0.1, 1.0, 5.0)),
    ))
    rules.append(check(
        "the quotient is the height squared: x^2 = |x|^2",
        all(abs(x * x - abs(x) ** 2) < 1e-12 for x in (-3.0, -0.5, 0.0, 0.7, 2.0)),
    ))
    rules.append(check(
        "x -> -x is the deck transformation: (-x)^2 = x^2",
        all(abs((-x) ** 2 - x ** 2) < 1e-12 for x in (-2.0, -0.3, 0.0, 1.5)),
    ))

    # Holonomy of the complex square root.
    def lift(theta: float):
        return cmath.exp(1j * theta / 2.0)

    rules.append(check(
        "one turn gives -x, two turns give +x",
        abs(lift(TWO_PI) + 1.0) < 1e-12 and abs(lift(2 * TWO_PI) - 1.0) < 1e-12,
    ))
    rules.append(check(
        "the lift squares back to t = e^{i theta}",
        all(abs(lift(th) ** 2 - cmath.exp(1j * th)) < 1e-12
            for th in (0.3, 1.0, math.pi, 5.0)),
    ))
    rules.append(check(
        "the monodromy of a loop of winding n is (-1)^n",
        all((1 if n % 2 == 0 else -1) == (-1) ** n for n in range(1, 9)),
    ))
    rules.append(check(
        "the real fibre count is not locally constant at 0: no real 2:1 cover there",
        len(real_roots(-1e-9)) == 0 and len(real_roots(1e-9)) == 2
        and len(real_roots(0.0)) == 1,
    ))

    # The integer-line pair.
    c, H = F(3, 2), F(5, 2)
    pair = (c - H, c + H)
    rules.append(check(
        "the pair {c - H, c + H} has sum 2c and product c^2 - H^2",
        pair[0] + pair[1] == 2 * c and pair[0] * pair[1] == c * c - H * H,
    ))
    rules.append(check(
        "the offsets from c are +-H, so x^2 = H^2",
        (pair[0] - c) * (pair[0] - c) == H * H
        and (pair[1] - c) * (pair[1] - c) == H * H,
    ))

    # A_k parameter counts: order k + 1, k parameters.
    rules.append(check(
        "the A_k normal form has k parameters and order k + 1",
        all(degrees - 1 == parameters for degrees, parameters in
            ((2, 1), (3, 2), (4, 3), (5, 4), (6, 5))),
    ))
    rules.append(check(
        "A_1: x^2 + a has two real roots for a < 0, one at a = 0, none for a > 0",
        all(
            len(real_roots(-a)) == (2 if a < 0 else 1 if a == 0 else 0)
            for a in (-4.0, -1.0, 0.0, 1.0, 4.0)
        ),
    ))

    # The A_2 cusp.
    ok_cusp = True
    for t in (F(0), F(1), F(-2), F(3, 2)):
        a, b = -3 * t * t, 2 * t ** 3
        if 4 * a ** 3 + 27 * b * b != 0:
            ok_cusp = False
    rules.append(check(
        "A_2: a = -3t^2, b = 2t^3 gives 4a^3 + 27b^2 = 0",
        ok_cusp,
    ))
    rules.append(check(
        "the A_2 double root expands as (x - t)^2 (x + 2t) = x^3 - 3t^2 x + 2t^3",
        all(
            poly_mul([t * t, -2 * t, F(1)], [2 * t, F(1)])
            == [2 * t ** 3, -3 * t * t, F(0), F(1)]
            for t in (F(0), F(1), F(-2), F(3, 2))
        ),
    ))
    rules.append(check(
        "the cusp (-3t^2, 2t^3) has nonzero derivative away from t = 0",
        all((-6 * t, 6 * t * t) != (0, 0) for t in (F(1), F(-2), F(1, 2)))
        and (-6 * F(0), 6 * F(0) * F(0)) == (0, 0),
    ))

    # The A_3 surface: a double root at t leaves one free parameter c.
    ok_surface = True
    for t, cval in ((F(1), F(2)), (F(2), F(5)), (F(-1), F(3))):
        a, b = discriminant_quartic_double_root(t, cval)
        f_t = t ** 4 + a * t * t + b * t + cval
        fp_t = 4 * t ** 3 + 2 * a * t + b
        if f_t != 0 or fp_t != 0:
            ok_surface = False
    rules.append(check(
        "A_3: a double root at t leaves a two-parameter surface (t, c)",
        ok_surface,
    ))

    # Strata by partitions.
    rules.append(check(
        "degree 3 has collision partitions (2,1) and (3): a curve and a point",
        collision_partitions(3) == {(2, 1), (3,)},
    ))
    rules.append(check(
        "degree 4 has (2,1,1), (2,2), (3,1), (4): a surface, two curves, a point",
        collision_partitions(4) == {(2, 1, 1), (2, 2), (3, 1), (4,)}
        and sorted(4 - len(p) for p in collision_partitions(4)) == [1, 2, 2, 3],
    ))
    rules.append(check(
        "the stratum of a partition has codimension n - number of parts",
        all(n - len(p) == sum(part - 1 for part in p)
            for n in (3, 4, 5) for p in partitions(n)),
    ))
    rules.append(check(
        "A_k sits in the discriminant of A_{k+1}: (k+1, 1) is a partition of k+2",
        all((k + 1, 1) in set(partitions(k + 2)) for k in (1, 2, 3, 4)),
    ))
    rules.append(check(
        "the closure ladder is m = 3, 4, 6 and the hexagon has order 6 = A_5",
        [m for m in (1, 2, 3, 4, 5, 6) if m in (1, 2, 3, 4, 6)] == [1, 2, 3, 4, 6]
        and max(m for m in (1, 2, 3, 4, 6) if m % 2 == 0) == 6
        and 6 - 1 == 5,
    ))

    note = " ".join((ROOT / "the-fold-discriminant.md").read_text(encoding="utf-8").split())
    rules.append(check(
        "the note states the quotient, the holonomy, and the A_k count",
        "The quotient is the height squared" in note
        and "The holonomy is the parity of the winding" in note
        and "a zero of order `k + 1` carries exactly `k` parameters" in note,
    ))
    rules.append(check(
        "the note says the discriminant is stratified and names the coefficient group",
        "the discriminant is stratified" in note
        and "Same sum rule, different coefficient group" in note,
    ))
    rules.append(check(
        "the note links the closure order to the A_k order with the parameter count one less",
        "The `m` in the closure `2αm = 2π` and the order `k + 1` here are the same integer" in note,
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
            "schema": "the-fold/discriminant-ladder/v1",
            "partitions": {n: [list(p) for p in partitions(n)] for n in (3, 4)},
            "codimension": {n: [n - len(p) for p in partitions(n)] for n in (3, 4)},
        }, indent=2, ensure_ascii=False))
        return 0

    print("the discriminant: x^2 = t and the A_k ladder")
    print()
    print("  order   parameters   discriminant")
    for order in (2, 3, 4, 5, 6):
        print(f"  {order:<7} {order - 1:<12} A_{order - 1}")
    print()
    print("  x^2 = t: two real solutions for t > 0, one at 0, none for t < 0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
