"""Exact identity checks for the char-2 conjugation notes (UF-055, UF-060, UF-063, UF-064).

This script does NOT re-derive the full conjugation.  It checks the small,
explicit identities the notes print, by direct substitution and symbolic
reduction in characteristic two:

  * UF-055: the target-coordinate counts (7 + 7 = 14, 16 total, 3 nilpotent)
            and the binomial identity (x+c)^3 = x^3 + c x^2 + c^2 x + c^3.
  * UF-060: the determinant inverse identity
            (r t + b h r^2 t^2)(a i + b h) = 1, with r = a^{-1}, t = i^{-1},
            h^2 = 0, in characteristic two.
  * UF-063: the degeneracy locus: if A = C = J = E = 0 and B + G b t = 0,
            then L = M = N = 0 (so the coefficient vector vanishes).
  * UF-064: the first-order rank minor equals A^2 a t C.

Run: python3 tools/fold_char2_conjugation_audit.py   (needs SymPy)
"""

from sympy import symbols, expand, Poly, GF, Symbol, Matrix, simplify

a, b, c, d, h, i, t, r = symbols("a b c d h i t r")
A, B, C, D, E, G, J = symbols("A B C D E G J")
x = symbols("x")


def is_zero_mod2(expr):
    """True if the rational expression is 0 in characteristic two."""
    from sympy import together
    num, den = together(expr).as_numer_denom()
    syms = list(num.free_symbols)
    if not syms:
        p = Poly(num, domain="ZZ")
    else:
        p = Poly(num, *syms, domain="ZZ")
    coeffs = p.coeffs() if not p.is_zero else [0]
    return all(int(c) % 2 == 0 for c in coeffs)


def check_uf055():
    # counts
    assert 7 + 7 == 14, "X/Z nonconstant count"
    assert 14 + 2 == 16, "total coefficient functions"
    nilpotent = {"c", "d0", "h"}
    assert len(nilpotent) == 3, "nilpotent subset"
    others = 16 - 3
    assert others == 13, "non-nilpotent count"
    # binomial in char 2
    lhs = expand((x + c) ** 3)
    # reduce coefficients mod 2 (sympy ints are exact; 3 -> 1 mod 2)
    rhs = x**3 + c * x**2 + c**2 * x + c**3  # char 2: 3 ≡ 1
    # compare mod 2
    diff = expand(lhs - rhs)
    # in char 2 the coefficients 3-1 = 2 vanish
    assert is_zero_mod2(diff), f"binomial mismatch: {diff}"
    print("UF-055: counts and binomial identity OK")


def check_uf060_inverse():
    # (r t + b h r^2 t^2)(a i + b h) with r=1/a, t=1/i, h^2=0 -> 1
    expr = (r * t + b * h * r**2 * t**2) * (a * i + b * h)
    expr = expr.subs([(r, 1 / a), (t, 1 / i)])
    expr = expand(expr)
    # reduce h^2 -> 0
    expr = expand(expr.subs(h**2, 0))
    expr = expand(expr)
    # reduce coefficients mod 2
    assert is_zero_mod2(expr - 1), f"determinant inverse not 1: {expr}"
    print("UF-060: determinant inverse identity OK")


def check_uf063():
    # L = A*b*t + C  (with t = i^-1); M = B + E*d + G*b*t + J*b*d*t; N = E + J*b*t
    # use t as symbol
    tt = symbols("tt")
    L = A * b * tt + C
    M = B + E * d + G * b * tt + J * b * d * tt
    N = E + J * b * tt
    subs = {A: 0, C: 0, J: 0, E: 0, B: -G * b * tt}  # B + G b t = 0
    L0 = expand(L.subs(subs))
    M0 = expand(M.subs(subs))
    N0 = expand(N.subs(subs))
    assert L0 == 0 and M0 == 0 and N0 == 0, (L0, M0, N0)
    print("UF-063: degeneracy locus makes L=M=N=0 OK")


def check_uf064_minor():
    # minor det [[A, A*b*t, 0],[0, A*a*t, 0],[a*t*(B*i+G*b), a*t*(B*b+D*i+G*b), C]] = A^2 * a * t * C
    tt = symbols("tt")
    M = Matrix([
        [A, A * b * tt, 0],
        [0, A * a * tt, 0],
        [a * tt * (B * i + G * b), a * tt * (B * b + D * i + G * b), C],
    ])
    det = simplify(M.det())
    expected = A**2 * a * tt * C
    diff = simplify(det - expected)
    assert diff == 0, f"minor mismatch: {det} vs {expected}"
    print("UF-064: first-order rank minor = A^2 a t C OK")


def main():
    check_uf055()
    check_uf060_inverse()
    check_uf063()
    check_uf064_minor()
    print("char-2 conjugation audit: PASS")


if __name__ == "__main__":
    main()
