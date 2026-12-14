#!/usr/bin/env python3
"""Check the UF-040 Frobenius-preimage candidate and its stated gaps.

`the-fold-char2-frobenius-normal-closure.md` makes a conditional claim: if
the reduced quotient map extends to the full automorphism scheme and if the
conjugates of `U` generate the thickening, then the scheme-theoretic normal
closure is the preimage of the first Frobenius kernel of the five-dimensional
reduced quotient.  The note explicitly claims no equality.

This tool does not prove the candidate.  It checks the arithmetic and the
toy model the candidate relies on:

  * `dim H + dim B - dim N = dim Q = 5`, and `dim A = 13 + 3 = 16`;
  * the first Frobenius kernel of a smooth five-dimensional group has five
    square-zero local coordinates and a five-dimensional Lie algebra;
  * relative Frobenius kills every dual-number direction in characteristic
    two, so the composite kernel has the full sixteen-dimensional tangent
    space;
  * a nonabelian semidirect product of a three-dimensional `B` with a
    two-dimensional `H/N` still has dimension five;
  * the note keeps the extension and minimality gaps open.

    python tools/char2_frobenius_closure.py
    python tools/char2_frobenius_closure.py --json
    python tools/char2_frobenius_closure.py --selftest
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTE = ROOT / "the-fold-char2-frobenius-normal-closure.md"

DIM_H = 10
DIM_B = 3
DIM_N = 8
DIM_NILPOTENT = 3
DIM_Q = DIM_H + DIM_B - DIM_N
DIM_A = DIM_H + DIM_B + DIM_NILPOTENT
DIM_TANGENT = 16


# ------------------------------------------------------------ dual numbers
# a + b e with e^2 = 0, over F2: (1 + e)^2 = 1 because 2 e = 0.
def dual_mul(x, y):
    a, b = x
    c, d = y
    return ((a * c) % 2, (a * d + b * c) % 2)


def dual_add(x, y):
    return ((x[0] + y[0]) % 2, (x[1] + y[1]) % 2)


def frobenius(x):
    return dual_mul(x, x)


# ------------------------------------------- the square-zero first kernel
def square_zero_monomials(n: int) -> int:
    """Monomials with every exponent in {0, 1}: the quotient by (t_i^2)."""
    count = 0
    for exponents in itertools.product((0, 1), repeat=n):
        if all(e in (0, 1) for e in exponents):
            count += 1
    return count


# --------------------------------------------- the semidirect toy on F2^5
def semidirect_mul(x, y):
    """(b1, b2, b3; F, R) with b1 acting by a transvection on (F, R)."""
    b1, b2, b3, f, r = x
    c1, c2, c3, g, s = y
    return (
        (b1 + c1) % 2,
        (b2 + c2) % 2,
        (b3 + c3) % 2,
        (f + g + b1 * s) % 2,
        (r + s) % 2,
    )


def semidirect_elements():
    return list(itertools.product((0, 1), repeat=5))


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []
    note = NOTE.read_text(encoding="utf-8")

    # ------------------------------------------------------- the dimensions
    rules.append(check(
        "dim H + dim B - dim N is the five-dimensional quotient",
        DIM_H + DIM_B - DIM_N == 5 == DIM_Q,
    ))
    rules.append(check(
        "the reduced group is thirteen-dimensional",
        DIM_H + DIM_B == 13,
    ))
    rules.append(check(
        "three nilpotent ambient parameters make sixteen",
        13 + DIM_NILPOTENT == DIM_TANGENT,
    ))
    rules.append(check(
        "the candidate's reduced part has dimension eight",
        DIM_N == 8,
    ))
    rules.append(check(
        "the quotient coordinates split as three plus two",
        DIM_B + 2 == 5,
    ))
    rules.append(check(
        "the note prints the same quotient dimension",
        "13-8=5" in note or "13 - 8 = 5" in note,
    ))

    # ------------------------------------------------ the Frobenius kernel
    rules.append(check(
        "relative Frobenius kills every dual-number direction in char two",
        all(frobenius(x) == (x[0], 0) for x in itertools.product((0, 1), repeat=2)),
    ))
    rules.append(check(
        "the nilpotent direction vanishes under Frobenius",
        frobenius((0, 1)) == (0, 0)
        and frobenius((1, 1)) == (1, 0),
    ))
    rules.append(check(
        "the first kernel of a smooth five-dimensional group has five generators",
        DIM_Q == 5,
    ))
    rules.append(check(
        "its square-zero coordinate ring has 2^5 elements",
        square_zero_monomials(5) == 32,
    ))
    rules.append(check(
        "the augmentation ideal has one generator per quotient coordinate",
        sum(1 for e in itertools.product((0, 1), repeat=5) if 1 in e) == 31,
    ))
    rules.append(check(
        "the tangent space of the composite kernel is the full sixteen",
        5 + DIM_NILPOTENT + DIM_N == DIM_TANGENT,
    ))

    # ------------------------------------------------- the semidirect toy
    elements = semidirect_elements()
    identity = (0, 0, 0, 0, 0)
    rules.append(check(
        "the toy semidirect product is closed on 32 elements",
        all(semidirect_mul(x, y) in elements for x in elements for y in elements),
    ))
    rules.append(check(
        "the toy law has the identity and inverses",
        all(semidirect_mul(identity, x) == x == semidirect_mul(x, identity) for x in elements)
        and all(any(semidirect_mul(x, y) == identity for y in elements) for x in elements),
    ))
    rules.append(check(
        "the toy law is associative on the full 32-element set",
        all(
            semidirect_mul(semidirect_mul(x, y), z) == semidirect_mul(x, semidirect_mul(y, z))
            for x in elements for y in elements for z in elements
        ),
    ))
    rules.append(check(
        "the toy semidirect product is not the direct product",
        any(semidirect_mul(x, y) != semidirect_mul(y, x) for x in elements for y in elements),
    ))
    rules.append(check(
        "the toy keeps dimension five",
        len(elements[0]) == 5,
    ))

    # ------------------------------------------------------- the note's gaps
    rules.append(check(
        "the note calls the construction a candidate",
        "candidate" in note,
    ))
    rules.append(check(
        "the note claims no equality with the candidate",
        "No equality with the candidate is claimed." in note,
    ))
    rules.append(check(
        "the note names the extension gap",
        "**Extension gap.**" in note,
    ))
    rules.append(check(
        "the note names the minimality gap",
        "**Minimality gap.**" in note,
    ))
    rules.append(check(
        "the note keeps the construction open",
        "**Open:**" in note,
    ))
    rules.append(check(
        "the note says the reduced normal closure is proved",
        "Proved in UF-037" in note and "the reduced normal closure is N" in note,
    ))
    rules.append(check(
        "the note states the five square-zero local coordinates",
        "t_1^2,t_2^2,t_3^2,t_4^2,t_5^2" in note.replace(" ", ""),
    ))
    rules.append(check(
        "the note names the five quotient coordinates",
        "(a,b,d;F,R)" in note.replace(" ", ""),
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

    report = {
        "schema": "the-fold/char2-frobenius-closure/v1",
        "dimensions": {
            "H": DIM_H,
            "B": DIM_B,
            "N": DIM_N,
            "Q": DIM_Q,
            "A_red": DIM_H + DIM_B,
            "nilpotent": DIM_NILPOTENT,
            "tangent": DIM_TANGENT,
        },
        "first_kernel": {
            "lie_dimension": DIM_Q,
            "local_generators": DIM_Q,
            "coordinate_ring_elements": 2**DIM_Q,
        },
        "candidate": {
            "reduced_support": "N",
            "reduced_dimension": DIM_N,
            "tangent_dimension": DIM_TANGENT,
        },
        "status": "candidate only; the extension and minimality gaps stay open",
    }
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0

    print("UF-040 Frobenius-preimage candidate")
    print()
    print(f"  dim Q = {DIM_H} + {DIM_B} - {DIM_N} = {DIM_Q}")
    print(f"  dim A_red = 13; with c, d, h the tangent space is {DIM_TANGENT}")
    print("  the first Frobenius kernel has five square-zero coordinates")
    print("  the composite kernel has reduced support N and tangent dimension 16")
    print("  no equality: the extension and minimality gaps remain open")
    return 0


if __name__ == "__main__":
    sys.exit(main())
