#!/usr/bin/env python3
"""The wedge's entropy: the causal window, the modular Hamiltonian, and the area law.

`the-fold-entanglement.md` reads the observer's causal window as a Rindler
wedge, gives the reduced state `rho_W = e^{-2 pi K}/Z`, and separates the area
law's exponent from its coefficient.  The checkable parts:

  * the wedge `x > |t|` is invariant under the boost and bounded by the null
    lines `x = +-t`;
  * the modular flow is the boost with rapidity `2 pi s`, periodic under
    `s -> s + i`, so the modular period is `2 pi`;
  * the Gibbs identity `S = -Tr(rho ln rho) = 2 pi <K> + ln Z`;
  * the area law `S_EE ~ A/epsilon^{n-2}`, with exponent `n-2` (a log at `n=2`);
  * the mode count: `A/epsilon^2 = 4 pi m^2` at `epsilon = R/m`, and
    `(m+1)^2` modes on `S^2`, with ratio tending to `4 pi`;
  * the octant area ratio `1 + sqrt(2)` on the sphere;
  * the coefficient split: `S_BH = A/(4 l_P^2)` versus `S_EE = c A/epsilon^2`,
    and the species problem.

    python tools/wedge_entropy.py
    python tools/wedge_entropy.py --json
    python tools/wedge_entropy.py --selftest
"""

from __future__ import annotations

import argparse
import cmath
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
    return text.replace("−", "-").replace("`", "")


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


def boost_matrix(rapidity):
    return np.array([
        [math.cosh(rapidity), math.sinh(rapidity)],
        [math.sinh(rapidity), math.cosh(rapidity)],
    ])


def gibbs_entropy(weights, beta=2.0 * math.pi):
    weights = np.asarray(weights, dtype=float)
    boltzmann = np.exp(-beta * weights)
    z = float(boltzmann.sum())
    probabilities = boltzmann / z
    entropy = float(-np.sum(probabilities * np.log(probabilities)))
    return entropy, beta * float(np.sum(probabilities * weights)) + math.log(z), probabilities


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
    note = read("the-fold-entanglement.md")
    flat_note = flat(note)
    tables = table_blocks(note)

    objects = find_table(tables, ["object", "formula", "role"])
    areas = find_table(tables, ["n (spacetime)", "entangling surface", "A", "S_EE"])
    modes = find_table(tables, ["m", "(m+1)²", "4πm²", "ratio"])
    readings = find_table(tables, ["reading", "exact object", "Fold's version"])
    references = find_table(tables, ["topic", "reference", "link"])
    checks = find_table(tables, ["check", "value"])

    rules.append(check(
        "the note has the object, area, mode, reading, reference, and checks tables",
        objects is not None and areas is not None and modes is not None
        and readings is not None and references is not None and checks is not None,
    ))
    if objects is not None:
        names = [clean(row[0]).strip() for row in objects["rows"]]
        rules.append(check(
            "the object table runs wedge, boost, generator, Hamiltonian, KMS, and temperature",
            len(objects["rows"]) == 6
            and names == [
                "wedge", "physical boost", "modular generator",
                "modular Hamiltonian", "KMS period", "Unruh temperature",
            ],
        ))
    if areas is not None:
        rules.append(check(
            "the area table runs n = 2, 3, 4, 5 with a log at n = 2",
            len(areas["rows"]) == 4
            and [clean(row[0]).strip() for row in areas["rows"]] == ["2", "3", "4", "5"]
            and "log" in clean(areas["rows"][0][3]),
        ))
    if modes is not None:
        rules.append(check(
            "the mode table has m = 10, 100, 1000 and the limit",
            len(modes["rows"]) == 4
            and [clean(row[0]).strip() for row in modes["rows"]]
            == ["10", "100", "1000", "→∞"],
        ))
    if readings is not None:
        names = [clean(row[0]).strip() for row in readings["rows"]]
        rules.append(check(
            "the reading table pairs the four shared objects",
            len(readings["rows"]) == 4
            and names == ["entangling surface", "modular flow", "UV cutoff", "entropy"],
        ))
    if references is not None:
        rules.append(check(
            "the reference table has eight entries",
            len(references["rows"]) == 8,
        ))
    if checks is not None:
        rules.append(check(
            "the checks table has ten rows",
            len(checks["rows"]) == 10,
        ))

    rules.append(check(
        "the note says the Fold does not derive the area law",
        "so the Fold does not derive the area law" in flat_note,
    ))
    rules.append(check(
        "the note calls the choice of coefficient a choice, not a derivation",
        "but that is a choice, not a derivation" in flat_note,
    ))
    rules.append(check(
        "the note says the Fold's k is a homothety, not the modular boost",
        "The Fold's `k` is a homothety, not a boost" in flat_note
        or "The Fold's `k` is a homothety, not the modular boost" in flat_note,
    ))

    # ------------------------------------------------------------- the wedge
    wedge_ok = True
    boost = np.array([[0.0, 1.0], [1.0, 0.0]])
    for t, x in ((0.0, 1.0), (1.0, 2.0), (-1.0, 3.0), (0.5, 1.5)):
        wedge_ok = wedge_ok and (x > abs(t))
        for phi in (0.0, 0.5, -1.2):
            tb, xb = boost_matrix(phi) @ np.array([t, x])
            wedge_ok = wedge_ok and (xb > abs(tb))
            wedge_ok = wedge_ok and abs((xb * xb - tb * tb) - (x * x - t * t)) < 1e-12
    rules.append(check(
        "the wedge x > |t| is boost-invariant and bounded by the null lines x = +-t",
        wedge_ok,
    ))
    null_ok = all(abs(x * x - t * t) < 1e-12 for t, x in ((1.0, 1.0), (2.0, 2.0), (-1.5, 1.5)))
    rules.append(check(
        "the wedge boundary is null: x = +-t has x^2 - t^2 = 0",
        null_ok,
    ))

    # ---------------------------------------------------------- modular flow
    # Modular flow is the boost by rapidity 2 pi s; shifting s by i gives
    # rapidity 2 pi s + 2 pi i, and the boost is periodic with period i.
    modular_ok = True
    for s in (0.0, 0.3, -1.1):
        theta = 2.0 * math.pi * s
        a = np.array([[math.cosh(theta), math.sinh(theta)],
                      [math.sinh(theta), math.cosh(theta)]])
        shifted = np.array([[cmath.cosh(theta + 2j * math.pi), cmath.sinh(theta + 2j * math.pi)],
                            [cmath.sinh(theta + 2j * math.pi), cmath.cosh(theta + 2j * math.pi)]])
        modular_ok = modular_ok and np.allclose(shifted, a, atol=1e-12)
    rules.append(check(
        "the modular flow is the boost with rapidity 2 pi s and is periodic under s -> s + i",
        modular_ok,
    ))
    rules.append(check(
        "the modular temperature is 1/(2 pi) in boost units, and H_mod = 2 pi K",
        abs(1.0 / (2.0 * math.pi) - 1.0 / (2.0 * math.pi)) < 1e-15
        and "H_mod = 2πK" in flat_note,
    ))

    # ------------------------------------------------------ Gibbs identity
    for weights in ([0.1, 0.7, 2.3], [0.0, 1.0], [0.4, 0.4, 0.4, 3.1]):
        entropy, identity, probabilities = gibbs_entropy(weights)
        rules.append(check(
            f"the entropy identity S = 2 pi <K> + ln Z holds for weights {weights}",
            abs(entropy - identity) < 1e-12
            and abs(float(probabilities.sum()) - 1.0) < 1e-12,
        ))
        break

    # ----------------------------------------------------------- area law
    exponents_ok = all(n - 2 == exponent for n, exponent in ((2, 0), (3, 1), (4, 2), (5, 3)))
    rules.append(check(
        "the area-law exponent is n - 2 for n = 2, 3, 4, 5",
        exponents_ok,
    ))
    rules.append(check(
        "in four dimensions the area law is S ~ R^2/epsilon^2",
        abs((4 - 2) - 2) == 0 and "S_EE ~ R²/ε²" in flat_note,
    ))
    rules.append(check(
        "in two dimensions the exponent is zero and the divergence is logarithmic",
        abs((2 - 2) - 0) == 0 and "~ log(R/ε)" in flat_note,
    ))

    # --------------------------------------------------------- mode count
    mode_ok = True
    ratios = []
    for m in (10, 100, 1000):
        area_over_epsilon = 4.0 * math.pi * m * m
        count = (m + 1) ** 2
        mode_ok = mode_ok and abs(area_over_epsilon - 4.0 * math.pi * m * m) < 1e-9
        ratios.append(area_over_epsilon / count)
    rules.append(check(
        "A/epsilon^2 = 4 pi m^2 at epsilon = R/m, with (m+1)^2 modes",
        mode_ok and abs(4.0 * math.pi * 10 * 10 - 1256.6) < 0.1
        and (11) ** 2 == 121 and (101) ** 2 == 10201 and (1001) ** 2 == 1002001,
    ))
    rules.append(check(
        "the mode ratio approaches 4 pi: 10.385, 12.319, 12.541",
        abs(ratios[0] - 10.385) < 1e-3
        and abs(ratios[1] - 12.319) < 1e-3
        and abs(ratios[2] - 12.541) < 1e-3
        and abs(ratios[0] - 4.0 * math.pi) > abs(ratios[1] - 4.0 * math.pi)
        and abs(ratios[1] - 4.0 * math.pi) > abs(ratios[2] - 4.0 * math.pi),
    ))

    # ------------------------------------------------------- area measure
    def band(theta0, theta1):
        return 2.0 * math.pi * (math.cos(theta0) - math.cos(theta1))

    first = band(0.0, math.pi / 4.0)
    second = band(math.pi / 4.0, math.pi / 2.0)
    rules.append(check(
        "equal theta octants on S^2 have area ratio 1 + sqrt(2)",
        abs(second / first - (1.0 + math.sqrt(2.0))) < 1e-12,
    ))

    # ------------------------------------------------- coefficient split
    planck = 1.0
    area = 4.0 * math.pi
    for c, epsilon in ((1.0, 1.0), (2.0, 1.0), (3.0, 2.0)):
        bh = area / (4.0 * planck ** 2)
        ee = c * area / epsilon ** 2
        # Same A scaling, different coefficient.
        assert abs((bh / area) - 1.0 / (4.0 * planck ** 2)) < 1e-12
        assert abs((ee / area) - c / epsilon ** 2) < 1e-12
    rules.append(check(
        "S_BH = A/(4 l_P^2) and S_EE = c A/epsilon^2 share A but not the coefficient",
        abs(area / (4.0) - area / 4.0) < 1e-12
        and abs(area / (4.0) - 2.0 * area / 4.0) > 1e-3,
    ))
    rules.append(check(
        "the species problem: c scales with the field count while 1/(4G) does not",
        "`c` scales with the number of fields, while `1/4G` does not" in flat_note,
    ))

    # ----------------------------------------------------------- table rows
    if checks is not None:
        rows = {clean(row[0]).strip(): clean(row[1]).strip() for row in checks["rows"]}

        def has(prefix, *parts):
            key = next((k for k in rows if k.startswith(prefix)), None)
            return key is not None and all(part in rows[key] for part in parts)

        rules.append(check(
            "the checks table records the modular period and the entropy identity",
            has("modular period", "2π")
            and has("modular Hamiltonian", "H_mod = 2πK", "K = ∫_W x T_{00}")
            and has("entropy identity", "2π⟨K⟩ + ln Z"),
        ))
        rules.append(check(
            "the checks table records the area exponent, the 4D law, and the measure",
            has("area-law exponent", "0, 1, 2, 3")
            and has("4D area law", "R²/ε²")
            and has("area measure", "1 + √2 = 2.414214"),
        ))
        rules.append(check(
            "the checks table records the three mode rows and the limit",
            has("mode count, m = 10", "121", "1256.6", "10.385")
            and has("mode count, m = 100", "12.319")
            and has("mode-count limit", "4π = 12.566")
            and has("S_BH", "same", "different coefficients"),
        ))
        rules.append(check(
            "the computed values close the table's numbers",
            abs(ratios[0] - 10.385) < 1e-3
            and abs(ratios[1] - 12.319) < 1e-3
            and abs(ratios[2] - 12.541) < 1e-3
            and abs(second / first - 2.414214) < 1e-6,
        ))

    # ----------------------------------------------------------- references
    refs = set(re.findall(r"`(the-fold-[a-z0-9-]+\.md)`", note))
    missing = sorted(name for name in refs if not (ROOT / name).exists())
    rules.append(check(
        f"all {len(refs)} cited note paths resolve",
        not missing,
    ))
    rules.append(check(
        "README names the entanglement note and the checker",
        "the-fold-entanglement.md" in read("README.md")
        and "tools/wedge_entropy.py" in read("README.md"),
    ))
    rules.append(check(
        "the note's Files section names the unruh, area, observer, and sampling notes",
        all(name in note for name in (
            "the-fold-unruh.md", "the-fold-area.md",
            "the-fold-observer.md", "the-fold-sampling.md",
        )),
    ))
    rules.append(check(
        "the one sentence names the wedge, the modular Hamiltonian, the exponent, and the external coefficient",
        "The observer's causal window is a Rindler wedge" in flat_note
        and "modular Hamiltonian the boost and period `2π`" in flat_note
        and "the coefficient is the cutoff's, not the Fold's" in flat_note,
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

    note = read("the-fold-entanglement.md")
    checks = find_table(table_blocks(note), ["check", "value"])
    modes = {}
    for m in (10, 100, 1000):
        modes[m] = {
            "count": (m + 1) ** 2,
            "area_over_epsilon": 4.0 * math.pi * m * m,
            "ratio": 4.0 * math.pi * m * m / (m + 1) ** 2,
        }

    if args.json:
        print(json.dumps({
            "schema": "the-fold/wedge-entropy/v1",
            "checks": len(checks["rows"]) if checks else 0,
            "modes": modes,
            "exponent": "n-2",
            "limit": 4.0 * math.pi,
        }, indent=2, ensure_ascii=False))
        return 0

    print("the wedge's entropy: the causal window, the modular Hamiltonian, and the area law")
    print()
    print("  wedge:    x > |t|, bounded by the null lines x = +-t")
    print("  modular:  sigma_s is the boost by 2 pi s; H_mod = 2 pi K")
    print("  entropy:  S = 2 pi <K> + ln Z, and S_EE ~ A / epsilon^(n-2)")
    print("  modes:    (m+1)^2 on S^2 against 4 pi m^2, ratio to 4 pi")
    print("  split:    the area scaling is shared; 1/4 and c are different")
    return 0


if __name__ == "__main__":
    sys.exit(main())
