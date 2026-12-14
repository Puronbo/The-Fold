#!/usr/bin/env python3
"""The critical line as a crease: the term, the fold, the zeros, the formula.

`the-fold-zeta.md` identifies the Dirichlet term with the Fold's complex `k`,
the completed functional equation with a fold, and RH with a location.  The
checkable parts:

  * `n^{-s} = n^{-sigma} e^{-i t ln n}`, so `|k| = n^{-sigma}` and
    `arg k = -t ln n`, at height `h = ln n`;
  * `R(s) = 1 - conj(s)` is an involution whose fixed set is `Re s = 1/2`;
    it reverses orientation, and `(s + R(s))/2 = 1/2 + i Im s`;
  * `xi(s) = xi(1-s)`, `xi(conj s) = conj xi(s)`, hence `xi(R(s)) = conj xi(s)`;
  * the first five zeros have real part `1/2` to working precision;
  * the explicit formula at `x = 20` approaches `psi(20) = 19.265658...`.

    python tools/zeta_crease.py
    python tools/zeta_crease.py --json
    python tools/zeta_crease.py --selftest
"""

from __future__ import annotations

import argparse
import json
import re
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
        cells = [
            c.strip().replace("\\|", "|")
            for c in re.split(r"(?<!\\)\|", stripped.strip("|"))
        ]
        if len(cells) != ncols:
            continue
        if all(set(c) <= set("-: ") for c in cells):
            continue
        out.append(cells)
    return out


def xi(s):
    return mp.mpf(1) / 2 * s * (s - 1) * mp.pi ** (-s / 2) * mp.gamma(s / 2) * mp.zeta(s)


def R(s):
    return 1 - mp.conj(s)


def psi_approx(x, nzeros: int):
    total = mp.mpf(0)
    for k in range(1, nzeros + 1):
        z = mp.zetazero(k)
        for rho in (z, mp.conj(z)):
            total += x ** rho / rho
    return x - total - mp.mpf(1) / 2 * mp.log(1 - x ** -2) - mp.log(2 * mp.pi)


def selftest(verbose: bool = True) -> int:
    if mp is None:
        print("FAIL mpmath is not installed", file=sys.stderr)
        return 1
    mp.mp.dps = 30

    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []
    note = read("the-fold-zeta.md")
    flat_note = flat(note)

    # The Dirichlet term is the complex k.
    terms_ok = True
    for n in (2, 3, 5, 10, 100):
        for sigma, t in ((2, 3), (0.3, 14), (1.5, -2)):
            s = mp.mpc(sigma, t)
            k = mp.power(n, -s)
            rebuilt = mp.e ** (-sigma * mp.log(n)) * mp.e ** (-1j * t * mp.log(n))
            terms_ok = terms_ok and abs(k - rebuilt) < 1e-25
            terms_ok = terms_ok and abs(abs(k) - mp.power(n, -sigma)) < 1e-25
    rules.append(check(
        "n^{-s} = n^{-sigma} e^{-i t ln n}: modulus and angle are the Fold's k",
        terms_ok,
    ))

    # The height h = ln n.
    rules.append(check(
        "the height is h = ln n, so the term is a scale e^{-sigma h} and a twist e^{-i t h}",
        all(
            abs(mp.power(n, -mp.mpc(0.7, 2.0))
                - mp.e ** (-0.7 * mp.log(n)) * mp.e ** (-2j * mp.log(n))) < 1e-25
            for n in (2, 3, 5, 7, 11)
        ),
    ))

    # The fold R.
    rules.append(check(
        "R(s) = 1 - conj(s) is an involution",
        all(
            abs(R(R(mp.mpc(x, y))) - mp.mpc(x, y)) < 1e-25
            for x, y in ((0.3, 3), (2, -1), (-1.5, 4))
        ),
    ))
    rules.append(check(
        "the fixed set of R is the line Re s = 1/2",
        all(
            abs(R(mp.mpc(0.5, y)) - mp.mpc(0.5, y)) < 1e-25
            for y in (0, 1, 14.134725, -3)
        )
        and abs((R(mp.mpc(0.6, 1)) - mp.mpc(0.6, 1))) > 1e-3,
    ))
    rules.append(check(
        "the fixed set of s -> 1 - s is the single point s = 1/2",
        abs((1 - mp.mpc(0.5, 0)) - mp.mpc(0.5, 0)) < 1e-25
        and abs((1 - mp.mpc(0.5, 1)) - mp.mpc(0.5, 1)) > 1e-3,
    ))
    rules.append(check(
        "the midpoint of s and R(s) is 1/2 + i Im s, on the crease",
        all(
            abs((mp.mpc(x, y) + R(mp.mpc(x, y))) / 2 - mp.mpc(0.5, y)) < 1e-25
            for x, y in ((0.3, 3), (2, -1), (-1.5, 4))
        ),
    ))
    def reals(s):
        return (mp.re(s), mp.im(s))

    base = reals(R(mp.mpc(0, 0)))
    cols = [
        reals(R(mp.mpc(1, 0))),
        reals(R(mp.mpc(0, 1))),
    ]
    M = [
        [cols[0][0] - base[0], cols[1][0] - base[0]],
        [cols[0][1] - base[1], cols[1][1] - base[1]],
    ]
    rules.append(check(
        "R reverses orientation: its real-linear part has det = -1",
        abs(M[0][0] * M[1][1] - M[0][1] * M[1][0] + 1) < 1e-25,
    ))
    rules.append(check(
        "the projection (I + R)/2 is idempotent and lands on the line",
        all(
            abs(
                (R((mp.mpc(x, y) + R(mp.mpc(x, y))) / 2)
                 + (mp.mpc(x, y) + R(mp.mpc(x, y))) / 2) / 2
                - (mp.mpc(x, y) + R(mp.mpc(x, y))) / 2
            ) < 1e-25
            for x, y in ((0.3, 3), (2, -1))
        ),
    ))

    # xi: the functional equation and reality.
    points = (mp.mpc("0.3", "3"), mp.mpc("2", "3"))
    rules.append(check(
        "xi(s) = xi(1 - s) at the note's points",
        all(abs(xi(s) - xi(1 - s)) < 1e-25 for s in points),
    ))
    rules.append(check(
        "xi(conj s) = conj xi(s): the function is real on the line",
        all(abs(xi(mp.conj(s)) - mp.conj(xi(s))) < 1e-25 for s in points)
        and abs(mp.im(xi(mp.mpc("0.5", "14.134725")))) < 1e-20,
    ))
    rules.append(check(
        "xi(R(s)) = conj xi(s), so |xi(R(s))| = |xi(s)|",
        all(
            abs(xi(R(s)) - mp.conj(xi(s))) < 1e-25
            and abs(abs(xi(R(s))) - abs(xi(s))) < 1e-25
            for s in points
        ),
    ))
    rules.append(check(
        "the functional-equation residuals in the note are working zero",
        abs(xi(mp.mpc("0.3", "3")) - xi(1 - mp.mpc("0.3", "3"))) < 1e-25
        and abs(xi(mp.mpc("2", "3")) - xi(1 - mp.mpc("2", "3"))) < 1e-25,
    ))

    # The first five zeros.
    zero_table = [
        cells for cells in rows(note, 3) if cells[0] in ("1", "2", "3", "4", "5")
    ]
    rules.append(check(
        "the note lists the first five zeros",
        len(zero_table) == 5,
    ))
    listed = [
        float(cells[1].strip("`").split("+")[1].rstrip("i"))
        for cells in zero_table
    ]
    exact = [mp.zetazero(k) for k in range(1, 6)]
    rules.append(check(
        "the listed imaginary parts are the zeta zeros",
        all(abs(listed[k] - exact[k].imag) < 1e-5 for k in range(5)),
    ))
    rules.append(check(
        "the first five zeros have Re = 1/2 to working precision",
        all(abs(z.real - mp.mpf(1) / 2) < 1e-20 for z in exact),
    ))
    rules.append(check(
        "the first zero is a zero: |zeta(1/2 + 14.134725...i)| is tiny",
        abs(mp.zeta(exact[0])) < mp.mpf("1e-25"),
    ))

    # The explicit formula.
    x = mp.mpf(20)
    psi20 = mp.mpf("19.2656583145")
    approx = {N: psi_approx(x, N) for N in (10, 50, 100, 200)}
    rules.append(check(
        "psi(20) = 19.265658...",
        abs(psi20 - (mp.log(2) * 4 + mp.log(3) * 2 + mp.log(5) + mp.log(7)
                     + mp.log(11) + mp.log(13) + mp.log(17) + mp.log(19))) < 1e-9,
    ))
    report = [
        cells for cells in rows(note, 3) if cells[0] in ("10", "50", "100", "200")
    ]
    rules.append(check(
        "the note tabulates four partial sums",
        len(report) == 4,
    ))
    rules.append(check(
        "the tabulated partial sums match the recomputation",
        all(
            abs(float(cells[1].strip("`")) - mp.re(approx[int(cells[0])])) < 5e-4
            for cells in report
        ),
    ))
    rules.append(check(
        "the error falls from 0.490 at ten zeros to -0.003 at two hundred",
        abs(approx[10] - psi20) < mp.mpf("0.491")
        and abs(approx[200] - psi20) < mp.mpf("0.004")
        and abs(approx[200] - psi20) < abs(approx[10] - psi20),
    ))

    # The dictionary table.
    dict_rows = [
        cells for cells in rows(note, 3)
        if cells[0] in ("complex `k`", "height `h`", "crease `H`", "horizon", "signature")
    ]
    rules.append(check(
        "the dictionary names k, h, the crease, and the two warning rows",
        len(dict_rows) == 5,
    ))
    rules.append(check(
        "the horizon and signature rows are marked not to be used",
        any("pole at `s = 1`" in c[1] and "not exact" in c[2] for c in dict_rows)
        and any("not applicable" in c[1] for c in dict_rows),
    ))

    rules.append(check(
        "the note states RH as the crease location, not a proof",
        "every zero of `ξ` is fixed by `R`" in flat_note
        and "This is a reformulation, not a proof" in flat_note,
    ))
    rules.append(check(
        "the note warns that the fixed set of s -> 1 - s is a point",
        "the fixed set of `s ↦ 1−s` is the single point `s = 1/2`" in flat_note,
    ))
    rules.append(check(
        "the one sentence makes the dictionary not a proof",
        "the dictionary is not a proof" in flat_note,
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
    mp.mp.dps = 30

    zeros = [mp.zetazero(k) for k in range(1, 6)]
    x = mp.mpf(20)
    psi20 = mp.mpf("19.2656583145")

    if args.json:
        print(json.dumps({
            "schema": "the-fold/zeta-crease/v1",
            "first_five_zeros": [
                {"im": float(z.imag), "re_minus_half": float(z.real - mp.mpf("0.5"))}
                for z in zeros
            ],
            "psi20": float(psi20),
            "partial_sums": {
                str(N): float(mp.re(psi_approx(x, N))) for N in (10, 50, 100, 200)
            },
        }, indent=2, ensure_ascii=False))
        return 0

    print("the critical line as a crease")
    print()
    print("   n          Re(rho_n) - 1/2")
    for k, z in enumerate(zeros, 1):
        print(f"  {k:<2}         {float(z.real - mp.mpf('0.5')):.2e}")
    print()
    print(f"  psi(20) = {float(psi20):.10f}")
    for N in (10, 50, 100, 200):
        v = psi_approx(x, N)
        print(f"  {N:>3} zeros: {float(mp.re(v)):.4f}  error {float(mp.re(v - psi20)):+.3f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
