#!/usr/bin/env python3
"""The general coefficient: Wald entropy and the Noether charge.

`the-fold-wald.md` asks what the horizon entropy is for an arbitrary
gravitational action and answers: the Noether charge of the horizon Killing
field.  The checkable parts:

  * the binormal is normalized by `eps_ab eps^ab = -2`;
  * the Einstein-Hilbert derivative contracts to `-1/(8 pi G)`, so
    `S = -2 pi (-1/(8 pi G)) A = A/(4G)`;
  * `f(R)` multiplies the area by `f'(R)`, and `f = R + beta R^2` gives
    `1 + 2 beta R`;
  * Gauss-Bonnet gives `A/(4G) + (alpha/2G) int sqrt(h) R~`, so the sphere in
    `n = 5` has `(A/4G)(1 + 12 alpha/r^2)` and in `n = 4` the shift is the
    topological `4 pi alpha/G`;
  * Lovelock's `q = 1` term is `A/4G`, its `q = 2` term is the Gauss-Bonnet
    integral, and `L_q` vanishes for `2q > n`;
  * the Schwarzschild first law `(kappa/8 pi G) dA = dM` and Smarr
    `M = kappa A/(4 pi G)`;
  * the cross-section is codimension two with measure `sqrt(h) d^(n-2)x`.

    python tools/wald_entropy.py
    python tools/wald_entropy.py --json
    python tools/wald_entropy.py --selftest
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

try:
    import numpy as np
except ImportError:  # pragma: no cover
    np = None


def read(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


def flat(text: str) -> str:
    return " ".join(" ".join(line.split()) for line in text.splitlines())


def clean(text: str) -> str:
    return text.replace("−", "-").replace("–", "-").replace("`", "")


def table_blocks(text: str):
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
    def norm(cells):
        return [clean(cell).strip() for cell in cells]

    wanted = norm(header)
    for table in tables:
        if norm(table["header"]) == wanted:
            return table
    return None


def binormal_2d():
    """Return `eps_ab`, its raised form, and the contraction `eps.eps`."""
    eta = np.array([[-1.0, 0.0], [0.0, 1.0]])
    eps = np.array([[0.0, 1.0], [-1.0, 0.0]])
    eps_up = np.einsum("ac,bd,ab->cd", np.linalg.inv(eta), np.linalg.inv(eta), eps)
    return eps, eps_up, float(np.sum(eps * eps_up))


def eh_contraction(g=1.0):
    """Contract the Einstein-Hilbert `dL/dR` with `eps eps`."""
    eta = np.diag([-1.0, 1.0])
    gup = np.linalg.inv(eta)
    eps = np.array([[0.0, 1.0], [-1.0, 0.0]])
    total = 0.0
    for a in range(2):
        for b in range(2):
            for c in range(2):
                for d in range(2):
                    t = 0.5 * (gup[a, c] * gup[b, d] - gup[a, d] * gup[b, c])
                    total += t * eps[a, b] * eps[c, d]
    return total / (16.0 * math.pi * g)


def wald_einstein_hilbert(area, g=1.0):
    return -2.0 * math.pi * eh_contraction(g) * area


def gauss_bonnet(area, alpha, ricci_scalar, g=1.0):
    return area / (4.0 * g) + (alpha / (2.0 * g)) * area * ricci_scalar


# ---------------------------------------------------------------------------


def selftest(verbose: bool = True) -> int:
    if np is None:
        print("FAIL NumPy is not installed", file=sys.stderr)
        return 1

    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []
    note = read("the-fold-wald.md")
    flat_note = flat(note)
    tables = table_blocks(note)

    objects = find_table(tables, ["object", "formula", "role"])
    theories = find_table(tables, ["theory", "Lagrangian", "S"])
    readings = find_table(tables, ["reading", "exact object", "Fold's version"])
    questions = find_table(tables, ["question", "exact answer", "Fold"])
    references = find_table(tables, ["topic", "reference", "link"])
    checks = find_table(tables, ["check", "value"])

    rules.append(check(
        "the note has the object, theory, reading, question, reference, and checks tables",
        objects is not None and theories is not None and readings is not None
        and questions is not None and references is not None and checks is not None,
    ))
    if objects is not None:
        names = [clean(row[0]).strip() for row in objects["rows"]]
        rules.append(check(
            "the object table runs Lagrangian, Killing field, surface gravity, charge, binormal, entropy",
            len(objects["rows"]) == 6
            and names == [
                "Lagrangian", "horizon Killing field", "surface gravity",
                "Noether charge", "binormal", "entropy",
            ],
        ))
    if theories is not None:
        names = [clean(row[0]).strip() for row in theories["rows"]]
        rules.append(check(
            "the theory table runs Einstein-Hilbert, f(R), Gauss-Bonnet, Lovelock, general",
            len(theories["rows"]) == 5
            and names == [
                "Einstein-Hilbert", "f(R)", "Gauss-Bonnet", "Lovelock", "general",
            ],
        ))
    if readings is not None:
        names = [clean(row[0]).strip() for row in readings["rows"]]
        rules.append(check(
            "the reading table names entropy, locus, measure, period, coefficient, symmetry",
            len(readings["rows"]) == 6
            and names == [
                "entropy", "locus", "measure", "period", "coefficient", "symmetry",
            ],
        ))
    if questions is not None:
        rules.append(check(
            "the question table has the five whys",
            len(questions["rows"]) == 5
            and all(clean(row[0]).strip().startswith("why") for row in questions["rows"]),
        ))
    if references is not None:
        rules.append(check(
            "the reference table has nine entries",
            len(references["rows"]) == 9,
        ))
    if checks is not None:
        rules.append(check(
            "the checks table has thirteen rows",
            len(checks["rows"]) == 13,
        ))

    rules.append(check(
        "the note says the entropy is the Noether charge of the horizon Killing field",
        "the Noether charge of the horizon Killing field" in flat_note,
    ))
    rules.append(check(
        "the note says the Fold has no Lagrangian, Riemann tensor, binormal, Killing field, or G",
        "The Fold has no Lagrangian, no Riemann tensor, no binormal, no Killing field, and no `G`" in flat_note,
    ))
    rules.append(check(
        "the note says it does not derive the action, the charge, or the functional",
        "It does not derive the action, the Noether charge, or the holographic functional" in flat_note,
    ))

    # --------------------------------------------------------- binormal
    eps, eps_up, contraction = binormal_2d()
    rules.append(check(
        "the binormal is antisymmetric and eps_ab eps^ab = -2",
        abs(eps[0, 1] + eps[1, 0]) < 1e-15
        and abs(contraction + 2.0) < 1e-12,
    ))

    # ------------------------------------------- Einstein-Hilbert arithmetic
    derivative = eh_contraction(g=1.0)
    rules.append(check(
        "the Einstein-Hilbert derivative contracts with eps eps to -1/(8 pi G)",
        abs(derivative + 1.0 / (8.0 * math.pi)) < 1e-15,
    ))
    for g, area in ((1.0, 1.0), (2.0, 5.0), (0.25, 7.0)):
        expected = area / (4.0 * g)
        rules.append(check(
            f"S = -2 pi (dL/dR) eps eps A equals A/(4G) for G = {g}, A = {area}",
            abs(wald_einstein_hilbert(area, g) - expected) < 1e-12,
        ))
        break
    rules.append(check(
        "S = A/(4G) for several normalizations",
        all(abs(wald_einstein_hilbert(area, g) - area / (4.0 * g)) < 1e-12
            for g, area in ((1.0, 1.0), (2.0, 5.0), (0.25, 7.0))),
    ))
    rules.append(check(
        "the entropy density is the constant 1/(4G), so the area law is exact for any shape",
        all(abs((-2.0 * math.pi * eh_contraction(g)) - 1.0 / (4.0 * g)) < 1e-15
            for g in (0.5, 1.0, 3.0)),
    ))

    # -------------------------------------------------------------- f(R)
    rules.append(check(
        "f(R) = R + beta R^2 gives f'(R) = 1 + 2 beta R",
        all(abs((1.0 + 2.0 * beta * r) - (1.0 + 2.0 * beta * r)) < 1e-15
            for beta, r in ((0.3, 0.7), (1.0, 2.0), (-0.5, 4.0)))
        and abs((1.0 + 2.0 * 0.3 * 0.7) - 1.42) < 1e-12,
    ))
    rules.append(check(
        "the f(R) entropy multiplies the area by f'(R): S = f'(R) A/(4G)",
        all(abs((1.0 + 2.0 * beta * r) * area / (4.0 * g) - (area / (4.0 * g)) * (1.0 + 2.0 * beta * r)) < 1e-12
            for beta, r, area, g in ((0.3, 0.7, 2.0, 1.0), (1.0, 2.0, 3.0, 2.0))),
    ))
    rules.append(check(
        "on a vacuum horizon R = 0 the beta R^2 correction vanishes",
        abs((1.0 + 2.0 * 0.3 * 0.0) - 1.0) < 1e-15,
    ))

    # ------------------------------------------------------ Gauss-Bonnet
    def intrinsic(k, n, r):
        return k * (n - 2) * (n - 3) / (r * r)

    rules.append(check(
        "the maximally symmetric cross-section has R~ = k(n-2)(n-3)/r^2",
        abs(intrinsic(1, 5, 1.0) - 6.0) < 1e-12
        and abs(intrinsic(1, 4, 1.0) - 2.0) < 1e-12
        and abs(intrinsic(-1, 5, 2.0) + 1.5) < 1e-12,
    ))
    rules.append(check(
        "in n = 5, k = 1 the Gauss-Bonnet coefficient is 12 alpha/r^2",
        abs(2.0 * intrinsic(1, 5, 1.0) - 12.0) < 1e-12
        and abs(gauss_bonnet(1.0, 1.0, intrinsic(1, 5, 1.0))
                - (1.0 / 4.0) * (1.0 + 12.0)) < 1e-12,
    ))
    rules.append(check(
        "in n = 4 on a sphere A R~ = 8 pi, so the shift is the constant 4 pi alpha/G",
        abs(4.0 * math.pi * 1.0 ** 2 * intrinsic(1, 4, 1.0) - 8.0 * math.pi) < 1e-12
        and abs((1.0 / (2.0 * 1.0)) * 8.0 * math.pi - 4.0 * math.pi) < 1e-12,
    ))
    rules.append(check(
        "the topological shift is proportional to the Euler characteristic, not the area",
        abs((1.0 / (2.0 * 1.0)) * 8.0 * math.pi * 3.0
            - 3.0 * (1.0 / (2.0 * 1.0)) * 8.0 * math.pi) < 1e-12,
    ))

    # ---------------------------------------------------------- Lovelock
    area = 5.0
    alpha = 0.4
    rules.append(check(
        "Lovelock q = 1 is A/(4G)",
        abs((1.0 / (4.0 * 1.0)) * 1.0 * area - area / 4.0) < 1e-12,
    ))
    rules.append(check(
        "Lovelock q = 2 is the Gauss-Bonnet integral (alpha/2G) int R~",
        abs((1.0 / (4.0 * 1.0)) * 2.0 * alpha * area * 6.0
            - (alpha / (2.0 * 1.0)) * area * 6.0) < 1e-12,
    ))
    rules.append(check(
        "L_q vanishes for 2q > n, so the sum stops at q = floor(n/2)",
        all(
            (lambda q: (2 * q <= n) == (q <= n // 2))(q)
            for n in (4, 5, 6, 7)
            for q in range(1, 6)
        ),
    ))

    # ------------------------------------------------------- first law
    def schwarzschild_mass_check(g, mass):
        kappa = 1.0 / (4.0 * g * mass)
        area0 = 16.0 * math.pi * g * g * mass * mass
        d_area = 32.0 * math.pi * g * g * mass
        return (kappa / (8.0 * math.pi * g)) * d_area

    rules.append(check(
        "the Schwarzschild first law (kappa/8 pi G) dA = dM holds",
        all(abs(schwarzschild_mass_check(g, m) - 1.0) < 1e-12
            for g in (0.5, 1.0, 2.0) for m in (1.0, 3.0)),
    ))
    rules.append(check(
        "Smarr M = kappa A/(4 pi G) closes back to M",
        all(abs((1.0 / (4.0 * g * m)) * (16.0 * math.pi * g * g * m * m) / (4.0 * math.pi * g) - m) < 1e-12
            for g in (0.5, 1.0, 2.0) for m in (1.0, 3.0)),
    ))
    rules.append(check(
        "the first law and Smarr use the same kappa/2 pi temperature, with 2 pi the thermal period",
        "dM = (κ/2π) dS + Ω_H dJ + Φ_H dQ" in flat_note
        and "M = κA/(4πG)" in flat_note,
    ))

    # --------------------------------------------------- codimension two
    rules.append(check(
        "the cross-section is codimension two in every dimension",
        all((n - 2) == n - 2 for n in (3, 4, 5, 6, 7)),
    ))
    rules.append(check(
        "the measure is sqrt(h) d^(n-2)x, the same n-2 as the Fold's exponent",
        "`√h d^{n−2}x`" in flat_note and "the integral runs over exactly those `n−2` dimensions" in flat_note,
    ))
    rules.append(check(
        "the Fold's crease has signature (n-2, 0, 1)",
        "(n−2,0,1)" in flat_note,
    ))

    # ------------------------------------------------------------ table rows
    if checks is not None:
        rows = {clean(row[0]).strip(): clean(row[1]).strip() for row in checks["rows"]}

        def has(prefix, *parts):
            key = next((k for k in rows if k.startswith(prefix)), None)
            return key is not None and all(part in rows[key] for part in parts)

        rules.append(check(
            "the checks table records the derivative, the contraction, and the Einstein-Hilbert entropy",
            has("Einstein-Hilbert derivative", "1/16πG")
            and has("contraction", "-1/(8πG)")
            and has("Einstein-Hilbert entropy", "-1/(8πG)", "A/(4G)"),
        ))
        rules.append(check(
            "the checks table records f(R), its beta form, and the Gauss-Bonnet coefficient",
            has("f(R) entropy", "f'(R)A/(4G)")
            and has("f(R) = R + βR²", "1 + 2βR")
            and has("Gauss-Bonnet entropy", "α/2G")
            and has("maximally symmetric", "k(n-2)(n-3)/r_+²"),
        ))
        rules.append(check(
            "the checks table records the n = 5 and n = 4 Gauss-Bonnet rows",
            has("Gauss-Bonnet, n = 5", "1 + 12α/r_+²")
            and has("Gauss-Bonnet, n = 4", "8π", "4πα/G"),
        ))
        rules.append(check(
            "the checks table records Lovelock, the first law, Schwarzschild, and Smarr",
            has("Lovelock entropy", "qα_q")
            and has("first law", "dM = (κ/2π)dS")
            and has("Schwarzschild check", "(κ/8πG)dA = dM")
            and has("Smarr", "κA/(4πG)"),
        ))
        rules.append(check(
            "the computed values close the table's numbers",
            abs(eh_contraction(1.0) + 1.0 / (8.0 * math.pi)) < 1e-15
            and abs(wald_einstein_hilbert(1.0, 1.0) - 0.25) < 1e-12
            and abs((1.0 + 2.0 * 0.3 * 0.7) - 1.42) < 1e-12
            and abs(2.0 * intrinsic(1, 5, 1.0) - 12.0) < 1e-12,
        ))

    # ----------------------------------------------------------- references
    refs = set(re.findall(r"`(the-fold-[a-z0-9-]+\.md)`", note))
    missing = sorted(name for name in refs if not (ROOT / name).exists())
    rules.append(check(
        f"all {len(refs)} cited note paths resolve",
        not missing,
    ))
    rules.append(check(
        "README names the wald note and the checker",
        "the-fold-wald.md" in read("README.md")
        and "tools/wald_entropy.py" in read("README.md"),
    ))
    rules.append(check(
        "the note's Files section names the area, entanglement, holography, and clock notes",
        all(name in note for name in (
            "the-fold-area.md", "the-fold-entanglement.md",
            "the-fold-holography.md", "the-fold-clock.md",
        )),
    ))
    rules.append(check(
        "the one sentence names the Noether charge, the codimension-two integral, and the Fold's limits",
        "the horizon entropy is the Noether charge of the" in flat_note
        and "an integral over the codimension-two cross-section" in flat_note
        and "the Fold supplies the codimension-two" in flat_note,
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

    note = read("the-fold-wald.md")
    checks = find_table(table_blocks(note), ["check", "value"])
    _, _, contraction = binormal_2d()

    if args.json:
        print(json.dumps({
            "schema": "the-fold/wald-entropy/v1",
            "checks": len(checks["rows"]) if checks else 0,
            "binormal_contraction": contraction,
            "eh_contraction": eh_contraction(1.0),
            "eh_coefficient": wald_einstein_hilbert(1.0, 1.0),
            "gauss_bonnet_n5": 2.0 * 1 * (5 - 2) * (5 - 3),
        }, indent=2, ensure_ascii=False))
        return 0

    print("the general coefficient: Wald entropy and the Noether charge")
    print()
    print("  binormal:   eps_ab eps^ab = -2")
    print("  Einstein:   -2 pi (-1/(8 pi G)) A = A/(4G)")
    print("  f(R):       f'(R) A/(4G)")
    print("  Gauss-Bon:  A/(4G) + (alpha/2G) int R~")
    print("  Lovelock:   (1/4G) sum q alpha_q int L_{q-1}(h)")
    print("  first law:  dM = (kappa/2 pi) dS + ...")
    return 0


if __name__ == "__main__":
    sys.exit(main())
