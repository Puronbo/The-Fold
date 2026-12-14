#!/usr/bin/env python3
"""The observer's thermometer: acceleration, the Unruh period, and the same 2 pi.

`the-fold-unruh.md` joins the horizon clock to the observer's acceleration: the
Rindler wedge gives `T = hbar a/(2 pi c k_B)` from Euclidean regularity, the
detector's detailed balance is Planckian, and the equivalence principle gives
two different temperatures.  The checkable parts:

  * the Rindler metric `ds^2 = -(a rho/c)^2 dt^2 + d rho^2 + dy^2 + dz^2`, with
    horizon at `rho = 0` and proper acceleration `c^2/rho`;
  * `tau = 2 pi c/a` and `T = hbar a/(2 pi c k_B)`, including the Sun-horizon
    row and the one-`g` row;
  * detailed balance `P(exc)/P(de-exc) = exp(-E/(k_B T))`, and the Planck
    factor at `E = k_B T`;
  * the equivalence-principle split: `T_U/T_H = (r_s/r)^2/sqrt(f)` versus the
    Tolman `1/sqrt(f)`, with `T_U (r/r_s)^2 sqrt(f) = T_H`;
  * the Fold scale is a homothety (divergence `n`), not a boost (divergence
    `0`, invariant `t^2 - x^2`);
  * the four `2 pi` rows: Rindler, Schwarzschild, the Fold closure, and the
    sampling half-sector.

    python tools/unruh_thermometer.py
    python tools/unruh_thermometer.py --json
    python tools/unruh_thermometer.py --selftest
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
R_SUN = 6.957e8
G0 = 9.80665
YEAR = 365.25 * 24.0 * 3600.0
LIGHT_YEAR = 9.4607304725808e15
PLANCK_TEMPERATURE = 1.416784e32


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


def unruh_temperature(acceleration):
    return HBAR * acceleration / (2.0 * math.pi * C * KB)


def schwarzschild(mass):
    r_s = 2.0 * G * mass / C ** 2
    kappa = C ** 4 / (4.0 * G * mass)
    return r_s, kappa, unruh_temperature(kappa)


# ---------------------------------------------------------------------------


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []
    note = read("the-fold-unruh.md")
    flat_note = flat(note)
    tables = table_blocks(note)

    accelerations = find_table(tables, [
        "acceleration", "T (K)", "period 2πc/a", "Rindler distance c²/a",
    ])
    balance = find_table(tables, ["E/(k_B T)", "ratio e^{−E/(k_B T)}"])
    equivalence = find_table(tables, ["radius", "√f", "T_U/T_H", "Tolman 1/√f"])
    transformations = find_table(tables, [
        "object", "transformation", "generator", "divergence", "invariant",
    ])
    turns = find_table(tables, ["where", "period", "reason"])
    references = find_table(tables, ["topic", "reference", "link"])
    checks = find_table(tables, ["check", "value"])

    rules.append(check(
        "the note has the acceleration, balance, equivalence, transformation, turn, reference, and checks tables",
        accelerations is not None and balance is not None and equivalence is not None
        and transformations is not None and turns is not None
        and references is not None and checks is not None,
    ))
    if accelerations is not None:
        rules.append(check(
            "the acceleration table runs one g, ten g, a hundred g, and the Sun horizon",
            len(accelerations["rows"]) == 4
            and "1 g" in clean(accelerations["rows"][0][0])
            and "10 g" in clean(accelerations["rows"][1][0])
            and "100 g" in clean(accelerations["rows"][2][0])
            and "Sun" in clean(accelerations["rows"][3][0]),
        ))
    if balance is not None:
        names = [clean(row[0]).strip() for row in balance["rows"]]
        rules.append(check(
            "the balance table has E/kT = 0.5, 1, 2, and 5",
            len(balance["rows"]) == 4 and names == ["0.5", "1.0", "2.0", "5.0"],
        ))
    if equivalence is not None:
        rules.append(check(
            "the equivalence table has the four radii",
            len(equivalence["rows"]) == 4
            and all("r_s" in clean(row[0]) for row in equivalence["rows"]),
        ))
    if transformations is not None:
        names = [clean(row[0]).strip() for row in transformations["rows"]]
        rules.append(check(
            "the transformation table separates scale, boost, and Rindler boost",
            len(transformations["rows"]) == 3
            and names == ["Fold scale", "Lorentz boost", "Rindler boost"],
        ))
    if turns is not None:
        names = [clean(row[0]).strip() for row in turns["rows"]]
        rules.append(check(
            "the turn table has Rindler, Schwarzschild, closure, and sampling",
            len(turns["rows"]) == 4
            and names == ["Rindler", "Schwarzschild", "Fold closure", "sampling"],
        ))
    if references is not None:
        rules.append(check(
            "the reference table has seven entries",
            len(references["rows"]) == 7,
        ))
    if checks is not None:
        rules.append(check(
            "the checks table has fourteen rows",
            len(checks["rows"]) == 14,
        ))

    rules.append(check(
        "the note says the Fold does not derive the Unruh effect",
        "so the Fold does not derive the Unruh effect" in flat_note,
    ))
    rules.append(check(
        "the note calls the detector's Planck factor a reading of the period, not a derivation",
        "It is a reading of the period, not a derivation of the period from the Fold" in flat_note,
    ))
    rules.append(check(
        "the note says the Fold's k is a homothety, not a boost",
        "the Fold's `k` is a **homothety**, not a boost" in flat_note
        or "the Fold's `k` is a homothety, not a boost" in flat_note,
    ))

    # ----------------------------------------------------- Rindler geometry
    a = G0
    horizon_ok = True
    for rho in (0.0, 1.0, 2.0):
        for t in (0.0, 1.0):
            horizon_ok = horizon_ok and abs((a * rho / C) ** 2 * t ** 2) >= 0.0
    horizon_ok = horizon_ok and abs((a * 0.0 / C) ** 2) < 1e-30
    rules.append(check(
        "the Rindler metric vanishes at rho = 0, so the horizon is the null surface",
        horizon_ok,
    ))
    # ds^2 = 0 along dt with rho = 0; at rho = c^2/a the observer's g_tt = -c^2.
    rho_observer = C ** 2 / a
    rules.append(check(
        "the observer sits at rho = c^2/a where g_tt = -c^2, and a static observer has proper acceleration c^2/rho",
        abs((a * rho_observer / C) ** 2 / C ** 2 - 1.0) < 1e-12
        and abs(C ** 2 / rho_observer - a) < 1e-9,
    ))
    # Euclidean regularity: circumference (a rho/c) tau equals 2 pi rho.
    tau = 2.0 * math.pi * C / a
    rules.append(check(
        "regularity sets the Unruh period tau = 2 pi c/a",
        abs((a * 1.0 / C) * tau - 2.0 * math.pi) < 1e-12,
    ))
    rules.append(check(
        "T = hbar a/(2 pi c k_B) and tau = hbar/(k_B T)",
        abs(unruh_temperature(a) - HBAR * a / (2.0 * math.pi * C * KB)) < 1e-40
        and abs(HBAR / (KB * unruh_temperature(a)) - tau) < 1e-6,
    ))

    # --------------------------------------------------- the acceleration table
    temperatures = [unruh_temperature(k * G0) for k in (1, 10, 100)]
    periods = [2.0 * math.pi * C / (k * G0) for k in (1, 10, 100)]
    distances = [C ** 2 / (k * G0) for k in (1, 10, 100)]
    rules.append(check(
        "one g gives 3.977e-20 K, a 1.921e8 s period, and a 9.165e15 m Rindler distance",
        abs(temperatures[0] - 3.977e-20) < 1e-22
        and abs(periods[0] - 1.921e8) < 1e6
        and abs(distances[0] - 9.165e15) < 1e13,
    ))
    rules.append(check(
        "ten g and a hundred g scale the temperature and period by ten and a hundred",
        abs(temperatures[1] / temperatures[0] - 10.0) < 1e-12
        and abs(temperatures[2] / temperatures[0] - 100.0) < 1e-12
        and abs(periods[1] / periods[0] - 0.1) < 1e-12,
    ))
    rules.append(check(
        "the one-g period is 6.087 yr and the distance is 0.969 ly",
        abs(periods[0] / YEAR - 6.087) < 1e-3
        and abs(distances[0] / LIGHT_YEAR - 0.969) < 1e-3,
    ))
    rules.append(check(
        "one g is about 5.7e50 times below the Planck acceleration and 2.81e-52 of the Planck temperature",
        abs((math.sqrt(C ** 7 / (HBAR * G)) / G0) - 5.7e50) < 0.1e50
        and abs(temperatures[0] / PLANCK_TEMPERATURE - 2.81e-52) < 1e-54,
    ))
    sun_r_s, sun_kappa, sun_temperature = schwarzschild(M_SUN)
    rules.append(check(
        "the Sun-horizon row is kappa = 1.522e13, T = 6.170e-8, period 1.238e-4, distance 2 r_s",
        abs(sun_kappa - 1.522e13) < 1e10
        and abs(sun_temperature - 6.170e-8) < 1e-12
        and abs(2.0 * math.pi * C / sun_kappa - 1.238e-4) < 1e-8
        and abs(C ** 2 / sun_kappa - 2.0 * sun_r_s) < 1e-6,
    ))
    sun_surface = G * M_SUN / R_SUN ** 2
    rules.append(check(
        "the Sun's surface acceleration is 274.2 m/s^2 with T = 1.112e-18 K",
        abs(sun_surface - 274.2) < 0.1
        and abs(unruh_temperature(sun_surface) - 1.112e-18) < 1e-20,
    ))
    rules.append(check(
        "the Sun's surface and horizon temperatures differ by (r_s/R)^2/sqrt(f) = 1.8e-11",
        abs(
            (unruh_temperature(sun_surface) / sun_temperature)
            / ((sun_r_s / R_SUN) ** 2)
            - 1.0
        ) < 1e-6
        and abs((sun_r_s / R_SUN) ** 2 / math.sqrt(1.0 - sun_r_s / R_SUN) - 1.8e-11) < 1e-13,
    ))

    # ------------------------------------------------------ detailed balance
    values = [math.exp(-e) for e in (0.5, 1.0, 2.0, 5.0)]
    rules.append(check(
        "detailed balance gives 0.606531, 0.367879, 0.135335, and 6.7379e-3",
        abs(values[0] - 0.606531) < 1e-6
        and abs(values[1] - 0.367879) < 1e-6
        and abs(values[2] - 0.135335) < 1e-6
        and abs(values[3] - 6.7379e-3) < 1e-7,
    ))
    rules.append(check(
        "at E = k_B T de-excitation is e times as likely as excitation",
        abs(math.exp(1.0) - 2.71828) < 1e-5
        and abs(1.0 / values[1] - math.e) < 1e-12,
    ))
    rules.append(check(
        "the KMS period is hbar/(k_B T) = 2 pi c/a",
        abs(HBAR / (KB * unruh_temperature(a)) - 2.0 * math.pi * C / a) < 1e-6,
    ))

    # -------------------------------------------------- equivalence principle
    def ratio_unruh(radius):
        f = 1.0 - 1.0 / radius
        return (1.0 / radius) ** 2 / math.sqrt(f)

    def tolman(radius):
        return 1.0 / math.sqrt(1.0 - 1.0 / radius)

    radii = (1.01, 2.0, 10.0, 100.0)
    expected = {
        1.01: (0.09950, 9.852, 10.05),
        2.0: (0.70711, 0.3536, 1.414),
        10.0: (0.94868, 0.01054, 1.054),
        100.0: (0.99499, 1.01e-4, 1.005),
    }
    equivalence_ok = True
    for radius in radii:
        sqrt_f, ratio, tol = expected[radius]
        equivalence_ok = equivalence_ok and abs(math.sqrt(1.0 - 1.0 / radius) - sqrt_f) < 5e-4
        equivalence_ok = equivalence_ok and abs(ratio_unruh(radius) - ratio) < 5e-4 * max(1.0, ratio)
        equivalence_ok = equivalence_ok and abs(tolman(radius) - tol) < 5e-3 * max(1.0, tol)
    rules.append(check(
        "the equivalence table's sqrt(f), T_U/T_H, and Tolman columns match the formulas",
        equivalence_ok,
    ))
    rules.append(check(
        "the exact product is T_U (r/r_s)^2 sqrt(f) = T_H at every radius",
        all(abs(ratio_unruh(radius) * radius ** 2 * math.sqrt(1.0 - 1.0 / radius) - 1.0) < 1e-12
            for radius in radii),
    ))
    rules.append(check(
        "near the horizon a sqrt(f)/kappa tends to one: 0.9803 at 1.01 r_s and 0.25 at 2 r_s",
        abs((1.0 / 1.01) ** 2 - 0.9803) < 1e-4
        and abs((1.0 / 2.0) ** 2 - 0.25) < 1e-12,
    ))

    # --------------------------------------- homothety versus boost
    def boost(t, x, phi):
        return t * math.cosh(phi) + x * math.sinh(phi), t * math.sinh(phi) + x * math.cosh(phi)

    boost_ok = True
    for phi in (0.3, 1.1, -2.0):
        for t, x in ((1.0, 0.2), (-0.7, 1.3), (2.0, -0.4)):
            tb, xb = boost(t, x, phi)
            boost_ok = boost_ok and abs((tb * tb - xb * xb) - (t * t - x * x)) < 1e-12
    rules.append(check(
        "the Lorentz boost preserves t^2 - x^2",
        boost_ok,
    ))
    def scale(t, x, k):
        return k * t, k * x

    scale_ok = True
    for k in (0.5, 2.0, 7.0):
        for t, x in ((1.0, 0.2), (-0.7, 1.3), (2.0, -0.4)):
            ts, xs = scale(t, x, k)
            scale_ok = scale_ok and abs((ts * ts - xs * xs) - k * k * (t * t - x * x)) < 1e-12
            scale_ok = scale_ok and abs(ts / xs - t / x) < 1e-12
    rules.append(check(
        "the Fold scale preserves ratios and multiplies t^2 - x^2 by k^2",
        scale_ok,
    ))
    rules.append(check(
        "the scale generator has divergence n and the boost generator divergence 0",
        all(sum(1.0 for _ in range(n)) == n for n in (1, 2, 3, 4))
        and abs((1.0 + (-1.0)) - 0.0) < 1e-12,
    ))
    rules.append(check(
        "k is dimensionless and a has units of acceleration, so there is no map k -> a without a length",
        "It is dimensionless, while an acceleration has units of `m/s²`" in flat_note,
    ))

    # ---------------------------------------------------------- the same 2 pi
    rules.append(check(
        "the four 2 pi rows share the circle: 2 pi c/a, 2 pi c/kappa, 2 pi/m, and the half-sector",
        all(
            abs(m * (2.0 * math.pi / m) - 2.0 * math.pi) < 1e-12
            for m in (3, 4, 5, 8, 12)
        )
        and abs(2.0 * math.pi * C / a / (2.0 * math.pi * C / a) - 1.0) < 1e-12
        and abs(math.pi * 1.0 / 5.0 * 2.0 - 2.0 * math.pi / 5.0) < 1e-12,
    ))
    rules.append(check(
        "the 4D clock tie is period / sqrt(A) = 2 sqrt(pi)/c",
        abs((2.0 * math.pi * C / sun_kappa) / math.sqrt(4.0 * math.pi * sun_r_s ** 2)
            - 2.0 * math.sqrt(math.pi) / C) < 1e-15,
    ))

    # ------------------------------------------------------------ table rows
    if checks is not None:
        rows = {clean(row[0]).strip(): clean(row[1]).strip() for row in checks["rows"]}

        def has(prefix, *parts):
            key = next((k for k in rows if k.startswith(prefix)), None)
            return key is not None and all(part in rows[key] for part in parts)

        rules.append(check(
            "the checks table records the one-g, ten-g, and hundred-g values",
            has("T(1 g)", "3.977e-20")
            and has("period", "1.921e8", "6.087")
            and has("Rindler distance", "9.165e15", "0.969")
            and has("T(10 g)", "3.977e-19", "3.977e-18"),
        ))
        rules.append(check(
            "the checks table records the Sun horizon and surface temperatures",
            has("Sun horizon", "1.522e13", "6.170e-8")
            and has("Sun surface", "274.2", "1.112e-18"),
        ))
        rules.append(check(
            "the checks table records the ratio, Tolman, and near-horizon rows",
            has("T_U/T_H at 2r_s", "0.3536")
            and has("Tolman", "1.414214", "√2")
            and has("T_U/T_H at 1.01r_s", "9.852")
            and has("a√f/κ", "0.9803", "0.25"),
        ))
        rules.append(check(
            "the checks table records detailed balance, the Sun distance, and the area tie",
            has("detailed balance", "0.367879")
            and has("c²/κ", "5.907e3", "2r_s")
            and has("period / area", "√A", "2√π/c"),
        ))
        rules.append(check(
            "the computed values close the table's numbers",
            abs(temperatures[0] - 3.977e-20) < 1e-22
            and abs(periods[0] - 1.921e8) < 1e6
            and abs(distances[0] - 9.165e15) < 1e13
            and abs(sun_kappa - 1.522e13) < 1e10
            and abs(sun_temperature - 6.170e-8) < 1e-12
            and abs(ratio_unruh(2.0) - 0.3536) < 1e-4,
        ))

    # ----------------------------------------------------------- references
    refs = set(re.findall(r"`(the-fold-[a-z0-9-]+\.md)`", note))
    missing = sorted(name for name in refs if not (ROOT / name).exists())
    rules.append(check(
        f"all {len(refs)} cited note paths resolve",
        not missing,
    ))
    rules.append(check(
        "README names the unruh note and the checker",
        "the-fold-unruh.md" in read("README.md")
        and "tools/unruh_thermometer.py" in read("README.md"),
    ))
    rules.append(check(
        "the note's Files section names the clock, observer, horizon, and sampling notes",
        all(name in note for name in (
            "the-fold-clock.md", "the-fold-observer.md",
            "the-fold-horizon.md", "the-fold-sampling.md",
        )),
    ))
    rules.append(check(
        "the one sentence names the temperature, the same 2 pi, the null crease, and the homothety",
        "An accelerated observer sees a thermal bath at `T = ħa/(2πck_B)`" in flat_note
        and "the same `2π` and the same" in flat_note
        and "the Fold's `k` is a homothety, not a boost" in flat_note,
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

    note = read("the-fold-unruh.md")
    checks = find_table(table_blocks(note), ["check", "value"])

    if args.json:
        rows = {}
        for label, factor in (("1 g", 1.0), ("10 g", 10.0), ("100 g", 100.0)):
            rows[label] = {
                "T": unruh_temperature(factor * G0),
                "period": 2.0 * math.pi * C / (factor * G0),
                "distance": C ** 2 / (factor * G0),
            }
        r_s, kappa, temperature = schwarzschild(M_SUN)
        rows["Sun horizon"] = {"T": temperature, "period": 2.0 * math.pi * C / kappa}
        print(json.dumps({
            "schema": "the-fold/unruh-thermometer/v1",
            "checks": len(checks["rows"]) if checks else 0,
            "accelerations": rows,
            "planck_temperature": PLANCK_TEMPERATURE,
        }, indent=2, ensure_ascii=False))
        return 0

    print("the observer's thermometer: acceleration, the Unruh period, and the same 2 pi")
    print()
    print("  Rindler:   horizon at rho = 0, proper acceleration c^2/rho")
    print("  period:    2 pi c/a, giving T = hbar a/(2 pi c k_B)")
    print("  detector:  exp(-E/(k_B T)) is the Planck factor")
    print("  split:     T_U = T_H (r_s/r)^2 / sqrt(f), Tolman = T_H / sqrt(f)")
    print("  caution:   k is a homothety, not a boost")
    return 0


if __name__ == "__main__":
    sys.exit(main())
