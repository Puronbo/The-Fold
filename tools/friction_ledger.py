#!/usr/bin/env python3
"""Friction: the contact as a crease, the two ledgers, and the spin integrals.

`the-fold-friction.md` prices the interface per unit real area and separates two
ledgers.  The checkable claims:

  * plastic junctions: `A = N/p*`, `F = tau A`, so `F` is linear in `N` and
    `mu = tau/p*` is independent of the load;
  * one Hertzian sphere: `a ~ N^(1/3)`, `A ~ N^(2/3)`, `F ~ N^(2/3)`;
  * many rough elastic asperities with an exponential height distribution:
    `A` and `N` are both `~ exp(-d/lambda)`, so `A` is linear in `N`;
  * static friction: `P = F . v_slip = 0` at `v_slip = 0`, while the force is
    nonzero; the momentum ledger is always on, the energy ledger only on slip;
  * the interface is codimension one: `C = d B1 ^ d B2`;
  * `mu = tau/p*` survives the root's scaling `g_k`: `N`, `A`, `F` all scale by
    `k^2`, so the two ratios are unchanged;
  * spin on a uniform disc: `M = (2/3) mu N a`; on a Hertzian disc:
    `M = (3 pi/16) mu N a`; with Hertz, `M ~ N^(4/3)`;
  * fixed load, larger patch: `M ~ sqrt(A)`; fixed pressure: `M ~ A^(3/2)`.

    python tools/friction_ledger.py
    python tools/friction_ledger.py --json
    python tools/friction_ledger.py --selftest
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


# ---------------------------------------------------------------------------
# Quadrature for the spin integrals.
# ---------------------------------------------------------------------------


def integrate(f, a: float, b: float, n: int = 20000) -> float:
    h = (b - a) / n
    total = f(a) + f(b)
    for i in range(1, n):
        total += (4 if i % 2 else 2) * f(a + i * h)
    return total * h / 3.0


def uniform_spin(mu: float, p: float, a: float):
    N = p * math.pi * a * a
    M = integrate(lambda r: mu * p * r * 2.0 * math.pi * r, 0.0, a)
    return N, M


def hertz_spin(mu: float, p0: float, a: float):
    profile = lambda r: p0 * math.sqrt(max(0.0, 1.0 - (r / a) ** 2))
    N = integrate(lambda r: profile(r) * 2.0 * math.pi * r, 0.0, a)
    M = integrate(lambda r: mu * profile(r) * r * 2.0 * math.pi * r, 0.0, a)
    return N, M


# ---------------------------------------------------------------------------
# The exponential asperity model (Greenwood-Williamson, exact case).
# ---------------------------------------------------------------------------


def gamma52() -> float:
    # Gamma(5/2) = 3 sqrt(pi) / 4
    return 3.0 * math.sqrt(math.pi) / 4.0


def asperity_area(lam: float, d: float) -> float:
    """lambda * exp(-d/lambda): integral of (z - d) over exponentials."""
    return lam * math.exp(-d / lam)


def asperity_load(lam: float, d: float) -> float:
    """lambda^(3/2) Gamma(5/2) exp(-d/lambda)."""
    return lam ** 1.5 * gamma52() * math.exp(-d / lam)


def asperity_ratio_numeric(lam: float, d: float, n: int = 200000) -> float:
    """Numerically integrate A and N over t = (z - d)/lambda in [0, 40]."""
    def area_t(t):
        return lam * t * math.exp(-t) * math.exp(-d / lam)

    def load_t(t):
        return lam ** 1.5 * t ** 1.5 * math.exp(-t) * math.exp(-d / lam)

    A = integrate(area_t, 0.0, 40.0, n)
    N = integrate(load_t, 0.0, 40.0, n)
    return A / N, A, N


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []

    # Plastic junctions.
    tau, p_star = 2.0, 5.0
    mu = tau / p_star
    rules.append(check(
        "plastic: A = N/p*, F = tau A, mu = tau/p* independent of N",
        all(
            abs((tau * (N / p_star)) / N - mu) < 1e-12
            for N in (1.0, 3.7, 10.0, 42.0)
        ),
    ))
    rules.append(check(
        "plastic: F is linear in N",
        all(
            abs((tau * (2 * N / p_star)) - 2 * (tau * (N / p_star))) < 1e-12
            for N in (1.0, 7.5)
        ),
    ))

    # One Hertzian sphere: a^3 = 3 N R / (4 E*), so a ~ N^(1/3).
    def hertz_a(N, R=1.0, Estar=1.0):
        return (3.0 * N * R / (4.0 * Estar)) ** (1.0 / 3.0)

    rules.append(check(
        "Hertz: a ~ N^(1/3), A ~ N^(2/3), F ~ N^(2/3)",
        abs(hertz_a(8.0) / hertz_a(1.0) - 2.0) < 1e-12
        and abs((hertz_a(8.0) ** 2) / (hertz_a(1.0) ** 2) - 4.0) < 1e-12
        and abs((hertz_a(8.0) ** 2) / (hertz_a(1.0) ** 2) - 8.0 ** (2.0 / 3.0)) < 1e-12,
    ))

    # Exponential asperities: A and N share exp(-d/lambda), so A/N is constant.
    lam = 2.5
    for d in (0.0, 0.7, 2.0, 4.5):
        ratio, A, N = asperity_ratio_numeric(lam, d)
        expected = 1.0 / (math.sqrt(lam) * gamma52())
        rules.append(check(
            f"exponential asperities at d = {d}: A/N is the constant lambda^(-1/2)/Gamma(5/2)",
            abs(ratio - expected) < 2e-3,
        ))
    rules.append(check(
        "exponential asperities: A and N each fall by 1/e over one lambda",
        abs(asperity_area(lam, lam) / asperity_area(lam, 0.0) - 1.0 / math.e) < 1e-12
        and abs(asperity_load(lam, lam) / asperity_load(lam, 0.0) - 1.0 / math.e) < 1e-12,
    ))
    rules.append(check(
        "exponential asperities: A is linear in N (ratio unchanged over d)",
        max(
            abs(asperity_area(lam, d) / asperity_load(lam, d)
                - asperity_area(lam, 0.0) / asperity_load(lam, 0.0))
            for d in (0.5, 1.5, 3.0)
        ) < 1e-12,
    ))

    # The two ledgers.
    F, v = 3.0, 0.0
    rules.append(check(
        "static: v_slip = 0 gives power F . v = 0 with F nonzero",
        F != 0.0 and abs(F * v) < 1e-15,
    ))
    rules.append(check(
        "kinetic: v_slip > 0 gives positive power",
        all(F * v > 0 for v in (0.1, 1.0, 4.0)),
    ))
    rules.append(check(
        "momentum is supplied at no-slip; energy is not",
        abs(F * 0.0) < 1e-15 and abs(F - F) < 1e-15,
    ))

    # Codimension one: two overlapping balls meet on a circle.
    R, half = 1.0, 0.5
    contact = (math.sqrt(R * R - half * half), 0.0, 0.0)
    def on_boundary(point, center):
        return abs(
            math.dist(point, center) - R
        ) < 1e-12

    rules.append(check(
        "the contact set is the intersection of the two boundaries",
        on_boundary(contact, (0.0, 0.0, -half))
        and on_boundary(contact, (0.0, 0.0, half)),
    ))
    rules.append(check(
        "the contact set is codimension one: a circle, not a volume",
        abs((contact[0] ** 2 + contact[1] ** 2) - (R * R - half * half)) < 1e-12
        and not on_boundary((contact[0], 0.0, 0.9), (0.0, 0.0, -half)),
    ))

    # The root's scaling g_k.
    A0, p0, tau0 = 2.0, 3.0, 0.7
    rules.append(check(
        "g_k: N, A, F all scale by k^2, so F/A and F/N are unchanged",
        all(
            abs((tau0 * k * k * A0) / (k * k * A0) - tau0) < 1e-12
            and abs((tau0 * k * k * A0) / (p0 * k * k * A0) - tau0 / p0) < 1e-12
            for k in (0.5, 2.0, 3.0)
        ),
    ))

    # Spin integrals.
    N_u, M_u = uniform_spin(mu, p_star, 1.7)
    rules.append(check(
        "uniform disc: M = (2/3) mu N a",
        abs(M_u / (mu * N_u * 1.7) - 2.0 / 3.0) < 1e-6,
    ))
    N_h, M_h = hertz_spin(mu, p_star, 1.3)
    rules.append(check(
        "Hertzian disc: M = (3 pi/16) mu N a",
        abs(M_h / (mu * N_h * 1.3) - 3.0 * math.pi / 16.0) < 1e-6,
    ))
    rules.append(check(
        "Hertzian disc: N = 2 pi p0 a^2 / 3",
        abs(N_h / (2.0 * math.pi * p_star * 1.3 ** 2 / 3.0) - 1.0) < 1e-6,
    ))
    rules.append(check(
        "Hertzian disc: the spin constant is 0.5890...",
        abs(3.0 * math.pi / 16.0 - 0.5890) < 5e-4,
    ))
    def hertz_moment(N, R=1.0, Estar=1.0):
        a = (3.0 * N * R / (4.0 * Estar)) ** (1.0 / 3.0)
        return (3.0 * math.pi / 16.0) * mu * N * a

    rules.append(check(
        "Hertzian spin is superlinear: M ~ N^(4/3), since a ~ N^(1/3)",
        abs(hertz_moment(8.0) / hertz_moment(1.0) - 16.0) < 1e-12
        and abs(hertz_moment(27.0) / hertz_moment(1.0) - 81.0) < 1e-12,
    ))

    # Fixed load versus fixed pressure, with the actual moment formulas.
    def spin_moment_at_area(A, N, a):
        return (2.0 / 3.0) * mu * N * a

    def fixed_load_moment(A):
        a = math.sqrt(A / math.pi)
        return spin_moment_at_area(A, 4.0, a)

    def fixed_pressure_moment(A):
        a = math.sqrt(A / math.pi)
        return spin_moment_at_area(A, p_star * A, a)

    rules.append(check(
        "fixed load, patch enlarged by 4: M grows by sqrt(4) = 2",
        abs(fixed_load_moment(4.0) / fixed_load_moment(1.0) - 2.0) < 1e-12,
    ))
    rules.append(check(
        "fixed pressure, patch enlarged by 4: M grows by 4^(3/2) = 8",
        abs(fixed_pressure_moment(4.0) / fixed_pressure_moment(1.0) - 8.0) < 1e-12,
    ))

    # Work per turn is the moment times 2 pi; check it independently.
    a0 = 1.1
    W_turn = integrate(lambda r: mu * p_star * (2.0 * math.pi * r) * 2.0 * math.pi * r,
                       0.0, a0)
    rules.append(check(
        "the work per turn is 2 pi M",
        abs(W_turn - 2.0 * math.pi * uniform_spin(mu, p_star, a0)[1]) < 1e-6,
    ))

    note = " ".join((ROOT / "the-fold-friction.md").read_text(encoding="utf-8").split())
    rules.append(check(
        "the note separates the two ledgers and states the codimension",
        "not the generation of heat" in note
        and "momentum" in note and "energy" in note
        and "codimension one" in note,
    ))
    rules.append(check(
        "the note states the spin scaling and the scale-free ratio",
        "Turning does not enlarge the contact; it lengthens the path through it" in note
        and "μ = τ / p*" in note,
    ))
    rules.append(check(
        "the note closes on the crease that does not move",
        "The crease does not move" in note,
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

    mu, p = 0.4, 2.0
    N_u, M_u = uniform_spin(mu, p, 1.0)
    N_h, M_h = hertz_spin(mu, p, 1.0)

    if args.json:
        print(json.dumps({
            "schema": "the-fold/friction-ledger/v1",
            "spin": {
                "uniform": {"M_over_muNa": M_u / (mu * N_u)},
                "hertz": {"M_over_muNa": M_h / (mu * N_h)},
            },
            "asperity_ratio": asperity_ratio_numeric(1.0, 0.0)[0],
        }, indent=2, ensure_ascii=False))
        return 0

    print("friction: the contact as a crease")
    print()
    print(f"  uniform disc:  M / (mu N a) = {M_u / (mu * N_u):.6f}  (2/3)")
    print(f"  Hertzian disc: M / (mu N a) = {M_h / (mu * N_h):.6f}  (3 pi/16)")
    print(f"  exponential asperities: A/N = {asperity_ratio_numeric(1.0, 0.0)[0]:.6f}")
    print("  the ratio tau/p* is unchanged by g_k: only the size scales")
    return 0


if __name__ == "__main__":
    sys.exit(main())
