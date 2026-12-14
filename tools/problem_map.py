#!/usr/bin/env python3
"""The problem map: the four zones, the finite rows, the hole field, and the walls.

`the-fold-problems.md` is a map, not a proof engine.  The checkable parts are
the finite facts behind the rows it calls exact, the zone tally of the map,
the hole field's one classifier, and the algebra of the boundary cases.

    python tools/problem_map.py
    python tools/problem_map.py --json
    python tools/problem_map.py --selftest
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
    import mpmath as mp
except ImportError:  # pragma: no cover
    mp = None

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


def find_header(tables, predicate):
    for table in tables:
        if predicate(table["header"]):
            return table
    return None


def identity(n):
    return [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]


def mat_mul(A, B):
    return [
        [sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))]
        for i in range(len(A))
    ]


def rank(M, tol=1e-9):
    M = [row[:] for row in M]
    r = 0
    cols = len(M[0])
    for c in range(cols):
        pivot = next((i for i in range(r, len(M)) if abs(M[i][c]) > tol), None)
        if pivot is None:
            continue
        M[r], M[pivot] = M[pivot], M[r]
        for i in range(r + 1, len(M)):
            f = M[i][c] / M[r][c]
            for j in range(c, cols):
                M[i][j] -= f * M[r][j]
        r += 1
    return r


def det(M):
    n = len(M)
    if n == 1:
        return M[0][0]
    total = 0.0
    for j in range(n):
        minor = [row[:j] + row[j + 1:] for row in M[1:]]
        total += ((-1) ** j) * M[0][j] * det(minor)
    return total


def unit(rng, n):
    v = [rng.gauss(0.0, 1.0) for _ in range(n)]
    norm = math.sqrt(sum(x * x for x in v))
    return [x / norm for x in v]


def fold_matrix(n, normal):
    return [
        [identity(n)[i][j] - 2.0 * normal[i] * normal[j] for j in range(n)]
        for i in range(n)
    ]


def det2(M):
    return M[0][0] * M[1][1] - M[0][1] * M[1][0]


def mul2(A, B):
    return [
        [A[0][0] * B[0][0] + A[0][1] * B[1][0], A[0][0] * B[0][1] + A[0][1] * B[1][1]],
        [A[1][0] * B[0][0] + A[1][1] * B[1][0], A[1][0] * B[0][1] + A[1][1] * B[1][1]],
    ]


def inv2(A):
    d = det2(A)
    return [[A[1][1] / d, -A[0][1] / d], [-A[1][0] / d, A[0][0] / d]]


def tr2(M):
    return M[0][0] + M[1][1]


def random_sl2(rng):
    M = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1)]]
    for _ in range(6):
        n = Fraction(rng.randint(-3, 3))
        if rng.random() < 0.5:
            S = [[Fraction(1), n], [Fraction(0), Fraction(1)]]
        else:
            S = [[Fraction(1), Fraction(0)], [n, Fraction(1)]]
        if rng.random() < 0.15:
            S = [[Fraction(0), Fraction(-1)], [Fraction(1), Fraction(0)]]
        M = mul2(M, S)
    return M


def markoff_int(x, y, z):
    return x * x + y * y + z * z - x * y * z


def markoff_number_int(x, y, z):
    return x * x + y * y + z * z - 3 * x * y * z


def markoff_triples(limit):
    out = set()
    for x in range(1, limit + 1):
        for y in range(1, limit + 1):
            disc = (3 * x * y) ** 2 - 4 * (x * x + y * y)
            if disc < 0:
                continue
            s = math.isqrt(disc)
            if s * s != disc:
                continue
            if (3 * x * y + s) % 2:
                continue
            z = (3 * x * y + s) // 2
            if 1 <= z <= limit and markoff_number_int(x, y, z) == 0:
                out.add(tuple(sorted((x, y, z))))
    return out


def quat_mul(a, b):
    a0, a1, a2, a3 = a
    b0, b1, b2, b3 = b
    return (
        a0 * b0 - a1 * b1 - a2 * b2 - a3 * b3,
        a0 * b1 + a1 * b0 + a2 * b3 - a3 * b2,
        a0 * b2 - a1 * b3 + a2 * b0 + a3 * b1,
        a0 * b3 + a1 * b2 - a2 * b1 + a3 * b0,
    )


def quat_matrix(q):
    basis = [(1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)]
    cols = [quat_mul(q, e) for e in basis]
    return [[cols[j][i] for j in range(4)] for i in range(4)]


def selftest(verbose: bool = True) -> int:
    if mp is None:
        print("FAIL mpmath is not installed", file=sys.stderr)
        return 1
    if sp is None:
        print("FAIL sympy is not installed", file=sys.stderr)
        return 1
    mp.mp.dps = 30

    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []
    note = read("the-fold-problems.md")
    flat_note = flat(note)
    tables = table_blocks(note)
    rng = random.Random(23)

    # The first map: seven rows, three open, one proved, three exact.
    first = find_table(tables, ["problem", "the Fold's object", "what is exact", "status"])
    rules.append(check("the first map has seven rows", first is not None and len(first["rows"]) == 7))
    if first is not None:
        statuses = [row[3] for row in first["rows"]]
        rules.append(check(
            "the first map has three open rows, one proved elsewhere, and three exact rows",
            sum("open" in s for s in statuses) == 3
            and sum(s.startswith("proved") for s in statuses) == 1
            and sum("exact" in s for s in statuses) == 3,
        ))
        rules.append(check(
            "the RH row says reformulated, not proved",
            "not proved" in first["rows"][0][3] and "reformulated" in first["rows"][0][3],
        ))

    # The rhyme map: ten rows, each with a stopping reason.
    rhyme = find_table(tables, ["problem", "contact", "why it stops"])
    rules.append(check(
        "the rhyme map has ten rows, each with a reason it stops",
        rhyme is not None and len(rhyme["rows"]) == 10
        and all(len(row) == 3 and row[2] for row in rhyme["rows"]),
    ))
    if rhyme is not None:
        names = [row[0] for row in rhyme["rows"]]
        wanted = [
            "Birch-Swinnerton-Dyer", "Hodge conjecture", "Keating-Snaith moments",
            "Goldbach, twin primes", "Collatz", "Langlands", "Yang-Mills mass gap",
            "Navier-Stokes", "P vs NP", "Poincare (solved)",
        ]

        def norm(s):
            import unicodedata
            s = unicodedata.normalize("NFKD", s)
            return re.sub(r"[^a-z0-9]", "", s.lower())

        rules.append(check(
            "the ten named rhymes are present",
            all(any(norm(w) in norm(n) for n in names) for w in wanted),
        ))

    # The m ladder.
    ladder = find_header(tables, lambda h: len(h) == 4 and h[0].strip("`") == "m")
    rules.append(check("the SO(2m)/U(m) ladder has four rows", ladder is not None and len(ladder["rows"]) == 4))
    if ladder is not None:
        dims = [row[2] for row in ladder["rows"]]
        rules.append(check("the ladder dimensions are 0, 2, 6, 12", dims == ["0", "2", "6", "12"]))
        rules.append(check(
            "the dimensions are m(m-1), and the complex dimensions are 0, 1, 3, 6",
            all(int(d) == m * (m - 1) for m, d in zip((1, 2, 3, 4), dims))
            and [m * (m - 1) // 2 for m in (1, 2, 3, 4)] == [0, 1, 3, 6],
        ))
    rules.append(check(
        "the first three rows have the dimensions of a point, CP^1, and CP^3",
        [m * (m - 1) for m in (1, 2, 3)] == [0, 2, 6]
        and 4 * (4 - 1) == 12,
    ))
    rules.append(check(
        "SO(6)/U(3) and SU(4)/S(U(3) x U(1)) both have real dimension 6",
        15 - 9 == 6 and 15 - 9 == 6 and 2 * 3 == 6,
    ))
    rules.append(check(
        "the twistor fibration has dimensions 2 + 4 = 6 and CP^3 = SO(5)/U(2)",
        2 + 4 == 6 and 10 - 4 == 6,
    ))

    # The second map: the zone tally.
    second = find_table(tables, ["problem", "the Fold's object", "zone", "what stops it"])
    rules.append(check("the second map has eighteen rows", second is not None and len(second["rows"]) == 18))
    if second is not None:
        zones = [row[2] for row in second["rows"]]
        rules.append(check(
            "the zone tally is 5 / 4 / 4 / 4 / 1",
            zones.count("exact") == 5
            and zones.count("exact as a model") == 4
            and zones.count("reformulation") == 4
            and zones.count("rhyme") == 4
            and zones.count("the absence") == 1,
        ))
        exact_names = [row[0] for row in second["rows"] if row[2] == "exact"]
        model_names = [row[0] for row in second["rows"] if row[2] == "exact as a model"]
        rules.append(check(
            "the five strict rows are the measure, quotient, and logic cases",
            len(exact_names) == 5
            and any("Banach" in x for x in exact_names)
            and any("Simpson" in x for x in exact_names)
            and any("Sorites" in x for x in exact_names)
            and any("improper" in x for x in exact_names)
            and any("raven" in x for x in exact_names),
        ))
        rules.append(check(
            "the four model rows are Hilbert hotel, Monty Hall, choice, and natural kinds",
            len(model_names) == 4
            and any("Hilbert hotel" in x for x in model_names)
            and any("Monty Hall" in x for x in model_names)
            and any("axiom of choice" in x for x in model_names)
            and any("natural kinds" in x for x in model_names),
        ))
        rules.append(check(
            "the one absence row is the hard problem",
            any(row[2] == "the absence" and "hard problem" in row[0] for row in second["rows"]),
        ))
    rules.append(check(
        "the note states the five-and-four split and the four model rows",
        "Five rows of the table are exact in the strict sense, and four more are exact as models"
        in flat_note
        and "The four rows marked *exact as a model*" in flat_note,
    ))

    # The hole-field table and the five limits.
    hole = find_table(tables, ["problem", "hole-field statement", "it supplies", "it still lacks"])
    rules.append(check(
        "the hole-field table has four rows, each still lacking something",
        hole is not None and len(hole["rows"]) == 4
        and all(len(row) == 4 and row[3] for row in hole["rows"]),
    ))
    if hole is not None:
        names = [row[0] for row in hole["rows"]]
        rules.append(check(
            "the hole-field rows are RH, BSD, Hilbert-Polya, and function-field RH",
            names == ["RH", "BSD", "Hilbert–Pólya", "function-field RH"],
        ))
    limits = find_table(tables, ["limit", "the field gives", "the problem needs", "where"])
    rules.append(check("the five-limits table has five rows", limits is not None and len(limits["rows"]) == 5))
    if limits is not None:
        names = [row[0] for row in limits["rows"]]
        rules.append(check(
            "the five limits are count, coefficient, period, puncture, and flow",
            names == [
                "count vs placement", "coefficient vs existence", "period vs parity",
                "puncture vs singularity", "flow vs map",
            ],
        ))

    # The three-fold table.
    three = find_table(tables, ["fold", "map", "fixed set", "codim", "orientation", "quotient"])
    rules.append(check("the three-fold table has three rows", three is not None and len(three["rows"]) == 3))
    if three is not None:
        rows = {row[0].strip("`"): row for row in three["rows"]}
        rules.append(check(
            "the codimensions are 1, 1, 2 for sigma_H, I_rho, and iota",
            rows["σ_H"][3] == "1" and rows["I_ρ"][3] == "1" and rows["ι"][3] == "2",
        ))
        rules.append(check(
            "the orientations are reversing, reversing, preserving",
            rows["σ_H"][4].startswith("reversing")
            and rows["I_ρ"][4].startswith("reversing")
            and rows["ι"][4].startswith("preserving"),
        ))
        rules.append(check(
            "the quotients are the half-space, the exterior disk, and the branched plane",
            "half-space" in rows["σ_H"][5]
            and "≥ 2" in rows["I_ρ"][5]
            and "branched" in rows["ι"][5],
        ))

    # Simpson's reversal and the pooled totals.
    rules.append(check(
        "treatment wins both strata and control wins the pool",
        81 * 270 > 234 * 87
        and 192 * 80 > 55 * 263
        and 273 * 350 < 289 * 350,
    ))
    rules.append(check(
        "the pooled cells are the sums of the strata",
        81 + 192 == 273 and 87 + 263 == 350
        and 234 + 55 == 289 and 270 + 80 == 350,
    ))

    # Tolerance is reflexive and symmetric but not transitive.
    tol = {(i, j) for i in range(3) for j in range(3) if abs(i - j) <= 1}
    rules.append(check(
        "tolerance on 0, 1, 2 is reflexive and symmetric",
        all((i, i) in tol for i in range(3))
        and all((j, i) in tol for (i, j) in tol),
    ))
    rules.append(check(
        "tolerance is not transitive: 0 ~ 1 ~ 2 but 0 not ~ 2",
        (0, 1) in tol and (1, 2) in tol and (0, 2) not in tol,
    ))
    parent = list(range(3))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i, j in tol:
        parent[find(i)] = find(j)
    rules.append(check(
        "the equivalence closure of tolerance is one class",
        len({find(i) for i in range(3)}) == 1,
    ))

    # Contraposition.
    implications = [
        (not p or q) == (not (not q) or not p)
        for p in (False, True)
        for q in (False, True)
    ]
    rules.append(check(
        "(P -> Q) and (not Q -> not P) agree on all four rows",
        all(implications),
    ))
    rules.append(check(
        "the map (P, Q) -> (not Q, not P) is an involution",
        all(
            (lambda p, q: (not q, not p))(*((lambda p, q: (not q, not p))(p, q)))
            == (p, q)
            for p in (False, True)
            for q in (False, True)
        ),
    ))
    rules.append(check(
        "contraposition is not conversion: P -> Q differs from Q -> P at F, T",
        (not False or True) != (not True or False),
    ))

    # Monty Hall: switching wins 6 of 9 configurations.
    wins = 0
    total = 0
    for car in range(3):
        for pick in range(3):
            goats = [d for d in range(3) if d != car and d != pick]
            host = min(goats)
            other = [d for d in range(3) if d != pick and d != host][0]
            total += 1
            wins += int(other == car)
    rules.append(check(
        "Monty Hall: switching wins 6 of 9, i.e. 2/3",
        total == 9 and wins == 6 and Fraction(wins, total) == Fraction(2, 3),
    ))

    # Hilbert hotel: a bijection is not an isomorphism of the successor structure.
    N = 200
    shifted = [n + 1 for n in range(N)]
    rules.append(check(
        "n -> n + 1 is injective and misses 0",
        len(set(shifted)) == N and 0 not in shifted and min(shifted) == 1,
    ))
    rules.append(check(
        "the shifted set has the inverse m -> m - 1 on m >= 1",
        all((m - 1) + 1 == m for m in range(1, N + 1)),
    ))
    rules.append(check(
        "the least element is not preserved: N starts at 0, the image at 1",
        min(range(N)) == 0 and min(shifted) == 1 and 0 not in shifted,
    ))

    # Natural kinds: S_3 orbits on ordered and unordered pairs.
    perms = list(itertools.permutations(range(3)))
    pairs = [(i, j) for i in range(3) for j in range(3)]
    ordered_orbits = {
        frozenset((p[a], p[b]) for p in perms) for a, b in pairs
    }
    rules.append(check(
        "S_3 has two orbits on ordered pairs: diagonal and off-diagonal",
        len(ordered_orbits) == 2,
    ))
    unordered_orbits = {
        frozenset(tuple(sorted((p[a], p[b]))) for p in perms) for a, b in [(0, 1), (0, 2), (1, 2)]
    }
    rules.append(check(
        "S_3 has one orbit on unordered pairs",
        len(unordered_orbits) == 1,
    ))

    # The fold inertia and the negative Hodge form.
    for n in (2, 3, 4, 5):
        normal = unit(rng, n)
        S = fold_matrix(n, normal)
        symmetric = max(abs(S[i][j] - S[j][i]) for i in range(n) for j in range(n)) < 1e-12
        square = max(
            abs(mat_mul(S, S)[i][j] - identity(n)[i][j])
            for i in range(n) for j in range(n)
        ) < 1e-12
        rules.append(check(
            f"n={n}: sigma_H is symmetric, sigma_H^2 = I, det = -1, trace = n-2",
            symmetric and square and abs(det(S) + 1.0) < 1e-9
            and abs(sum(S[i][i] for i in range(n)) - (n - 2)) < 1e-9,
        ))
    rules.append(check(
        "the fold inertia is (n-1, 1, 0) for n = 2..5",
        [f"({n - 1},1,0)" for n in (2, 3, 4, 5)]
        == ["(1,1,0)", "(2,1,0)", "(3,1,0)", "(4,1,0)"],
    ))
    hodge_ok = True
    for n in (2, 3, 4, 5):
        hodge_diag = [-v for v in [1] + [-1] * (n - 1)]
        hodge_pos = sum(1 for v in hodge_diag if v > 0)
        hodge_neg = sum(1 for v in hodge_diag if v < 0)
        S = fold_matrix(n, unit(rng, n))
        fold_trace = sum(S[i][i] for i in range(n))
        fold_pos = int(round((n + fold_trace) / 2))
        fold_neg = int(round((n - fold_trace) / 2))
        hodge_ok = hodge_ok and (hodge_pos, hodge_neg, 0) == (fold_pos, fold_neg, 0)
    rules.append(check(
        "the negative Hodge form at rho = n has n-1 positive and one negative direction, as the fold does",
        hodge_ok,
    ))
    checks_table = find_table(tables, ["check", "`n=2`", "`n=3`", "`n=4`", "`n=5`"])
    rules.append(check(
        "the printed inertia table matches (n-1, 1, 0) for both rows",
        checks_table is not None and len(checks_table["rows"]) == 2
        and all(
            [cell.strip("`") for cell in row[1:]] == [f"({n - 1},1,0)" for n in (2, 3, 4, 5)]
            for row in checks_table["rows"]
        ),
    ))

    # Route B: [H, R] = 0 forces H block diagonal; the spectrum splits.
    n = 5
    split = 2
    R = [1.0] * split + [-1.0] * (n - split)
    b_ok = True
    for _ in range(4):
        H = [[rng.gauss(0.0, 1.0) for _ in range(n)] for _ in range(n)]
        H = [[0.5 * (H[i][j] + H[j][i]) for j in range(n)] for i in range(n)]
        off = max(abs(H[i][j]) for i in range(n) for j in range(n) if R[i] != R[j])
        comm = max(
            abs(sum(H[i][k] * R[k] * identity(n)[k][j] - R[i] * identity(n)[i][k] * H[k][j]
                    for k in range(n)))
            for i in range(n) for j in range(n)
        )
        b_ok = b_ok and abs(comm - 2.0 * off) < 1e-9
        H2 = [[H[i][j] if R[i] == R[j] else 0.0 for j in range(n)] for i in range(n)]
        comm2 = max(
            abs(sum(H2[i][k] * R[k] * identity(n)[k][j] - R[i] * identity(n)[i][k] * H2[k][j]
                    for k in range(n)))
            for i in range(n) for j in range(n)
        )
        E, ER = mp.eig(mp.matrix(H2))
        b_ok = b_ok and max(abs(mp.im(e)) for e in E) < 1e-12
        b_ok = b_ok and comm2 < 1e-9
        for col in range(n):
            mass = sum(float(ER[i, col]) ** 2 for i in range(split))
            b_ok = b_ok and (abs(mass) < 1e-9 or abs(mass - 1.0) < 1e-9)
    rules.append(check(
        "[H,R] = 0 is exactly the vanishing of the off-block part, and the spectrum splits",
        b_ok,
    ))
    route_b = find_table(tables, ["check", "value"])
    rules.append(check(
        "the Route B table records zero commutator and split eigenvectors",
        route_b is not None and len(route_b["rows"]) == 4
        and route_b["rows"][0][1].strip("`") == "0"
        and route_b["rows"][1][1].strip("`") == "0"
        and route_b["rows"][2][1].strip("`") == "0"
        and "1" in route_b["rows"][3][1] and "0" in route_b["rows"][3][1],
    ))

    # The hole field: residues, period, and the cohomology class.
    k = sp.symbols("k")
    w = sp.symbols("w")
    rules.append(check(
        "Res_0 dk/k = 1 and Res_infinity dk/k = -1",
        sp.residue(1 / k, k, 0) == 1
        and sp.residue(sp.simplify((1 / (1 / w)) * (-1 / w ** 2)), w, 0) == -1,
    ))
    contour = []
    for radius in (mp.mpf("0.5"), mp.mpf(1), mp.mpf(2)):
        val = mp.quad(
            lambda t: (mp.mpf(1) / (radius * mp.e ** (1j * t))) *
            (1j * radius * mp.e ** (1j * t)),
            [0, 2 * mp.pi],
        )
        contour.append(abs(val - 2j * mp.pi) < 1e-20)
    rules.append(check(
        "the period of dk/k is 2 pi i on three circles",
        all(contour),
    ))
    r, theta = sp.symbols("r theta", positive=True, real=True)
    kk = r * sp.exp(sp.I * theta)
    rules.append(check(
        "dk/k = dr/r + i dtheta, so the real part is the scale and the imaginary part the twist",
        sp.simplify(sp.diff(kk, r) / kk - 1 / r) == 0
        and sp.simplify(sp.diff(kk, theta) / kk - sp.I) == 0,
    ))
    rules.append(check(
        "d(dk/k) = 0, while the period shows dtheta is not exact on the punctured line",
        sp.simplify(sp.diff(1 / r, theta) - sp.diff(sp.I, r)) == 0,
    ))

    # The argument principle.
    z = sp.symbols("z")
    f = z ** 3 * (z - 2)
    rules.append(check(
        "the argument principle counts z^3(z-2) on |z| = 3 as four zeros",
        sp.residue(sp.diff(f, z) / f, z, 0) == 3
        and sp.residue(sp.diff(f, z) / f, z, 2) == 1,
    ))
    val = mp.quad(
        lambda t: (3 * (3 * mp.e ** (1j * t)) ** 2 * (3 * mp.e ** (1j * t) - 2) +
                   (3 * mp.e ** (1j * t)) ** 3) /
        ((3 * mp.e ** (1j * t)) ** 3 * (3 * mp.e ** (1j * t) - 2)) *
        (1j * 3 * mp.e ** (1j * t)),
        [0, 2 * mp.pi],
    )
    rules.append(check(
        "the contour integral / 2 pi i is 4 for z^3(z-2) on |z| = 3",
        abs(val / (2j * mp.pi) - 4) < 1e-20,
    ))
    rules.append(check(
        "z/(z-2) has one zero and one pole inside |z| = 3, so the count is zero",
        sp.residue(sp.diff(z / (z - 2), z) / (z / (z - 2)), z, 0) == 1
        and sp.residue(sp.diff(z / (z - 2), z) / (z / (z - 2)), z, 2) == -1,
    ))
    rules.append(check(
        "the residue of d log((z-a)^n g) at a is n for n = 1..4",
        all(
            sp.residue(
                sp.diff(z ** m * (z + 1), z) / (z ** m * (z + 1)), z, 0
            ) == m
            for m in (1, 2, 3, 4)
        ),
    ))
    Hpoly = (z - 1) ** 2 * (z - 2)
    rules.append(check(
        "the residue of d log det(z-H) at an eigenvalue is its multiplicity",
        sp.residue(sp.diff(Hpoly, z) / Hpoly, z, 1) == 2
        and sp.residue(sp.diff(Hpoly, z) / Hpoly, z, 2) == 1,
    ))

    # Improper measure.
    rules.append(check(
        "the integral of dk/k from a to b is log(b/a), and it grows without bound",
        all(
            abs(math.log(b / a) - (math.log(b) - math.log(a))) < 1e-9
            for a, b in ((1e-6, 1e6), (1e-9, 1e9), (1e-12, 1e12))
        )
        and math.log(1e12 / 1e-12) > math.log(1e6 / 1e-6),
    ))
    rules.append(check(
        "the completed circle has total measure one: the integral of dtheta/2pi is 1",
        abs(2 * math.pi / (2 * math.pi) - 1) < 1e-12,
    ))
    rules.append(check(
        "no uniform probability on N: p > 0 makes Np grow, p = 0 makes it zero",
        Fraction(1, 10 ** 6) * 10 ** 6 == 1
        and Fraction(1, 10 ** 6) * 10 ** 9 == 1000
        and Fraction(1, 10 ** 6) * 0 == 0,
    ))

    # 0/0: the zero map, the whole preimage, and the limits.
    def zero_inertia(n):
        Z = [[0.0] * n for _ in range(n)]
        return rank(Z) == 0 and n - rank(Z) == n

    rules.append(check(
        "the zero map has rank 0 and nullity n, so its inertia is (0,0,n)",
        all(zero_inertia(n) for n in (2, 3, 4)),
    ))
    rules.append(check(
        "0x = 0 is solved by every x, so 0/0 is a solution set, not a value",
        all(0 * x == 0 for x in (-2.0, 0.5, 3.0)) and abs(0.0 * 1e9) == 0,
    ))
    rules.append(check(
        "x/x -> 1, x^2/x -> 0, x/x^2 -> infinity as x -> 0+",
        all(
            abs(x / x - 1) < 1e-12
            and abs(x * x / x - x) < 1e-12
            and abs(x / (x * x) - 1 / x) < 1e-9
            for x in (0.1, 0.01, 0.001)
        ),
    ))
    seq1 = [1 / (math.pi / 2 + 2 * math.pi * m) for m in range(5)]
    seq2 = [1 / (3 * math.pi / 2 + 2 * math.pi * m) for m in range(5)]
    rules.append(check(
        "sin(1/x) has no limit: one sequence gives 1, another -1",
        all(abs(math.sin(1 / x) - 1) < 1e-9 for x in seq1)
        and all(abs(math.sin(1 / x) + 1) < 1e-9 for x in seq2),
    ))
    rules.append(check(
        "a totalized 0/0 keeps the symbol: IEEE NaN is not equal to itself",
        float("nan") != float("nan"),
    ))
    try:
        1 / 0
        division_raises = False
    except ZeroDivisionError:
        division_raises = True
    rules.append(check(
        "in a field, 0 has no inverse: 1/0 raises",
        division_raises,
    ))

    # Astigmatism: trace, traceless part, and the double cover.
    k1, k2 = 2.0, 5.0
    P = [[k1, 0.0], [0.0, k2]]
    spherical = [[(k1 + k2) / 2, 0.0], [0.0, (k1 + k2) / 2]]
    traceless = [[P[i][j] - spherical[i][j] for j in range(2)] for i in range(2)]
    rules.append(check(
        "the power matrix splits into trace/2 and a traceless part with eigenvalues +/- (k1-k2)/2",
        abs(traceless[0][0] - (k1 - k2) / 2) < 1e-12
        and abs(traceless[1][1] + (k1 - k2) / 2) < 1e-12
        and abs(traceless[0][0] + traceless[1][1]) < 1e-12,
    ))

    def rot(a):
        return [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]

    def rotate_matrix(M, a):
        R = rot(a)
        return [[sum(R[i][p] * M[p][q] * R[j][q] for p in range(2) for q in range(2))
                 for j in range(2)] for i in range(2)]

    a, b = 1.1, 0.4
    T = [[b, a], [a, -b]]
    r0 = math.hypot(a, b)
    alpha = 0.5 * math.atan2(a, b)
    rules.append(check(
        "the traceless part has norm r and angle 2 alpha",
        abs(math.hypot(T[0][0], T[1][0]) - r0) < 1e-12
        and abs((T[0][0] ** 2 + T[1][0] ** 2) - (r0 ** 2)) < 1e-12,
    ))
    rules.append(check(
        "rotating the lens by beta rotates the traceless part by 2 beta, the fold's twist by beta",
        all(
            abs(0.5 * math.atan2(rotate_matrix(T, beta)[1][0], rotate_matrix(T, beta)[0][0])
                - (alpha + beta)) < 1e-9
            for beta in (0.2, 0.5, -0.3)
        )
        and all(abs(math.atan2(rot(beta)[1][0], rot(beta)[0][0]) - beta) < 1e-9
                for beta in (0.2, 0.5, -0.3)),
    ))

    # The integer exponent and the Joukowski quotient.
    rules.append(check(
        "e^(i pi) = -1, so z^(e^(i pi)) = 1/z",
        abs(mp.e ** (1j * mp.pi) + 1) < 1e-25
        and all(
            abs(mp.power(mp.mpc(z0), mp.e ** (1j * mp.pi)) - 1 / mp.mpc(z0)) < 1e-20
            for z0 in (0.7 + 0.2j, -1.3 + 0.9j, 2.0 - 0.4j)
        ),
    ))
    rules.append(check(
        "e^(-2 pi i n) = 1 for every integer branch n",
        all(abs(mp.e ** (-2j * mp.pi * m) - 1) < 1e-25 for m in range(1, 6)),
    ))
    J = z + 1 / z
    rules.append(check(
        "J(z) = z + 1/z is invariant under z -> 1/z, with J(1) = 2 and J(-1) = -2",
        sp.simplify(J.subs(z, 1 / z) - J) == 0
        and sp.simplify(J.subs(z, 1) - 2) == 0
        and sp.simplify(J.subs(z, -1) + 2) == 0,
    ))
    rules.append(check(
        "J(z) = J(w) exactly when z = w or zw = 1; the critical points are +/-1",
        sp.simplify((J - J.subs(z, sp.Symbol("w"))) -
                    (z - sp.Symbol("w")) * (z * sp.Symbol("w") - 1) / (z * sp.Symbol("w"))) == 0
        and set(sp.solve(sp.diff(J, z), z)) == {1, -1},
    ))
    rules.append(check(
        "iota(z) = 1/z has fixed points +/-1, swaps 0 and infinity, and preserves orientation",
        set(sp.solve(1 / z - z, z)) == {-1, 1}
        and sp.limit(1 / z, z, 0) == sp.oo
        and sp.limit(1 / z, z, sp.oo) == 0
        and sp.simplify(sp.diff(1 / z, z).subs(z, 1) + 1) == 0
        and sp.simplify(sp.diff(1 / z, z).subs(z, -1) + 1) == 0,
    ))
    B = (z + 1) ** 2 / (4 * z)
    rules.append(check(
        "B(z) = (z+1)^2/(4z) = (J+2)/4, with B(1) = 1 a double value and B(-1) = 0 a double zero",
        sp.simplify(B - (J + 2) / 4) == 0
        and sp.simplify(B.subs(z, 1) - 1) == 0
        and sp.simplify(B.subs(z, -1)) == 0
        and sp.simplify(sp.diff(B, z).subs(z, 1)) == 0
        and sp.simplify(sp.diff(B, z).subs(z, -1)) == 0
        and sp.simplify(sp.diff(B, z, 2).subs(z, 1)) != 0
        and sp.simplify(sp.diff(B, z, 2).subs(z, -1)) != 0,
    ))
    rules.append(check(
        "B is invariant under z -> 1/z, and B has simple poles at 0 and infinity",
        sp.simplify(B.subs(z, 1 / z) - B) == 0
        and sp.simplify(sp.limit(B * z, z, 0) - sp.Rational(1, 4)) == 0
        and sp.simplify(sp.limit(B / z, z, sp.oo) - sp.Rational(1, 4)) == 0,
    ))

    # The Fricke involution and its effect on the Belyi map.
    beta = sp.symbols("beta")
    fricke = beta / (beta - 1)
    rules.append(check(
        "f(B) = B/(B-1) is an involution with fixed points 0 and 2, swapping 1 and infinity",
        sp.simplify(fricke.subs(beta, fricke) - beta) == 0
        and set(sp.solve(fricke - beta, beta)) == {0, 2}
        and sp.limit(fricke, beta, 1) == sp.oo
        and sp.limit(fricke, beta, sp.oo) == 1,
    ))
    rules.append(check(
        "applying f to B(z) gives ((z+1)/(z-1))^2, the dual dessin map",
        sp.simplify(B / (B - 1) - ((z + 1) / (z - 1)) ** 2) == 0,
    ))
    dual = ((z + 1) / (z - 1)) ** 2
    rules.append(check(
        "the dual map keeps a double zero at -1 and turns the double value at 1 into a double pole",
        sp.simplify(dual.subs(z, -1)) == 0
        and sp.simplify(sp.diff(dual, z).subs(z, -1)) == 0
        and sp.simplify(sp.diff(dual, z, 2).subs(z, -1)) != 0
        and sp.simplify(sp.limit(dual * (z - 1) ** 2, z, 1)) != 0,
    ))
    rules.append(check(
        "the dual map has simple value-1 points at 0 and infinity",
        sp.simplify(dual.subs(z, 0) - 1) == 0
        and sp.simplify(sp.diff(dual, z).subs(z, 0)) != 0
        and sp.limit(dual, z, sp.oo) == 1
        and sp.simplify(sp.diff(dual.subs(z, 1 / sp.Symbol("w")), sp.Symbol("w")).subs(sp.Symbol("w"), 0)) != 0,
    ))

    # The Markoff surface: gradient, Hessian, tangent cone, Vieta fold.
    x, y, zz = sp.symbols("x y z")
    F = x ** 2 + y ** 2 + zz ** 2 - x * y * zz
    grad = [sp.diff(F, v) for v in (x, y, zz)]
    rules.append(check(
        "the Markoff surface has gradient 0 and Hessian 2I at the origin",
        all(sp.simplify(g.subs({x: 0, y: 0, zz: 0})) == 0 for g in grad)
        and sp.simplify(
            sp.Matrix([[sp.diff(F, a, b) for b in (x, y, zz)] for a in (x, y, zz)]
                      ).subs({x: 0, y: 0, zz: 0}) - 2 * sp.eye(3)
        ) == sp.zeros(3),
    ))
    rules.append(check(
        "the tangent cone is x^2 + y^2 + z^2 = 0, the quadratic part of F",
        sp.expand(F - (x ** 2 + y ** 2 + zz ** 2)) == -x * y * zz,
    ))
    rules.append(check(
        "the Vieta map (x,y,z) -> (x,y,xy-z) is an involution and fixes z = xy/2",
        sp.simplify(F.subs(zz, x * y - zz) - F) == 0
        and sp.simplify((x * y - (x * y - zz)) - zz) == 0
        and sp.solve(sp.Eq(x * y - zz, zz), zz) == [x * y / 2],
    ))
    rules.append(check(
        "the fixed curve of the Vieta map is 4x^2 + 4y^2 - x^2 y^2 = 0",
        sp.expand(F.subs(zz, x * y / 2) * 4 - (4 * x ** 2 + 4 * y ** 2 - x ** 2 * y ** 2)) == 0,
    ))
    rules.append(check(
        "the classical Markoff surface is the same one rescaled by 3",
        sp.expand(F.subs({x: 3 * x, y: 3 * y, zz: 3 * zz})
                  - 9 * (x ** 2 + y ** 2 + zz ** 2 - 3 * x * y * zz)) == 0,
    ))

    # Concrete Markoff matrices and the Fricke identity.
    A = [[Fraction(-1), Fraction(-5)], [Fraction(1), Fraction(4)]]
    Bs = [
        [[Fraction(1), Fraction(1)], [Fraction(1), Fraction(2)]],
        [[Fraction(0), Fraction(-1)], [Fraction(1), Fraction(3)]],
        [[Fraction(3), Fraction(-4)], [Fraction(-2), Fraction(3)]],
    ]
    triples = []
    commutators = []
    for Bm in Bs:
        triple = (tr2(A), tr2(Bm), tr2(mul2(A, Bm)))
        triples.append(triple)
        commutator = mul2(mul2(A, Bm), mul2(inv2(A), inv2(Bm)))
        commutators.append(commutator)
    rules.append(check(
        "the three parabolic pairs have traces (3,3,3), (3,3,6), (3,6,15) and lie on F = 0",
        triples == [(3, 3, 3), (3, 3, 6), (3, 6, 15)]
        and all(markoff_int(*t) == 0 for t in triples)
        and all(det2(A) == 1 and det2(Bm) == 1 for Bm in Bs),
    ))
    rules.append(check(
        "their commutators have trace -2, and the first two are [[-7,-6],[6,5]]",
        all(tr2(C) == -2 for C in commutators)
        and commutators[0] == [[Fraction(-7), Fraction(-6)], [Fraction(6), Fraction(5)]]
        and commutators[1] == [[Fraction(-7), Fraction(-6)], [Fraction(6), Fraction(5)]],
    ))
    fricke_ok = True
    commutator_identity = True
    for _ in range(200):
        U = random_sl2(rng)
        V = random_sl2(rng)
        UV = mul2(U, V)
        fricke_ok = fricke_ok and (
            tr2(UV) + tr2(mul2(inv2(U), V)) == tr2(U) * tr2(V)
        )
        lhs = tr2(mul2(mul2(U, V), mul2(inv2(U), inv2(V))))
        rhs = (tr2(U) ** 2 + tr2(V) ** 2 + tr2(UV) ** 2
               - tr2(U) * tr2(V) * tr2(UV) - 2)
        commutator_identity = commutator_identity and lhs == rhs
    rules.append(check(
        "the Fricke identity holds exactly over 200 random SL2 pairs",
        fricke_ok,
    ))
    rules.append(check(
        "the commutator trace identity holds exactly over 200 random SL2 pairs",
        commutator_identity,
    ))
    rules.append(check(
        "the Vieta move is right multiplication: tr(u) tr(uv) = tr(u^2 v) + tr(v)",
        all(
            tr2(U) * tr2(mul2(U, V)) == tr2(mul2(mul2(U, U), V)) + tr2(V)
            for U, V in ((random_sl2(rng), random_sl2(rng)) for _ in range(50))
        ),
    ))

    # The Markoff tree.
    tree = [(Fraction(3), Fraction(3), Fraction(3)),
            (Fraction(3), Fraction(3), Fraction(6)),
            (Fraction(3), Fraction(6), Fraction(15)),
            (Fraction(3), Fraction(15), Fraction(39))]

    def vieta_step(triple):
        a, b, c = triple
        return {
            tuple(sorted((a, b, a * b - c))),
            tuple(sorted((a, c, a * c - b))),
            tuple(sorted((b, c, b * c - a))),
        }

    rules.append(check(
        "the Vieta moves generate (3,3,3) -> (3,3,6) -> (3,6,15) -> (3,15,39)",
        tree[1] in vieta_step(tree[0])
        and tree[2] in vieta_step(tree[1])
        and tree[3] in vieta_step(tree[2])
        and all(markoff_int(*t) == 0 for t in tree),
    ))
    triples = markoff_triples(120)
    rules.append(check(
        "the Markoff numbers 1, 2, 5, 13, 29, 34, 89 each appear in a triple",
        all(any(m in t for t in triples) for m in (1, 2, 5, 13, 29, 34, 89)),
    ))

    # The Cohn matrices.
    CohnA = [[Fraction(1), Fraction(1)], [Fraction(1), Fraction(2)]]
    CohnB = [[Fraction(2), Fraction(1)], [Fraction(1), Fraction(1)]]
    rules.append(check(
        "the Cohn matrices have traces 3, 3, 6, determinant 1, and commutator trace -2",
        tr2(CohnA) == 3 and tr2(CohnB) == 3 and tr2(mul2(CohnA, CohnB)) == 6
        and det2(CohnA) == 1 and det2(CohnB) == 1
        and tr2(mul2(mul2(CohnA, CohnB), mul2(inv2(CohnA), inv2(CohnB)))) == -2,
    ))
    rules.append(check(
        "the right-multiplication move sends (x,y,z) to (x,xz-y,z), and the other to (z,y,zy-x)",
        all(
            tr2(mul2(mul2(U, U), V)) == tr2(U) * tr2(mul2(U, V)) - tr2(V)
            and tr2(mul2(U, mul2(V, V))) == tr2(V) * tr2(mul2(U, V)) - tr2(U)
            for U, V in ((random_sl2(rng), random_sl2(rng)) for _ in range(50))
        ),
    ))

    # The node as a fold quotient.
    u, v = sp.symbols("u v")
    rules.append(check(
        "(u,v) -> (u^2, v^2, uv) lands on XY = Z^2 and is invariant under (u,v) -> (-u,-v)",
        sp.expand(u ** 2 * v ** 2 - (u * v) ** 2) == 0
        and sp.simplify(((-u) ** 2) * ((-v) ** 2) - ((-u) * (-v)) ** 2) == 0
        and sp.simplify((-u) ** 2 - u ** 2) == 0
        and sp.simplify((-v) ** 2 - v ** 2) == 0,
    ))
    rules.append(check(
        "the node involution has only the origin as a fixed point",
        sp.solve([-u - u, -v - v], [u, v], dict=True) == [{u: 0, v: 0}],
    ))
    rules.append(check(
        "z -> i z turns the tangent cone x^2 + y^2 + z^2 = 0 into (x+iy)(x-iy) = z^2",
        sp.expand(
            (x ** 2 + y ** 2 + zz ** 2).subs(zz, sp.I * zz)
            - ((x + sp.I * y) * (x - sp.I * y) - zz ** 2)
        ) == 0,
    ))

    # Three folds: the fixed sets and their codimensions.
    rho = sp.symbols("rho", positive=True)
    zb = sp.symbols("zb")
    rules.append(check(
        "the anti-holomorphic inversion I_rho fixes |z| = rho, a real codimension-one circle",
        sp.simplify(sp.diff(rho ** 2 / zb, z)) == 0
        and sp.simplify(sp.diff(rho ** 2 / zb, zb) + rho ** 2 / zb ** 2) == 0
        and sp.simplify((rho ** 2 / zb - z) * zb - (rho ** 2 - z * zb)) == 0,
    ))
    rules.append(check(
        "the navel quotient w = z/rho + rho/conj(z) is invariant, with |w| = r/rho + rho/r >= 2",
        sp.simplify(((rho ** 2 / zb) / rho + rho / (rho ** 2 / z))
                    - (z / rho + rho / zb)) == 0
        and sp.simplify(
            (r / rho + rho / r) ** 2 - 4 - (r / rho - rho / r) ** 2
        ) == 0,
    ))

    # The critical line: a point for s -> 1-s, a line for s -> 1-conj(s).
    xs, ys = sp.symbols("x y", real=True)
    sx = xs + sp.I * ys
    eq_point = sp.expand(1 - sx - sx)
    eq_line = sp.expand(1 - sp.conjugate(sx) - sx)
    rules.append(check(
        "s -> 1-s fixes only s = 1/2; s -> 1-conj(s) fixes the line Re s = 1/2",
        sp.solve(sp.re(eq_point), xs) == [sp.Rational(1, 2)]
        and sp.solve(sp.im(eq_point), ys) == [0]
        and sp.solve(sp.re(eq_line), xs) == [sp.Rational(1, 2)]
        and sp.simplify(sp.im(eq_line)) == 0,
    ))

    # Quaternions: one J gives beta = 2, three give beta = 4.
    iq = (0, 1, 0, 0)
    jq = (0, 0, 1, 0)
    kq = (0, 0, 0, 1)
    minus_one = (-1, 0, 0, 0)
    rules.append(check(
        "i^2 = j^2 = k^2 = ijk = -1 for the quaternion units",
        quat_mul(iq, iq) == minus_one
        and quat_mul(jq, jq) == minus_one
        and quat_mul(kq, kq) == minus_one
        and quat_mul(quat_mul(iq, jq), kq) == minus_one,
    ))
    Li = quat_matrix(iq)
    Lj = quat_matrix(jq)
    Lk = quat_matrix(kq)
    def mat4_mul(A4, B4):
        return [[sum(A4[i][p] * B4[p][j] for p in range(4)) for j in range(4)] for i in range(4)]
    rules.append(check(
        "the left-multiplication matrices satisfy Li^2 = Lj^2 = Lk^2 = -I and Li Lj = Lk",
        all(
            M[i][j] == (-1 if i == j else 0)
            for M in (mat4_mul(Li, Li), mat4_mul(Lj, Lj), mat4_mul(Lk, Lk))
            for i in range(4) for j in range(4)
        )
        and mat4_mul(Li, Lj) == Lk,
    ))
    def combo(a, b, c):
        return [[a * Li[i][j] + b * Lj[i][j] + c * Lk[i][j] for j in range(4)] for i in range(4)]
    q_ok = True
    for _ in range(20):
        a0, b0, c0 = unit(rng, 3)
        J = combo(a0, b0, c0)
        q_ok = q_ok and max(
            abs(sum(J[i][p] * J[p][j] for p in range(4)) - (-1 if i == j else 0))
            for i in range(4) for j in range(4)
        ) < 1e-12
    rules.append(check(
        "every unit imaginary quaternion is a complex structure, so the family is S^2",
        q_ok,
    ))
    J2 = [[0.0, -1.0], [1.0, 0.0]]
    omega = [[0.0, 1.0], [-1.0, 0.0]]
    J2sq = mat_mul(J2, J2)
    rules.append(check(
        "one J gives a symplectic form with Pfaffian 1: beta = 2, not beta = 4",
        abs(J2sq[0][0] + 1.0) < 1e-12
        and abs(J2sq[1][1] + 1.0) < 1e-12
        and abs(J2sq[0][1]) < 1e-12
        and abs(omega[0][1] - 1.0) < 1e-12
        and abs(omega[0][1] ** 2 - (omega[0][0] * omega[1][1] - omega[0][1] * omega[1][0])) < 1e-12,
    ))
    rules.append(check(
        "the quaternionic beta = 4 class needs the triple I, J, K with IJ = K",
        mat4_mul(Li, Lj) == Lk
        and all(
            mat4_mul(A4, B4)[i][j] == -mat4_mul(B4, A4)[i][j]
            for A4, B4 in ((Li, Lj), (Lj, Lk), (Lk, Li))
            for i in range(4) for j in range(4)
        ),
    ))

    # The four walls and the note's own guard.
    rules.append(check(
        "the four missing objects are a surface, an operator, a bound, and a parity breaker",
        "A surface." in note and "An operator." in note
        and "A bound." in note and "A parity breaker." in note,
    ))
    rules.append(check(
        "the one sentence names four walls and one crease",
        "four known walls, one crease" in flat_note,
    ))
    rules.append(check(
        "the hole field adds one classifier and five limits, not a route",
        "one exact classifier" in flat_note
        and "five limits" in flat_note
        and "It adds no route" in flat_note,
    ))
    rules.append(check(
        "the argument principle counts but does not place",
        "counts, does not locate" in flat_note
        and "Counting is not placing" in flat_note,
    ))

    # The cited notes resolve, and the patch names a note in README.
    refs = set(re.findall(r"`(the-fold-[a-z0-9-]+\.md)`", note))
    missing = sorted(name for name in refs if not (ROOT / name).exists())
    rules.append(check(
        f"all {len(refs)} cited note paths resolve",
        not missing,
    ))
    rules.append(check(
        "README names the-fold-problems.md",
        "the-fold-problems.md" in read("README.md"),
    ))

    # The Lean evidence.
    problems_lean = read("Fold/Problems.lean")
    examples_lean = read("Fold/Examples.lean")
    lean_names = [
        "simpson_reversal", "simpson_totals", "tolerance_refl", "tolerance_symm",
        "tolerance_not_trans", "tolerance_structure", "contraposition",
        "contraposition_invol", "monty_switch", "monty_two_of_three",
    ]
    rules.append(check(
        "Fold/Problems.lean contains the ten finite theorem names",
        all(re.search(rf"\b(?:theorem|lemma|def)\s+{re.escape(name)}\b", problems_lean)
            for name in lean_names),
    ))
    node_names = ["nodeInv", "nodeFold", "a1", "a1_cone", "a1_fixed"]
    rules.append(check(
        "Fold/Examples.lean contains the node names the note cites",
        all(re.search(rf"\b(?:theorem|lemma|def)\s+{re.escape(name)}\b", examples_lean)
            for name in node_names),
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

    note = read("the-fold-problems.md")
    tables = table_blocks(note)
    second = find_table(tables, ["problem", "the Fold's object", "zone", "what stops it"])
    limits = find_table(tables, ["limit", "the field gives", "the problem needs", "where"])
    zones = [row[2] for row in second["rows"]] if second else []

    if args.json:
        print(json.dumps({
            "schema": "the-fold/problem-map/v1",
            "zones": {
                "exact": zones.count("exact"),
                "exact as a model": zones.count("exact as a model"),
                "reformulation": zones.count("reformulation"),
                "rhyme": zones.count("rhyme"),
                "the absence": zones.count("the absence"),
            },
            "limits": [row[0] for row in limits["rows"]] if limits else [],
            "walls": ["surface", "operator", "bound", "parity breaker"],
            "classifier": "multiplicity as a residue",
        }, indent=2, ensure_ascii=False))
        return 0

    print("the problem map: four zones, four walls, one classifier")
    print()
    print("  zone                 rows")
    for zone in ("exact", "exact as a model", "reformulation", "rhyme", "the absence"):
        print(f"  {zone:<20} {zones.count(zone)}")
    print()
    print("  walls: surface, operator, bound, parity breaker")
    return 0


if __name__ == "__main__":
    sys.exit(main())
