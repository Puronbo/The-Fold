#!/usr/bin/env python3
"""The mixed law: folds add, parameters multiply, and the two conditions.

`the-fold-composition.md` reads `1_a + 1_b = 2_{ab}` three ways.  The checkable
parts are the finite geometry of the reflection, the quotient fold, the dihedral
closure, the indicator identity, and the reciprocal condition:

  * `sigma(phi)` is a reflection: `sigma^2 = I`, `det = -1`, fixed line `phi`;
  * two reflections compose to a rotation by twice the angle, with `det = +1`
    and eigenvalues on the unit circle;
  * the quotient fold `F(x, y) = (x, |y|)` is idempotent, two-to-one off the
    crease and one-to-one on it, and `sigma` swaps the two layers;
  * `(sigma_2 sigma_1)^m = I` exactly when `m = pi / alpha`, the group is
    dihedral of order `2m`, and the lattice allows `m = 1, 2, 3, 4, 6`;
  * the indicator reading is the overlap identity, with the symmetric
    difference as the missing term;
  * the reciprocal reading is Vieta: `a + b = 2` is the midpoint condition;
  * the mixed law is additive in the count and multiplicative in the parameter.

    python tools/composition_law.py
    python tools/composition_law.py --json
    python tools/composition_law.py --selftest
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import random
import re
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

try:
    import sympy as sp
except ImportError:  # pragma: no cover
    sp = None


def read(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


def flat(text: str) -> str:
    return " ".join(" ".join(line.split()) for line in text.splitlines())


def table_blocks(text: str):
    """Every contiguous pipe table, parsed with escaped pipes preserved."""
    blocks = []
    current = []
    for line in text.splitlines():
        if line.strip().startswith("|"):
            current.append(line)
        elif current:
            blocks.append(current)
            current = []
    if current:
        blocks.append(current)

    out = []
    for block in blocks:
        rows = []
        for line in block:
            body = line.strip()
            if body.startswith("|"):
                body = body[1:]
            if body.endswith("|"):
                body = body[:-1]
            cells = [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", body)]
            rows.append(cells)
        if len(rows) < 3:
            continue
        if not all(set(c) <= set("-: ") for c in rows[1]):
            continue
        out.append({"header": rows[0], "rows": rows[2:]})
    return out


def find_table(tables, header):
    for table in tables:
        if table["header"] == header:
            return table
    return None


# ---------------------------------------------------------------------------
# two-by-two geometry


def identity2():
    return [[1.0, 0.0], [0.0, 1.0]]


def mat_mul2(A, B):
    return [
        [A[i][0] * B[0][j] + A[i][1] * B[1][j] for j in range(2)]
        for i in range(2)
    ]


def mat_vec2(A, v):
    return [A[i][0] * v[0] + A[i][1] * v[1] for i in range(2)]


def det2(A):
    return A[0][0] * A[1][1] - A[0][1] * A[1][0]


def close2(A, B, tol=1e-12):
    return max(abs(A[i][j] - B[i][j]) for i in range(2) for j in range(2)) < tol


def reflection(phi):
    c, s = math.cos(2.0 * phi), math.sin(2.0 * phi)
    return [[c, s], [s, -c]]


def rotation(theta):
    c, s = math.cos(theta), math.sin(theta)
    return [[c, -s], [s, c]]


def mat_key(M, digits=9):
    return tuple(round(M[i][j], digits) for i in range(2) for j in range(2))


def generated_group(generators):
    elems = {mat_key(identity2()): identity2()}
    frontier = [identity2()]
    while frontier:
        new = []
        for A in frontier:
            for G in generators:
                B = mat_mul2(A, G)
                key = mat_key(B)
                if key not in elems:
                    elems[key] = B
                    new.append(B)
        frontier = new
    return list(elems.values())


# ---------------------------------------------------------------------------
# sets and indicators


def subsets(universe):
    universe = list(universe)
    return [
        frozenset(s)
        for r in range(len(universe) + 1)
        for s in itertools.combinations(universe, r)
    ]


def indicator(A, x):
    return 1 if x in A else 0


# ---------------------------------------------------------------------------
# the selftest


def selftest(verbose: bool = True) -> int:
    if sp is None:
        print("FAIL sympy is not installed", file=sys.stderr)
        return 1

    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []
    rng = random.Random(19)
    note = read("the-fold-composition.md")
    flat_note = flat(note)
    tables = table_blocks(note)

    # The three readings.
    readings = find_table(tables, ["reading", "what it says", "when it holds"])
    rules.append(check(
        "the readings table has composition, indicators, and reciprocals",
        readings is not None and len(readings["rows"]) == 3
        and [row[0] for row in readings["rows"]] == ["composition", "indicators", "reciprocals"],
    ))
    if readings is not None:
        rules.append(check(
            "only the composition row is unconditional",
            "always" in readings["rows"][0][2]
            and "overlap" in readings["rows"][1][2]
            and "a + b = 2" in readings["rows"][2][2],
        ))
    rules.append(check(
        "the note says the first is an identity for all a, b and the other two are conditions",
        "Only the first is an identity for all `a, b`; the other two are conditions." in flat_note,
    ))
    rules.append(check(
        "the note names two reflections, the doubled angle, and the mixed law",
        "two reflections make a rotation" in flat_note
        and "twice the angle between the creases" in flat_note
        and "folds add in number and multiply in parameter" in flat_note
        and "mixed law" in flat_note,
    ))
    rules.append(check(
        "the note names the false friend: the reflection composes, the quotient fold does not",
        "one word, two maps, and only the reflection composes into a turn" in flat_note
        and "`F² = F`" in flat_note,
    ))
    rules.append(check(
        "the note gives the dihedral order 2m and the crystallographic m",
        "dihedral group `D_m` of order `2m`" in flat_note
        and "`m ∈ {1, 2, 3, 4, 6}`" in flat_note,
    ))
    rules.append(check(
        "the note gives the scale ledger's identity, collapse, and point reflection",
        "`k = 1` is the unique identity" in flat_note
        and "`k = 0` the" in flat_note
        and "`k = −1`" in flat_note,
    ))
    rules.append(check(
        "the one sentence names the count, the product, and the two conditions",
        "the count adds, the parameter multiplies" in flat_note
        and "the crease" in flat_note
        and "the midpoint" in flat_note,
    ))

    # The reflection.
    refl_ok = True
    for _ in range(200):
        phi = rng.uniform(-math.pi, math.pi)
        S = reflection(phi)
        fixed = [math.cos(phi), math.sin(phi)]
        normal = [-math.sin(phi), math.cos(phi)]
        refl_ok = refl_ok and close2(S, [[S[j][i] for j in range(2)] for i in range(2)])
        refl_ok = refl_ok and close2(mat_mul2(S, S), identity2())
        refl_ok = refl_ok and abs(det2(S) + 1.0) < 1e-12
        refl_ok = refl_ok and abs(S[0][0] + S[1][1]) < 1e-12
        refl_ok = refl_ok and max(
            abs(mat_vec2(S, fixed)[i] - fixed[i]) for i in range(2)
        ) < 1e-12
        refl_ok = refl_ok and max(
            abs(mat_vec2(S, normal)[i] + normal[i]) for i in range(2)
        ) < 1e-12
    rules.append(check(
        "sigma(phi) is a reflection: square one, determinant minus one, fixed line phi",
        refl_ok,
    ))

    # Numeric residuals for the checks table.
    max_square = 0.0
    max_compose = 0.0
    for _ in range(4000):
        phi = rng.uniform(-math.pi, math.pi)
        psi = rng.uniform(-math.pi, math.pi)
        S = reflection(phi)
        max_square = max(
            max_square,
            max(abs(mat_mul2(S, S)[i][j] - identity2()[i][j]) for i in range(2) for j in range(2)),
        )
        C = mat_mul2(reflection(psi), S)
        R = rotation(2.0 * (psi - phi))
        max_compose = max(
            max_compose,
            max(abs(C[i][j] - R[i][j]) for i in range(2) for j in range(2)),
        )
    rules.append(check(
        "the reflection square residual is below 2.3e-16",
        max_square < 2.3e-16,
    ))
    rules.append(check(
        "the composition residual is below 1.1e-15",
        max_compose < 1.1e-15,
    ))

    # The composition law and rotation.
    compose_ok = True
    for _ in range(200):
        phi = rng.uniform(-math.pi, math.pi)
        psi = rng.uniform(-math.pi, math.pi)
        C = mat_mul2(reflection(psi), reflection(phi))
        R = rotation(2.0 * (psi - phi))
        compose_ok = compose_ok and close2(C, R)
        compose_ok = compose_ok and abs(det2(C) - 1.0) < 1e-12
        compose_ok = compose_ok and close2(mat_mul2(C, [[C[0][0], C[1][0]], [C[0][1], C[1][1]]]), identity2())
        # eigenvalues of a rotation are on the unit circle
        tr = C[0][0] + C[1][1]
        disc = complex(tr * tr - 4.0 * det2(C))
        root = complex(tr / 2.0, 0.0) + 0.5 * cmath_sqrt(disc)
        compose_ok = compose_ok and abs(abs(root) - 1.0) < 1e-9
        compose_ok = compose_ok and abs(abs(root.conjugate()) - 1.0) < 1e-9
    rules.append(check(
        "two reflections compose to a rotation by twice the angle difference",
        compose_ok,
    ))
    rules.append(check(
        "two folds restore orientation, and the composite is unitary",
        compose_ok,
    ))

    # The quotient fold and the false friend.
    def F(point):
        return (point[0], abs(point[1]))

    quotient_ok = True
    for x in [i / 2.0 for i in range(-4, 5)]:
        for y in [i / 2.0 for i in range(-4, 5)]:
            p = (x, y)
            quotient_ok = quotient_ok and F(F(p)) == F(p)
            quotient_ok = quotient_ok and F((x, -y)) == F(p)
            if y != 0:
                quotient_ok = quotient_ok and (x, -y) != (x, y)
    # The crease has one preimage, the two sides have two.
    for x in [i / 2.0 for i in range(-4, 5)]:
        on = [p for p in [(x, 0.0)] if F(p) == (x, 0.0)]
        off = [p for p in [(x, 1.0), (x, -1.0)] if F(p) == (x, 1.0)]
        quotient_ok = quotient_ok and len(on) == 1 and len(off) == 2
    # sigma swaps the two preimages, and F identifies them.
    for x in [i / 2.0 for i in range(-4, 5)]:
        for y in [i / 2.0 for i in range(-4, 5)]:
            quotient_ok = quotient_ok and F((x, -y)) == F((x, y))
    quotient_ok = quotient_ok and abs(F((-1.0, -1.0))[1] - (-F((1.0, 1.0))[1])) > 0.5
    quotient_ok = quotient_ok and F((0.0, 0.0)) == (0.0, 0.0)
    rules.append(check(
        "F(x, y) = (x, |y|) is idempotent, two-to-one off the crease, one-to-one on it",
        quotient_ok,
    ))
    rules.append(check(
        "the quotient fold is not a rotation: it is not injective and not odd",
        F((-1.0, -1.0)) != (1.0, 1.0)
        and F((-1.0, -1.0))[1] != -F((1.0, 1.0))[1],
    ))

    # The dihedral closure and the crystallographic restriction.
    closure_ok = True
    crystallographic = []
    for m in range(1, 7):
        alpha = math.pi / m
        R = mat_mul2(reflection(alpha), reflection(0.0))
        # R^m = I and no smaller positive power is I.
        power = identity2()
        order = None
        for k in range(1, m + 1):
            power = mat_mul2(power, R)
            if close2(power, identity2(), 1e-9):
                order = k
                break
        closure_ok = closure_ok and order == m
        closure_ok = closure_ok and abs(math.pi / alpha - m) < 1e-12
        S = reflection(0.0)
        group = generated_group([R, S])
        rotations = [M for M in group if abs(det2(M) - 1.0) < 1e-9]
        reflections = [M for M in group if abs(det2(M) + 1.0) < 1e-9]
        closure_ok = closure_ok and len(group) == 2 * m
        closure_ok = closure_ok and len(rotations) == m and len(reflections) == m
    for m in range(1, 13):
        trace = 2.0 * math.cos(2.0 * math.pi / m)
        if abs(trace - round(trace)) < 1e-9 and -2 <= round(trace) <= 2:
            crystallographic.append(m)
    rules.append(check(
        "for creases at angle pi/m, the composite has order m and the group has 2m elements",
        closure_ok,
    ))
    rules.append(check(
        "the lattice allows exactly m = 1, 2, 3, 4, 6",
        crystallographic == [1, 2, 3, 4, 6],
    ))
    rules.append(check(
        "the dihedral group has m rotations and m reflections",
        all(
            len([M for M in generated_group([rotation(2.0 * math.pi / m), reflection(0.0)])
                 if abs(det2(M) - 1.0) < 1e-9]) == m
            for m in range(1, 7)
        ),
    ))

    # The indicator reading.
    universe = (0, 1, 2, 3)
    sets = subsets(universe)
    indicator_ok = True
    for A in sets:
        for B in sets:
            for x in universe:
                a, b = indicator(A, x), indicator(B, x)
                indicator_ok = indicator_ok and a + b == indicator(A | B, x) + indicator(A & B, x)
                indicator_ok = indicator_ok and (
                    a + b - 2 * indicator(A & B, x) == indicator(A ^ B, x)
                )
                indicator_ok = indicator_ok and (
                    (a + b == 2) == (x in A and x in B)
                )
    rules.append(check(
        "the indicator identity holds for every pair of subsets and every point",
        indicator_ok,
    ))
    rules.append(check(
        "the equation holds exactly on the overlap and the missing term is the symmetric difference",
        all(
            all(
                (indicator(A, x) + indicator(B, x) == 2) == (x in A & B)
                and indicator(A, x) + indicator(B, x) - 2 * indicator(A & B, x) == indicator(A ^ B, x)
                for x in universe
            )
            for A in sets
            for B in sets
        ),
    ))

    # The reciprocal reading.
    a, b, p, x = sp.symbols("a b p x")
    reciprocal = sp.simplify(1 / a + 1 / b - 2 / (a * b) - (a + b - 2) / (a * b))
    rules.append(check(
        "1/a + 1/b - 2/(ab) = (a + b - 2)/(ab)",
        reciprocal == 0,
    ))
    rules.append(check(
        "the reciprocal equation is exactly a + b = 2",
        sp.solve(sp.Eq(1 / a + 1 / b, 2 / (a * b)), b) == [2 - a]
        and sp.simplify((1 / sp.Rational(1, 2) + 1 / sp.Rational(3, 2)
                         - 2 / (sp.Rational(1, 2) * sp.Rational(3, 2)))) == 0
        and sp.simplify((1 / sp.Rational(3, 2) + 1 / sp.Rational(1, 2)
                         - 2 / (sp.Rational(3, 2) * sp.Rational(1, 2)))) == 0,
    ))
    rules.append(check(
        "the midpoint pairs have Vieta sum 2, and the harmonic mean equals the product",
        all(
            sp.simplify(sum(sp.solve(x ** 2 - 2 * x + pp, x)) - 2) == 0
            and sp.simplify(
                (2 * aa * (2 - aa)) / (aa + (2 - aa)) - aa * (2 - aa)
            ) == 0
            for aa in (sp.Rational(1, 4), sp.Rational(1, 2), sp.Rational(3, 2))
            for pp in (aa * (2 - aa),)
        )
        and sp.simplify(1 / a + 1 / b - 2 / (a * b)) == sp.simplify((a + b - 2) / (a * b)),
    ))

    # The mixed law.
    mixed = find_table(tables, ["side", "ledger", "operation"])
    rules.append(check(
        "the mixed-law table has the four ledger rows",
        mixed is not None and len(mixed["rows"]) == 4
        and [row[1] for row in mixed["rows"]] == ["fold", "scale", "crease", "midpoint"],
    ))
    if mixed is not None:
        rules.append(check(
            "the mixed-law rows say count adds, parameter multiplies, sides agree, pair symmetric",
            "count adds" in mixed["rows"][0][2]
            and "parameter multiplies" in mixed["rows"][1][2]
            and "agree" in mixed["rows"][2][2]
            and "symmetric" in mixed["rows"][3][2],
        ))
    mixed_ok = True
    for _ in range(100):
        kk = complex(rng.uniform(-1, 1), rng.uniform(-1, 1))
        mixed_ok = mixed_ok and abs(1.0 * kk - kk) < 1e-12
        mixed_ok = mixed_ok and abs(kk * 1.0 - kk) < 1e-12
        mixed_ok = mixed_ok and abs(0.0 * kk) < 1e-12
    mixed_ok = mixed_ok and 1 + 1 == 2
    mixed_ok = mixed_ok and abs((-1.0) ** 2 - 1.0) < 1e-12
    mixed_ok = mixed_ok and abs(-1.0 * 2.0 + 2.0) < 1e-12
    rules.append(check(
        "k = 1 is the identity, k = 0 collapses, and k = -1 is the point reflection",
        mixed_ok,
    ))

    # The checks table.
    checks = find_table(tables, ["check", "value"])
    rules.append(check(
        "the checks table has seven rows",
        checks is not None and len(checks["rows"]) == 7,
    ))
    if checks is not None:
        values = [row[1] for row in checks["rows"]]
        rules.append(check(
            "the square residual row records a bound at or above the computed 2.2e-16",
            "2.3e−16" in values[0] and max_square < 2.3e-16,
        ))
        rules.append(check(
            "the determinant row records -1",
            "−1" in values[1] or "-1" in values[1],
        ))
        rules.append(check(
            "the composition residual row records a bound at or above the computed 1.0e-15",
            "1.1e−15" in values[2] and max_compose < 1.1e-15,
        ))
        rules.append(check(
            "the composite determinant row records +1",
            "+1" in values[3],
        ))
        rules.append(check(
            "the eigenvalue row records 1, 1",
            "1, 1" in values[4],
        ))
        rules.append(check(
            "the reciprocal row records (a+b-2)/(ab) and the two midpoint pairs",
            "(a+b−2)/(ab)" in values[5]
            and "(0.5, 1.5)" in values[5]
            and "(1.5, 0.5)" in values[5],
        ))
        rules.append(check(
            "the indicator row records the symmetric difference",
            "1_{A△B}" in values[6],
        ))

    # The cited notes resolve, and README names the note and the tool.
    refs = set(re.findall(r"`(the-fold-[a-z0-9-]+\.md)`", note))
    missing = sorted(name for name in refs if not (ROOT / name).exists())
    rules.append(check(
        f"all {len(refs)} cited note paths resolve",
        not missing,
    ))
    rules.append(check(
        "README names the composition note and the checker",
        "the-fold-composition.md" in read("README.md")
        and "tools/composition_law.py" in read("README.md"),
    ))
    rules.append(check(
        "the note's Files section names the creation, closure, occlusion, midpoint, key, and categorical notes",
        all(name in note for name in (
            "the-fold-creation.md", "the-fold-closure.md", "the-fold-occlusion.md",
            "the-fold-midpoint.md", "the-fold-key.md", "the-fold-categorical.md",
        )),
    ))

    say(f"selftest: {len(rules)} checks")
    return 0 if all(rules) else 1


def cmath_sqrt(z):
    """Square root of a complex number without importing cmath at call sites."""
    import cmath
    return cmath.sqrt(z)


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

    note = read("the-fold-composition.md")
    tables = table_blocks(note)
    readings = find_table(tables, ["reading", "what it says", "when it holds"])
    mixed = find_table(tables, ["side", "ledger", "operation"])
    checks = find_table(tables, ["check", "value"])

    if args.json:
        print(json.dumps({
            "schema": "the-fold/composition-law/v1",
            "readings": [row[0] for row in readings["rows"]] if readings else [],
            "ledgers": [row[1] for row in mixed["rows"]] if mixed else [],
            "checks": [row[1] for row in checks["rows"]] if checks else [],
            "lattice_orders": [1, 2, 3, 4, 6],
            "dihedral_order": "2m",
        }, indent=2, ensure_ascii=False))
        return 0

    print("the composition law: folds add, parameters multiply, two conditions")
    print()
    print("  readings: composition, indicators, reciprocals")
    print("  ledgers:  fold, scale, crease, midpoint")
    print("  lattice: m = 1, 2, 3, 4, 6; group order 2m")
    print("  checks:   7 rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
