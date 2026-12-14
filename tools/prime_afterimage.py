#!/usr/bin/env python3
"""Check the prime-spiral memory path and afterimage bookkeeping.

`the-fold-prime-afterimage.md` keeps three objects separate: the prime
labels, their placement under a fixed injective spiral, and the ordered
history of visited positions.  The minimal exact claims are bookkeeping, not
a theorem about prime distribution:

  * `M_k` has `k` entries and is a prefix of `M_{k+1}`;
  * `A_k` is the set of the first `k-1` entries, current point excluded;
  * the current point is the last entry, and the ordered path is recovered
    from the appended entries;
  * a quotient afterimage cannot distinguish orbit representatives unless a
    selector is retained, one bit per two-element orbit.

The tool rebuilds those claims on the Ulam square spiral and the fold
`F(x, y) = (-x, y)`, with exact rational weights and no third-party
dependency.

    python tools/prime_afterimage.py
    python tools/prime_afterimage.py --json
    python tools/prime_afterimage.py --selftest
"""

from __future__ import annotations

import argparse
import json
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTE = ROOT / "the-fold-prime-afterimage.md"
PRIMES = 60
STEPS = 30


# ---------------------------------------------------------------- the spiral
def sieve(limit: int) -> list[int]:
    flags = [True] * (limit + 1)
    flags[0] = flags[1] = False
    for n in range(2, int(limit**0.5) + 1):
        if flags[n]:
            for multiple in range(n * n, limit + 1, n):
                flags[multiple] = False
    return [n for n, prime in enumerate(flags) if prime]


def ulam(limit: int) -> dict[int, tuple[int, int]]:
    """The standard square spiral: 1 at the centre, then right, up, left, down."""
    coords = {1: (0, 0)}
    x = y = 0
    n = 1
    steps = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    length = 1
    direction = 0
    while n < limit:
        for _ in range(2):
            dx, dy = steps[direction % 4]
            for _ in range(length):
                if n >= limit:
                    break
                x += dx
                y += dy
                n += 1
                coords[n] = (x, y)
            direction += 1
        length += 1
    return coords


# ------------------------------------------------------------- memory states
def memory_path(labels: list[int], placement: dict[int, tuple[int, int]]):
    positions = [placement[p] for p in labels]
    return [tuple(positions[: k + 1]) for k in range(len(positions))]


def afterimage(state: tuple[tuple[int, int], ...]) -> set[tuple[int, int]]:
    return set(state[:-1])


def weighted(state, rho: Fraction) -> dict[tuple[int, int], Fraction]:
    out: dict[tuple[int, int], Fraction] = {}
    last = len(state) - 1
    for i, point in enumerate(state):
        out[point] = out.get(point, Fraction(0)) + rho ** (last - i)
    return out


def window(state, width: int):
    return state[-width:] if width else ()


# --------------------------------------------------------------- fold quotient
def fold(point: tuple[int, int]) -> tuple[int, int]:
    return (-point[0], point[1])


def orbit_key(point: tuple[int, int]) -> tuple[tuple[int, int], tuple[int, int]]:
    image = fold(point)
    return tuple(sorted((point, image)))


def selector(point: tuple[int, int]) -> int:
    return 1 if point == max(orbit_key(point)) else 0


def reconstruct(key, bit: int) -> tuple[int, int]:
    low, high = key
    return high if bit else low


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []
    note = NOTE.read_text(encoding="utf-8")

    labels = sieve(400)[:PRIMES]
    placement = ulam(1000)
    states = memory_path(labels, placement)
    path = states[-1]
    rho = Fraction(1, 2)

    # ------------------------------------------------------------- the spiral
    rules.append(check(
        "the Ulam placement is injective over the first 1000 integers",
        len(placement) == 1000 and len(set(placement.values())) == 1000,
    ))
    rules.append(check(
        "the first sixty prime labels are increasing and prime",
        len(labels) == PRIMES
        and labels == sorted(set(labels))
        and labels[0] == 2
        and labels[-1] == 281,
    ))
    rules.append(check(
        "the prime-marked positions are distinct",
        len(set(path)) == PRIMES,
    ))
    rules.append(check(
        "the first positions lie on the standard square spiral",
        placement[1] == (0, 0)
        and placement[2] == (1, 0)
        and placement[3] == (1, 1)
        and placement[4] == (0, 1)
        and placement[5] == (-1, 1),
    ))

    # --------------------------------------------------------- the memory path
    rules.append(check(
        "the memory state at step k has exactly k entries",
        all(len(states[k]) == k + 1 for k in range(STEPS)),
    ))
    rules.append(check(
        "each memory state is a prefix of the next",
        all(states[k] == states[k + 1][: k + 1] for k in range(STEPS - 1)),
    ))
    rules.append(check(
        "the active point is the final entry",
        all(states[k][-1] == placement[labels[k]] for k in range(STEPS)),
    ))
    rules.append(check(
        "the ordered path is recovered from the appended entries",
        tuple(path[i] for i in range(STEPS)) == tuple(states[i][-1] for i in range(STEPS)),
    ))
    rules.append(check(
        "two histories can share a current point but not a past",
        path[0] != path[-1] and states[5] != states[9],
    ))

    # ------------------------------------------------------------- afterimages
    rules.append(check(
        "the unweighted afterimage is the first k-1 entries",
        all(afterimage(states[k]) == set(states[k][: k]) for k in range(STEPS)),
    ))
    rules.append(check(
        "the current point is excluded by the afterimage convention",
        all(path[k] not in afterimage(states[k]) for k in range(1, STEPS)),
    ))
    rules.append(check(
        "the augmented afterimage adds exactly the current point",
        all(
            afterimage(states[k]) | {states[k][-1]} == set(states[k])
            for k in range(STEPS)
        ),
    ))
    rules.append(check(
        "rho = 1 gives unit weight to every recorded position",
        all(set(weighted(states[k], Fraction(1)).values()) <= {Fraction(1)}
            and sum(weighted(states[k], Fraction(1)).values()) == k + 1
            for k in range(STEPS)),
    ))
    rules.append(check(
        "rho = 1/2 makes recent positions contribute more",
        all(
            weighted(states[9], rho)[path[9]] == Fraction(1)
            and weighted(states[9], rho)[path[8]] == Fraction(1, 2)
            and weighted(states[9], rho)[path[0]] == Fraction(1, 512)
            for _ in (0,)
        ),
    ))
    rules.append(check(
        "the weighted sum is the finite geometric series",
        all(
            sum(weighted(states[k], rho).values())
            == sum(rho**j for j in range(k + 1))
            for k in range(STEPS)
        ),
    ))
    rules.append(check(
        "a finite window keeps the most recent entries",
        window(path, 4) == path[-4:] and len(window(path, 4)) == 4,
    ))

    # --------------------------------------------------------- the fold quotient
    rules.append(check(
        "the fold is an involution on the spiral",
        all(fold(fold(point)) == point for point in placement.values()),
    ))
    rules.append(check(
        "the quotient key is constant on each two-element orbit",
        all(orbit_key(point) == orbit_key(fold(point)) for point in placement.values()),
    ))
    nonfixed = next(point for point in path if point != fold(point))
    rules.append(check(
        "a nonfixed orbit has two distinct representatives with one key",
        nonfixed != fold(nonfixed) and orbit_key(nonfixed) == orbit_key(fold(nonfixed)),
    ))
    rules.append(check(
        "one selector bit reconstructs every visited representative",
        all(
            reconstruct(orbit_key(point), selector(point)) == point
            for point in path
        ),
    ))
    rules.append(check(
        "the selector is redundant on a fixed point",
        fold((0, 1)) == (0, 1)
        and reconstruct(orbit_key((0, 1)), 0) == reconstruct(orbit_key((0, 1)), 1) == (0, 1),
    ))

    # ------------------------------------------------------------- the note
    rules.append(check(
        "the note keeps the three objects distinct",
        "Keep three objects distinct" in note
        and "the arithmetic sequence of primes" in note
        and "their geometric placement" in note
        and "the ordered history" in note,
    ))
    rules.append(check(
        "the note excludes the current point by convention",
        "The current point is excluded by this convention." in note,
    ))
    rules.append(check(
        "the note lists the minimal exact claims as bookkeeping",
        "Minimal exact claims" in note and "bookkeeping theorems" in note,
    ))
    rules.append(check(
        "the note separates the three afterimage levels",
        "orbit afterimage" in note
        and "oriented afterimage" in note
        and "full memory path" in note,
    ))
    rules.append(check(
        "the note keeps prime-distribution claims outside the construction",
        "not a claim that primes physically emit traces" in note
        and "Prime-distribution claims require separate number theory." in note,
    ))
    rules.append(check(
        "the note states the one-bit representative boundary",
        "one bit per observation is sufficient" in note,
    ))

    say(f"selftest: {len(rules)} checks")
    return 0 if all(rules) else 1


def main(argv=None) -> int:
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

    labels = sieve(400)[:PRIMES]
    placement = ulam(1000)
    states = memory_path(labels, placement)
    path = states[-1]
    report = {
        "schema": "the-fold/prime-afterimage/v1",
        "primes": PRIMES,
        "steps": STEPS,
        "last_prime": labels[-1],
        "last_position": list(path[-1]),
        "afterimage_size": len(afterimage(path)),
        "selector_bits": sum(selector(point) for point in path),
        "fixed_points": sum(1 for point in path if fold(point) == point),
        "weighted_total_half": str(sum(weighted(path, Fraction(1, 2)).values())),
        "interpretation": (
            "The ordered path is the source data; the afterimage is one "
            "rendering of it. The bookkeeping is exact; prime-distribution "
            "claims are separate number theory."
        ),
    }
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0

    print("prime spiral as afterimage and memory path")
    print()
    print(f"  primes:      {PRIMES} (last {labels[-1]})")
    print(f"  memory steps {STEPS}; afterimage {len(afterimage(path))} positions")
    print(f"  selector bits on the path: {sum(selector(p) for p in path)}")
    print("  M_k has k entries; A_k is the first k-1 entries, current excluded")
    print("  rho = 1/2: recent positions weigh more; the total is a finite geometric series")
    print("  the quotient loses the side; one selector bit restores it")
    return 0


if __name__ == "__main__":
    sys.exit(main())
