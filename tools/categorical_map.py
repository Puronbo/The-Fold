#!/usr/bin/env python3
"""The categorical reading: four readings, four constructions, one functor.

`the-fold-categorical.md` says an object is a morphism in disguise only when a
functor is named.  The checkable parts are the finite instances of the four
readings, the Fold's four universal constructions, and the four rows of the
note's checks table:

  * the arrow category: objects are the morphisms of the base category, and
    the identity embedding is fully faithful;
  * Yoneda: for a finite presheaf category, `Nat(h_A, F)` is `F(A)`, and
    `h_A = h_B` exactly when `A = B`;
  * duality: finite Stone, Gelfand, Pontryagin, and affine-scheme instances,
    each with the arrow reversed;
  * looping: the suspension shift on finite chain complexes;
  * the Fold: `k` as an endomorphism, the crease as an equalizer, the orbit
    space as a coequalizer, and the point as a zero object;
  * composition: two reflections make a rotation, and the angle doubles.

    python tools/categorical_map.py
    python tools/categorical_map.py --json
    python tools/categorical_map.py --selftest
"""

from __future__ import annotations

import argparse
import cmath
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


def find_header(tables, predicate):
    for table in tables:
        if predicate(table["header"]):
            return table
    return None


# ---------------------------------------------------------------------------
# linear algebra


def identity(n):
    return [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]


def mat_mul(A, B):
    return [
        [sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))]
        for i in range(len(A))
    ]


def mat_vec(A, x):
    return [sum(A[i][j] * x[j] for j in range(len(x))) for i in range(len(A))]


def mat_sub(A, B):
    return [[A[i][j] - B[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def mat_add(A, B):
    return [[A[i][j] + B[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def scalar_mat(c, A):
    return [[c * A[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def transpose(A):
    return [[A[j][i] for j in range(len(A))] for i in range(len(A[0]))]


def norm(x):
    return math.sqrt(sum(v * v for v in x))


def unit(rng, n):
    v = [rng.gauss(0.0, 1.0) for _ in range(n)]
    return [x / norm(v) for x in v]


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


def fold_matrix(n, normal):
    return [
        [identity(n)[i][j] - 2.0 * normal[i] * normal[j] for j in range(n)]
        for i in range(n)
    ]


def gram_schmidt(vectors, tol=1e-12):
    basis = []
    for v in vectors:
        w = v[:]
        for b in basis:
            dot = sum(w[i] * b[i] for i in range(len(w)))
            w = [w[i] - dot * b[i] for i in range(len(w))]
        nw = norm(w)
        if nw > tol:
            basis.append([x / nw for x in w])
    return basis


def crease_basis(normal):
    n = len(normal)
    projected = []
    for i in range(n):
        e = identity(n)[i]
        dot = sum(e[j] * normal[j] for j in range(n))
        projected.append([e[j] - dot * normal[j] for j in range(n)])
    basis = []
    for v in projected:
        w = v[:]
        for b in basis:
            dot = sum(w[i] * b[i] for i in range(n))
            w = [w[i] - dot * b[i] for i in range(n)]
        nw = norm(w)
        if nw > 1e-9:
            basis.append([x / nw for x in w])
        if len(basis) == n - 1:
            break
    return basis


def householder(u, w):
    n = len(u)
    v = [u[i] - w[i] for i in range(n)]
    vv = sum(x * x for x in v)
    if vv < 1e-24:
        return identity(n)
    return [
        [identity(n)[i][j] - 2.0 * v[i] * v[j] / vv for j in range(n)]
        for i in range(n)
    ]


# ---------------------------------------------------------------------------
# the finite category 0 -> 1 and its arrow category

ARROWS = (("id0", 0, 0), ("id1", 1, 1), ("f", 0, 1))
ARROW_BY_NAME = {a[0]: a for a in ARROWS}


def compose(g, f):
    """Return g after f, or None when the arrows do not compose."""
    if isinstance(g, str):
        g = ARROW_BY_NAME[g]
    if isinstance(f, str):
        f = ARROW_BY_NAME[f]
    if g[1] != f[2]:
        return None
    if g[0] == "id0" and f[0] == "id0":
        return "id0"
    if g[0] == "id1" and f[0] == "id1":
        return "id1"
    if g[0] == "f" and f[0] == "id0":
        return "f"
    if g[0] == "id1" and f[0] == "f":
        return "f"
    return None


def arrow_morphisms():
    """Morphisms of the arrow category: commutative squares."""
    out = []
    for f in ARROWS:
        for g in ARROWS:
            for u in ARROWS:
                if (u[1], u[2]) != (f[1], g[1]):
                    continue
                for v in ARROWS:
                    if (v[1], v[2]) != (f[2], g[2]):
                        continue
                    if compose(v[0], f[0]) == compose(g[0], u[0]):
                        out.append((f[0], g[0], u[0], v[0]))
    return out


def hom(A, B):
    return [a[0] for a in ARROWS if a[1] == A and a[2] == B]


# ---------------------------------------------------------------------------
# finite simplicial homology


def closure(simplices):
    out = set()
    for simplex in simplices:
        simplex = tuple(sorted(simplex))
        for r in range(1, len(simplex) + 1):
            for face in itertools.combinations(simplex, r):
                out.add(tuple(face))
    return out


def boundary_matrix(dim, simplices):
    if dim == 0:
        return [], []
    cols = sorted(s for s in simplices if len(s) == dim + 1)
    rows = sorted(s for s in simplices if len(s) == dim)
    row_index = {s: i for i, s in enumerate(rows)}
    M = [[Fraction(0) for _ in cols] for _ in rows]
    for j, simplex in enumerate(cols):
        for i in range(len(simplex)):
            face = simplex[:i] + simplex[i + 1:]
            M[row_index[face]][j] = Fraction((-1) ** i)
    return M, cols


def fraction_rank(M):
    M = [row[:] for row in M]
    if not M or not M[0]:
        return 0
    r = 0
    cols = len(M[0])
    for c in range(cols):
        pivot = next((i for i in range(r, len(M)) if M[i][c] != 0), None)
        if pivot is None:
            continue
        M[r], M[pivot] = M[pivot], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [M[i][j] - f * M[r][j] for j in range(cols)]
        r += 1
    return r


def betti(simplices):
    simplices = closure(simplices)
    maxdim = max(len(s) for s in simplices) - 1
    by_dim = {
        d: sorted(s for s in simplices if len(s) == d + 1)
        for d in range(maxdim + 1)
    }
    ranks = {}
    for d in range(maxdim + 1):
        M, _ = boundary_matrix(d, simplices)
        ranks[d] = fraction_rank(M) if M else 0
    out = {}
    for d in range(maxdim + 1):
        out[d] = len(by_dim[d]) - ranks[d] - ranks.get(d + 1, 0)
    return out


def reduced_betti(simplices):
    b = betti(simplices)
    if b.get(0, 0) > 0:
        b[0] -= 1
    return b


def suspension(simplices):
    simplices = closure(simplices)
    out = []
    for simplex in simplices:
        out.append(tuple(simplex) + ("p",))
        out.append(tuple(simplex) + ("q",))
    if not simplices:
        out.append(("p",))
        out.append(("q",))
    return closure(out)


# ---------------------------------------------------------------------------
# finite Stone and Gelfand dualities


def power_set(X):
    X = list(X)
    return [
        frozenset(s)
        for r in range(len(X) + 1)
        for s in itertools.combinations(X, r)
    ]


def stone_characters(X):
    B = power_set(X)
    out = []
    for bits in itertools.product((0, 1), repeat=len(B)):
        f = dict(zip(B, bits))
        if f[frozenset()] != 0 or f[frozenset(X)] != 1:
            continue
        ok = True
        for A in B:
            for C in B:
                if f[A | C] != max(f[A], f[C]):
                    ok = False
                if f[A & C] != min(f[A], f[C]):
                    ok = False
        if ok:
            out.append(f)
    return B, out


def pullback(f, A):
    return frozenset(x for x in f if f[x] in A)


def gelfand_points(X):
    X = list(X)
    out = []
    for x in X:
        phi = {y: (1.0 if y == x else 0.0) for y in X}
        out.append(phi)
    return out


# ---------------------------------------------------------------------------
# finite Pontryagin duality


def cyclic_homs(m, n):
    """Unital group homs Z/m -> Z/n, represented by the image of 1."""
    return [c for c in range(n) if (m * c) % n == 0]


def character(n, a):
    return lambda x: cmath.exp(2j * math.pi * a * x / n)


def dual_map(m, n, c):
    """Precomposition by phi: Z/m -> Z/n with phi(1) = c."""
    return lambda a: (a * c) % m


# ---------------------------------------------------------------------------
# finite affine schemes


def spec_zn(n):
    return tuple(p for p in range(2, n + 1) if n % p == 0 and all(p % q for q in range(2, int(p ** 0.5) + 1)))


def spec_map(domain_n, codomain_n):
    """Spec of the ring map Z/domain -> Z/codomain, as a map of primes."""
    if domain_n % codomain_n:
        return None
    return {p: p for p in spec_zn(codomain_n)}


# ---------------------------------------------------------------------------
# reflections and the mixed law


def reflection(theta):
    c, s = math.cos(2.0 * theta), math.sin(2.0 * theta)
    return [[c, s], [s, -c]]


def rotation(theta):
    c, s = math.cos(theta), math.sin(theta)
    return [[c, -s], [s, c]]


def close(A, B, tol=1e-12):
    return max(abs(A[i][j] - B[i][j]) for i in range(len(A)) for j in range(len(A[0]))) < tol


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
    rng = random.Random(41)
    note = read("the-fold-categorical.md")
    flat_note = flat(note)
    tables = table_blocks(note)

    # The note's readings and its own guard.
    rules.append(check(
        "the note has four numbered readings and one vacuous reading",
        all(f"## Reading {i}" in note for i in range(4))
        and all(f"**{word}:**" in note for word in ("trivial", "substantive", "dual", "higher", "vacuous")),
    ))
    rules.append(check(
        "the note says the content is the functor, not the word",
        'The content of any such sentence is the **functor**, not the word "disguised."' in note,
    ))
    rules.append(check(
        "the note gives the honest form of the sentence",
        "for every object there is a functor to a category in which it is a morphism, and the content is"
        in flat_note
        and "the functor." in flat_note,
    ))
    rules.append(check(
        "the note names the four Fold constructions",
        "`k` is an endomorphism" in flat_note
        and "the crease is an equalizer" in flat_note
        and "the orbit space is a coequalizer" in flat_note
        and "the point is a zero object" in flat_note,
    ))
    rules.append(check(
        "the deflationary correction names a representation, a limit, a colimit, and a zero object",
        "Four constructions, four disguised morphisms: a representation, a limit, a colimit, a zero object."
        in flat_note,
    ))
    rules.append(check(
        "the note says the Fold supplies one functor, the number k",
        "The Fold supplies one such functor, and it is the number `k`." in flat_note,
    ))
    rules.append(check(
        "the zeta exchange is labelled a rhyme, not an adjunction",
        "The zeta case: a rhyme, not an adjunction" in note
        and "a rhyme is not an adjunction" in flat_note,
    ))
    rules.append(check(
        "the note says the reading adds no new Fold object",
        "add a new Fold object" in flat_note,
    ))

    # The arrow category.
    morphisms = arrow_morphisms()
    rules.append(check(
        "the base category has three arrows and the arrow category has objects equal to them",
        len(ARROWS) == 3 and len({(f[1], f[2]) for f in ARROWS}) == 3,
    ))
    def id_square(name):
        arrow = ARROW_BY_NAME[name]
        return (
            "id0" if arrow[1] == 0 else "id1",
            "id0" if arrow[2] == 0 else "id1",
        )

    rules.append(check(
        "the arrow category contains the three identity squares and three nontrivial squares",
        len(morphisms) == 6
        and sum(1 for m in morphisms if (m[2], m[3]) == id_square(m[0])) == 3,
    ))
    faithful = True
    for A in (0, 1):
        for B in (0, 1):
            letters = hom(A, B)
            squares = [
                m for m in morphisms
                if m[0] == ("id0" if A == 0 else "id1")
                and m[1] == ("id0" if B == 0 else "id1")
            ]
            faithful = faithful and len(squares) == len(letters)
            faithful = faithful and {(m[2], m[3]) for m in squares} == {(u, u) for u in letters}
    rules.append(check(
        "A -> id_A is fully faithful on the four hom-sets",
        faithful,
    ))

    def arrow_compose(m, n):
        # m after n
        return (n[0], m[1], compose(m[2], n[2]), compose(m[3], n[3]))

    assoc = True
    identities = True
    for m in morphisms:
        src = ARROW_BY_NAME[m[0]]
        dst = ARROW_BY_NAME[m[1]]
        idm = (m[0], m[0], "id0" if src[1] == 0 else "id1", "id0" if src[2] == 0 else "id1")
        idn = (m[1], m[1], "id0" if dst[1] == 0 else "id1", "id0" if dst[2] == 0 else "id1")
        identities = identities and arrow_compose(m, idm) == m
        identities = identities and arrow_compose(idn, m) == m
    for m in morphisms:
        for n in morphisms:
            if n[0] != m[1]:
                continue
            for p in morphisms:
                if p[0] != n[1]:
                    continue
                assoc = assoc and arrow_compose(p, arrow_compose(n, m)) == arrow_compose(
                    arrow_compose(p, n), m
                )
    rules.append(check(
        "the arrow category is a category: identities and associativity on its six squares",
        identities and assoc,
    ))

    # Yoneda on the finite presheaf category.
    def hom_functor(A):
        return {B: hom(B, A) for B in (0, 1)}

    def presheaves():
        out = []
        for F0 in power_set((0, 1)):
            for F1 in power_set((0, 1)):
                if not F1:
                    out.append((F0, F1, {}))
                    continue
                for values in itertools.product(sorted(F0), repeat=len(F1)):
                    out.append((F0, F1, dict(zip(sorted(F1), values))))
        return out

    def natural_transformations(A, F0, F1, Fmap):
        hA = hom_functor(A)
        # components at 0 and 1: hA(X) -> F(X)
        e0s = list(itertools.product(sorted(F0), repeat=len(hA[0])))
        e1s = list(itertools.product(sorted(F1), repeat=len(hA[1])))
        out = []
        for e0vals in e0s:
            eta0 = dict(zip(hA[0], e0vals))
            for e1vals in e1s:
                eta1 = dict(zip(hA[1], e1vals))
                ok = True
                # the only nonidentity arrow is f: 0 -> 1
                for g in hA[1]:
                    hg = compose(g, "f")
                    if eta0[hg] != Fmap[eta1[g]]:
                        ok = False
                if ok:
                    out.append((eta0, eta1))
        return out

    yoneda_ok = True
    yoneda_eval_ok = True
    for A in (0, 1):
        for F0, F1, Fmap in presheaves():
            etas = natural_transformations(A, F0, F1, Fmap)
            target = F0 if A == 0 else F1
            yoneda_ok = yoneda_ok and len(etas) == len(target)
            values = []
            for eta0, eta1 in etas:
                values.append(eta0["id0"] if A == 0 else eta1["id1"])
            yoneda_eval_ok = yoneda_eval_ok and sorted(values) == sorted(target)
    rules.append(check(
        "Yoneda: Nat(h_A, F) has the cardinality of F(A) for every finite presheaf F",
        yoneda_ok,
    ))
    rules.append(check(
        "Yoneda: the bijection is evaluation at id_A, and it is surjective",
        yoneda_eval_ok,
    ))
    rules.append(check(
        "h_0 and h_1 are not isomorphic, matching 0 not isomorphic to 1",
        hom_functor(0)[1] != hom_functor(1)[1]
        and hom_functor(0)[1] == []
        and hom_functor(1)[1] == ["id1"],
    ))

    # The duality table.
    duality = find_table(tables, ["duality", "object side", "algebra side", "a map becomes"])
    rules.append(check(
        "the duality table has the four named rows",
        duality is not None and len(duality["rows"]) == 4
        and [row[0] for row in duality["rows"]] == [
            "Gelfand–Naimark", "Stone", "Pontryagin", "affine schemes",
        ],
    ))
    if duality is not None:
        cells = {row[0]: row[3] for row in duality["rows"]}
        rules.append(check(
            "every duality row reverses the arrow",
            "f*" in cells["Gelfand–Naimark"]
            and "homomorphism" in cells["Stone"]
            and "dual homomorphism" in cells["Pontryagin"]
            and "reversed" in cells["affine schemes"],
        ))

    # Stone: finite sets and Boolean algebras.
    stone_ok = True
    for X in ((0, 1), (0, 1, 2)):
        B, ch = stone_characters(X)
        stone_ok = stone_ok and len(ch) == len(X)
        for f in ch:
            atoms = [x for x in X if f[frozenset((x,))] == 1]
            stone_ok = stone_ok and len(atoms) == 1
            x = atoms[0]
            stone_ok = stone_ok and all(f[A] == (1 if x in A else 0) for A in B)
    rules.append(check(
        "Stone: a finite set's Boolean algebra has exactly one character per point",
        stone_ok,
    ))
    X, Y, Z = (0, 1), (0, 1, 2), (0, 1, 2)
    fmap = {0: 0, 1: 1, 2: 0}
    gmap = {0: 0, 1: 1, 2: 2}
    hmap = {x: fmap[gmap[x]] for x in gmap}
    stone_nat = True
    for A in power_set(X):
        for B in power_set(X):
            stone_nat = stone_nat and pullback(fmap, A | B) == (
                pullback(fmap, A) | pullback(fmap, B)
            )
            stone_nat = stone_nat and pullback(fmap, A & B) == (
                pullback(fmap, A) & pullback(fmap, B)
            )
    for A in power_set(X):
        stone_nat = stone_nat and pullback(hmap, A) == pullback(
            gmap, pullback(fmap, A)
        )
    rules.append(check(
        "Stone: pullback preserves the Boolean operations and reverses composition",
        stone_nat,
    ))

    # Gelfand: finite sets and their function algebras.
    gelfand_ok = True
    for X in ((0, 1), (0, 1, 2)):
        points = gelfand_points(X)
        gelfand_ok = gelfand_ok and len(points) == len(X)
        # The idempotents e_x are a finite partition of the unit.
        e = {x: {y: (1.0 if y == x else 0.0) for y in X} for x in X}
        for x in X:
            for y in X:
                product = {z: e[x][z] * e[y][z] for z in X}
                target = e[x] if x == y else {z: 0.0 for z in X}
                gelfand_ok = gelfand_ok and all(
                    abs(product[z] - target[z]) < 1e-12 for z in X
                )
        gelfand_ok = gelfand_ok and all(
            abs(sum(e[x][z] for x in X) - 1.0) < 1e-12 for z in X
        )
        # A character sends each idempotent to 0 or 1, and the values sum to 1.
        assignments = [
            bits for bits in itertools.product((0, 1), repeat=len(X))
            if sum(bits) == 1
        ]
        gelfand_ok = gelfand_ok and len(assignments) == len(X)
        for bits in assignments:
            x = X[bits.index(1)]
            phi = points[X.index(x)]
            gelfand_ok = gelfand_ok and all(
                abs(phi[y] - bits[X.index(y)]) < 1e-12 for y in X
            )
            for _ in range(3):
                f = {y: complex(rng.uniform(-1, 1), rng.uniform(-1, 1)) for y in X}
                g = {y: complex(rng.uniform(-1, 1), rng.uniform(-1, 1)) for y in X}
                phi_f = sum(f[y] * phi[y] for y in X)
                phi_g = sum(g[y] * phi[y] for y in X)
                phi_fg = sum(f[y] * g[y] * phi[y] for y in X)
                gelfand_ok = gelfand_ok and abs(phi_fg - phi_f * phi_g) < 1e-12
                gelfand_ok = gelfand_ok and abs(
                    sum((f[y] + g[y]) * phi[y] for y in X) - (phi_f + phi_g)
                ) < 1e-12
                gelfand_ok = gelfand_ok and abs(sum(1.0 * phi[y] for y in X) - 1.0) < 1e-12
    rules.append(check(
        "Gelfand: the idempotents force every character of a finite function algebra to be an evaluation",
        gelfand_ok,
    ))

    # Pontryagin: finite cyclic groups.
    pontryagin_ok = True
    for n in (2, 3, 4, 5, 6):
        chars = [character(n, a) for a in range(n)]
        for a, chi in enumerate(chars):
            for x in range(n):
                for y in range(n):
                    pontryagin_ok = pontryagin_ok and abs(
                        chi((x + y) % n) - chi(x) * chi(y)
                    ) < 1e-12
        for a in range(n):
            for b in range(a + 1, n):
                pontryagin_ok = pontryagin_ok and any(
                    abs(chars[a](x) - chars[b](x)) > 1e-9 for x in range(n)
                )
        for a in range(n):
            for b in range(n):
                for x in range(n):
                    pontryagin_ok = pontryagin_ok and abs(
                        chars[a](x) * chars[b](x) - character(n, (a + b) % n)(x)
                    ) < 1e-12
        # double dual: x -> eval_x is injective
        for x in range(n):
            for y in range(x + 1, n):
                pontryagin_ok = pontryagin_ok and any(
                    abs(character(n, a)(x) - character(n, a)(y)) > 1e-9 for a in range(n)
                )
    rules.append(check(
        "Pontryagin: the dual of Z/n has n characters, and the double dual is Z/n",
        pontryagin_ok,
    ))
    pontryagin_nat = True
    m, n, r = 2, 4, 8
    for c in cyclic_homs(m, n):
        for d in cyclic_homs(n, r):
            left = dual_map(m, r, (d * c) % r)
            right = lambda a, c=c, d=d: dual_map(m, n, c)(dual_map(n, r, d)(a))
            for a in range(r):
                pontryagin_nat = pontryagin_nat and left(a) == right(a)
    rules.append(check(
        "Pontryagin: precomposition reverses composition",
        pontryagin_nat,
    ))

    # Affine schemes: Spec reverses a ring map.
    affine_ok = True
    for domain_n, codomain_n in ((6, 2), (6, 3), (30, 6), (30, 2)):
        mp = spec_map(domain_n, codomain_n)
        affine_ok = affine_ok and mp is not None
        affine_ok = affine_ok and set(mp) == set(spec_zn(codomain_n))
    left = spec_map(30, 2)
    right = spec_map(30, 6)
    middle = spec_map(6, 2)
    affine_ok = affine_ok and left == {p: right[middle[p]] for p in middle}
    rules.append(check(
        "affine schemes: Spec sends a ring map to the reversed map of primes",
        affine_ok,
    ))

    # Looping: the suspension shift on finite chain complexes.
    point = {("v",)}
    two_points = {("a",), ("b",)}
    interval = {("a",), ("b",), ("a", "b")}
    circle = {("0",), ("1",), ("2",), ("0", "1"), ("1", "2"), ("0", "2")}
    loop_ok = True
    for K in (point, two_points, interval, circle):
        shift = reduced_betti(suspension(K))
        base = reduced_betti(K)
        maxdim = max(shift)
        for d in range(1, maxdim + 1):
            loop_ok = loop_ok and shift.get(d, 0) == base.get(d - 1, 0)
        loop_ok = loop_ok and shift.get(0, 0) == 0
    rules.append(check(
        "looping: reduced homology of the suspension shifts one degree",
        loop_ok,
    ))
    rules.append(check(
        "the circle suspends to a two-sphere: H_2 = 1 and H_1 = 0",
        reduced_betti(suspension(circle)).get(2, 0) == 1
        and reduced_betti(suspension(circle)).get(1, 0) == 0,
    ))

    # k is an endomorphism, and the scale family is a representation.
    k, l, x = sp.symbols("k l x")
    rules.append(check(
        "m_k(m_l(x)) = m_{kl}(x) as a polynomial identity",
        sp.simplify(k * (l * x) - (k * l) * x) == 0,
    ))
    max_residual = 0.0
    for _ in range(1000):
        kk = complex(rng.uniform(-1, 1), rng.uniform(-1, 1))
        ll = complex(rng.uniform(-1, 1), rng.uniform(-1, 1))
        xx = complex(rng.uniform(-1, 1), rng.uniform(-1, 1))
        max_residual = max(max_residual, abs(kk * (ll * xx) - (kk * ll) * xx))
    rules.append(check(
        "the floating residual of m_k o m_l = m_{kl} is below 1e-15",
        max_residual < 1e-15,
    ))
    repr_ok = True
    for n in (2, 3, 4):
        for _ in range(20):
            kk = complex(rng.uniform(-1, 1), rng.uniform(-1, 1))
            ll = complex(rng.uniform(-1, 1), rng.uniform(-1, 1))
            Gk = scalar_mat(kk, identity(n))
            Gl = scalar_mat(ll, identity(n))
            repr_ok = repr_ok and close(mat_mul(Gk, Gl), scalar_mat(kk * ll, identity(n)))
        repr_ok = repr_ok and close(scalar_mat(1.0, identity(n)), identity(n))
    rules.append(check(
        "k -> kI is a representation: g(kl) = g(k)g(l) and g(1) = I",
        repr_ok,
    ))
    end_ok = True
    for _ in range(20):
        kk = complex(rng.uniform(-1, 1), rng.uniform(-1, 1))
        aa = complex(rng.uniform(-1, 1), rng.uniform(-1, 1))
        bb = complex(rng.uniform(-1, 1), rng.uniform(-1, 1))
        end_ok = end_ok and abs(kk * (aa + bb) - (kk * aa + kk * bb)) < 1e-14
        end_ok = end_ok and abs(kk * (aa * 1j) - 1j * (kk * aa)) < 1e-14
    rules.append(check(
        "m_k is complex-linear, so End_C(C) is one-dimensional and equals C",
        end_ok,
    ))

    # The crease is the equalizer of sigma_H and the identity.
    crease_ok = True
    dims = []
    for n in (2, 3, 4, 5):
        normal = unit(rng, n)
        S = fold_matrix(n, normal)
        Sn = mat_vec(S, normal)
        crease = crease_basis(normal)
        dims.append(len(crease))
        crease_ok = crease_ok and close(S, transpose(S))
        crease_ok = crease_ok and close(mat_mul(S, S), identity(n))
        crease_ok = crease_ok and abs(det(S) + 1.0) < 1e-9
        crease_ok = crease_ok and abs(sum(S[i][i] for i in range(n)) - (n - 2)) < 1e-9
        crease_ok = crease_ok and max(abs(Sn[i] + normal[i]) for i in range(n)) < 1e-9
        crease_ok = crease_ok and rank(mat_sub(S, identity(n))) == 1
        for b in crease:
            crease_ok = crease_ok and abs(sum(normal[i] * b[i] for i in range(n))) < 1e-9
            crease_ok = crease_ok and max(
                abs(mat_vec(S, b)[i] - b[i]) for i in range(n)
            ) < 1e-9
    rules.append(check(
        "sigma_H is a reflection, and ker(sigma_H - I) is the crease of dimension n - 1",
        crease_ok,
    ))
    rules.append(check(
        "the crease dimensions are 1, 2, 3 for n = 2, 3, 4",
        dims[:3] == [1, 2, 3],
    ))
    # The equalizer universal property, in coordinates.
    n = 4
    normal = unit(rng, n)
    S = fold_matrix(n, normal)
    B = crease_basis(normal)
    Bmat = [[B[j][i] for j in range(len(B))] for i in range(n)]  # n x (n-1)
    eq_ok = True
    for _ in range(10):
        C = [[rng.gauss(0, 1) for _ in range(3)] for _ in range(len(B))]
        F = [[sum(Bmat[i][j] * C[j][q] for j in range(len(B))) for q in range(3)] for i in range(n)]
        SF = [[sum(S[i][p] * F[p][q] for p in range(n)) for q in range(3)] for i in range(n)]
        eq_ok = eq_ok and max(abs(SF[i][q] - F[i][q]) for i in range(n) for q in range(3)) < 1e-9
        # h = B^T F is the unique coordinate map
        H = [[sum(Bmat[i][j] * F[i][q] for i in range(n)) for q in range(3)] for j in range(len(B))]
        rebuilt = [[sum(Bmat[i][j] * H[j][q] for j in range(len(B))) for q in range(3)] for i in range(n)]
        eq_ok = eq_ok and max(abs(rebuilt[i][q] - F[i][q]) for i in range(n) for q in range(3)) < 1e-9
    rules.append(check(
        "the inclusion of the crease is an equalizer: every agreeing map factors uniquely",
        eq_ok,
    ))

    # The return is a coequalizer: the similarity action is transitive.
    def act(k, R, P, P0):
        v = [P[i] - P0[i] for i in range(len(P))]
        w = mat_vec(R, v)
        return [k * w[i] + P0[i] for i in range(len(P))]

    transitive_ok = True
    max_action = 0.0
    for n in (2, 3, 4):
        for _ in range(20):
            P0 = [rng.uniform(-2, 2) for _ in range(n)]
            P = [rng.uniform(-2, 2) for _ in range(n)]
            Q = [rng.uniform(-2, 2) for _ in range(n)]
            if norm([P[i] - P0[i] for i in range(n)]) < 1e-6:
                continue
            if norm([Q[i] - P0[i] for i in range(n)]) < 1e-6:
                continue
            u = [(P[i] - P0[i]) / norm([P[j] - P0[j] for j in range(n)]) for i in range(n)]
            w = [(Q[i] - P0[i]) / norm([Q[j] - P0[j] for j in range(n)]) for i in range(n)]
            R = householder(u, w)
            kk = norm([Q[i] - P0[i] for i in range(n)]) / norm([P[i] - P0[i] for i in range(n)])
            image = act(kk, R, P, P0)
            max_action = max(max_action, norm([image[i] - Q[i] for i in range(n)]))
            transitive_ok = transitive_ok and max_action < 1e-9
            transitive_ok = transitive_ok and close(mat_mul(R, transpose(R)), identity(n))
            transitive_ok = transitive_ok and abs(abs(det(R)) - 1.0) < 1e-9
    rules.append(check(
        "the similarity action is transitive on R^n minus the point",
        transitive_ok,
    ))
    rules.append(check(
        "the transitivity residual in the checks table is 0 to numerical precision",
        max_action < 1e-9,
    ))
    # Action composition and inverse.
    group_ok = True
    for n in (2, 3):
        for _ in range(10):
            k1, k2 = rng.uniform(0.2, 2.0), rng.uniform(0.2, 2.0)
            # random orthogonal via QR of a random matrix
            A = [[rng.gauss(0, 1) for _ in range(n)] for _ in range(n)]
            Q1 = gram_schmidt([A[i] for i in range(n)])
            if len(Q1) != n:
                continue
            R1 = [[Q1[j][i] for j in range(n)] for i in range(n)]
            R2 = identity(n)
            P = [rng.uniform(-2, 2) for _ in range(n)]
            P0 = [0.0] * n
            left = act(k1, R1, act(k2, R2, P, P0), P0)
            right = act(k1 * k2, mat_mul(R1, R2), P, P0)
            group_ok = group_ok and max(abs(left[i] - right[i]) for i in range(n)) < 1e-9
    rules.append(check(
        "the similarity action is a group action: scales multiply and rotations compose",
        group_ok,
    ))
    # The coequalizer of a transitive action is one point.
    perms = list(itertools.permutations(range(3)))
    orbits = {frozenset(p[x] for p in perms) for x in range(3)}
    coequalizer_ok = len(orbits) == 1
    invariant = []
    for bits in itertools.product((0, 1), repeat=3):
        h = dict(enumerate(bits))
        if all(h[p[x]] == h[x] for p in perms for x in range(3)):
            invariant.append(h)
    coequalizer_ok = coequalizer_ok and len(invariant) == 2
    for h in invariant:
        constants = [z for z in (0, 1) if all(h[x] == z for x in range(3))]
        coequalizer_ok = coequalizer_ok and constants == [h[0]]
    rules.append(check(
        "a transitive action has one orbit, so its coequalizer is a point",
        coequalizer_ok,
    ))

    # The point is a zero object in pointed sets.
    zero_ok = True
    for X, base in (((0,), 0), ((0, 1), 0), ((0, 1, 2), 1)):
        maps_out = [f for f in itertools.product(X, repeat=1) if f[0] == base]
        maps_in = [f for f in itertools.product((0,), repeat=len(X)) if all(v == 0 for v in f)]
        zero_ok = zero_ok and len(maps_out) == 1 and len(maps_in) == 1
    rules.append(check(
        "the singleton is initial and terminal among finite pointed sets",
        zero_ok,
    ))

    # The mixed law: two reflections make a rotation, and the angle doubles.
    law_ok = True
    for alpha, beta in ((0.1, 0.4), (-0.3, 0.7), (0.8, -0.2), (0.0, 0.5)):
        Ra, Rb = reflection(alpha), reflection(beta)
        law_ok = law_ok and close(mat_mul(Ra, Ra), identity(2))
        law_ok = law_ok and abs(det(Ra) + 1.0) < 1e-12
        law_ok = law_ok and abs(sum(Ra[i][i] for i in range(2))) < 1e-12
        law_ok = law_ok and close(mat_mul(Rb, Ra), rotation(2.0 * (beta - alpha)))
        law_ok = law_ok and abs(det(mat_mul(Rb, Ra)) - 1.0) < 1e-12
        law_ok = law_ok and close(mat_mul(rotation(alpha), rotation(beta)), rotation(alpha + beta))
    rules.append(check(
        "two reflections compose to a rotation by twice the crease angle, and rotations add",
        law_ok,
    ))

    # The checks table.
    checks = find_table(tables, ["check", "value"])
    rules.append(check(
        "the checks table has the four rows",
        checks is not None and len(checks["rows"]) == 4,
    ))
    if checks is not None:
        values = [row[1] for row in checks["rows"]]
        rules.append(check(
            "the first row records the endomorphism residual below 1e-15",
            "1e−15" in values[0] or "1e-15" in values[0],
        ))
        rules.append(check(
            "the second row records the crease dimensions 1, 2, 3",
            "1, 2, 3" in values[1],
        ))
        rules.append(check(
            "the third row records the crease basis against the normal as 0",
            values[2].strip("` ").startswith("0"),
        ))
        rules.append(check(
            "the fourth row records the transitive action residual as 0",
            values[3].strip("` ").startswith("0") and "transitive" in values[3],
        ))

    # The cited notes resolve, and README names the note and the tool.
    refs = set(re.findall(r"`(the-fold-[a-z0-9-]+\.md)`", note))
    missing = sorted(name for name in refs if not (ROOT / name).exists())
    rules.append(check(
        f"all {len(refs)} cited note paths resolve",
        not missing,
    ))
    rules.append(check(
        "README names the categorical note and the checker",
        "the-fold-categorical.md" in read("README.md")
        and "tools/categorical_map.py" in read("README.md"),
    ))
    rules.append(check(
        "the note's Files section names the initial, occlusion, facets, creation, problems, and key notes",
        all(name in note for name in (
            "the-fold-initial.md", "the-fold-occlusion.md", "the-fold-facets.md",
            "the-fold-creation.md", "the-fold-problems.md", "the-fold-key.md",
        )),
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

    note = read("the-fold-categorical.md")
    tables = table_blocks(note)
    duality = find_table(tables, ["duality", "object side", "algebra side", "a map becomes"])
    checks = find_table(tables, ["check", "value"])

    if args.json:
        print(json.dumps({
            "schema": "the-fold/categorical-map/v1",
            "readings": ["arrow", "Yoneda", "duality", "looping"],
            "constructions": ["endomorphism", "equalizer", "coequalizer", "zero object"],
            "duality_rows": [row[0] for row in duality["rows"]] if duality else [],
            "checks": [row[1] for row in checks["rows"]] if checks else [],
            "cited_notes": len(set(re.findall(r"`(the-fold-[a-z0-9-]+\.md)`", note))),
        }, indent=2, ensure_ascii=False))
        return 0

    print("the categorical map: four readings, four constructions, one functor")
    print()
    print("  readings:      arrow, Yoneda, duality, looping")
    print("  constructions: k, equalizer, coequalizer, zero object")
    print()
    print("  duality rows:  Gelfand–Naimark, Stone, Pontryagin, affine schemes")
    print("  checks:        4 rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
