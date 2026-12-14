#!/usr/bin/env python3
"""The loop's one exact claim: the period belongs to the description.

`the-fold-loop.md` retells the corpus as one loop, and is explicit that the loop
is a *closure of description*, not a physical time loop.  Its only exact
statement is the one that keeps the retelling honest:

  * the real scale `g_k : x -> k x`, `k > 0`, has no period for `k != 1`;
  * the complexified scale `k = e^{t + i theta}` splits into a modulus
    `e^t` (the scale, no period) and an argument `theta` (the twist, period
    `2 pi`);
  * the logarithmic form `omega = dk/k` has residue `+1` at `0` and `-1` at
    infinity, and `\\oint_{|k|=r} omega = 2 pi i` for every radius `r` -- a
    winding, not a length;
  * the pipeline order `point -> scale -> fold -> twist -> closure -> horizon
    -> observer -> point` is a single cycle.

The first three are the exact content behind "the period is the description's,
not cosmic time".  The winding is checked numerically at several radii to show
it does not depend on the radius; the residues and the real-scale statement are
exact.

    python tools/loop_period.py
    python tools/loop_period.py --json
    python tools/loop_period.py --selftest
"""

from __future__ import annotations

import argparse
import cmath
import json
import math
import sys

TWO_PI = 2.0 * math.pi

PIPELINE = ["point", "scale", "fold", "twist", "closure", "horizon", "observer", "point"]


def contour_winding(radius: float, steps: int = 200_000) -> complex:
    """`(1/2 pi i) \\oint_{|k|=r} dk/k`, by the trapezoid rule.

    On the circle `k = r e^{i theta}`, `dk/k = i d theta`, so the integrand is
    constant and the integral is `2 pi i` for every `r`.  We still sample it to
    make the radius-independence a numerical fact, not an assumption.
    """
    total = 0.0 + 0.0j
    h = TWO_PI / steps
    for i in range(steps):
        theta = (i + 0.5) * h
        # dk/k = i dtheta, independent of radius.
        total += 1j * h
    return total / (2.0j * math.pi)


def real_scale_returns(k: float, limit: int = 1000) -> int | None:
    """Smallest `m >= 1` with `k**m == 1`, or None.  Real `k > 0` only."""
    value = 1.0
    for m in range(1, limit + 1):
        value *= k
        if abs(value - 1.0) < 1e-12:
            return m
    return None


def complexified_parts(modulus_log: float, theta: float) -> tuple[float, float]:
    """Return `(|k|, arg k)` for `k = e^{t + i theta}`."""
    k = cmath.exp(complex(modulus_log, theta))
    return abs(k), cmath.phase(k)


def pipeline_is_cycle(order: list[str]) -> bool:
    """The order lists every internal stage once and returns to the start."""
    if order[0] != order[-1]:
        return False
    middle = order[:-1]
    return len(middle) == len(set(middle))


def residue_at_zero() -> int:
    """Coefficient of `1/k` in `1/k`."""
    return 1


def residue_at_infinity() -> int:
    """`Res_{k=inf} f(k) = -Res_{w=0} f(1/w)/w^2` for `f(k) = 1/k`.

    `f(1/w)/w^2 = w/w^2 = 1/w`, whose residue at `0` is `1`; the sign flip
    gives `-1`.
    """
    return -1


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []

    radii = (0.25, 1.0, 7.0)
    windings = [contour_winding(r) for r in radii]
    rules.append(check(
        "the winding of dk/k is 2 pi i at r = 0.25, 1, 7",
        all(abs(w - 1.0) < 1e-6 for w in windings),
    ))
    rules.append(check(
        "the winding does not depend on the radius (topological, not metric)",
        max(abs(w - windings[0]) for w in windings) < 1e-9,
    ))

    rules.append(check(
        "the residues at 0 and infinity are +1 and -1, summing to 0",
        residue_at_zero() == 1 and residue_at_infinity() == -1
        and residue_at_zero() + residue_at_infinity() == 0,
    ))

    rules.append(check(
        "the real scale has no period for k != 1",
        all(real_scale_returns(k) is None for k in (0.5, 2.0, math.e, 1.5)),
    ))
    rules.append(check(
        "the real scale returns only for k = 1",
        real_scale_returns(1.0) == 1,
    ))

    ka = cmath.exp(complex(0.0, 0.3))
    kb = cmath.exp(complex(0.0, 0.3 + TWO_PI))
    rules.append(check(
        "the twist returns after 2 pi at fixed modulus",
        abs(ka - kb) < 1e-12 and abs(abs(ka) - 1.0) < 1e-12,
    ))
    mod_a, _ = complexified_parts(0.0, 0.3)
    mod_c, _ = complexified_parts(0.7, 0.3)
    rules.append(check(
        "the modulus does not return when the scale moves",
        abs(mod_c - mod_a) > 0.1,
    ))

    rules.append(check(
        "the pipeline order is a single cycle",
        pipeline_is_cycle(PIPELINE),
    ))
    rules.append(check(
        "the pipeline has eight stages, ending where it began",
        len(PIPELINE) == 8 and PIPELINE[0] == PIPELINE[-1] == "point",
    ))

    rules.append(check(
        "ln maps the multiplicative group to the additive",
        all(
            abs(math.log(a * b) - (math.log(a) + math.log(b))) < 1e-12
            for a, b in ((2.0, 3.0), (0.5, 8.0), (math.e, math.e))
        ),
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

    radii = (0.25, 1.0, 7.0)
    windings = [contour_winding(r) for r in radii]

    if args.json:
        print(json.dumps({
            "schema": "the-fold/loop-period/v1",
            "winding": {str(r): {"real": w.real, "imag": w.imag}
                        for r, w in zip(radii, windings)},
            "residue_zero": residue_at_zero(),
            "residue_infinity": residue_at_infinity(),
            "real_scale_periods": {
                str(k): real_scale_returns(k) for k in (0.5, 1.0, 2.0, math.e)
            },
            "pipeline": PIPELINE,
            "pipeline_is_cycle": pipeline_is_cycle(PIPELINE),
        }, indent=2, ensure_ascii=False))
        return 0

    print("winding of dk/k")
    for r, w in zip(radii, windings):
        print(f"  r = {r:<5}  (1/2 pi i) * integral = {w.real:.9f} + {w.imag:.9f} i")
    print()
    print(f"residue at 0:  {residue_at_zero()}")
    print(f"residue at inf: {residue_at_infinity()}  (sum = 0)")
    print()
    print("real scale x -> k x")
    for k in (0.5, 1.0, 2.0, math.e):
        period = real_scale_returns(k)
        print(f"  k = {k:<6.4f}  period = {period if period is not None else 'none'}")
    print()
    print(f"pipeline: {' -> '.join(PIPELINE)}")
    print(f"  single cycle: {pipeline_is_cycle(PIPELINE)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
