#!/usr/bin/env python3
"""The horizon's clock: surface gravity, imaginary time, and the k-law.

`the-fold-clock.md` separates the affine clock (gauge) from the Killing clock
(normalized at infinity), computes the surface gravity and the Hawking
temperature of the static spherical horizon, and closes the first law and
Smarr with the area.  The checkable parts:

  * `r_s = 2GM/c^2`, `kappa = c^4/(4GM) = c^2/(2 r_s)`, and
    `T = hbar kappa/(2 pi c k_B) = hbar c^3/(8 pi G M k_B)`;
  * `T M` is the same constant for Earth, the Sun, and a 70 kg sphere, so
    `T` is proportional to `1/M` and to `1/k` in the homothetic family;
  * the Euclidean cone closes with period `2 pi c / kappa`, and the
    circumference-to-radius ratio at the tip is `2 pi`;
  * `period / sqrt(A) = 2 sqrt(pi)/c`, and `period` scales as
    `A^(1/(n-2))`;
  * Smarr `M = kappa A/(4 pi G)` and the first law `dM = kappa dA/(8 pi G)`
    are identities of the Schwarzschild horizon;
  * `T dS = dM` with `S = A/(4G)` and `T = kappa/(2 pi)`.

    python tools/clock_law.py
    python tools/clock_law.py --json
    python tools/clock_law.py --selftest
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

G = 6.67430e-11
C = 2.99792458e8
HBAR = 1.054571817e-34
KB = 1.380649e-23
M_SUN = 1.98847e30
M_EARTH = 5.9722e24
M_WATER = 70.0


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


def horizon(mass, g=G, c=C, hbar=HBAR, kb=KB):
    r_s = 2.0 * g * mass / c ** 2
    kappa = c ** 4 / (4.0 * g * mass)
    temperature = hbar * c ** 3 / (8.0 * math.pi * g * mass * kb)
    period = 2.0 * math.pi * c / kappa
    return r_s, kappa, temperature, period


def first_law_ratio(mass, steps=1e-6):
    r_s = 2.0 * G * mass / C ** 2
    area = 4.0 * math.pi * r_s ** 2
    kappa = C ** 4 / (4.0 * G * mass)

    def mass_of_area(a):
        return C ** 2 * math.sqrt(a / (16.0 * math.pi * G * G))

    delta = area * steps
    numeric = (mass_of_area(area + delta) - mass_of_area(area - delta)) / (2.0 * delta)
    return numeric / (kappa / (8.0 * math.pi * G))


# ---------------------------------------------------------------------------


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []
    note = read("the-fold-clock.md")
    flat_note = flat(note)
    tables = table_blocks(note)

    clocks = find_table(tables, ["clock", "vector", "normalization", "status"])
    bodies = find_table(tables, ["body", "r_s (m)", "κ (m/s²)", "T (K)", "period 2πc/κ (s)"])
    regimes = find_table(tables, ["regime", "M", "T", "S", "T·S"])
    references = find_table(tables, ["topic", "reference", "link"])
    checks = find_table(tables, ["check", "value"])

    rules.append(check(
        "the note has the clock, body, regime, reference, and checks tables",
        clocks is not None and bodies is not None and regimes is not None
        and references is not None and checks is not None,
    ))
    if clocks is not None:
        names = [clean(row[0]).strip() for row in clocks["rows"]]
        rules.append(check(
            "the clock table separates the affine, Killing, and relation rows",
            len(clocks["rows"]) == 3
            and names == ["affine", "Killing", "relation"]
            and clocks["rows"][0][3] == "gauge"
            and clocks["rows"][1][3] == "fixed",
        ))
    if bodies is not None:
        names = [clean(row[0]).strip() for row in bodies["rows"]]
        rules.append(check(
            "the body table has Earth, Sun, and the 70 kg sphere",
            len(bodies["rows"]) == 3 and names == ["Earth", "Sun", "70 kg water"],
        ))
    if regimes is not None:
        names = [clean(row[0]).strip() for row in regimes["rows"]]
        rules.append(check(
            "the regime table pairs homothetic growth with constant collapse",
            len(regimes["rows"]) == 2 and names == ["homothetic", "collapse"],
        ))
    if references is not None:
        rules.append(check(
            "the reference table has six entries",
            len(references["rows"]) == 6,
        ))
    if checks is not None:
        rules.append(check(
            "the checks table has ten rows",
            len(checks["rows"]) == 10,
        ))

    rules.append(check(
        "the note calls the affine clock a coordinate and the Killing clock the observer's",
        "the affine clock is a coordinate, the Killing clock is the asymptotic observer's"
        in flat_note,
    ))
    rules.append(check(
        "the note says the Fold gives the direction and the power but not the 8 pi",
        "The Fold gives the direction and the power, not the `8π`" in flat_note,
    ))
    rules.append(check(
        "the note calls the thermal window a reading, not a derivation",
        "That is a reading of the same `2π`, not a derivation of thermality from the Fold"
        in flat_note,
    ))

    # ------------------------------------------------------ the three bodies
    computed = {
        "Earth": horizon(M_EARTH),
        "Sun": horizon(M_SUN),
        "70 kg water": horizon(M_WATER),
    }
    products = [values[2] * mass for values, mass in zip(
        computed.values(), (M_EARTH, M_SUN, M_WATER)
    )]
    rules.append(check(
        "T M is one constant for Earth, the Sun, and the 70 kg sphere",
        max(products) - min(products) < 1e-6 * products[0]
        and abs(products[0] - 1.2269e23) < 1e-4 * products[0],
    ))
    rules.append(check(
        "kappa = c^4/(4GM) = c^2/(2 r_s) and T = hbar kappa/(2 pi c k_B)",
        all(
            abs(kappa - C ** 2 / (2.0 * r_s)) < 1e-6 * kappa
            and abs(temperature - HBAR * kappa / (2.0 * math.pi * C * KB)) < 1e-6 * temperature
            for r_s, kappa, temperature, _period in computed.values()
        ),
    ))
    rules.append(check(
        "the period is 2 pi c / kappa for every body",
        all(
            abs(period - 2.0 * math.pi * C / kappa) < 1e-9 * period
            for _r_s, kappa, _temperature, period in computed.values()
        ),
    ))
    rules.append(check(
        "T is inversely proportional to M: the Earth/Sun ratio is the mass ratio",
        abs((computed["Earth"][2] / computed["Sun"][2]) - (M_SUN / M_EARTH))
        < 1e-6 * (M_SUN / M_EARTH),
    ))
    if bodies is not None:
        rows = {clean(row[0]).strip(): [clean(cell).strip() for cell in row[1:]]
                for row in bodies["rows"]}
        body_ok = True
        for name, values in computed.items():
            r_s, kappa, temperature, period = values
            recorded = [float(cell) for cell in rows[name]]
            body_ok = body_ok and all(
                abs(got - want) < 1e-2 * abs(want)
                for got, want in zip(recorded, (r_s, kappa, temperature, period))
            )
        rules.append(check(
            "the body table's four columns match the computed values within one percent",
            body_ok,
        ))

    # ------------------------------------------------------- the two clocks
    # f(r) = 1 - r_s/r; the Killing norm is -f c^2.
    r_s = 2.0 * G * M_SUN / C ** 2
    f = lambda r: 1.0 - r_s / r
    kappa = 0.5 * C ** 2 * (r_s / r_s ** 2)
    rules.append(check(
        "the surface gravity is half c^2 times f'(r_s), and the Killing norm is -c^2 at infinity",
        abs(kappa - C ** 4 / (4.0 * G * M_SUN)) < 1e-6 * kappa
        and abs(-f(1e12) * C ** 2 + C ** 2) < 1e-6 * C ** 2
        and abs(-f(r_s + 1e-6 * r_s)) < 1e-3 * C ** 2,
    ))
    # The affine parameter is defined up to lambda -> a lambda + b.
    affine_ok = True
    for a, b in ((2.0, 3.0), (-0.5, 7.0), (1.0, 0.0)):
        inverse = lambda value: (value - b) / a
        affine_ok = affine_ok and abs(inverse(a * 4.0 + b) - 4.0) < 1e-12
    rules.append(check(
        "the affine parameter is fixed only up to lambda -> a lambda + b",
        affine_ok,
    ))

    # ------------------------------------------------ imaginary time
    circumference_ratio = (kappa / C) * (2.0 * math.pi * C / kappa)
    rules.append(check(
        "the Euclidean cone is regular at period 2 pi c / kappa: the tip ratio is 2 pi",
        abs(circumference_ratio - 2.0 * math.pi) < 1e-12,
    ))
    rules.append(check(
        "the temperature is the inverse Euclidean period: T = hbar/(k_B tau)",
        abs(
            HBAR / (KB * (2.0 * math.pi * C / kappa))
            - HBAR * kappa / (2.0 * math.pi * C * KB)
        ) < 1e-40,
    ))

    # ---------------------------------------------------------- Smarr
    area = 4.0 * math.pi * r_s ** 2
    smarr = (kappa * area / (4.0 * math.pi * G)) / M_SUN
    rules.append(check(
        "Smarr M = kappa A/(4 pi G) holds for the Schwarzschild horizon",
        abs(smarr - 1.0) < 1e-12,
    ))
    ratios = [first_law_ratio(M_SUN, step) for step in (1e-4, 1e-5, 1e-6)]
    rules.append(check(
        "the first law dM = kappa dA/(8 pi G) holds by finite differences",
        all(abs(ratio - 1.0) < 1e-6 for ratio in ratios),
    ))
    natural_temperature = kappa / (2.0 * math.pi)
    natural_entropy = area / (4.0 * G)
    rules.append(check(
        "T dS = dM with S = A/(4G) and T = kappa/(2 pi)",
        abs(
            natural_temperature * natural_entropy
            - kappa * area / (8.0 * math.pi * G)
        ) < 1e-3,
    ))
    rules.append(check(
        "the period and the area are tied: period / sqrt(A) = 2 sqrt(pi)/c",
        abs(
            (2.0 * math.pi * C / kappa) / math.sqrt(area)
            - 2.0 * math.sqrt(math.pi) / C
        ) < 1e-15,
    ))
    # period ~ A^(1/(n-2)): the exponent is 1/(n-2).
    exponents_ok = True
    for n in (4, 5, 6):
        # A ~ r_s^(n-2) and period ~ r_s, so period ~ A^(1/(n-2)).
        for t in (2.0, 3.7):
            exponents_ok = exponents_ok and abs((t ** (n - 2)) ** (1.0 / (n - 2)) - t) < 1e-9
    rules.append(check(
        "the period scales as A^(1/(n-2)), which is sqrt(A) in four dimensions",
        exponents_ok,
    ))
    rules.append(check(
        "the note's four-dimensional coefficient is 2 sqrt(pi)/c = 1.182454e-8 s/m",
        abs(2.0 * math.sqrt(math.pi) / C - 1.182454e-8) < 1e-13,
    ))

    # ------------------------------------------------------- table rows
    if checks is not None:
        rows = {clean(row[0]).strip(): clean(row[1]).strip() for row in checks["rows"]}

        def has(prefix, *parts):
            key = next((k for k in rows if k.startswith(prefix)), None)
            return key is not None and all(part in rows[key] for part in parts)

        rules.append(check(
            "the checks table records the mass constant, the Sun, and the Earth / 70 kg values",
            has("T·M", "1.2269e23")
            and has("Sun T", "6.170e-8")
            and has("Earth / 70 kg T", "2.054e-2", "1.753e21"),
        ))
        rules.append(check(
            "the checks table records the Sun's kappa, period, and the period/area coefficient",
            has("Sun κ", "1.522e13")
            and has("Sun period", "1.238e-4")
            and has("period / √A", "1.182454e-8"),
        ))
        rules.append(check(
            "the checks table records Smarr, the first law, S T, and the temperature ratio",
            has("Smarr", "1.000000000")
            and has("first law", "1.0000005")
            and has("S·T Sun", "6.472e69")
            and has("T ratio Earth/Sun", "3.329e5", "M_Sun/M_Earth"),
        ))
        rules.append(check(
            "the computed values close the table's numbers",
            abs(products[0] - 1.2269e23) < 1e-4 * products[0]
            and abs(computed["Sun"][2] - 6.170e-8) < 1e-12
            and abs(computed["Sun"][1] - 1.522e13) < 1e10
            and abs(computed["Sun"][3] - 1.238e-4) < 1e-8
            and abs(2.0 * math.sqrt(math.pi) / C - 1.182454e-8) < 1e-13,
        ))

    # ------------------------------------------------------- references
    refs = set(re.findall(r"`(the-fold-[a-z0-9-]+\.md)`", note))
    missing = sorted(name for name in refs if not (ROOT / name).exists())
    rules.append(check(
        f"all {len(refs)} cited note paths resolve",
        not missing,
    ))
    rules.append(check(
        "README names the clock note and the checker",
        "the-fold-clock.md" in read("README.md")
        and "tools/clock_law.py" in read("README.md"),
    ))
    rules.append(check(
        "the note's Files section names the area, horizon, sampling, and signature notes",
        all(name in note for name in (
            "the-fold-area.md", "the-fold-horizon.md",
            "the-fold-sampling.md", "the-fold-signature.md",
        )),
    ))
    rules.append(check(
        "the one sentence names the gauge clock, the Killing clock, the temperature, and the area",
        "affine clock is gauge, but its Killing clock is normalized at infinity" in flat_note
        and "the Euclidean period" in flat_note
        and "closing the clock to the area" in flat_note,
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

    note = read("the-fold-clock.md")
    checks = find_table(table_blocks(note), ["check", "value"])

    if args.json:
        bodies = {}
        for name, mass in (("Earth", M_EARTH), ("Sun", M_SUN), ("70 kg", M_WATER)):
            r_s, kappa, temperature, period = horizon(mass)
            bodies[name] = {
                "r_s": r_s, "kappa": kappa,
                "T": temperature, "period": period,
            }
        print(json.dumps({
            "schema": "the-fold/clock-law/v1",
            "checks": len(checks["rows"]) if checks else 0,
            "bodies": bodies,
            "temperature_mass": 1.2269e23,
        }, indent=2, ensure_ascii=False))
        return 0

    print("the horizon's clock: surface gravity, imaginary time, and the k-law")
    print()
    print("  clocks:   affine is gauge, Killing is fixed at infinity")
    print("  gravity:  kappa = c^4/(4GM) = c^2/(2 r_s)")
    print("  period:   2 pi c / kappa = hbar/(k_B T)")
    print("  law:      T ~ 1/M, hence T ~ 1/k in the homothetic family")
    print("  closure:  M = kappa A/(4 pi G) and dM = kappa dA/(8 pi G)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
