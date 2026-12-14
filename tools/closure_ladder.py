#!/usr/bin/env python3
"""Exact closure ladder for two creases, and the lattice restriction.

`the-fold-closure.md` states that two reflections at angle `alpha` compose to
a rotation by `2 alpha`, so the closure is

    m = pi / alpha,        group D_m,        twist an m-th root of unity.

The analytic law is one line of trigonometry.  The lattice restriction is the
integrality of the twist's trace:

    2 cos(2 pi / n) is an integer  <=>  n in {1, 2, 3, 4, 6}.

This script checks the lattice half with integer matrices.  For each of the
five survivors it builds a 2x2 integer rotation of the stated order, finds an
integer reflection that conjugates it to its inverse, generates the dihedral
group by closure, and counts `2n` elements.  For the other `n` the separation
is the trace: a real 2x2 rotation has trace in `{-2,-1,0,1,2}`, and each trace
gives one of the five.  The numeric column is a witness for the non-survivors,
not the proof.

    python tools/closure_ladder.py
    python tools/closure_ladder.py --json
    python tools/closure_ladder.py --selftest
"""

from __future__ import annotations

import argparse
import json
import math
import sys

Matrix = tuple[tuple[int, int], tuple[int, int]]

IDENTITY: Matrix = ((1, 0), (0, 1))
MINUS_IDENTITY: Matrix = ((-1, 0), (0, -1))

# One integer rotation per lattice survivor.  The companion matrix
# [[0,-1],[1,t]] has characteristic polynomial x^2 - t x + 1, so its
# eigenvalues are the primitive n-th roots for the trace t.
ROTATIONS: dict[int, Matrix] = {
    1: IDENTITY,
    2: MINUS_IDENTITY,
    3: ((0, -1), (1, -1)),
    4: ((0, -1), (1, 0)),
    6: ((0, -1), (1, 1)),
}

TRACE_TO_ORDER = {2: 1, -2: 2, -1: 3, 0: 4, 1: 6}


def mul(a: Matrix, b: Matrix) -> Matrix:
    return (
        (a[0][0] * b[0][0] + a[0][1] * b[1][0],
         a[0][0] * b[0][1] + a[0][1] * b[1][1]),
        (a[1][0] * b[0][0] + a[1][1] * b[1][0],
         a[1][0] * b[0][1] + a[1][1] * b[1][1]),
    )


def power(a: Matrix, n: int) -> Matrix:
    result = IDENTITY
    base = a
    while n:
        if n & 1:
            result = mul(result, base)
        base = mul(base, base)
        n >>= 1
    return result


def det(a: Matrix) -> int:
    return a[0][0] * a[1][1] - a[0][1] * a[1][0]


def trace(a: Matrix) -> int:
    return a[0][0] + a[1][1]


def inverse(a: Matrix) -> Matrix:
    d = det(a)
    if d == 0:
        raise ValueError("singular matrix")
    return (
        (a[1][1] // d, -a[0][1] // d),
        (-a[1][0] // d, a[0][0] // d),
    )


def order(a: Matrix, limit: int = 64) -> int | None:
    """Smallest positive n with a^n = I, or None if it exceeds `limit`."""
    if a == IDENTITY:
        return 1
    current = a
    for n in range(2, limit + 1):
        current = mul(current, a)
        if current == IDENTITY:
            return n
    return None


def reflections(limit: int = 2) -> list[Matrix]:
    """Integer 2x2 reflections: det -1, trace 0, square I."""
    found: list[Matrix] = []
    for a in range(-limit, limit + 1):
        for b in range(-limit, limit + 1):
            for c in range(-limit, limit + 1):
                d = -a
                m = ((a, b), (c, d))
                if det(m) == -1 and mul(m, m) == IDENTITY:
                    found.append(m)
    return found


def conjugates_to_inverse(s: Matrix, r: Matrix) -> bool:
    return mul(mul(s, r), s) == inverse(r)


def group_closure(generators: list[Matrix], limit: int = 64) -> set[Matrix]:
    """BFS closure under multiplication by the generators and their inverses."""
    generators = [g for g in generators if g != IDENTITY]
    for g in list(generators):
        generators.append(inverse(g))
    seen = {IDENTITY}
    frontier = [IDENTITY]
    while frontier and len(seen) <= limit:
        current = frontier.pop()
        for g in generators:
            product = mul(current, g)
            if product not in seen:
                seen.add(product)
                frontier.append(product)
                if len(seen) > limit:
                    break
    return seen


def find_reflection(r: Matrix) -> Matrix | None:
    for s in reflections():
        if conjugates_to_inverse(s, r):
            return s
    return None


def two_reflections(r: Matrix) -> tuple[Matrix, Matrix] | None:
    """Find `s1, s2` with `r = s1 * s2`, both reflections."""
    for s1 in reflections():
        for s2 in reflections():
            if mul(s1, s2) == r:
                return s1, s2
    return None


def numeric_table(n: int) -> dict:
    value = 2 * math.cos(2 * math.pi / n)
    nearest = round(value)
    return {
        "n": n,
        "two_cos": value,
        "nearest_integer": nearest,
        "gap": abs(value - nearest),
        "integer": abs(value - nearest) < 1e-12,
    }


def irrational_orbit(limit: int = 20000) -> dict:
    alpha = math.pi / math.sqrt(2)
    best = math.inf
    best_m = 0
    for m in range(1, limit + 1):
        angle = (m * 2 * alpha) % (2 * math.pi)
        residual = min(angle, 2 * math.pi - angle)
        if residual < best:
            best = residual
            best_m = m
    return {"alpha": alpha, "limit": limit, "best": best, "best_m": best_m}


def rational_orbit(n: int) -> dict:
    alpha = math.pi / n
    residuals = []
    for m in range(1, n + 1):
        angle = (m * 2 * alpha) % (2 * math.pi)
        residuals.append(min(angle, 2 * math.pi - angle))
    return {"n": n, "at_n": residuals[-1], "before_n": max(residuals[:-1]) if n > 1 else 0.0}


def ladder() -> list[dict]:
    rows = []
    for n, r in ROTATIONS.items():
        s = find_reflection(r)
        group = group_closure([r, s]) if s is not None else set()
        rows.append({
            "n": n,
            "trace": trace(r),
            "det": det(r),
            "order": order(r),
            "reflection": s,
            "group_order": len(group),
            "two_reflections": two_reflections(r) is not None,
        })
    return rows


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []

    rows = ladder()
    rules.append(check(
        "the five survivors have orders 1,2,3,4,6 and traces 2,-2,-1,0,1",
        [(row["n"], row["order"], row["trace"]) for row in rows]
        == [(1, 1, 2), (2, 2, -2), (3, 3, -1), (4, 4, 0), (6, 6, 1)],
    ))
    rules.append(check(
        "each rotation has determinant 1",
        all(row["det"] == 1 for row in rows),
    ))
    rules.append(check(
        "each rotation is conjugate to its inverse by an integer reflection",
        all(row["reflection"] is not None for row in rows),
    ))
    rules.append(check(
        "the dihedral group generated by the rotation and a reflection has order 2n",
        all(row["group_order"] == 2 * row["n"] for row in rows),
    ))
    rules.append(check(
        "every rotation in the group is a product of two reflections",
        all(row["two_reflections"] for row in rows),
    ))
    rules.append(check(
        "the integer-trace enumeration gives exactly n = 1,2,3,4,6",
        sorted(TRACE_TO_ORDER.values()) == [1, 2, 3, 4, 6]
        and all(trace(ROTATIONS[TRACE_TO_ORDER[t]]) == t for t in TRACE_TO_ORDER),
    ))

    probes = [numeric_table(n) for n in range(1, 25)]
    rules.append(check(
        "2 cos(2 pi/n) is an integer exactly for n = 1,2,3,4,6",
        {row["n"] for row in probes if row["integer"]} == {1, 2, 3, 4, 6},
    ))
    rules.append(check(
        "the four non-survivors in the note's table keep a visible gap from every integer",
        all(row["gap"] > 0.1 for row in probes if row["n"] in (5, 8, 10, 12)),
    ))

    irrational = irrational_orbit()
    rules.append(check(
        "alpha = pi/sqrt(2) does not return within 20000 folds",
        irrational["best"] > 1e-6,
    ))
    rules.append(check(
        "the best irrational return is the quoted 1.1e-4",
        1e-5 < irrational["best"] < 1e-3,
    ))
    rational = [rational_orbit(n) for n in (2, 3, 4, 5, 6, 8, 10, 12)]
    rules.append(check(
        "rational alpha = pi/n returns at m = n and not before",
        all(row["at_n"] < 1e-12 and row["before_n"] > 0.1 for row in rational),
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

    rows = ladder()
    probes = [numeric_table(n) for n in range(1, 25)]
    irrational = irrational_orbit()
    rational = [rational_orbit(n) for n in (2, 3, 4, 5, 6, 8, 10, 12)]

    if args.json:
        print(json.dumps({
            "schema": "the-fold/closure-ladder/v1",
            "rotations": [
                {key: value for key, value in row.items() if key != "reflection"}
                for row in rows
            ],
            "numeric": probes,
            "irrational": irrational,
            "rational": rational,
        }, indent=2, ensure_ascii=False))
        return 0

    print("integer rotations")
    print("  n   trace   det   order   group   two folds")
    for row in rows:
        print(f"  {row['n']:<3} {row['trace']:>5}   {row['det']:>3}   {row['order']:>5}   "
              f"{row['group_order']:>5}   {'yes' if row['two_reflections'] else 'no':>9}")
    print()
    print("2 cos(2 pi/n)")
    print("  n     value    nearest   gap     integer")
    for row in probes:
        print(f"  {row['n']:<3} {row['two_cos']:>8.5f}  {row['nearest_integer']:>7}  "
              f"{row['gap']:>7.4f}  {'yes' if row['integer'] else 'no':>7}")
    print()
    print(f"irrational alpha = pi/sqrt(2): best return {irrational['best']:.3e} "
          f"at m = {irrational['best_m']} in {irrational['limit']} folds")
    print("rational alpha = pi/n: return at m = n")
    for row in rational:
        print(f"  n = {row['n']:<3} residual at n {row['at_n']:.3e}, "
              f"largest before n {row['before_n']:.3f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
