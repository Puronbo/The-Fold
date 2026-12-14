#!/usr/bin/env python3
"""Exact first-step pushforwards of doubling on Z/n.

`the-fold-lean.md` names the finite probability model: the uniform counting
measure on `Z/n`, the doubling action, and its pushforward.  This script runs
the first steps exactly, with integer weights instead of floating point.

For odd `n`, doubling is a bijection, so the uniform measure stays uniform at
every step.  For `n = 2^a m` with `m` odd, the first `a` steps halve the
support and double the maximum weight; after that the map is a bijection on
the odd part and the distribution is uniform on the surviving subgroup, with
period the multiplicative order of `2` mod `m`.

    python tools/first_steps.py                  # n = 7, 8, 12, four steps
    python tools/first_steps.py 6 10 15 --steps 5
    python tools/first_steps.py --json
    python tools/first_steps.py --selftest
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from fractions import Fraction


def step(weights: list[int]) -> list[int]:
    """Push the counting weights through one doubling."""
    n = len(weights)
    out = [0] * n
    for x, weight in enumerate(weights):
        out[(2 * x) % n] += weight
    return out


def odd_part(n: int) -> tuple[int, int]:
    """Return `(a, m)` with `n = 2^a m` and `m` odd."""
    a = 0
    m = n
    while m % 2 == 0:
        m //= 2
        a += 1
    return a, m


def order_two(m: int) -> int:
    """The multiplicative order of `2` modulo the odd number `m`."""
    if m == 1:
        return 1
    value = 2 % m
    order = 1
    while value != 1:
        value = (value * 2) % m
        order += 1
    return order


def tv_from_uniform(weights: list[int]) -> Fraction:
    """Total variation distance from the uniform measure on all of Z/n."""
    n = len(weights)
    total = sum(weights)
    return Fraction(sum(abs(weight * n - total) for weight in weights), 2 * total * n)


def odd_distance(weights: list[int]) -> Fraction:
    """Total variation distance from uniform on the odd part.

    `weights` live on Z/n with n = 2^a m.  The odd part is the image of the
    a-fold doubling, the multiples of 2^a, read as Z/m by x = 2^a y.  The
    measure is conditioned on that image, so the answer does not see how much
    mass the transient has carried.  It is zero exactly when the induced
    measure is uniform there.
    """
    n = len(weights)
    a, m = odd_part(n)
    induced = [weights[(2 ** a) * y] for y in range(m)]
    total = sum(induced)
    if total == 0:
        return Fraction(0)
    return Fraction(sum(abs(weight * m - total) for weight in induced), 2 * total * m)


def entropy(weights: list[int]) -> float:
    """Shannon entropy in bits."""
    total = sum(weights)
    terms = [
        (weight / total) * math.log2(weight / total)
        for weight in weights
        if weight
    ]
    return -sum(terms) if terms else 0.0


def fraction(value: Fraction) -> str:
    return str(value)


def run(n: int, steps: int) -> dict:
    weights = [1] * n
    a, m = odd_part(n)
    rows = []
    for k in range(steps + 1):
        total = sum(weights)
        rows.append({
            "step": k,
            "weights": list(weights),
            "support": sum(1 for weight in weights if weight),
            "max": fraction(Fraction(max(weights), total)),
            "tv": fraction(tv_from_uniform(weights)),
            "odd_tv": fraction(odd_distance(weights)),
            "entropy_bits": round(entropy(weights), 6),
            "p_zero": fraction(Fraction(weights[0], total)),
        })
        weights = step(weights)
    return {
        "n": n,
        "two_part": a,
        "odd_part": m,
        "order_two": order_two(m),
        "rows": rows,
    }


def print_run(data: dict, steps: int) -> None:
    n = data["n"]
    print(
        f"n={n}  n=2^{data['two_part']}*{data['odd_part']}  "
        f"odd part {data['odd_part']}  doubling order {data['order_two']}"
    )
    print("  k  support  max/n     TV(uniform)  H(bits)  P(hit 0)  weights")
    for row in data["rows"]:
        weights = row["weights"]
        shown = str(weights) if n <= 16 else ""
        print(
            f"  {row['step']:>2}  {row['support']:>7}  {row['max']:>8}  "
            f"{float(Fraction(row['tv'])):>11.4f}  {row['entropy_bits']:>7.4f}  "
            f"{float(Fraction(row['p_zero'])):>8.4f}  {shown}"
        )
    values = sorted({row["odd_tv"] for row in data["rows"]})
    if values == ["0"]:
        print(f"  odd part: {data['odd_part']} states, TV(odd) = 0 at every step")
    else:
        print(f"  odd part: {data['odd_part']} states, TV(odd) in {values}")
    print()


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []

    eight = step([1] * 8)
    rules.append(check("doubling halves the support for n = 8", eight == [2, 0, 2, 0, 2, 0, 2, 0]))

    odd = run(7, 4)
    rules.append(check(
        "odd n keeps the uniform measure",
        all(row["weights"] == [1] * 7 for row in odd["rows"])
        and all(row["tv"] == "0" for row in odd["rows"]),
    ))

    eight_run = run(8, 4)
    rules.append(check(
        "n = 8 collapses to the crease in three steps",
        [row["support"] for row in eight_run["rows"]] == [8, 4, 2, 1, 1]
        and eight_run["rows"][-1]["p_zero"] == "1",
    ))

    twelve = run(12, 4)
    rules.append(check(
        "n = 12 keeps a uniform odd-part subgroup",
        [row["support"] for row in twelve["rows"]] == [12, 6, 3, 3, 3]
        and twelve["rows"][-1]["weights"] == [4, 0, 0, 0, 4, 0, 0, 0, 4, 0, 0, 0],
    ))

    rules.append(check(
        "the period is the order of two on the odd part",
        order_two(7) == 3 and order_two(9) == 6 and order_two(15) == 4,
    ))

    weights = [1] * 12
    conserved = True
    for _ in range(4):
        weights = step(weights)
        conserved = conserved and sum(weights) == 12
    rules.append(check("the total weight is conserved", conserved))

    # The closed form, checked against brute force on every small modulus:
    # step k <= a is uniform on the multiples of 2^k, and the tail is
    # uniform on the multiples of 2^a with period ord_m(2).
    closed = True
    for n in range(2, 65):
        a, m = odd_part(n)
        data = run(n, a + order_two(m) + 2)
        rows = data["rows"]
        for k in range(a + 1):
            support = {x for x in range(n) if x % (2 ** k) == 0}
            uniform = Fraction(n, len(support))
            closed = closed and rows[k]["support"] == len(support)
            closed = closed and Fraction(rows[k]["p_zero"]) == uniform / n
            closed = closed and Fraction(rows[k]["tv"]) == 1 - Fraction(1, 2 ** k)
            closed = closed and abs(rows[k]["entropy_bits"] - math.log2(len(support))) < 5e-7
        tail = rows[a:]
        closed = closed and all(
            tail[k]["weights"] == tail[k % order_two(m)]["weights"]
            for k in range(len(tail))
        )
    rules.append(check("the closed form matches brute force for n = 2..64", closed))

    # The distance that is invariant: on the odd part it is zero at every
    # step and every resolution; TV on Z/n climbs with the resolution.
    resolution = []
    for a in range(0, 8):
        n = (2 ** a) * 7
        data = run(n, a + 2)
        resolution.append((a, [row["odd_tv"] for row in data["rows"]], data["rows"][a]["tv"]))
    rules.append(check(
        "the odd-part distance stays zero while TV climbs with the resolution",
        all(all(value == "0" for value in odd) for _, odd, _ in resolution)
        and all(Fraction(tv) == 1 - Fraction(1, 2 ** a) for a, _, tv in resolution)
        and len({tv for _, _, tv in resolution}) == len(resolution),
    ))

    say(f"selftest: {len(rules)} checks")
    return 0 if all(rules) else 1


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, OSError):
        pass

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("n", nargs="*", type=int, default=[7, 8, 12],
                        help="moduli (default: 7 8 12)")
    parser.add_argument("--steps", type=int, default=4,
                        help="number of doubling steps (default: 4)")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args(argv)

    if args.selftest:
        return selftest()
    if args.steps < 0:
        parser.error("--steps must be non-negative")
    if any(n <= 0 for n in args.n):
        parser.error("every modulus must be positive")

    runs = [run(n, args.steps) for n in args.n]
    if args.json:
        print(json.dumps({
            "schema": "the-fold/first-steps/v1",
            "steps": args.steps,
            "runs": runs,
        }, indent=2, ensure_ascii=False))
    else:
        for data in runs:
            print_run(data, args.steps)
    return 0


if __name__ == "__main__":
    sys.exit(main())
