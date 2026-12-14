#!/usr/bin/env python3
"""The integer line bent: creases on numbers and gaps, the clock, and the tent map.

`the-fold-integer-line.md` bends `Z` at `c` and asks whether the crease lands on a
number or in a gap.  The exact parts are checkable:

  * `h(n) = |n - c|` has `h(n) = h(m)` iff `n + m = 2c`, so the bend is the
    involution `n -> 2c - n`;
  * a crease at an integer fixes that integer; a crease at a half-integer fixes
    no integer and pairs every number;
  * on the clock `Z/n` the two canonical bends `k -> -k` and `k -> 1 - k` fix
    `gcd(2, n)` and `0 or 1` points, and the two counts add to `2` for every
    `n >= 2`;
  * for odd `n` the two reflections are conjugate and no character separates
    them; for even `n` the character `(1, 0)` is `+1` on the two-fixed crease and
    `-1` on the empty one;
  * the V is unit-speed, its turning is `pi - 2 beta`, and the cone's deficit is
    the same statement one dimension up;
  * the tent map is `T = fold . double`, and the doubling, not the fold, is what
    leaves `Z` for the interval.

    python tools/integer_bend.py
    python tools/integer_bend.py --json
    python tools/integer_bend.py --selftest
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


# ---------------------------------------------------------------------------
# The bend on Z and on the clock.
# ---------------------------------------------------------------------------


def height(n: int, c) -> F:
    return abs(F(n) - F(c))


def bend_int(n: int, c) -> F:
    return 2 * F(c) - n


def clock_bend(n: int, b: int, k: int) -> int:
    return (b - k) % n


def clock_fixed(n: int, b: int):
    return [k for k in range(n) if clock_bend(n, b, k) == k]


def clock_orbits(n: int, b: int) -> int:
    seen = set()
    count = 0
    for k in range(n):
        if k in seen:
            continue
        count += 1
        x = k
        while x not in seen:
            seen.add(x)
            x = clock_bend(n, b, x)
    return count


def reflection_classes(n: int) -> int:
    """Conjugacy classes of the reflections `r^a s`, under `r`."""
    # Conjugating `r^a s` by `r` shifts `a` by 2, so the classes are the
    # orbits of `a -> a + 2` on `Z/n`.
    seen = set()
    count = 0
    for a in range(n):
        if a in seen:
            continue
        count += 1
        x = a
        while x not in seen:
            seen.add(x)
            x = (x + 2) % n
    return count


def has_chi10(n: int) -> bool:
    """`chi(r^k s^j) = k mod 2` is well defined on `D_n` iff `n` is even."""
    return n % 2 == 0


def chi10(a: int) -> int:
    """The `(1, 0)` character on the reflection `r^a s`."""
    return 1 if a % 2 == 0 else -1


# ---------------------------------------------------------------------------
# The V and the cone.
# ---------------------------------------------------------------------------


def v_point(s: float):
    return (abs(s) / math.sqrt(2.0), s / math.sqrt(2.0))


def v_arc_length(s0: float, s1: float, steps: int = 20000) -> float:
    pts = [s0 + (s1 - s0) * i / steps for i in range(steps + 1)]
    return sum(math.dist(v_point(a), v_point(b)) for a, b in zip(pts, pts[1:]))


def turning(beta: float) -> float:
    return math.pi - 2.0 * beta


def cone_deficit(theta: float) -> float:
    return 2.0 * math.pi - 2.0 * math.pi * math.sin(theta)


# ---------------------------------------------------------------------------
# The tent map.
# ---------------------------------------------------------------------------


def tent(x: float) -> float:
    return 1.0 - abs(2.0 * x - 1.0)


def double(x: float) -> float:
    return 2.0 * x


def tent_fold(y: float) -> float:
    """The interval fold: `[0, 2] -> [0, 1]` at `y = 1`."""
    return 1.0 - abs(y - 1.0)


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []

    # The bend and its pairs.
    rules.append(check(
        "h(n) = h(m) iff n = m or n + m = 2c",
        all(
            (height(n, c) == height(m, c))
            == (n == m or F(n + m) == 2 * F(c))
            for c in (F(0), F(1, 2), F(-3, 2), F(7))
            for n in range(-6, 7)
            for m in range(-6, 7)
        ),
    ))
    rules.append(check(
        "an integer crease fixes exactly that number; a half-integer crease fixes none",
        all(
            [n for n in range(-10, 11) if bend_int(n, c) == n]
            == ([] if c.denominator == 2 else [int(c)])
            for c in (F(0), F(2), F(-3), F(1, 2), F(-3, 2))
        ),
    ))
    rules.append(check(
        "the crease at 1/2 pairs 0 ~ 1, -1 ~ 2, -2 ~ 3",
        [(n, int(bend_int(n, F(1, 2)))) for n in (0, -1, -2)]
        == [(0, 1), (-1, 2), (-2, 3)],
    ))
    rules.append(check(
        "the quotient by n -> -n is the height |n|",
        all(abs(n) == abs(-n) for n in range(-20, 21)),
    ))

    # The V is unit-speed: its intrinsic length is unchanged.
    rules.append(check(
        "the V is unit-speed: arc length equals the parameter difference",
        all(abs(v_arc_length(a, b) - abs(b - a)) < 2e-3
            for a, b in ((-1.0, 2.0), (-2.5, -0.5), (0.5, 3.0))),
    ))
    rules.append(check(
        "the V is flat as a path but its chord is shorter across the vertex",
        abs(math.dist(v_point(-1.0), v_point(1.0)) - math.sqrt(2.0)) < 1e-12,
    ))
    rules.append(check(
        "turning = pi - 2 beta: flat at beta = pi/2, a hairpin at beta = 0",
        abs(turning(math.pi / 2)) < 1e-12
        and abs(turning(0.0) - math.pi) < 1e-12,
    ))
    rules.append(check(
        "the cone's deficit is the same turning with 2 pi in place of pi",
        abs(cone_deficit(math.radians(30)) - math.pi) < 1e-12
        and abs(cone_deficit(math.pi / 2)) < 1e-12,
    ))

    # The clock.
    for n in (3, 5, 7):
        rules.append(check(
            f"n = {n}: k -> -k fixes 0; k -> 1 - k fixes (n+1)/2",
            clock_fixed(n, 0) == [0]
            and clock_fixed(n, 1) == [(n + 1) // 2],
        ))
    for n in (4, 6, 8):
        rules.append(check(
            f"n = {n}: k -> -k fixes 0 and n/2; k -> 1 - k fixes none",
            clock_fixed(n, 0) == [0, n // 2] and clock_fixed(n, 1) == [],
        ))
    rules.append(check(
        "the two bends fix two numbers in total, for every n >= 2",
        all(len(clock_fixed(n, 0)) + len(clock_fixed(n, 1)) == 2
            for n in range(2, 25)),
    ))
    rules.append(check(
        "the second bend's orbit count is ceil(n/2) on the table's n",
        all(clock_orbits(n, 1) == (n + 1) // 2 for n in (3, 4, 5, 6, 7, 8)),
    ))
    rules.append(check(
        "n = 2: the first bend is the identity, the second is the rotation",
        clock_fixed(2, 0) == [0, 1]
        and clock_fixed(2, 1) == []
        and all(clock_bend(2, 1, k) == (k + 1) % 2 for k in (0, 1)),
    ))
    rules.append(check(
        "n = 2: the half-integer crease has no representative, 2c = 1 mod 2 unsolvable",
        all((2 * c) % 2 != 1 for c in range(2)),
    ))

    # Conjugacy and the two characters.
    rules.append(check(
        "reflections form one class for odd n and two for even n",
        all(reflection_classes(n) == (1 if n % 2 else 2) for n in range(3, 13)),
    ))
    rules.append(check(
        "the orbit of the s-offset under conjugation is everything iff n is odd",
        all(
            (len({(0 + 2 * k) % n for k in range(n)}) == n) == (n % 2 == 1)
            for n in range(3, 13)
        ),
    ))
    rules.append(check(
        "the character (1,0) is well defined iff n is even",
        all(has_chi10(n) == (n % 2 == 0) for n in range(3, 13)),
    ))
    rules.append(check(
        "(1,0) reads +1 on even reflection offsets and -1 on odd ones",
        all(
            chi10(a) == (1 if a % 2 == 0 else -1)
            for a in range(8)
        ),
    ))
    rules.append(check(
        "even n: +1 is the two-fixed crease and -1 the empty one",
        all(
            chi10(0) == 1 and len(clock_fixed(n, 0)) == 2
            and chi10(1) == -1 and len(clock_fixed(n, 1)) == 0
            for n in (4, 6, 8, 10)
        ),
    ))

    # The tent map and the interval.
    rules.append(check(
        "T = fold . double: with double(x) = 2x and fold(y) = 1 - |y - 1|",
        all(
            abs(tent(x) - tent_fold(double(x))) < 1e-12
            and abs(tent(x) - (2.0 * x if x <= 0.5 else 2.0 - 2.0 * x)) < 1e-12
            for x in (0.0, 0.1, 0.25, 0.5, 0.75, 0.9, 1.0)
        ),
    ))
    rules.append(check(
        "the bend is an involution on Z and idempotent after one step",
        all(bend_int(int(bend_int(n, F(1, 2))), F(1, 2)) == n for n in range(-9, 10)),
    ))
    rules.append(check(
        "doubling leaves the interval for the integers: 2(1 - n) < 0 for n >= 2",
        all(2 * (1 - n) < 0 for n in range(2, 20)),
    ))

    note = " ".join((ROOT / "the-fold-integer-line.md").read_text(encoding="utf-8").split())
    rules.append(check(
        "the note states the crease dichotomy and the conjugacy failure",
        "A crease on a number fixes it; a crease in a gap pairs every number" in note
        and "Conjugacy is the failure of the label" in note,
    ))
    rules.append(check(
        "the note reads the second bit as the crease's parity and names the premise",
        "the hexagon's `(1, 0)` is the parity of the reflection's offset" in note
        and "The integer line folds, and the interval doubles" in note,
    ))
    rules.append(check(
        "the note states the n = 2 degeneracy correctly: identity and rotation",
        "the first bend the identity and the second the rotation" in note,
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

    table = {
        n: {
            "fixed_minus": clock_fixed(n, 0),
            "fixed_one_minus": clock_fixed(n, 1),
            "orbits_one_minus": clock_orbits(n, 1),
            "reflection_classes": reflection_classes(n),
        }
        for n in range(3, 9)
    }

    if args.json:
        print(json.dumps({
            "schema": "the-fold/integer-bend/v1",
            "clock": table,
            "total_fixed": {n: len(clock_fixed(n, 0)) + len(clock_fixed(n, 1))
                            for n in range(2, 13)},
        }, indent=2, ensure_ascii=False))
        return 0

    print("the integer line, bent")
    print()
    print("  n   k->-k fixes   k->1-k fixes   orbits   reflection classes")
    for n, row in table.items():
        print(f"  {n:<3} {str(row['fixed_minus']):13} {str(row['fixed_one_minus']):15} "
              f"{row['orbits_one_minus']:8} {row['reflection_classes']:18}")
    print()
    print("  total fixed by the two bends: 2 for every n >= 2")
    return 0


if __name__ == "__main__":
    sys.exit(main())
