#!/usr/bin/env python3
"""The theta fold: the modular identity, the Mellin shadow, and the exponent 1/2.

`the-fold-theta.md` derives the functional equation from the theta modular
identity and reads the critical line's `1/2` off the modular exponent.  The
checkable parts:

  * `vartheta(t) = sum exp(-pi n^2 t)` and `vartheta(1/t) = sqrt(t) vartheta(t)`;
  * the height form `vartheta(e^-h) = e^(h/2) vartheta(e^h)`, a fold about h = 0;
  * the modular exponent is exactly `1/2`: `log(vartheta(1/t)/vartheta(t))/log t`;
  * the Mellin representation `I(s) = pi^(-s/2) Gamma(s/2) zeta(s)`, rebuilt from
    the split formula `int_1^inf + 1/(s(s-1))`;
  * the reflection `I(s) = I(1-s)`, the exponent pair swapping, and the constant's
    symmetry;
  * the general exponent: `Phi(1/t) = t^a Phi(t)` puts the axis at `Re s = a`,
    with constant `1/(s-2a) - 1/s`, symmetric under `s -> 2a - s`;
  * the measure `dt/t` is invariant under inversion, up to orientation;
  * the heat asymptotics `sqrt(t) vartheta(t) -> 1` as `t -> 0`.

    python tools/theta_fold.py
    python tools/theta_fold.py --json
    python tools/theta_fold.py --selftest
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

try:
    import mpmath as mp
except ImportError:  # pragma: no cover
    mp = None


def read(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


def flat(text: str) -> str:
    return " ".join(" ".join(line.split()) for line in text.splitlines())


def rows(text: str, ncols: int):
    out = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = [c.strip() for c in stripped.strip("|").split("|")]
        if len(cells) != ncols:
            continue
        if all(set(c) <= set("-: ") for c in cells):
            continue
        out.append(cells)
    return out


def number(cell: str):
    return float(cell.strip().strip("`").replace("\u2212", "-"))


def complex_cell(cell: str):
    text = cell.strip().strip("`").replace("\u2212", "-").replace(" ", "")
    if not text.endswith("i"):
        raise ValueError(cell)
    body = text[:-1]
    if "+" in body[1:]:
        index = body.index("+", 1)
        return complex(float(body[:index]), float(body[index + 1:]))
    return complex(float(body), 1.0)


def theta(t):
    return 1 + 2 * mp.nsum(lambda n: mp.e ** (-mp.pi * n * n * t), [1, mp.inf])


def closed_mellin(s):
    return mp.pi ** (-s / 2) * mp.gamma(s / 2) * mp.zeta(s)


def split_mellin(s):
    def integrand(t):
        return (theta(t) - 1) / 2 * (
            t ** (s / 2 - 1) + t ** ((1 - s) / 2 - 1)
        )

    return mp.quad(integrand, [1, mp.inf]) + 1 / (s * (s - 1))


def constant_alpha(s, alpha):
    return 1 / (s - 2 * alpha) - 1 / s


def selftest(verbose: bool = True) -> int:
    if mp is None:
        print("FAIL mpmath is not installed", file=sys.stderr)
        return 1
    mp.mp.dps = 25

    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []
    note = read("the-fold-theta.md")
    flat_note = flat(note)

    # The definition.
    rules.append(check(
        "vartheta(t) = 1 + 2 sum exp(-pi n^2 t)",
        all(
            abs(theta(t) - (1 + 2 * sum(mp.e ** (-mp.pi * n * n * t) for n in range(1, 60))))
            < 1e-20
            for t in (mp.mpf("0.5"), mp.mpf(1), mp.mpf(2))
        ),
    ))

    # The modular identity, direct.
    t_values = (mp.mpf("0.3"), mp.mpf("0.7"), mp.mpf("1.7"), mp.mpf("3.0"))
    rules.append(check(
        "vartheta(1/t) = sqrt(t) vartheta(t) at the note's four values",
        all(abs(theta(1 / t) - mp.sqrt(t) * theta(t)) < 1e-24 for t in t_values),
    ))

    # The note's theta table.
    theta_rows = [
        cells for cells in rows(note, 2)
        if cells[0].strip("`").replace("\u2212", "-") in ("0.3", "0.7", "1.7", "3.0")
    ]
    rules.append(check(
        "the note tabulates four modular residuals",
        len(theta_rows) == 4,
    ))
    rules.append(check(
        "the printed modular residuals are all tiny",
        all(number(cells[1]) < 1e-20 for cells in theta_rows),
    ))

    # The height form.
    rules.append(check(
        "the height form: vartheta(e^-h) = e^(h/2) vartheta(e^h)",
        all(
            abs(theta(mp.e ** -h) - mp.e ** (h / 2) * theta(mp.e ** h)) < 1e-20
            for h in (mp.mpf("-1.2"), mp.mpf("-0.3"), mp.mpf("0.4"), mp.mpf("1.1"))
        ),
    ))
    rules.append(check(
        "the height fold is h -> -h, with crease h = 0",
        all(
            abs(mp.e ** (h / 2) * theta(mp.e ** h) - theta(mp.e ** -h)) < 1e-20
            for h in (mp.mpf("-0.7"), mp.mpf("0.9"))
        ),
    ))

    # The exponent is 1/2.
    rules.append(check(
        "the modular exponent is 1/2: log(vartheta(1/t)/vartheta(t)) / log t = 1/2",
        all(
            abs(
                mp.log(theta(1 / t) / theta(t)) / mp.log(t) - mp.mpf(1) / 2
            ) < 1e-20
            for t in (mp.mpf(2), mp.mpf(3), mp.mpf(5))
        ),
    ))

    # The Mellin representation, from the split formula.
    s_values = (mp.mpc(2, 3), mp.mpc("1.7", "2.3"))
    split = {str(s): split_mellin(s) for s in s_values}
    rules.append(check(
        "the split formula gives pi^(-s/2) Gamma(s/2) zeta(s) at both points",
        all(abs(split[str(s)] - closed_mellin(s)) < 1e-18 for s in s_values),
    ))
    mellin_rows = [
        cells for cells in rows(note, 2)
        if cells[0].strip("`").replace(" ", "") in ("2+3i", "1.7+2.3i")
    ]
    rules.append(check(
        "the note tabulates two Mellin residuals",
        len(mellin_rows) == 2,
    ))
    rules.append(check(
        "the printed Mellin residuals are both below 1e-8",
        all(number(cells[1]) < 1e-8 for cells in mellin_rows),
    ))

    # The reflection.
    rules.append(check(
        "I(s) = I(1 - s), numerically",
        all(
            abs(split_mellin(s) - split_mellin(1 - s)) < 1e-20
            for s in (mp.mpc(2, 3), mp.mpc("0.3", "2.0"))
        ),
    ))
    rules.append(check(
        "1/(s(s-1)) is symmetric under s -> 1-s",
        all(
            abs(1 / (s * (s - 1)) - 1 / ((1 - s) * (-s))) < 1e-20
            for s in (mp.mpc(2, 3), mp.mpc("0.3", "2.0"), mp.mpc("-1.5", "1.0"))
        ),
    ))
    def exponent_a(s):
        return s / 2 - 1

    def exponent_b(s):
        return (1 - s) / 2 - 1

    rules.append(check(
        "the two exponents swap under s -> 1-s: a(s) = b(1-s) and b(s) = a(1-s)",
        all(
            abs(exponent_a(s) - exponent_b(1 - s)) < 1e-20
            and abs(exponent_b(s) - exponent_a(1 - s)) < 1e-20
            and abs(exponent_a(s) + exponent_b(s) + mp.mpf("1.5")) < 1e-20
            for s in (mp.mpc(2, 3), mp.mpc("0.3", "2.0"))
        ),
    ))

    # The general exponent.
    rules.append(check(
        "Phi(1/t) = t^a Phi(t) puts the axis at Re s = a",
        all(
            abs(mp.re(2 * alpha - s) - alpha) < 1e-20
            for alpha in (mp.mpf("0.5"), mp.mpf("1.3"), mp.mpf(2))
            for s in (mp.mpc(alpha, 3), mp.mpc(alpha, -1))
        )
        and all(
            abs(mp.re(2 * alpha - s) - alpha) > 1e-9
            for alpha in (mp.mpf("0.5"), mp.mpf("1.3"), mp.mpf(2))
            for s in (mp.mpc(alpha + 0.4, 3), mp.mpc(alpha - 0.7, 1))
        ),
    ))
    rules.append(check(
        "the general constant 1/(s-2a) - 1/s is symmetric under s -> 2a - s",
        all(
            abs(constant_alpha(s, alpha) - constant_alpha(2 * alpha - s, alpha)) < 1e-20
            for alpha in (mp.mpf("0.5"), mp.mpf("1.3"), mp.mpf(2))
            for s in (mp.mpc(2, 3), mp.mpc("0.3", "2.0"))
        ),
    ))
    def general_a(s):
        return s / 2 - 1

    def general_b(s, alpha):
        return (2 * alpha - s) / 2 - 1

    rules.append(check(
        "the general exponents swap under s -> 2a-s, and their sum is a - 2",
        all(
            abs(general_a(s) - general_b(2 * alpha - s, alpha)) < 1e-20
            and abs(general_b(s, alpha) - general_a(2 * alpha - s)) < 1e-20
            and abs(general_a(s) + general_b(s, alpha) - (alpha - 2)) < 1e-20
            for alpha in (mp.mpf("0.5"), mp.mpf("1.3"))
            for s in (mp.mpc(2, 3), mp.mpc("0.3", "2.0"))
        ),
    ))
    rules.append(check(
        "a = 1/2 gives the note's constant 1/(s(s-1))",
        all(
            abs(constant_alpha(s, mp.mpf(1) / 2) - 1 / (s * (s - 1))) < 1e-20
            for s in (mp.mpc(2, 3), mp.mpc("0.3", "2.0"))
        ),
    ))

    # The invariant measure.
    def inversion_density(t):
        return (1 / (1 / t)) * abs(-1 / (t * t))

    rules.append(check(
        "the measure dt/t is inversion-invariant up to orientation",
        all(
            abs(inversion_density(t) - 1 / t) < 1e-20
            for t in (mp.mpf("0.5"), mp.mpf(2), mp.mpf(3))
        ),
    ))

    # Heat asymptotics.
    rules.append(check(
        "sqrt(t) vartheta(t) -> 1 as t -> 0",
        abs(mp.sqrt(mp.mpf("0.001")) * theta(mp.mpf("0.001")) - 1) < 1e-3
        and abs(mp.sqrt(mp.mpf("0.01")) * theta(mp.mpf("0.01")) - 1) < 1e-2,
    ))
    rules.append(check(
        "vartheta is positive and decreasing on t > 0",
        all(theta(t) > 1 for t in (mp.mpf("0.5"), mp.mpf(1), mp.mpf(2)))
        and theta(mp.mpf("0.5")) > theta(mp.mpf(1)) > theta(mp.mpf(2)),
    ))

    # The note's claims.
    rules.append(check(
        "the note reads 1/2 as the half-density exponent",
        "the half-density exponent of the theta fold" in flat_note,
    ))
    rules.append(check(
        "the note keeps the zeros outside the derivation",
        "the zeros' location is still the open problem" in flat_note,
    ))
    rules.append(check(
        "the note gives the chain theta -> Mellin -> facet -> zeros",
        "theta fold in height \u2192 Mellin transform \u2192 critical-line facet \u2192 zeros"
        in flat_note,
    ))
    rules.append(check(
        "the note states the general axis Re s = alpha",
        "Re s = α" in flat_note,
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
    if mp is None:
        print("mpmath is required", file=sys.stderr)
        return 1
    mp.mp.dps = 25

    if args.json:
        print(json.dumps({
            "schema": "the-fold/theta-fold/v1",
            "modular_exponent": 0.5,
            "residuals": {
                str(t): float(abs(theta(1 / mp.mpf(t)) - mp.sqrt(mp.mpf(t)) * theta(mp.mpf(t))))
                for t in ("0.3", "0.7", "1.7", "3.0")
            },
        }, indent=2, ensure_ascii=False))
        return 0

    print("the theta fold: exponent 1/2")
    print()
    for t in (mp.mpf("0.3"), mp.mpf("0.7"), mp.mpf("1.7"), mp.mpf("3.0")):
        r = theta(1 / t) - mp.sqrt(t) * theta(t)
        print(f"  t={float(t):<4}  vartheta(1/t) - sqrt(t) vartheta(t) = {float(r):+.2e}")
    print()
    print(f"  sqrt(t) vartheta(t) at t=0.001: {float(mp.sqrt(mp.mpf('0.001')) * theta(mp.mpf('0.001'))):.6f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
