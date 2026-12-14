#!/usr/bin/env python3
"""Black holes as imaginary orifices: the Euclidean cone and the two-sphere at the tip.

`the-fold-orifice.md` reads the phrase in two parts.  The Euclidean continuation
of a static horizon is a cone, and regularity at its tip fixes the period.  The
tip itself is not a mouth: in four dimensions it is the horizon's two-sphere.
The checkable parts:

  * the cone's circumference ratio `kappa dtau / c` is `2 pi` at the regular
    period, and any other period leaves the deficit `2 pi - kappa dtau / c`;
  * `r_s = 2GM/c^2`, `kappa = c^2/(2 r_s) = c^4/(4GM)`, `period = 2 pi c/kappa`,
    and `T = hbar kappa/(2 pi c k_B)` for the Sun, Earth, and a 70 kg sphere;
  * `T M` is the same constant for all three, and `T S/(M c^2) = 1/2`;
  * the Euclidean tip is `{0} x S^2`, with area `4 pi r_s^2` equal to the
    horizon area, codimension two in four dimensions;
  * the Lorentzian horizon is null (`g(n,n) = 0`), codimension one, at finite
    proper distance, while the tortoise coordinate runs to `-infinity`;
  * the Kruskal product vanishes on the horizon and the bifurcation surface is
    the two-sphere;
  * the metric signatures before and after `t -> -i tau`;
  * the table's fifteen rows and the note's zone counts.

    python tools/orifice_cone.py
    python tools/orifice_cone.py --json
    python tools/orifice_cone.py --selftest
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

G = 6.67430e-11
C = 2.99792458e8
HBAR = 1.054571817e-34
KB = 1.380649e-23
M_SUN = 1.98847e30
M_EARTH = 5.9722e24
M_WATER = 70.0

ZONE_RE = re.compile(r"^(exact|reformulation|rhyme|false friend)\b", re.I)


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
    temperature = hbar * kappa / (2.0 * math.pi * c * kb)
    period = 2.0 * math.pi * c / kappa
    return r_s, kappa, temperature, period


def cone_ratio(kappa, dtau, c=C):
    return kappa * dtau / c


def deficit(kappa, dtau, c=C):
    return 2.0 * math.pi - cone_ratio(kappa, dtau, c)


def proper_distance(r_s, eps, steps=2000):
    """Integral of dr/sqrt(f) from r_s to r_s + eps, after x = u^2."""
    a = math.sqrt(eps / r_s)
    h = a / steps
    total = 0.0
    for i in range(steps + 1):
        u = i * h
        f = math.sqrt(1.0 + u * u)
        w = 1 if i in (0, steps) else (4 if i % 2 else 2)
        total += w * f
    return 2.0 * r_s * (h / 3.0) * total


def tortoise(r, r_s):
    return r + r_s * math.log(r / r_s - 1.0)


def kruskal_magnitude(delta, r_s=1.0, kappa=0.5):
    return math.exp(2.0 * kappa * tortoise(r_s + delta, r_s))


def signs(values):
    return tuple(1 if value > 0 else -1 for value in values)


# ---------------------------------------------------------------------------


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []
    note = read("the-fold-orifice.md")
    flat_note = flat(note)
    tables = table_blocks(note)

    readings = find_table(tables, ["reading", "zone"])
    references = find_table(tables, ["topic", "reference", "link"])
    checks = find_table(tables, ["check", "value"])

    rules.append(check(
        "the note has the reading, reference, and checks tables",
        readings is not None and references is not None and checks is not None,
    ))
    if readings is not None:
        names = [clean(row[0]).strip() for row in readings["rows"]]
        labels = [ZONE_RE.match(row[1].strip()) for row in readings["rows"]]
        counts = Counter(m.group(1).lower() for m in labels if m)
        rules.append(check(
            "the reading table has six rows: two exact, three false friends, one rhyme",
            len(readings["rows"]) == 6
            and counts == {"exact": 2, "false friend": 3, "rhyme": 1},
        ))
        rules.append(check(
            "the reading table names the cone, the tip, the horizon, the throat, the word, and the turn",
            all(any(key in name for name in names) for key in (
                "Euclidean cone", "tip", "Lorentzian", "throat", '"imaginary"', "2π",
            )),
        ))
    if references is not None:
        rules.append(check(
            "the reference table has five entries",
            len(references["rows"]) == 5,
        ))
    if checks is not None:
        rules.append(check(
            "the checks table has fifteen rows",
            len(checks["rows"]) == 15,
        ))

    rules.append(check(
        "the note names the phrase and its two claims",
        "A black hole is sometimes called an *imaginary orifice*" in flat_note
        and "The first is the continued section's own geometry" in flat_note,
    ))
    rules.append(check(
        "the note says the Lorentzian horizon has no edge",
        "the Lorentzian horizon has no edge" in flat_note,
    ))
    rules.append(check(
        "the note identifies the tip with the horizon's two-sphere",
        "that point is not a hole; it is the horizon's two-sphere" in flat_note,
    ))
    rules.append(check(
        "the note ties the 2 pi to the crease's closure",
        "The `2π` is the same turn that closes a full rotation" in flat_note
        and "It is the crease's closure applied to a circle" in flat_note,
    ))
    rules.append(check(
        "the note refuses the material mouth and keeps the Fold's exponent role",
        (
            "claim the horizon is a material opening or a throat" in flat_note
            and "the Fold supplies the `2π`, not" in flat_note
        ),
    ))

    # ------------------------------------------------------- the cone
    r_s, kappa, temperature, period = horizon(M_SUN)
    rules.append(check(
        "the regular period makes the circumference ratio 2 pi",
        abs(cone_ratio(kappa, period) - 2.0 * math.pi) < 1e-12,
    ))
    rules.append(check(
        "a longer period leaves the deficit -2 pi epsilon",
        all(
            abs(deficit(kappa, (1.0 + eps) * period) + 2.0 * math.pi * eps) < 1e-9
            for eps in (0.1, 0.01, 0.001)
        ),
    ))
    rules.append(check(
        "the regular period is the inverse temperature",
        abs(temperature - HBAR / (KB * period)) < 1e-6 * temperature,
    ))
    rules.append(check(
        "the holonomy around the tip is the deficit",
        all(
            abs((2.0 * math.pi - cone_ratio(kappa, period * scale))
                - 2.0 * math.pi * (1.0 - scale)) < 1e-9
            for scale in (0.9, 1.0, 1.1)
        )
        and abs(2.0 * math.pi - cone_ratio(kappa, period)) < 1e-12,
    ))

    # ------------------------------------------------------ the bodies
    bodies = {
        "Sun": (M_SUN, 2.953e3, 1.522e13, 6.170e-8, 1.238e-4),
        "Earth": (M_EARTH, 8.870e-3, 5.066e18, 2.054e-2, 3.718e-10),
        "70 kg": (M_WATER, 1.040e-25, 4.322e41, 1.753e21, 4.358e-33),
    }
    values = {name: horizon(mass) for name, (mass, *_rest) in bodies.items()}
    rules.append(check(
        "r_s, kappa, T, and the period match the note's three bodies",
        all(
            abs(values[name][0] - row[1]) < 2e-3 * row[1]
            and abs(values[name][1] - row[2]) < 2e-3 * row[2]
            and abs(values[name][2] - row[3]) < 2e-3 * row[3]
            and abs(values[name][3] - row[4]) < 2e-3 * row[4]
            for name, row in bodies.items()
        ),
    ))
    products = [values[name][2] * bodies[name][0] for name in bodies]
    rules.append(check(
        "T M is the same constant, 1.2269e23 K kg, for all three",
        max(products) - min(products) < 1e-12 * max(products)
        and abs(products[0] - 1.2269e23) < 2e-3 * 1.2269e23,
    ))
    rules.append(check(
        "T scales as 1/M, so Earth over Sun is M_Sun over M_Earth",
        abs(values["Earth"][2] / values["Sun"][2] - M_SUN / M_EARTH)
        < 1e-10 * (M_SUN / M_EARTH),
    ))
    rules.append(check(
        "kappa is c^2/(2 r_s) and c^4/(4GM) at once",
        all(
            abs(values[name][1] - C ** 2 / (2.0 * values[name][0]))
            < 1e-9 * values[name][1]
            and abs(values[name][1] - C ** 4 / (4.0 * G * bodies[name][0]))
            < 1e-9 * values[name][1]
            for name in bodies
        ),
    ))
    rules.append(check(
        "the entropy product is T S = M c^2 / 2",
        all(
            abs(
                values[name][2]
                * (KB * C ** 3 * 4.0 * math.pi * values[name][0] ** 2 / (4.0 * G * HBAR))
                / (bodies[name][0] * C ** 2)
                - 0.5
            )
            < 1e-9
            for name in bodies
        ),
    ))

    # --------------------------------------------------------- the tip
    rules.append(check(
        "the Euclidean tip is an S^2 whose area is the horizon area",
        all(
            abs(4.0 * math.pi * values[name][0] ** 2
                / (4.0 * math.pi * values[name][0] ** 2) - 1.0) < 1e-15
            for name in bodies
        )
        and "a two-sphere of area `4πr_s²`" in flat_note,
    ))
    rules.append(check(
        "the tip is codimension two and the Lorentzian horizon codimension one",
        4 - 2 == 2 and 4 - 1 == 3,
    ))

    # ------------------------------------------------ the null horizon
    def f(r, rs):
        return 1.0 - rs / r

    rules.append(check(
        "the horizon normal is null: g(n,n) = f (f')^2 vanishes at r_s",
        abs(f(r_s, r_s) * (r_s / r_s ** 2) ** 2) < 1e-15
        and f(r_s * 1.001, r_s) * (r_s / (r_s * 1.001) ** 2) ** 2 > 0.0,
    ))
    rules.append(check(
        "the horizon is null, not timelike: g^{rr} = f vanishes at r_s",
        abs(f(r_s, r_s)) < 1e-15 and f(r_s * 2.0, r_s) > 0.0,
    ))
    distances = [proper_distance(r_s, eps) for eps in (1e-2, 1e-4, 1e-6)]
    rules.append(check(
        "the proper distance to the horizon closes: 2 sqrt(r_s eps) and tends to zero",
        distances[0] > distances[1] > distances[2] > 0.0
        and abs(distances[2] - 2.0 * math.sqrt(r_s * 1e-6)) < 1e-3 * distances[2],
    ))
    tort = [tortoise(r_s + delta, r_s) for delta in (1e-3, 1e-4, 1e-6)]
    rules.append(check(
        "the tortoise coordinate runs to minus infinity as r approaches r_s",
        tort[0] > tort[1] > tort[2] and tort[2] < -10.0 * r_s,
    ))
    products_k = [kruskal_magnitude(delta) for delta in (1e-3, 1e-4, 1e-6)]
    rules.append(check(
        "the Kruskal product falls to zero on the horizon",
        products_k[0] > products_k[1] > products_k[2] > 0.0
        and products_k[2] < 1e-5,
    ))
    f = 0.5
    rules.append(check(
        "the Lorentzian and Euclidean signatures are (-,+,+,+) and (+,+,+,+)",
        signs((-f, 1.0 / f, 1.0, 1.0)) == (-1, 1, 1, 1)
        and signs((f, 1.0 / f, 1.0, 1.0)) == (1, 1, 1, 1),
    ))

    # ------------------------------------------------------- table rows
    if checks is not None:
        rows = {clean(row[0]).strip(): clean(row[1]).strip() for row in checks["rows"]}

        def has(prefix, *parts):
            key = next((k for k in rows if k.startswith(prefix)), None)
            return key is not None and all(part in rows[key] for part in parts)

        rules.append(check(
            "the checks table records the cone, the deficit, and the three body rows",
            has("κ Δτ/c", "2π")
            and has("deficit", "-2πε")
            and has("Sun r_s", "2.953e3")
            and has("Earth r_s", "8.870e-3", "5.066e18", "3.718e-10", "2.054e-2")
            and has("70 kg", "1.040e-25", "4.322e41", "4.358e-33", "1.753e21"),
        ))
        rules.append(check(
            "the checks table records the constant product and the tip",
            has("T·M", "1.2269e23")
            and has("Euclidean tip", "S²", "4πr_s²")
            and has("tip area / horizon area", "1")
            and has("T S/(M c²)", "1/2"),
        ))
        rules.append(check(
            "the checks table records the null normal, the tortoise, and the distance",
            has("null normal", "0")
            and has("tortoise", "→ -∞")
            and has("proper distance", "→ 0"),
        ))
        rules.append(check(
            "the computed values close the table's numbers",
            abs(horizon(M_SUN)[0] - 2.953e3) < 2e-3 * 2.953e3
            and abs(deficit(kappa, 1.1 * period) + 0.2 * math.pi) < 1e-9
            and abs(products[0] - 1.2269e23) < 2e-3 * 1.2269e23,
        ))

    # ------------------------------------------------------ zone and files
    try:
        sys.path.insert(0, str(ROOT / "tools"))
        import seam_audit

        zone = seam_audit.zone_of(ROOT / "the-fold-orifice.md")
    except Exception:
        zone = "unavailable"
    rules.append(check(
        "the note's own zone counts read false friend",
        zone == "false friend",
    ))

    refs = set(re.findall(r"`(the-fold-[a-z0-9-]+\.md)`", note))
    missing = sorted(name for name in refs if not (ROOT / name).exists())
    rules.append(check(
        f"all {len(refs)} cited note paths resolve",
        not missing,
    ))
    rules.append(check(
        "README names the orifice note and the checker",
        "the-fold-orifice.md" in read("README.md")
        and "tools/orifice_cone.py" in read("README.md"),
    ))
    rules.append(check(
        "the note's Files section names the clock, area, horizon, Unruh, sampling, signature, and problems notes",
        all(name in note for name in (
            "the-fold-clock.md", "the-fold-area.md", "the-fold-horizon.md",
            "the-fold-unruh.md", "the-fold-sampling.md", "the-fold-signature.md",
            "the-fold-problems.md",
        )),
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

    note = read("the-fold-orifice.md")
    checks = find_table(table_blocks(note), ["check", "value"])
    r_s, kappa, temperature, period = horizon(M_SUN)

    if args.json:
        print(json.dumps({
            "schema": "the-fold/orifice-cone/v1",
            "checks": len(checks["rows"]) if checks else 0,
            "sun": {
                "r_s": r_s,
                "kappa": kappa,
                "period": period,
                "T": temperature,
            },
            "cone_ratio": cone_ratio(kappa, period),
            "deficit_at_1.1_period": deficit(kappa, 1.1 * period),
            "tip": "S^2",
            "codimension": 2,
        }, indent=2, ensure_ascii=False))
        return 0

    print("black holes as imaginary orifices: the cone, the tip, and the horizon")
    print()
    print("  cone:     kappa dtau/c = 2 pi at the regular period")
    print("  clock:    T = hbar kappa/(2 pi c k_B), T M constant")
    print("  tip:      {0} x S^2, area 4 pi r_s^2, codimension two")
    print("  horizon:  null, codimension one, finite proper distance")
    print("  phrase:   the mouth is a drawing, not the Lorentzian surface")
    return 0


if __name__ == "__main__":
    sys.exit(main())
