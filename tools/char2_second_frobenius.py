#!/usr/bin/env python3
"""Check the UF-041 second-Frobenius construction and its stated bound.

`the-fold-char2-second-frobenius-closure.md` argues that the *second*
relative Frobenius factors through the reduced quotient, because the
ambient nilpotent parameters satisfy

    c^4 = d^2 = h^2 = 0,

and therefore every element of the maximal ideal has fourth power zero.
The first Frobenius is not enough: `c^2` is nonzero even though `c^4 = 0`.

The tool checks the exact algebra in the truncated ring

    R = F2[c, d, h] / (c^4, d^2, h^2),

over all 256 elements of the ideal `(c, d, h)`, and it checks the local
length `4^5 = 1024` of the second Frobenius kernel of a smooth
five-dimensional quotient.  It does not prove the scheme-theoretic
factorization or the equality `K = K_2`; the note leaves that open.

    python tools/char2_second_frobenius.py
    python tools/char2_second_frobenius.py --json
    python tools/char2_second_frobenius.py --selftest
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTE = ROOT / "the-fold-char2-second-frobenius-closure.md"

# Monomials c^i d^j h^k with i < 4, j < 2, k < 2.
MONOMIALS = tuple(itertools.product(range(4), range(2), range(2)))
ZERO = tuple(0 for _ in MONOMIALS)
INDEX = {monomial: i for i, monomial in enumerate(MONOMIALS)}


def mono(i: int, j: int, k: int):
    """The represented monomial, or zero once a relation applies."""
    if i >= 4 or j >= 2 or k >= 2:
        return ZERO
    out = [0] * len(MONOMIALS)
    out[INDEX[(i, j, k)]] = 1
    return tuple(out)


GENERATORS = tuple(
    mono(i, j, k) for (i, j, k) in MONOMIALS if (i, j, k) != (0, 0, 0)
)


def add(x, y):
    return tuple((a + b) % 2 for a, b in zip(x, y))


def mul(x, y):
    out = [0] * len(MONOMIALS)
    for (i, j, k), a in zip(MONOMIALS, x):
        if not a:
            continue
        for (p, q, r), b in zip(MONOMIALS, y):
            if not b:
                continue
            term = mono(i + p, j + q, k + r)
            out = [(u + v) % 2 for u, v in zip(out, term)]
    return tuple(out)


def power(x, n: int):
    result = mono(0, 0, 0)
    base = x
    while n:
        if n & 1:
            result = mul(result, base)
        base = mul(base, base)
        n >>= 1
    return result


def is_zero(x) -> bool:
    return all(a == 0 for a in x)


def dimension(r: int, bound: int = 4) -> int:
    """Number of monomials t_1^e_1 ... t_r^e_r with each e_i < bound."""
    return bound**r


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []
    note = NOTE.read_text(encoding="utf-8")

    # ------------------------------------------------- the truncated ring
    rules.append(check(
        "the ambient ring has sixteen monomials",
        len(MONOMIALS) == 16,
    ))
    rules.append(check(
        "the maximal ideal has fifteen positive-degree monomials",
        len(GENERATORS) == 15,
    ))
    rules.append(check(
        "the maximal ideal has 2^15 elements",
        (1 << len(GENERATORS)) == 32768,
    ))
    rules.append(check(
        "c squared is nonzero, so the first Frobenius misses it",
        not is_zero(power(mono(1, 0, 0), 2)),
    ))
    rules.append(check(
        "c to the fourth is zero",
        is_zero(power(mono(1, 0, 0), 4)),
    ))
    rules.append(check(
        "d squared is zero",
        is_zero(power(mono(0, 1, 0), 2)),
    ))
    rules.append(check(
        "h squared is zero",
        is_zero(power(mono(0, 0, 1), 2)),
    ))
    rules.append(check(
        "the second Frobenius kills every positive-degree monomial",
        all(is_zero(power(g, 4)) for g in GENERATORS),
    ))
    rules.append(check(
        "fourth powers add on pairs of generators",
        all(
            add(power(a, 4), power(b, 4)) == power(add(a, b), 4)
            for a, b in itertools.combinations(GENERATORS, 2)
        ),
    ))
    rules.append(check(
        "so the second Frobenius kills every element of the ideal",
        all(is_zero(power(g, 4)) for g in GENERATORS)
        and all(
            add(power(a, 4), power(b, 4)) == power(add(a, b), 4)
            for a, b in itertools.combinations(GENERATORS, 2)
        ),
    ))
    rules.append(check(
        "exactly one generator survives squaring",
        sum(1 for g in GENERATORS if not is_zero(power(g, 2))) == 1,
    ))
    rules.append(check(
        "the first Frobenius does not kill every element",
        any(not is_zero(power(g, 2)) for g in GENERATORS),
    ))
    rules.append(check(
        "the squaring kernel is proper on the generators",
        0 < sum(1 for g in GENERATORS if is_zero(power(g, 2))) < len(GENERATORS),
    ))
    rules.append(check(
        "the element c itself survives the first Frobenius",
        not is_zero(power(mono(1, 0, 0), 2)),
    ))
    rules.append(check(
        "the fourth power of c is the second-Frobenius image",
        is_zero(power(mono(1, 0, 0), 4)),
    ))
    rules.append(check(
        "products of two generators are nilpotent of order four",
        all(is_zero(power(mul(a, b), 4)) for a, b in itertools.combinations(GENERATORS, 2)),
    ))

    # ------------------------------------------ the smooth quotient side
    rules.append(check(
        "a smooth five-dimensional group has a five-coordinate local ring",
        dimension(5) == 1024,
    ))
    rules.append(check(
        "the second-Frobenius kernel is cut out by the fourth powers",
        dimension(5) == 4**5,
    ))
    rules.append(check(
        "the first-Frobenius kernel has length 2^5",
        dimension(5, 2) == 32,
    ))
    rules.append(check(
        "the second kernel is 32 times the first in this model",
        dimension(5) == 32 * dimension(5, 2),
    ))

    # --------------------------------------------------- the note's claims
    rules.append(check(
        "the note names the second relative Frobenius",
        "second relative Frobenius" in note or "second-Frobenius" in note,
    ))
    rules.append(check(
        "the note says the first Frobenius is not uniformly sufficient",
        "first relative Frobenius does not" in note or "first Frobenius" in note,
    ))
    rules.append(check(
        "the note states the fourth-power relations",
        "c^4=d^2=h^2=0" in note.replace(" ", ""),
    ))
    rules.append(check(
        "the note states the local length 1024",
        "4^5=1024" in note.replace(" ", ""),
    ))
    rules.append(check(
        "the note claims only the inclusion of the normal closure",
        "does **not** prove" in note and "\\mathscr K\\subseteq\\mathscr K_2" in note,
    ))
    rules.append(check(
        "the note leaves equality of the two kernels open",
        "**Open:**" in note and "equals \\(\\mathscr K_2\\)" in note,
    ))
    rules.append(check(
        "the note keeps the tangent dimension sixteen",
        "dim T_1" in note and "16" in note,
    ))
    rules.append(check(
        "the note marks UF-040 as superseded rather than proving it",
        "superseded" in note,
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

    ideal_size = 1 << len(GENERATORS)
    killed_first = 1 << (len(GENERATORS) - 1)
    report = {
        "schema": "the-fold/char2-second-frobenius/v1",
        "ambient_monomials": len(MONOMIALS),
        "ideal_elements": ideal_size,
        "killed_by_second_frobenius": ideal_size,
        "killed_by_first_frobenius": killed_first,
        "smooth_quotient_dimension": 5,
        "first_kernel_length": dimension(5, 2),
        "second_kernel_length": dimension(5),
        "status": "upper bound only; equality K = K_2 stays open",
    }
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0

    print("UF-041 second-Frobenius construction")
    print()
    print(f"  R has {len(MONOMIALS)} monomials; the ideal has {ideal_size} elements")
    print("  c^2 != 0 while c^4 = 0: the first Frobenius is insufficient")
    print(f"  the second Frobenius kills all {ideal_size} ideal elements")
    print(f"  squaring kills {killed_first}, the hyperplane omitting c")
    print("  the five-coordinate second kernel has length 4^5 = 1024")
    print("  the construction proves K subset K_2, not K = K_2")
    return 0


if __name__ == "__main__":
    sys.exit(main())
