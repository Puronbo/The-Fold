#!/usr/bin/env python3
"""The division-point law, checked in exact rational arithmetic.

`the-fold-division.md` generalises the midpoint: take any fraction `t` of the
way from `P` to its image under `g_k`,

    q_t(P) = (1-t) P + t g_k(P) = g_phi(P),   phi = 1 - t + t k.

That is still a homothety about the datum, with determinant `phi^n`.  The note
then reads several consequences off the factor `phi`:

  * the collapse value is `k_t = (t-1)/t`, so `phi = 0` there;
  * every `k != 1` is owned by exactly one `t = 1/(1-k)`;
  * the pairing `t <-> 1-t` sends `k <-> 1/k`;
  * the midpoint map of the collapse of division `t` has factor
    `(1+k_t)/2 = 1 - 1/(2t)`, which is `-1` only at `t = 1/4` and `0` at
    `t = 1/2`;
  * iterating the map is `m_k^n = g_(f^n)` with `f = (1+k)/2` (E1);
  * repeated bisection is `f_n = 1 + (k-1)/2^n` (E2);
  * the midpoint maps close under composition, `m_a . m_b = m_c` with
    `c = 2 f(a) f(b) - 1`.

Everything is rational, so the checks use exact equality.

    python tools/division_law.py
    python tools/division_law.py --json
    python tools/division_law.py --selftest
"""

from __future__ import annotations

import argparse
import json
import sys
from fractions import Fraction as F


def scale(k, P, P0):
    return tuple(P0[i] + k * (P[i] - P0[i]) for i in range(len(P)))


def division(t, k, P, P0):
    """`q_t(P) = (1-t) P + t g_k(P)`."""
    q = scale(k, P, P0)
    return tuple((1 - t) * P[i] + t * q[i] for i in range(len(P)))


def phi(t, k):
    return 1 - t + t * k


def k_of(t):
    """The collapse value `k_t = (t-1)/t`, or None when `t = 0`."""
    return (t - 1) / t if t != 0 else None


def t_of(k):
    """The owner `t = 1/(1-k)`, or None when `k = 1`."""
    return 1 / (1 - k) if k != 1 else None


def midpoint_factor(k):
    return (1 + k) / 2


def compose(a, b, P, P0):
    """`m_a(m_b(P))`, with `m_k = g_((1+k)/2)`."""
    return scale(midpoint_factor(a), scale(midpoint_factor(b), P, P0), P0)


def det2(M):
    return M[0][0] * M[1][1] - M[0][1] * M[1][0]


def det3(M):
    a, b, c = M[0]
    d, e, f = M[1]
    g, h, i = M[2]
    return a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)


def linear_matrix(fn, n, P0):
    base = fn(P0, P0)
    columns = []
    for j in range(n):
        e = [F(0)] * n
        e[j] = F(1)
        probe = tuple(P0[i] + e[i] for i in range(n))
        image = fn(probe, P0)
        columns.append(tuple(image[i] - base[i] for i in range(n)))
    return [[columns[j][i] for j in range(n)] for i in range(n)]


def cross_ratio(vals):
    x1, x2, x3, x4 = vals
    return ((x1 - x3) * (x2 - x4)) / ((x1 - x4) * (x2 - x3))


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []

    P0 = (F(1, 3), F(-2, 5))
    points = [(F(1), F(0)), (F(-3, 2), F(7, 4)), (F(0), F(0)), (F(5, 7), F(-1, 9))]
    ts = [F(-1), F(-1, 2), F(0), F(1, 4), F(1, 3), F(1, 2), F(2, 3), F(3, 4),
          F(1), F(3, 2), F(2), F(3)]
    ks = [F(-3), F(-1), F(-1, 2), F(0), F(1, 3), F(1, 2), F(1), F(2), F(3)]

    rules.append(check(
        "q_t(P) = g_phi(P) with phi = 1 - t + t k exactly",
        all(
            division(t, k, P, P0) == scale(phi(t, k), P, P0)
            for t in ts for k in ks for P in points
        ),
    ))

    for n in (2, 3):
        base = tuple(F(1, 2) for _ in range(n))
        det_fn = det2 if n == 2 else det3
        ok = True
        for t in ts:
            for k in ks:
                M = linear_matrix(lambda P, Q: division(t, k, P, Q), n, base)
                if det_fn(M) != phi(t, k) ** n:
                    ok = False
        rules.append(check(
            f"det q_t = phi^{n} exactly in n = {n}",
            ok,
        ))

    rules.append(check(
        "phi vanishes exactly at k_t = (t-1)/t for every t != 0",
        all(t == 0 or phi(t, k_of(t)) == 0 for t in ts),
    ))
    rules.append(check(
        "the collapse value is unique for each t",
        all(len([k for k in ks if phi(t, k) == 0]) <= 1 for t in ts if t != 0),
    ))

    owners = [k for k in ks if k != 1]
    rules.append(check(
        "every k != 1 is owned by exactly one t = 1/(1-k)",
        all(k_of(t_of(k)) == k for k in owners),
    ))
    rules.append(check(
        "the round trip t -> k -> t closes for t != 0",
        all(t_of(k_of(t)) == t for t in ts if t != 0),
    ))
    rules.append(check(
        "k = 1 is the one unowned value",
        t_of(F(1)) is None,
    ))

    pair_ts = [F(1, 4), F(1, 3), F(2, 5), F(1, 2), F(3, 5), F(2, 3), F(3, 4)]
    rules.append(check(
        "the pairing t <-> 1-t sends k <-> 1/k",
        all(k_of(1 - t) == 1 / k_of(t) for t in pair_ts),
    ))

    rules.append(check(
        "(1+k_t)/2 = 1 - 1/(2t)",
        all(midpoint_factor(k_of(t)) == 1 - 1 / (2 * t) for t in ts if t != 0),
    ))
    rules.append(check(
        "the collapse midpoint factor is -1 only at t = 1/4",
        [t for t in ts if t != 0 and midpoint_factor(k_of(t)) == -1] == [F(1, 4)],
    ))
    rules.append(check(
        "the collapse midpoint factor is 0 only at t = 1/2",
        [t for t in ts if t != 0 and midpoint_factor(k_of(t)) == 0] == [F(1, 2)],
    ))
    rules.append(check(
        "m(k = -3) is g_{-1}, the fold",
        midpoint_factor(F(-3)) == -1
        and all(
            scale(midpoint_factor(F(-3)), P, P0) == scale(F(-1), P, P0) for P in points
        ),
    ))

    # E1: iterating the midpoint map.
    e1_ok = True
    for k in ks:
        f = midpoint_factor(k)
        for n in range(0, 7):
            for P in points:
                acc = P
                for _ in range(n):
                    acc = scale(f, acc, P0)
                if acc != scale(f ** n, P, P0):
                    e1_ok = False
    rules.append(check(
        "E1: m_k^n = g_(f^n) exactly for n <= 6",
        e1_ok,
    ))
    rules.append(check(
        "E1: f = -1 gives period two (m^2 = I)",
        midpoint_factor(F(-3)) % 1 == 0 and midpoint_factor(F(-3)) ** 2 == 1,
    ))

    # E2: repeated bisection from the same P.
    e2_ok = True
    for k in ks:
        for n in range(0, 9):
            formula = 1 + (k - 1) / (2 ** n)
            if n == 0:
                if formula != k:
                    e2_ok = False
            else:
                prev = 1 + (k - 1) / (2 ** (n - 1))
                if formula != (1 + prev) / 2:
                    e2_ok = False
    rules.append(check(
        "E2: f_n = 1 + (k-1)/2^n satisfies f_(n+1) = (1+f_n)/2",
        e2_ok,
    ))
    rules.append(check(
        "E2: f_n -> 1 as n grows (all k converge to the identity)",
        all(abs(1 + (k - 1) / (2 ** 20) - 1) < F(1, 1000) for k in ks),
    ))

    # The group law.
    group_ok = True
    for a in ks:
        for b in ks:
            c = 2 * midpoint_factor(a) * midpoint_factor(b) - 1
            for P in points:
                if compose(a, b, P, P0) != scale(midpoint_factor(c), P, P0):
                    group_ok = False
            if midpoint_factor(c) != midpoint_factor(a) * midpoint_factor(b):
                group_ok = False
    rules.append(check(
        "m_a . m_b = m_c with c = 2 f(a) f(b) - 1",
        group_ok,
    ))

    # A homothety preserves the cross-ratio.
    vals = [F(0), F(1), F(2), F(5)]
    cr = cross_ratio(vals)
    moved = [F(1, 3) + F(7, 4) * v for v in vals]
    rules.append(check(
        "a homothety preserves the cross-ratio",
        cross_ratio(moved) == cr,
    ))

    say(f"selftest: {len(rules)} checks")
    return 0 if all(rules) else 1


def main(argv: list[str] | None = None) -> int:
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

    if args.json:
        rows = []
        for t in (F(1, 4), F(1, 3), F(1, 2), F(2, 3), F(2)):
            kt = k_of(t)
            rows.append({
                "t": str(t),
                "k_t": str(kt),
                "collapse_midpoint_factor": str(midpoint_factor(kt)),
            })
        print(json.dumps({
            "schema": "the-fold/division-law/v1",
            "identity": "q_t(P) = g_phi(P), phi = 1 - t + t k",
            "rows": rows,
        }, indent=2, ensure_ascii=False))
        return 0

    print("q_t(P) = (1-t) P + t g_k(P) = g_phi(P),  phi = 1 - t + t k")
    print("  t        k_t       collapse midpoint factor (1+k_t)/2")
    for t in (F(1, 4), F(1, 3), F(1, 2), F(2, 3), F(2)):
        kt = k_of(t)
        print(f"  {str(t):<8} {str(kt):>8}   {str(midpoint_factor(kt)):>8}")
    print()
    print("every k != 1 is owned by t = 1/(1-k); k = 1 is unowned")
    return 0


if __name__ == "__main__":
    sys.exit(main())
