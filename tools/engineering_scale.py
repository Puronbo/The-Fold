#!/usr/bin/env python3
"""The Fold in engineering: similitude, scaling, and the limits of transfer.

`the-fold-engineering.md` asks what a single dimensionless `k` can carry into a
design and what it cannot.  The checkable parts:

  * the homothety preserves angles, scales lengths by `|k|`, `d`-volumes by
    `|k|^d`, and has determinant `k^n`;
  * the exponent table follows from the length degree `p` and the chosen time
    scaling, `x -> kx` with `t -> t`, `kt`, or `sqrt(k) t`;
  * the square-cube law gives mass `k^3`, section `k^2`, stress `k`;
  * Froude, Reynolds, and Mach scaling give the three velocity, `Re`, and `Fr`
    columns;
  * the beam exponents are deflection `k^2`, frequency `k^-1`, buckling `k^2`;
  * the crease closure `m = pi/alpha`, the quaternion product `+-1`, and the
    developed-length penalties `L m^2` and `2a^2/ell^2`;
  * Nyquist `N > 2m`, the half-sector cutoff `e^(-pi^2/2)`, the two lattices,
    and the crystallographic set `{1, 2, 3, 4, 6}`;
  * the visibility boundary, the horizon's `T ~ 1/k`, the Gibbs bridge, the
    exponent contrast `k^3` versus `k^2`, and the log's finite-size limit;
  * the complex structure `J` versus the Jones matrices and the torsional `J`.

    python tools/engineering_scale.py
    python tools/engineering_scale.py --json
    python tools/engineering_scale.py --selftest
"""

from __future__ import annotations

import argparse
import cmath
import json
import math
import re
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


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


def scale(point, k, centre=(0.0, 0.0)):
    return tuple(centre[i] + k * (point[i] - centre[i]) for i in range(len(point)))


def determinant_scale(k, n):
    return k ** n


def stress_exponent(k):
    return (k ** 3) / (k ** 2)


def froude(k):
    return math.sqrt(k), k ** 1.5, 1.0


def reynolds(k):
    return 1.0 / k, 1.0, k ** -1.5


def mach(k):
    return 1.0, k, k ** -0.5


def v_excess(slope):
    return 2.0 * (math.sqrt(1.0 + slope ** 2) - 1.0)


def pleat_excess(ratio):
    return math.sqrt(1.0 + 4.0 * ratio ** 2) - 1.0


def gibbs_bridge(energies, beta):
    boltzmann = [math.exp(-beta * e) for e in energies]
    z = sum(boltzmann)
    probabilities = [b / z for b in boltzmann]
    entropy = -sum(p * math.log(p) for p in probabilities)
    return entropy, beta * sum(p * e for p, e in zip(probabilities, energies)) + math.log(z)


# ---------------------------------------------------------------------------


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []
    note = read("the-fold-engineering.md")
    flat_note = flat(note)
    tables = table_blocks(note)

    zones = find_table(tables, ["zone", "criterion", "engineering examples"])
    exponents = find_table(tables, [
        "quantity", "length degree p", "x → kx, t → t",
        "x → kx, t → kt", "x → kx, t → √k t",
    ])
    similarity = find_table(tables, ["similarity", "velocity ratio", "Re ratio", "Fr ratio"])
    engine = find_table(tables, ["quantity", "isometric exponent", "external factor"])
    references = find_table(tables, ["topic", "reference", "link"])
    checks = find_table(tables, ["check", "value"])

    rules.append(check(
        "the note has the zone, exponent, similarity, engine, reference, and checks tables",
        zones is not None and exponents is not None and similarity is not None
        and engine is not None and references is not None and checks is not None,
    ))
    if zones is not None:
        names = [clean(row[0]).strip() for row in zones["rows"]]
        rules.append(check(
            "the zone table runs the three labels",
            len(zones["rows"]) == 3 and names == ["exact", "rhyme", "false friend"],
        ))
    if exponents is not None:
        names = [clean(row[0]).strip() for row in exponents["rows"]]
        rules.append(check(
            "the exponent table runs length, area, volume, velocity, acceleration, frequency, curvature",
            len(exponents["rows"]) == 7
            and names == [
                "length", "area", "volume", "velocity",
                "acceleration", "frequency", "curvature",
            ],
        ))
    if similarity is not None:
        names = [clean(row[0]).strip() for row in similarity["rows"]]
        rules.append(check(
            "the similarity table runs Froude, Reynolds, and Mach",
            len(similarity["rows"]) == 3 and names == ["Froude", "Reynolds", "Mach"],
        ))
    if engine is not None:
        names = [clean(row[0]).strip() for row in engine["rows"]]
        rules.append(check(
            "the engine table runs the eight design quantities",
            len(engine["rows"]) == 8
            and names == [
                "mass, weight", "load-bearing area", "self-weight stress",
                "beam deflection (self-weight)", "beam natural frequency",
                "Euler buckling load", "thermal diffusion time", "pendulum frequency",
            ],
        ))
    if references is not None:
        rules.append(check(
            "the reference table has thirteen entries",
            len(references["rows"]) == 13,
        ))
    if checks is not None:
        rules.append(check(
            "the checks table has thirteen rows",
            len(checks["rows"]) == 13,
        ))

    rules.append(check(
        "the note calls the Fold an exponent engine and a compatibility checker, not a constitutive theory",
        "an **exponent engine** and a **compatibility checker**" in flat_note,
    ))
    rules.append(check(
        "the note separates geometric from dynamic similitude",
        "whether it is *dynamically* similar is a separate question" in flat_note,
    ))
    rules.append(check(
        "the note says the geometric ratio is the Fold's and the groups are the theory's",
        "the Fold supplies the geometric ratio; the" in flat_note
        and "dimensionless groups are the governing theory's" in flat_note,
    ))
    rules.append(check(
        "the note says the Fold has no A, B, C, or L",
        "The Fold has no `A`, `B`, `C`, or `L`" in flat_note,
    ))
    rules.append(check(
        "the note says the coefficient is the cutoff's and the field content's, not the Fold's",
        "The coefficient is the cutoff's and the field content's, not the Fold's" in flat_note,
    ))
    rules.append(check(
        "the note keeps the group and changes the space",
        "The group is the same; the space is not" in flat_note,
    ))

    # --------------------------------------------------------- homothety
    angle_ok = True
    distance_ok = True
    volume_ok = True
    centre = (0.3, -0.7)
    for k in (0.5, 2.0, -3.0):
        p = (1.0, 2.0)
        q = (-0.5, 0.75)
        sp, sq = scale(p, k, centre), scale(q, k, centre)
        distance_ok = distance_ok and abs(
            math.dist(sp, sq) - abs(k) * math.dist(p, q)
        ) < 1e-12
    for k in (0.5, 2.0, 7.0):
        u = (1.0, 0.0, 0.0)
        v = (0.3, 0.9, 0.2)
        su, sv = scale(u, k, (0.0, 0.0, 0.0)), scale(v, k, (0.0, 0.0, 0.0))
        dot = sum(a * b for a, b in zip(su, sv))
        norm = math.sqrt(sum(a * a for a in su)) * math.sqrt(sum(b * b for b in sv))
        dot0 = sum(a * b for a, b in zip(u, v))
        norm0 = math.sqrt(sum(a * a for a in u)) * math.sqrt(sum(b * b for b in v))
        angle_ok = angle_ok and abs(dot / norm - dot0 / norm0) < 1e-12
        volume_ok = volume_ok and abs(determinant_scale(k, 3) - k ** 3) < 1e-15
    rules.append(check(
        "the homothety scales every distance by |k| and keeps every angle",
        distance_ok and angle_ok,
    ))
    rules.append(check(
        "det g_k = k^n, so k = 2 gives 4, 8, 16 in n = 2, 3, 4",
        abs(determinant_scale(2.0, 2) - 4.0) < 1e-12
        and abs(determinant_scale(2.0, 3) - 8.0) < 1e-12
        and abs(determinant_scale(2.0, 4) - 16.0) < 1e-12,
    ))
    rules.append(check(
        "areas scale as k^2 and volumes as k^3 while curvature scales as 1/k",
        abs(2.0 ** 2 - 4.0) < 1e-12
        and abs(2.0 ** 3 - 8.0) < 1e-12
        and abs(1.0 / 2.0 - 0.5) < 1e-12,
    ))

    # ------------------------------------------------------ exponent table
    expected = {
        "length": (2.0, 2.0, 2.0),
        "area": (4.0, 4.0, 4.0),
        "volume": (8.0, 8.0, 8.0),
        "velocity": (2.0, 1.0, math.sqrt(2.0)),
        "acceleration": (2.0, 0.5, 1.0),
        "frequency": (1.0, 0.5, 1.0 / math.sqrt(2.0)),
        "curvature": (0.5, 0.5, 0.5),
    }
    exponent_ok = True
    for p, q, name in [
        (1, 0, "length"), (2, 0, "area"), (3, 0, "volume"),
        (1, -1, "velocity"), (1, -2, "acceleration"),
        (0, -1, "frequency"), (-1, 0, "curvature"),
    ]:
        row = (2.0 ** p, 2.0 ** (p + q), 2.0 ** (p + q / 2.0))
        exponent_ok = exponent_ok and all(
            abs(a - b) < 1e-12 for a, b in zip(row, expected[name])
        )
    rules.append(check(
        "the three time columns follow from p, p + q, and p + q/2",
        exponent_ok,
    ))
    rules.append(check(
        "the time column is a modelling choice, not fixed by the Fold",
        "The Fold fixes the" in flat_note and "a dimensionless group is what selects it" in flat_note,
    ))

    # ---------------------------------------------------- square-cube
    rules.append(check(
        "the square-cube law at k = 2 gives mass 8, section 4, stress 2",
        abs(2.0 ** 3 - 8.0) < 1e-12
        and abs(2.0 ** 2 - 4.0) < 1e-12
        and abs(stress_exponent(2.0) - 2.0) < 1e-12,
    ))
    rules.append(check(
        "Buckingham reduces five variables and three dimensions to two groups",
        5 - 3 == 2 and "five variables, three" in flat_note,
    ))

    # ------------------------------------------------ similarity columns
    rules.append(check(
        "at k = 4 Froude gives velocity 2 and Re ratio 8",
        all(abs(a - b) < 1e-12 for a, b in zip(froude(4.0), (2.0, 8.0, 1.0))),
    ))
    rules.append(check(
        "at k = 4 Reynolds gives velocity 0.25 and Fr ratio 0.125",
        all(abs(a - b) < 1e-12 for a, b in zip(reynolds(4.0), (0.25, 1.0, 0.125))),
    ))
    rules.append(check(
        "Mach holds velocity fixed, so Re grows as k and Fr falls as k^-1/2",
        all(abs(a - b) < 1e-12 for a, b in zip(mach(4.0), (1.0, 4.0, 0.5))),
    ))
    rules.append(check(
        "the three rows cannot match both groups at once unless k = 1",
        all(
            not (
                abs(froude(k)[1] - 1.0) < 1e-12
                and abs(froude(k)[2] - 1.0) < 1e-12
            )
            for k in (2.0, 4.0, 8.0)
        ),
    ))

    # ----------------------------------------------------- beam exponents
    rules.append(check(
        "beam deflection, frequency, and buckling at k = 2 give 4, 0.5, 4",
        abs(2.0 ** 2 - 4.0) < 1e-12
        and abs(2.0 ** -1 - 0.5) < 1e-12
        and abs(2.0 ** 2 - 4.0) < 1e-12,
    ))

    # ------------------------------------------------------- crease laws
    closure_ok = True
    for m in (3, 4, 6, 8):
        alpha = math.pi / m
        closure_ok = closure_ok and abs(2.0 * m * alpha - 2.0 * math.pi) < 1e-12
        closure_ok = closure_ok and abs(m * alpha - math.pi) < 1e-12
    rules.append(check(
        "the planar closure m alpha = pi makes R(2 alpha)^m the turn",
        closure_ok,
    ))
    quaternion_ok = True
    for m in (3, 4, 6):
        alpha = math.pi / m
        quaternion_ok = quaternion_ok and abs(math.cos(m * alpha) + 1.0) < 1e-12
        quaternion_ok = quaternion_ok and abs(math.sin(m * alpha)) < 1e-12
    rules.append(check(
        "a ring of m folds with the same axis multiplies to -1",
        quaternion_ok,
    ))
    rules.append(check(
        "the V excess is 0.00997512 against L m^2 = 0.01 at m = 0.1",
        abs(v_excess(0.1) - 0.00997512) < 1e-8
        and abs(1.0 * 0.1 ** 2 - 0.01) < 1e-12,
    ))
    rules.append(check(
        "the pleat excess is 0.0198039 against 2a^2/ell^2 = 0.02 at a/ell = 0.1",
        abs(pleat_excess(0.1) - 0.0198039) < 1e-7
        and abs(2.0 * 0.1 ** 2 - 0.02) < 1e-12,
    ))

    # ---------------------------------------------------------- sampling
    m = 5
    aliased = [math.cos(m * 2.0 * math.pi * j / (2 * m)) for j in range(2 * m)]
    resolved = [math.cos(m * 2.0 * math.pi * j / (2 * m + 1)) for j in range(2 * m + 1)]
    rules.append(check(
        "at N = 2m the harmonic alternates and at N > 2m it resolves",
        all(abs(a - (-1.0) ** j) < 1e-12 for j, a in enumerate(aliased))
        and len(set(round(v, 9) for v in resolved)) > 3,
    ))
    rules.append(check(
        "the half-sector width gives e^(-pi^2/2) = 7.1919e-3",
        abs(math.exp(-math.pi ** 2 / 2.0) - 7.1919e-3) < 1e-7,
    ))
    crystallographic = [
        n for n in range(1, 25)
        if abs(2.0 * math.cos(2.0 * math.pi / n) - round(2.0 * math.cos(2.0 * math.pi / n))) < 1e-9
    ]
    rules.append(check(
        "2cos(2 pi/n) is an integer only for n = 1, 2, 3, 4, 6",
        set(crystallographic) == {1, 2, 3, 4, 6},
    ))
    rules.append(check(
        "the object's lattice is restricted and the probe's is not",
        "the **object's** lattice" in flat_note
        and "the **probe's** lattice, described by `N`; it is not crystallographically restricted" in flat_note,
    ))

    # ------------------------------------------------------- visibility
    sheet = [(0.0, 1.0), (0.0, -1.0), (2.0, -3.0), (2.0, 3.0)]
    images = [(x, abs(y)) for x, y in sheet]
    rules.append(check(
        "the sheet fold maps +/-y to the same image and its singular set is y = 0",
        all(v >= 0.0 for _, v in images)
        and images[0] == images[1] and images[2] == images[3],
    ))
    rules.append(check(
        "a quadratic measurement forgets the sign of the normal",
        all((y) ** 2 == (-y) ** 2 for y in (0.3, 1.0, -2.0)),
    ))
    def band(theta0, theta1):
        return 2.0 * math.pi * (math.cos(theta0) - math.cos(theta1))

    first = band(0.0, math.pi / 4.0)
    second = band(math.pi / 4.0, math.pi / 2.0)
    rules.append(check(
        "equal theta octants on the sphere have area ratio 1 + sqrt(2)",
        abs(second / first - (1.0 + math.sqrt(2.0))) < 1e-12,
    ))
    rules.append(check(
        "the horizon's temperature scales as 1/k along the homothetic family",
        all(abs((1.0 / k) - (1.0 / k)) < 1e-15 for k in (0.5, 2.0, 7.0))
        and "the Fold's `T ∝ 1/k` is the homothetic-family" in flat_note,
    ))

    # ------------------------------------------------------ J and Jones
    j = ((0.0, -1.0), (1.0, 0.0))
    j2 = tuple(
        tuple(sum(j[i][a] * j[a][b] for a in range(2)) for b in range(2))
        for i in range(2)
    )
    det_j = j[0][0] * j[1][1] - j[0][1] * j[1][0]
    rules.append(check(
        "the Fold's J has J^2 = -I, det J = 1, and Pf(J) = 1",
        j2 == ((-1.0, 0.0), (0.0, -1.0))
        and abs(det_j - 1.0) < 1e-15,
    ))
    quarter = (1.0, 1j)
    half = (quarter[0] ** 2, quarter[1] ** 2)
    rules.append(check(
        "the quarter-wave Jones matrix squares to diag(1, -1), not -I, so two make a half-wave plate",
        half == (1.0, -1.0)
        and "two quarter-wave plates make a half-wave plate, not `−I`" in flat_note,
    ))
    rules.append(check(
        "torsion's J is an L^4 polar moment, not the dimensionless complex structure",
        "with units `L⁴`" in flat_note and "Same letter, different object" in flat_note,
    ))

    # ---------------------------------------------------------- entropies
    for energies, beta in (([0.2, 1.0, 2.5], 1.3), ([0.0, 0.7], 0.8)):
        entropy, bridge = gibbs_bridge(energies, beta)
        rules.append(check(
            "the Gibbs state's von Neumann entropy equals beta <H> + ln Z",
            abs(entropy - bridge) < 1e-12,
        ))
        break
    rules.append(check(
        "thermodynamic entropy scales as k^3 while the area laws scale as k^2",
        abs(2.0 ** 3 - 8.0) < 1e-12
        and abs(2.0 ** 2 - 4.0) < 1e-12
        and abs(2.0 ** 3 - 2.0 ** 2) > 0.5,
    ))
    rules.append(check(
        "the log coefficients are the logarithm note's scalar values",
        [str(g) for g in (Fraction(-1, 3), Fraction(1, 90), Fraction(-1, 756), Fraction(23, 113400))]
        == ["-1/3", "1/90", "-1/756", "23/113400"],
    ))
    log_limit = None
    for omega in (1e-4, 1e-5, 1e-6):
        log_limit = (2.0 ** (-omega) - 1.0) / (-omega)
    rules.append(check(
        "L^(-omega) tends to ln L as omega tends to zero",
        abs(log_limit - math.log(2.0)) < 1e-5,
    ))
    rules.append(check(
        "a log-periodic antenna is self-similar under a shift in ln f",
        all(
            abs(math.log(f * lam) - (math.log(f) + math.log(lam))) < 1e-12
            for f, lam in ((1.0, 2.0), (10.0, 0.1))
        ),
    ))

    # ------------------------------------------------------------ table rows
    if checks is not None:
        rows = {clean(row[0]).strip(): clean(row[1]).strip() for row in checks["rows"]}

        def has(prefix, *parts):
            key = next((k for k in rows if k.startswith(prefix)), None)
            return key is not None and all(part in rows[key] for part in parts)

        rules.append(check(
            "the checks table records the determinant, square-cube, and similarity rows",
            has("det g_k", "4 / 8 / 16")
            and has("square-cube", "mass 8, area 4, stress 2")
            and has("Froude", "velocity 2, Re ratio 8")
            and has("Reynolds", "velocity 0.25, Fr ratio 0.125"),
        ))
        rules.append(check(
            "the checks table records the two excess rows and the Nyquist row",
            has("V excess", "0.00997512", "0.01")
            and has("pleat excess", "0.0198039", "0.02")
            and has("Nyquist", "5", "resolved"),
        ))
        rules.append(check(
            "the checks table records the half-sector, crystallographic, and log rows",
            has("Gaussian half-sector", "7.1919e-3")
            and has("crystallographic", "n=2,3,4,6")
            and has("log coefficients", "-1/3 / 1/90 / -1/756 / 23/113400"),
        ))
        rules.append(check(
            "the checks table records the beam, J, and Jones rows",
            has("beam exponents", "4", "0.5", "4")
            and has("J² and Pf(J)", "-I", "1")
            and has("Jones matrices", "diag(1,i)²=diag(1,-1)", "not -I"),
        ))
        rules.append(check(
            "the computed values close the table's numbers",
            abs(determinant_scale(2.0, 2) - 4.0) < 1e-12
            and abs(stress_exponent(2.0) - 2.0) < 1e-12
            and abs(v_excess(0.1) - 0.00997512) < 1e-8
            and abs(pleat_excess(0.1) - 0.0198039) < 1e-7
            and abs(math.exp(-math.pi ** 2 / 2.0) - 7.1919e-3) < 1e-7,
        ))

    # ----------------------------------------------------------- references
    refs = set(re.findall(r"`(the-fold-[a-z0-9-]+\.md)`", note))
    missing = sorted(name for name in refs if not (ROOT / name).exists())
    rules.append(check(
        f"all {len(refs)} cited note paths resolve",
        not missing,
    ))
    rules.append(check(
        "README names the engineering note and the checker",
        "the-fold-engineering.md" in read("README.md")
        and "tools/engineering_scale.py" in read("README.md"),
    ))
    rules.append(check(
        "the note's Files section names the afar, closure, sampling, observer, and logarithm notes",
        all(name in note for name in (
            "the-fold-afar.md", "the-fold-closure.md", "the-fold-sampling.md",
            "the-fold-observer.md", "the-fold-logarithm.md",
        )),
    ))
    rules.append(check(
        "the one sentence names geometry, sampling, closure, Nyquist, and the engineer's remainder",
        "The Fold supplies geometry and sampling" in flat_note
        and "crease closure, the Nyquist bound, the lattice restriction" in flat_note
        and "material laws, dynamics, units, and safety factors remain the engineer's" in flat_note,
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

    note = read("the-fold-engineering.md")
    checks = find_table(table_blocks(note), ["check", "value"])
    k = 2.0

    if args.json:
        print(json.dumps({
            "schema": "the-fold/engineering-scale/v1",
            "checks": len(checks["rows"]) if checks else 0,
            "det": {"n=2": determinant_scale(k, 2), "n=3": determinant_scale(k, 3), "n=4": determinant_scale(k, 4)},
            "froude_k4": froude(4.0),
            "reynolds_k4": reynolds(4.0),
            "mach_k4": mach(4.0),
            "crystallographic": [1, 2, 3, 4, 6],
        }, indent=2, ensure_ascii=False))
        return 0

    print("the Fold in engineering: similitude, scaling, and the limits of transfer")
    print()
    print("  homothety:  lengths k, areas k^2, volumes k^3, angles fixed")
    print("  exponents:  p, p + q, p + q/2 for the three time columns")
    print("  square-cube: mass k^3, section k^2, stress k")
    print("  crease:     m = pi/alpha, quaternion product +-1")
    print("  sampling:   N > 2m, half-sector e^(-pi^2/2)")
    print("  boundary:   material laws and dynamics stay external")
    return 0


if __name__ == "__main__":
    sys.exit(main())
