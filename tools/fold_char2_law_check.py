#!/usr/bin/env python3
"""Check the stated formulas of UF-037, UF-038 and UF-042 by substitution.

The notes state a composition law in coordinates.  This script rebuilds each
element as an automorphism of ``k[x,z]/(x^4,z^2)``, composes by substitution,
and compares the result with the formula the note prints.  It needs no
package beyond the standard library: the field is GF(4), built below, so the
graded parameters of UF-042 can take values other than zero and one.

Composition is written left to right, as in the notes: ``p q`` applies ``p``
first and ``q`` second, which is ``q . p`` in function notation.  The script
reports which side of each identity fails, so a swapped term is visible.

Run from the repository root:

    python3 tools/fold_char2_law_check.py

Exit status is 1 if any stated formula differs from the computed one.
"""

from __future__ import annotations

from itertools import product as tuples

# -----------------------------------------------------------------GF(4)
# Elements are 0, 1, 2, 3 as bit pairs a0 + a1*w with w^2 = w + 1.


def f_add(a: int, b: int) -> int:
    return a ^ b


def f_mul(a: int, b: int) -> int:
    if a == 0 or b == 0:
        return 0
    a0, a1 = a & 1, a >> 1
    b0, b1 = b & 1, b >> 1
    c0 = a0 * b0 + a1 * b1
    c1 = a0 * b1 + a1 * b0 + a1 * b1
    return (c0 & 1) | ((c1 & 1) << 1)


def f_inv(a: int) -> int:
    for b in (1, 2, 3):
        if f_mul(a, b) == 1:
            return b
    raise ValueError(f"{a} has no inverse")


ONE = 1
F2 = (0, 1)
F4_NONZERO = (1, 2, 3)

# ------------------------------------------------------------------ ring
# A polynomial is a dict {(i, j): coefficient} for x^i z^j, with x^4 = 0.

Poly = dict[tuple[int, int], int]


def padd(p: Poly, q: Poly) -> Poly:
    out = dict(p)
    for key, value in q.items():
        total = f_add(out.get(key, 0), value)
        if total:
            out[key] = total
        else:
            out.pop(key, None)
    return out


def pscale(c: int, p: Poly) -> Poly:
    if c == 0:
        return {}
    return {key: f_mul(c, value) for key, value in p.items() if value}


def pmul(p: Poly, q: Poly) -> Poly:
    out: Poly = {}
    for (i1, j1), c1 in p.items():
        for (i2, j2), c2 in q.items():
            i, j = i1 + i2, j1 + j2
            if i >= 4 or j >= 2:  # x^4 = 0 and z^2 = 0
                continue
            total = f_add(out.get((i, j), 0), f_mul(c1, c2))
            if total:
                out[(i, j)] = total
            else:
                out.pop((i, j), None)
    return out


def ppow(p: Poly, n: int) -> Poly:
    out: Poly = {(0, 0): ONE}
    for _ in range(n):
        out = pmul(out, p)
    return out


def substitute(outer: tuple[Poly, Poly], inner: tuple[Poly, Poly]):
    """Return outer . inner: the map that applies inner first."""
    ix, iz = inner
    result = []
    for polynomial in outer:
        total: Poly = {}
        for (i, j), coefficient in polynomial.items():
            term = pmul(ppow(ix, i), ppow(iz, j))
            total = padd(total, pscale(coefficient, term))
        result.append({k: v for k, v in total.items() if v})
    return (result[0], result[1])


def apply_first(*elements):
    """Left to right: e1 e2 e3 applies e1 first, then e2, then e3."""
    out = elements[0]
    for element in elements[1:]:
        out = substitute(element, out)
    return out


IDENTITY = ({(1, 0): ONE}, {(0, 1): ONE})


def same(g, h) -> bool:
    return g[0] == h[0] and g[1] == h[1]


# ------------------------------------------------------- UF-037 / UF-038: N
# (A, B, C, D, E, G, I, J) with
#   X = x + A x^2 + B x^3 + C xz + D x^2 z + E x^3 z
#   Z = z + G x^3 + A xz + I x^2 z + J x^3 z


def n_aut(p) -> tuple[Poly, Poly]:
    a, b, c, d, e, g, i, j = p
    x = padd({(1, 0): ONE},
             {(2, 0): a, (3, 0): b, (1, 1): c, (2, 1): d, (3, 1): e})
    z = padd({(0, 1): ONE}, {(3, 0): g, (1, 1): a, (2, 1): i, (3, 1): j})
    return ({k: v for k, v in x.items() if v}, {k: v for k, v in z.items() if v})


def n_coords(g) -> tuple[int, ...]:
    x, z = g
    return (
        x.get((2, 0), 0), x.get((3, 0), 0), x.get((1, 1), 0),
        x.get((2, 1), 0), x.get((3, 1), 0),
        z.get((3, 0), 0), z.get((2, 1), 0), z.get((3, 1), 0),
    )


def n_law_note(p, q) -> tuple[int, ...]:
    """The composition law as UF-038 prints it."""
    a, b, c, d, e, g, i, j = p
    a2, b2, c2, d2, e2, g2, i2, j2 = q
    return (
        f_add(a, a2), f_add(b, b2), f_add(c, c2), f_add(d, d2),
        # E' = E + e + A^2 c + A d + B c + C b + I c
        f_add(f_add(f_add(f_add(f_add(f_add(e, e2), f_mul(f_mul(a, a), c2)),
                                f_mul(a, d2)), f_mul(b, c2)), f_mul(c, b2)),
                    f_mul(i, c2)),
        f_add(g, g2), f_add(i, i2),
        # J' = J + j + A^2 a + A i + B a + C g + I a
        f_add(f_add(f_add(f_add(f_add(f_add(j, j2), f_mul(f_mul(a, a), a2)),
                                f_mul(a, i2)), f_mul(b, a2)), f_mul(c, g2)),
                    f_mul(i, a2)),
    )


def n_inv_note(p) -> tuple[int, ...]:
    """The inverse as UF-038 prints it."""
    a, b, c, d, e, g, i, j = p
    return (
        a, b, c, d,
        # E^-1 = E + A^2 C + A D + I C
        f_add(f_add(f_add(e, f_mul(f_mul(a, a), c)), f_mul(a, d)), f_mul(i, c)),
        g, i,
        # J^-1 = J + A^3 + B A + C G
        f_add(f_add(f_add(j, f_mul(f_mul(a, a), a)), f_mul(b, a)), f_mul(c, g)),
    )


# --------------------------------------------------------- UF-037: H (ten)
# (A, B, C, D, E, F, G, H, I, J); N sits inside H with F = 0 and H = A.


def h_aut(p) -> tuple[Poly, Poly]:
    a, b, c, d, e, f, g, h, i, j = p
    x = padd({(1, 0): ONE},
             {(2, 0): a, (3, 0): b, (1, 1): c, (2, 1): d, (3, 1): e})
    z = padd({(0, 1): ONE},
             {(2, 0): f, (3, 0): g, (1, 1): h, (2, 1): i, (3, 1): j})
    return ({k: v for k, v in x.items() if v}, {k: v for k, v in z.items() if v})


def h_coords(g) -> tuple[int, ...]:
    x, z = g
    return (
        x.get((2, 0), 0), x.get((3, 0), 0), x.get((1, 1), 0),
        x.get((2, 1), 0), x.get((3, 1), 0),
        z.get((2, 0), 0), z.get((3, 0), 0), z.get((1, 1), 0),
        z.get((2, 1), 0), z.get((3, 1), 0),
    )


# ------------------------------------------------------------ UF-042: B(3)
# g(a, b, d): x -> a x + b z, z -> d z, with a and d in GF(4)^*.


def b_coords(g) -> tuple[int, ...]:
    x, z = g
    return (x.get((1, 0), 0), x.get((0, 1), 0), z.get((0, 1), 0))


def b_aut(g) -> tuple[Poly, Poly]:
    a, b, d = g
    return ({(1, 0): a, (0, 1): b}, {(0, 1): d})


def b_law_note(g1, g2) -> tuple[int, ...]:
    """(a1,b1,d1)(a2,b2,d2) = (a1a2, a2 b1 + b2 d1, d1d2)."""
    a1, b1, d1 = g1
    a2, b2, d2 = g2
    return (f_mul(a1, a2), f_add(f_mul(a2, b1), f_mul(b2, d1)), f_mul(d1, d2))


def b_inv_note(g) -> tuple[int, ...]:
    a, b, d = g
    return (f_inv(a), f_mul(b, f_inv(f_mul(a, d))), f_inv(d))


def rho(a, b, d):
    """The matrix of UF-042 on (F, R) in column coordinates."""
    ai, di = f_inv(a), f_inv(d)
    return (f_mul(f_mul(a, a), di), 0, f_mul(f_mul(a, b), di), a)


def mat_mul(x, y):
    return (
        f_add(f_mul(x[0], y[0]), f_mul(x[1], y[2])),
        f_add(f_mul(x[0], y[1]), f_mul(x[1], y[3])),
        f_add(f_mul(x[2], y[0]), f_mul(x[3], y[2])),
        f_add(f_mul(x[2], y[1]), f_mul(x[3], y[3])),
    )


# ------------------------------------------------------------------ checks
failures: list[str] = []


def check(name: str, bad: int, total: int, example=None) -> None:
    if bad:
        failures.append(f"{name}: {bad} of {total} cases differ")
        if example is not None:
            print(f"  {name}: first difference {example}")
    else:
        print(f"  ok   {name} ({total} cases)")


def main() -> int:
    pairs = list(tuples(F2, repeat=8))
    print("UF-038, over GF(2), 256 elements of N")

    bad = 0
    example = None
    for p in pairs:
        for q in pairs:
            if n_law_note(p, q) != n_coords(apply_first(n_aut(p), n_aut(q))):
                bad += 1
                if example is None:
                    example = (p, q, n_coords(apply_first(n_aut(p), n_aut(q))),
                               n_law_note(p, q))
    check("composition law", bad, 65536, example)

    bad = sum(1 for p in pairs
              if n_coords(apply_first(n_aut(p), n_aut(n_inv_note(p)))) != (0,) * 8)
    bad += sum(1 for p in pairs
               if n_coords(apply_first(n_aut(n_inv_note(p)), n_aut(p))) != (0,) * 8)
    check("inverse", bad, 512)

    def lam(p):
        return p[1] ^ p[5] ^ p[6]

    bad = sum(1 for p in pairs for q in pairs
              if lam(n_law_note(p, q)) != f_add(lam(p), lam(q)))
    check("lambda = B + G + I is additive", bad, 65536)

    bad = 0
    example = None
    for p in pairs:
        for q in pairs:
            comm = n_coords(apply_first(n_aut(p), n_aut(q),
                                    n_aut(n_inv_note(p)), n_aut(n_inv_note(q))))
            a, b, c, d, e, g, i, j = p
            a2, b2, c2, d2, _, g2, i2, _ = q
            want_e = f_add(f_add(f_add(f_add(f_add(f_mul(f_mul(a, a), c2), f_mul(a, d2)),
                                              f_mul(f_mul(c, a2), a2)), f_mul(c, i2)),
                                        f_mul(d, a2)), f_mul(i, c2))
            want_j = f_add(f_add(f_add(f_add(f_add(f_mul(f_mul(a, a), a2), f_mul(f_mul(a, a2), a2)),
                                              f_mul(a, b2)), f_mul(b, a2)), f_mul(c, g2)),
                                f_mul(g, c2))
            if comm != (0, 0, 0, 0, want_e, 0, 0, want_j):
                bad += 1
                if example is None:
                    example = (p, q, comm, (0, 0, 0, 0, want_e, 0, 0, want_j))
    check("commutator is central with the stated E, J", bad, 65536, example)

    g_ex = h_aut((0, 0, 0, 0, 0, 1, 0, 0, 0, 0))   # x -> x, z -> z + x^2
    u_ex = h_aut((0, 0, 1, 0, 0, 0, 0, 0, 0, 0))   # x -> x + xz, z -> z
    conjugate = h_coords(apply_first(g_ex, u_ex, g_ex))
    print(f"       UF-037 conjugate gug^-1 = {conjugate}")
    if conjugate != (0, 1, 1, 0, 0, 0, 0, 0, 0, 0):
        failures.append(f"UF-037.1 conjugate: {conjugate}")
    if not (same(apply_first(g_ex, g_ex), IDENTITY) and same(apply_first(u_ex, u_ex), IDENTITY)):
        failures.append("UF-037.1: g or u is not an involution")
    if conjugate[1] ^ conjugate[6] ^ conjugate[8] == 0:
        failures.append("UF-037.1: the conjugate lies in U, so U is normal")
    print("  ok   UF-037.1 g, u involutions; the conjugate leaves U")

    elements = list(tuples(F2, repeat=10))
    inside_n = [e for e in elements if e[5] == 0 and e[7] == e[0]]
    bad = 0
    for p in inside_n:
        for q in inside_n:
            if h_coords(apply_first(h_aut(p), h_aut(q)))[5] != 0:
                bad += 1
    check("N = {F = 0, H = A} is closed", bad, len(inside_n) ** 2)

    bad = 0
    example = None
    for f, r in tuples(F2, repeat=2):
        section = h_aut((0, 0, 0, 0, 0, f, 0, r, 0, 0))
        inverse = h_aut((0, 0, 0, 0, 0, f, f_mul(f, r), r, f_mul(r, r),
                         f_mul(f_mul(r, r), r)))
        if not (same(apply_first(section, inverse), IDENTITY)
                and same(apply_first(inverse, section), IDENTITY)):
            bad += 1
            if example is None:
                example = (f, r, h_coords(apply_first(section, inverse)))
    check("UF-038.3 section and inverse", bad, 4, example)

    print("UF-042, over GF(4)")
    b_elements = list(tuples(F4_NONZERO, range(4), F4_NONZERO))
    bad = 0
    example = None
    for g1 in b_elements:
        for g2 in b_elements:
            got = b_coords(apply_first(b_aut(g1), b_aut(g2)))
            want = b_law_note(g1, g2)
            if got != want:
                bad += 1
                if example is None:
                    example = (g1, g2, got, want)
    check("B group law", bad, len(b_elements) ** 2, example)

    bad = 0
    for g in b_elements:
        inverse = b_aut(b_inv_note(g))
        if not (same(apply_first(b_aut(g), inverse), IDENTITY)
                and same(apply_first(inverse, b_aut(g)), IDENTITY)):
            bad += 1
    check("B inverse", bad, len(b_elements))

    bad = 0
    for g1 in b_elements:
        for g2 in b_elements:
            left = rho(*b_law_note(g1, g2))
            right = mat_mul(rho(*g1), rho(*g2))
            if left != right:
                bad += 1
    check("rho is a representation", bad, len(b_elements) ** 2)

    bad = 0
    example = None
    for g in b_elements:
        a, b, d = g
        ai, di = f_inv(a), f_inv(d)
        inverse = b_aut((ai, f_mul(b, f_inv(f_mul(a, d))), di))
        for a2, c2, f2, h2 in tuples(F2, repeat=4):
            delta = h_aut((a2, 0, c2, 0, 0, f2, 0, h2, 0, 0))
            got = h_coords(apply_first(b_aut(g), delta, inverse))
            want = (f_add(f_mul(a, a2), f_mul(f_mul(f_mul(a, b), di), f2)),
                    f_add(f_mul(d, c2), f_mul(b, h2)),
                    f_mul(f_mul(f_mul(a, a), di), f2),
                    f_mul(a, h2))
            if (got[0], got[2], got[5], got[7]) != want:
                bad += 1
                if example is None:
                    example = (g, (a2, c2, f2, h2),
                               (got[0], got[2], got[5], got[7]), want)
    check("UF-042.3 conjugation action", bad, len(b_elements) * 16, example)

    if failures:
        print(f"\n{len(failures)} failure(s)")
        for message in failures:
            print(f"  FAIL {message}")
        return 1
    print("\nall stated formulas agree with substitution")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
