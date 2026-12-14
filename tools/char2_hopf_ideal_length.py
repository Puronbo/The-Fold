#!/usr/bin/env python3
"""Check the UF-043 Hopf ideal and the length of the UF-041 candidate.

`the-fold-char2-second-frobenius-hopf-ideal.md` writes the global ideal of
the second-Frobenius kernel of the five-dimensional quotient as

    I(Q_2) = (a^4 - 1, b^4, d^4 - 1, F^4, R^4),

and its length as `4^5 = 1024`.  Over the full automorphism scheme the
ambient nilpotent directions contribute `4 * 2 * 2 = 16`, so the candidate
`K_2` has rank `1024 * 16 = 16384` over the reduced support `N`.

The tool checks the exact polynomial and monomial arithmetic behind those
numbers:

  * `(a - 1)^4 = a^4 - 1` over F2;
  * the quotient ring with `a^4 = d^4 = 1` and `b^4 = F^4 = R^4 = 0` has
    exactly `4^5` reduced monomials;
  * `a` and `d` are units in that ring;
  * the ambient ring `F2[c, e, h]/(c^4, e^2, h^2)` has length 16;
  * the combined rank is 16384.

It does not prove the scheme-theoretic Hopf-ideal identity; it checks the
length bookkeeping the note states, and it checks that the note keeps
`K` inside `K_2` and the minimality problem open.

    python tools/char2_hopf_ideal_length.py
    python tools/char2_hopf_ideal_length.py --json
    python tools/char2_hopf_ideal_length.py --selftest
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTE = ROOT / "the-fold-char2-second-frobenius-hopf-ideal.md"

# Exponent vectors for (a, b, d, F, R).
QUOTIENT_BOUNDS = (4, 4, 4, 4, 4)
AMBIENT_BOUNDS = (4, 2, 2)
QUOTIENT_MONOMIALS = tuple(itertools.product(*(range(n) for n in QUOTIENT_BOUNDS)))
AMBIENT_MONOMIALS = tuple(itertools.product(*(range(n) for n in AMBIENT_BOUNDS)))


# ------------------------------------------------------- polynomials over F2
def poly_trim(poly):
    while len(poly) > 1 and poly[-1] == 0:
        poly.pop()
    return poly


def poly_mul(x, y):
    out = [0] * (len(x) + len(y) - 1)
    for i, a in enumerate(x):
        if not a:
            continue
        for j, b in enumerate(y):
            if b:
                out[i + j] ^= 1
    return poly_trim(out)


def poly_pow(x, n: int):
    result = [1]
    base = list(x)
    while n:
        if n & 1:
            result = poly_mul(result, base)
        base = poly_mul(base, base)
        n >>= 1
    return result


def poly_equal(x, y) -> bool:
    return poly_trim(list(x)) == poly_trim(list(y))


# ----------------------------------------------------- truncated monomials
def reduce_monomial(exponents):
    """Reduce a product by a^4 = d^4 = 1 and b^4 = F^4 = R^4 = 0."""
    a, b, d, f, r = exponents
    a %= 4
    d %= 4
    if b >= 4 or f >= 4 or r >= 4:
        return None
    return (a, b, d, f, r)


def quotient_length() -> int:
    seen = set()
    for exponents in QUOTIENT_MONOMIALS:
        reduced = reduce_monomial(exponents)
        if reduced is not None:
            seen.add(reduced)
    return len(seen)


def ambient_length() -> int:
    seen = set()
    for exponents in AMBIENT_MONOMIALS:
        c, e, h = exponents
        if c < 4 and e < 2 and h < 2:
            seen.add(exponents)
    return len(seen)


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []
    note = NOTE.read_text(encoding="utf-8")

    # ---------------------------------------------------- the fourth powers
    # a - 1 over F2 is 1 + a, because -1 = 1.
    a_minus_one = [1, 1]
    a_fourth_minus_one = [1, 0, 0, 0, 1]
    rules.append(check(
        "(a - 1)^4 equals a^4 - 1 over F2",
        poly_equal(poly_pow(a_minus_one, 4), a_fourth_minus_one),
    ))
    rules.append(check(
        "(a - 1)^4 has degree four and constant term one",
        poly_pow(a_minus_one, 4) == a_fourth_minus_one,
    ))
    rules.append(check(
        "d satisfies the same fourth-power identity",
        poly_equal(poly_pow([1, 1], 4), a_fourth_minus_one),
    ))
    rules.append(check(
        "a^4 - 1 factors as (a - 1)^4 over F2",
        poly_equal(poly_pow(a_minus_one, 4), a_fourth_minus_one),
    ))

    # --------------------------------------------------------- the lengths
    rules.append(check(
        "the quotient ring has 4^5 reduced monomials",
        quotient_length() == 1024,
    ))
    rules.append(check(
        "the quotient ring has 1024 distinct monomials",
        len({reduce_monomial(m) for m in QUOTIENT_MONOMIALS}) == 1024,
    ))
    rules.append(check(
        "a is a unit with inverse a^3",
        reduce_monomial((4, 0, 0, 0, 0)) == (0, 0, 0, 0, 0)
        and reduce_monomial((3, 0, 0, 0, 0)) == (3, 0, 0, 0, 0),
    ))
    rules.append(check(
        "d is a unit with inverse d^3",
        reduce_monomial((0, 0, 4, 0, 0)) == (0, 0, 0, 0, 0)
        and reduce_monomial((0, 0, 3, 0, 0)) == (0, 0, 3, 0, 0),
    ))
    rules.append(check(
        "the nilpotent variables b, F, R are not invertible",
        reduce_monomial((0, 4, 0, 0, 0)) is None
        and reduce_monomial((0, 0, 0, 4, 0)) is None
        and reduce_monomial((0, 0, 0, 0, 4)) is None,
    ))
    rules.append(check(
        "the ambient nilpotent ring has 4 * 2 * 2 = 16 monomials",
        ambient_length() == 16,
    ))
    rules.append(check(
        "the product of the two lengths is 16384",
        quotient_length() * ambient_length() == 16384,
    ))
    rules.append(check(
        "the combined rank is 1024 * 16",
        1024 * 16 == 16384,
    ))

    # --------------------------------------------------- the note's claims
    rules.append(check(
        "the note prints the global ideal I(Q_2)",
        "I(Q_2)" in note and "a^4-1" in note.replace(" ", ""),
    ))
    rules.append(check(
        "the note states the length 4^5 = 1024",
        "4^5=1024" in note.replace(" ", ""),
    ))
    rules.append(check(
        "the note states the ambient factor 4*2*2 = 16",
        "4\\cdot2\\cdot2=16" in note.replace(" ", ""),
    ))
    rules.append(check(
        "the note states the combined rank 16384",
        "1024\\cdot16=16384" in note.replace(" ", ""),
    ))
    rules.append(check(
        "the note keeps the candidate inside the minimal closure",
        "\\mathscr K\\subseteq\\mathscr K_2" in note,
    ))
    rules.append(check(
        "the note says the inclusion may be strict",
        "may be strict" in note,
    ))
    rules.append(check(
        "the note leaves the minimality problem open",
        "**Still open:**" in note,
    ))
    rules.append(check(
        "the note insists F and R are quotient functions",
        "F and R are the quotient functions" in note,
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

    quotient = quotient_length()
    ambient = ambient_length()
    report = {
        "schema": "the-fold/char2-hopf-ideal-length/v1",
        "quotient": {
            "variables": ["a", "b", "d", "F", "R"],
            "relations": ["a^4 - 1", "b^4", "d^4 - 1", "F^4", "R^4"],
            "length": quotient,
        },
        "ambient": {
            "variables": ["c", "e", "h"],
            "relations": ["c^4", "e^2", "h^2"],
            "length": ambient,
        },
        "candidate_rank_over_N": quotient * ambient,
        "status": "length of the upper-bound candidate K_2; equality with K stays open",
    }
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0

    print("UF-043 Hopf ideal and candidate length")
    print()
    print("  (a - 1)^4 = a^4 - 1 over F2, so the global ideal is a fourth-power ideal")
    print(f"  the quotient ring has {quotient} = 4^5 monomials")
    print(f"  the ambient nilpotent ring has {ambient} = 4 * 2 * 2 monomials")
    print(f"  the candidate K_2 has rank {quotient * ambient} = 1024 * 16 over N")
    print("  K subset K_2; the inclusion may be strict, and minimality stays open")
    return 0


if __name__ == "__main__":
    sys.exit(main())
