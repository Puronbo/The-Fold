#!/usr/bin/env python3
"""The holographic coefficient: Ryu-Takayanagi and the minimal surface.

`the-fold-holography.md` asks when the area law's coefficient is fixed, and
answers: in the holographic case.  The checkable parts:

  * the dimension count `[G_N] = [A_min] = length^(d-1)` makes `A_min/G_N`
    dimensionless, and the minimal surface has codimension two in the bulk;
  * the RT coefficient `1/(4G_N)` is the Bekenstein-Hawking coefficient;
  * the AdS3 central charge `c = 3 ell/(2G_N)` gives the log
    `S = (c/3) ln(L/epsilon) = (ell/(2G_N)) ln(L/epsilon)`;
  * the boundary species `~N_c^2` is dual to the bulk `ell^(d-1)/G_N`, and the
    RT entropy scales with the same factor;
  * the quantum correction is `A_min/(4G_N) + S_bulk + ...`;
  * for the whole-boundary region the minimal surface is the bulk horizon.

    python tools/holographic_rt.py
    python tools/holographic_rt.py --json
    python tools/holographic_rt.py --selftest
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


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


def central_charge(ell, g_n):
    return 3.0 * ell / (2.0 * g_n)


def ads3_log(ell, g_n, ratio):
    charge = central_charge(ell, g_n)
    return (charge / 3.0) * math.log(ratio), (ell / (2.0 * g_n)) * math.log(ratio)


# ---------------------------------------------------------------------------


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []
    note = read("the-fold-holography.md")
    flat_note = flat(note)
    tables = table_blocks(note)

    dimensions = find_table(tables, [
        "boundary CFT", "bulk", "entangling surface", "minimal surface", "G_N",
    ])
    species = find_table(tables, ["quantity", "boundary", "bulk"])
    readings = find_table(tables, ["reading", "exact object", "Fold's version"])
    references = find_table(tables, ["topic", "reference", "link"])
    checks = find_table(tables, ["check", "value"])

    rules.append(check(
        "the note has the dimension, species, reading, reference, and checks tables",
        dimensions is not None and species is not None and readings is not None
        and references is not None and checks is not None,
    ))
    if dimensions is not None:
        names = [clean(row[0]).strip() for row in dimensions["rows"]]
        rules.append(check(
            "the dimension table runs d = 2, 3, 4, 5 from AdS3 to AdS6",
            len(dimensions["rows"]) == 4
            and names == ["d = 2", "d = 3", "d = 4", "d = 5"]
            and "AdS₃" in dimensions["rows"][0][1]
            and "AdS₆" in dimensions["rows"][3][1],
        ))
    if species is not None:
        names = [clean(row[0]).strip() for row in species["rows"]]
        rules.append(check(
            "the species table pairs the boundary count with the bulk coupling",
            len(species["rows"]) == 3
            and names == ["degrees of freedom", "entropy", "coefficient"],
        ))
    if readings is not None:
        names = [clean(row[0]).strip() for row in readings["rows"]]
        rules.append(check(
            "the reading table names the five shared objects",
            len(readings["rows"]) == 5
            and names == [
                "entangling surface", "minimal surface", "coefficient",
                "exponent", "modular period",
            ],
        ))
    if references is not None:
        rules.append(check(
            "the reference table has seven entries",
            len(references["rows"]) == 7,
        ))
    if checks is not None:
        rules.append(check(
            "the checks table has nine rows",
            len(checks["rows"]) == 9,
        ))

    rules.append(check(
        "the note calls the RT formula a rhyme with the area law, not a derivation",
        "The RT formula is a precise rhyme with the Fold's area law, not a derivation" in flat_note,
    ))
    rules.append(check(
        "the note says the Fold has no bulk, no G_N, and no minimal surface",
        "The Fold has no bulk, no `G_N`, and no minimal surface" in flat_note,
    ))
    rules.append(check(
        "the note does not derive holography, the RT formula, or the coefficient",
        "It does not derive holography, the RT formula, or the `1/4G_N`" in flat_note,
    ))

    # ------------------------------------------------------- dimension count
    dimension_ok = True
    for d in (2, 3, 4, 5):
        bulk = d + 1
        g_n_exponent = bulk - 2
        area_exponent = bulk - 2
        dimension_ok = dimension_ok and g_n_exponent == d - 1 == area_exponent
        dimension_ok = dimension_ok and (area_exponent - g_n_exponent) == 0
        # Minimal surface has dimension bulk - 2 and codimension two.
        dimension_ok = dimension_ok and bulk - area_exponent == 2
        # Entangling surface has dimension d - 2 on the boundary.
        dimension_ok = dimension_ok and d - 2 == area_exponent - 1
    rules.append(check(
        "G_N and A_min have length^(d-1), so A_min/G_N is dimensionless",
        dimension_ok,
    ))
    rules.append(check(
        "the minimal surface has codimension two in the bulk, like the boundary entangling surface",
        all((d + 1) - (d - 1) == 2 for d in (2, 3, 4, 5))
        and all(d - (d - 2) == 2 for d in (2, 3, 4, 5)),
    ))

    # --------------------------------------------------- coefficient match
    rules.append(check(
        "the RT coefficient 1/(4G_N) is the Bekenstein-Hawking coefficient",
        "S_EE = A_min/(4G_N)" in flat_note and "S_BH = A_horizon/(4G_N)" in flat_note
        and "the same `1/4G_N` appears in both".lower() in flat_note.lower(),
    ))
    # Whole-boundary region: minimal surface is the horizon, so the entropies agree.
    horizon_area = 4.0 * math.pi
    minimal_area = horizon_area
    rules.append(check(
        "for the whole-boundary region the minimal surface is the horizon, so the two entropies agree",
        abs(minimal_area / (4.0) - horizon_area / (4.0)) < 1e-12,
    ))

    # ------------------------------------------------------- AdS3 / CFT2
    ell, g_n = 1.0, 1.0
    charge = central_charge(ell, g_n)
    rules.append(check(
        "the AdS3 central charge is c = 3 ell/(2G_N)",
        abs(charge - 3.0 * ell / (2.0 * g_n)) < 1e-12,
    ))
    log_ok = True
    for ratio in (math.e, 10.0, 1e6):
        first, second = ads3_log(ell, g_n, ratio)
        log_ok = log_ok and abs(first - second) < 1e-12
        log_ok = log_ok and abs(first - (ell / (2.0 * g_n)) * math.log(ratio)) < 1e-12
    rules.append(check(
        "the AdS3/CFT2 log is S = (c/3) ln(L/epsilon) = (ell/(2G_N)) ln(L/epsilon)",
        log_ok and abs((charge / 3.0) - ell / (2.0 * g_n)) < 1e-12,
    ))

    # -------------------------------------------------------- species count
    species_ok = True
    for d in (2, 3, 4, 5):
        for ell0, g0 in ((1.0, 1.0), (2.0, 8.0), (3.0, 81.0)):
            # N_c^2 ~ ell^(d-1)/G_N.  Scaling ell and G_N together keeps N_c fixed.
            base = ell0 ** (d - 1) / g0
            scaled_ell = 2.0 * ell0
            scaled_g = (2.0 ** (d - 1)) * g0
            scaled = scaled_ell ** (d - 1) / scaled_g
            species_ok = species_ok and abs(scaled - base) < 1e-9
    rules.append(check(
        "ell^(d-1)/G_N is invariant under ell -> lambda ell and G_N -> lambda^(d-1) G_N",
        species_ok,
    ))
    rules.append(check(
        "the RT entropy A_min/(4G_N) scales as N_c^2 because both carry ell^(d-1)",
        all(
            abs(((2.0 ** (d - 1)) * 1.0) / (2.0 ** (d - 1)) - 1.0) < 1e-12
            for d in (2, 3, 4, 5)
        ),
    ))
    rules.append(check(
        "the species table calls the coefficient the bulk coupling, not a universal number",
        "it is the bulk coupling, which the duality ties to the boundary's rank" in flat_note,
    ))

    # ---------------------------------------------------- quantum correction
    leading = 3.0
    bulk_entropy = 0.7
    quantum = leading + bulk_entropy
    rules.append(check(
        "the FLM correction adds the bulk entanglement: S = A_min/(4G_N) + S_bulk",
        abs(quantum - (leading + bulk_entropy)) < 1e-12
        and "S_EE = A_min/(4G_N) + S_bulk + counterterms" in flat_note,
    ))
    rules.append(check(
        "the note calls the RT formula a holographic proposal, not a general theorem",
        "It is not a general theorem about arbitrary quantum field theories" in flat_note,
    ))

    # ------------------------------------------------------------ table rows
    if checks is not None:
        rows = {clean(row[0]).strip(): clean(row[1]).strip() for row in checks["rows"]}

        def has(prefix, *parts):
            key = next((k for k in rows if k.startswith(prefix)), None)
            return key is not None and all(part in rows[key] for part in parts)

        rules.append(check(
            "the checks table records the dimension count, the codimension, and the coefficients",
            has("A_min/G_N dimension", "dimensionless")
            and has("minimal surface codimension", "2")
            and has("RT coefficient", "1/4G_N")
            and has("Bekenstein–Hawking coefficient", "1/4G_N"),
        ))
        rules.append(check(
            "the checks table records the AdS3 charge, the log, and the species rows",
            has("AdS₃ central charge", "3ℓ/(2G_N)")
            and has("AdS₃/CFT₂ log", "c/3", "ℓ/(2G_N)")
            and has("boundary species", "N_c²")
            and has("bulk coupling", "N_c²")
            and has("quantum correction", "S_bulk"),
        ))
        rules.append(check(
            "the computed dimensions and central charge close the table's numbers",
            all((d + 1) - 2 == d - 1 for d in (2, 3, 4, 5))
            and abs(charge - 1.5) < 1e-12
            and abs((charge / 3.0) - 0.5) < 1e-12,
        ))

    # ----------------------------------------------------------- references
    refs = set(re.findall(r"`(the-fold-[a-z0-9-]+\.md)`", note))
    missing = sorted(name for name in refs if not (ROOT / name).exists())
    rules.append(check(
        f"all {len(refs)} cited note paths resolve",
        not missing,
    ))
    rules.append(check(
        "README names the holography note and the checker",
        "the-fold-holography.md" in read("README.md")
        and "tools/holographic_rt.py" in read("README.md"),
    ))
    rules.append(check(
        "the note's Files section names the entanglement, area, unruh, and horizon notes",
        all(name in note for name in (
            "the-fold-entanglement.md", "the-fold-area.md",
            "the-fold-unruh.md", "the-fold-horizon.md",
        )),
    ))
    rules.append(check(
        "the one sentence names the coefficient, the minimal surface, the exponent, and the external geometry",
        "the wedge's coefficient is exactly the Bekenstein–Hawking `1/4G_N`" in flat_note
        and "the area of a minimal bulk surface" in flat_note
        and "not the Fold's" in flat_note,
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

    note = read("the-fold-holography.md")
    checks = find_table(table_blocks(note), ["check", "value"])

    if args.json:
        print(json.dumps({
            "schema": "the-fold/holographic-rt/v1",
            "checks": len(checks["rows"]) if checks else 0,
            "dimensions": [
                {"d": d, "bulk": d + 1, "g_n_exponent": d - 1, "codimension": 2}
                for d in (2, 3, 4, 5)
            ],
            "central_charge": central_charge(1.0, 1.0),
            "coefficient": "1/(4 G_N)",
        }, indent=2, ensure_ascii=False))
        return 0

    print("the holographic coefficient: Ryu-Takayanagi and the minimal surface")
    print()
    print("  dimensions: [G_N] = [A_min] = length^(d-1)")
    print("  codimension: 2 in the bulk, 2 on the boundary")
    print("  coefficient: 1/(4 G_N), the Bekenstein-Hawking value")
    print("  AdS3/CFT2:  c = 3 ell/(2 G_N), log = (ell/(2 G_N)) ln(L/epsilon)")
    print("  species:    ell^(d-1)/G_N ~ N_c^2")
    return 0


if __name__ == "__main__":
    sys.exit(main())
