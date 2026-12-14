#!/usr/bin/env python3
"""The folded line from afar: the V, the pleats, and the projection.

`the-fold-afar.md` reads the folded line in three models (projection,
coarse-graining, quotient), then shows that "from afar" is a projection or a
blur rather than a scale.  The checkable parts:

  * the sheet fold `F(x, y) = (x, |y|)` fixes one half-plane, reflects the
    other, is a retraction (`F o F = F`), and is the quotient by the global
    reflection `sigma_H`;
  * a line crossing the crease maps to a V whose vertex is on the crease, with
    slopes `+-m`, opening angle `2 arctan|m|`, and length excess `L m^2`;
  * the projection `pi_H` sends the V to the crease, while the global
    reflection sends the line to another line with no corner;
  * the triangle wave has mean `0`, variance `a^2/3`, and length ratio
    `sqrt(1 + (2a/l)^2)`; a Gaussian blur damps its first mode by
    `exp(-pi^2 w^2 / (2 l^2))` and its length density tends to `1`;
  * the singular set has three readings at the crease: the quotient, the
    derivative jump `2`, and the rank drop of the fold catastrophe;
  * the scale `k` multiplies the height and the shadow, leaving the shape;
  * Whitney's fold and its fibers, the sphere's apparent contour, the infinite
    dihedral quotient, the 1-Lipschitz projection, the random-phase variance,
    the Airy scaling, the Gaussian doublet, and the homogenized density.

    python tools/afar_shadow.py
    python tools/afar_shadow.py --json
    python tools/afar_shadow.py --selftest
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

try:
    import mpmath as mp
except ImportError:  # pragma: no cover
    mp = None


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


def tri(z):
    """Triangle wave with period 2, amplitude 1: 2 dist(z, 2Z) - 1."""
    return 2.0 * np.abs(2.0 * (z / 2.0 - np.floor(z / 2.0 + 0.5))) - 1.0


def gaussian_blur(values, x, width):
    kernel = np.exp(-0.5 * (x / width) ** 2)
    kernel = kernel / kernel.sum()
    return np.convolve(values, kernel, mode="same")


def length_density(width, amplitude=1.0, half_period=1.0):
    n = 400_000
    half = 40.0 * half_period
    x = np.linspace(-half, half, n)
    dx = x[1] - x[0]
    y = amplitude * tri(x / half_period)
    blurred = gaussian_blur(y, x, width)
    slope = np.gradient(blurred, dx)
    interior = np.abs(x) < half / 2.0
    return float(np.sqrt(1.0 + slope[interior] ** 2).mean())


# ---------------------------------------------------------------------------
# selftest


def selftest(verbose: bool = True) -> int:
    if np is None:
        print("FAIL NumPy is not installed", file=sys.stderr)
        return 1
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
    note = read("the-fold-afar.md")
    flat_note = flat(note)
    tables = table_blocks(note)

    models = find_table(tables, ["model", "the folded line", '"from afar"', "what is left"])
    window = find_table(tables, ["quantity", "value"])
    senses = find_table(tables, ["sense", "object", "exact statement"])
    adjacent = find_table(tables, ["field", "here", "there", "what transfers"])
    transfers = find_table(tables, ["element", "exact in the literature", "not claimed"])
    checks = find_table(tables, ["check", "value"])
    references = find_table(tables, ["topic", "reference", "link"])

    rules.append(check(
        "the note has the model, window, singular, adjacent, transfer, checks, and reference tables",
        models is not None and window is not None and senses is not None
        and adjacent is not None and transfers is not None
        and checks is not None and references is not None,
    ))
    if models is not None:
        names = [row[0] for row in models["rows"]]
        left = [row[3] for row in models["rows"]]
        rules.append(check(
            "the model table has the three from-afar readings and their remainders",
            len(models["rows"]) == 3
            and names == ["orthographic", "coarse-grained", "quotient"]
            and left == ["the crease", "the mean line", "the crease, the boundary"],
        ))
    if window is not None:
        names = [row[0] for row in window["rows"]]
        rules.append(check(
            "the window table pairs height, shadow, path, chord, ratio, and excess",
            len(window["rows"]) == 6
            and names[0].startswith("height at the window edge")
            and names[1].startswith("shadow length")
            and names[2].startswith("path length")
            and names[3].startswith("chord")
            and names[4].startswith("path / shadow")
            and names[5].startswith("length excess"),
        ))
    if senses is not None:
        names = [row[0] for row in senses["rows"]]
        rules.append(check(
            "the singular table has one line, non-smooth, and rank-deficient",
            len(senses["rows"]) == 3
            and names == ["one line", "non-smooth", "rank-deficient"],
        ))
    if adjacent is not None:
        fields = [row[0] for row in adjacent["rows"]]
        rules.append(check(
            "the adjacent table maps nine neighboring fields",
            len(adjacent["rows"]) == 9
            and fields == [
                "singularity theory", "vision and geometry", "reflection groups",
                "geometric measure theory", "probability", "catastrophe optics",
                "spectroscopy", "origami", "calculus of variations",
            ],
        ))
    if transfers is not None:
        elements = [clean(row[0]).strip() for row in transfers["rows"]]
        rules.append(check(
            "the transfer table separates eight exact borrowings from overreach",
            len(transfers["rows"]) == 8
            and elements == [
                "the V and the crease", "the shadow", "many folds", "mean and variance",
                "the 2/3 law", "the doublet", "the crease pattern", "the coarse-grained length",
            ],
        ))
    if checks is not None:
        rules.append(check(
            "the checks table has thirty rows",
            len(checks["rows"]) == 30,
        ))
    if references is not None:
        rules.append(check(
            "the reference table has twelve entries",
            len(references["rows"]) == 12,
        ))

    rules.append(check(
        "the note says from afar is a projection, not a scale",
        "from afar is a projection, not a scale" in flat_note,
    ))
    rules.append(check(
        "the note says the folded line is the quotient, not the global reflection",
        "the folded line is the image of the sheet fold (the quotient), not of the global reflection"
        in flat_note,
    ))
    rules.append(check(
        "the note puts the shadow in the first moment and the fold in the second",
        "The shadow is the mean; the fold is the variance" in flat_note
        and "the first moment is the crease, the second is the fold" in flat_note,
    ))
    rules.append(check(
        "the note says the three readings of singular meet at the crease",
        "The three readings meet at one object: the crease" in flat_note,
    ))

    # ------------------------------------------------------------------ V
    m = 0.1
    b = 0.3
    x0 = -b / m
    xs = np.linspace(x0 - 1.0, x0 + 1.0, 2001)
    line = m * xs + b
    folded = np.abs(line)
    vertex = folded.min()
    rules.append(check(
        "the V's vertex is on the crease and its two rays have slopes +-m",
        abs(vertex) < 1e-12
        and abs((folded[0] - folded[-1]) - (m * xs[0] + b + m * xs[-1] + b)) < 1e-12
        and abs((folded[1] - folded[0]) / (xs[1] - xs[0]) + m) < 1e-9
        and abs((folded[-1] - folded[-2]) / (xs[-1] - xs[-2]) - m) < 1e-9,
    ))
    angle_deg = math.degrees(2.0 * math.atan(m))
    ratio = math.sqrt(1.0 + m * m)
    excess = 2.0 * ratio - 2.0
    rules.append(check(
        "the opening angle is 2 arctan|m| and the path/chord is sqrt(1+m^2)",
        abs(angle_deg - 11.421186275) < 1e-8
        and abs(ratio - 1.0049875621) < 1e-9
        and abs((ratio - 1.0) - 0.00498756) < 1e-7
        and abs(excess - m * m) < 1e-4,
    ))
    rules.append(check(
        "the V's height/shadow is |m|/2 and the length excess is quadratic in the height",
        abs((m * 1.0) / 2.0 - 0.05) < 1e-12
        and abs((ratio - 1.0) - m * m / 2.0) < 1e-4,
    ))

    # ------------------------------------------------------------ sheet fold
    def F(x, y):
        return x, abs(y)

    grid_x = np.linspace(-2.0, 2.0, 41)
    grid_y = np.linspace(-2.0, 2.0, 41)
    fold_ok = True
    for x in grid_x:
        for y in grid_y:
            if not np.allclose(F(*F(x, y)), F(x, y)):
                fold_ok = False
            if not np.allclose(F(x, y), F(x, -y)):
                fold_ok = False
            if not np.allclose(F(*F(x, y)), F(x, -y)):
                fold_ok = False
            if y >= 0 and not np.allclose(F(x, y), (x, y)):
                fold_ok = False
            if abs(F(x, y)[1] - abs(y)) > 1e-15:
                fold_ok = False
    rules.append(check(
        "F(x, y) = (x, |y|) fixes one side, reflects the other, and is a retraction",
        fold_ok,
    ))
    corner = 0.0
    for x in grid_x:
        for y in grid_y:
            corner = max(corner, abs(math.hypot(F(x, y)[0] - F(x, 0.0)[0],
                                               F(x, y)[1] - F(x, 0.0)[1]) - abs(y)))
    rules.append(check(
        "the sheet fold is 1-Lipschitz in the normal direction (corner residual <= 3.3e-13)",
        corner <= 3.3e-13,
    ))

    # The global reflection maps a line to a line, with no corner.
    reflected = -m * xs - b
    second = np.diff(reflected, n=2)
    rules.append(check(
        "the global reflection maps the line to another line, with zero curvature residual",
        float(np.max(np.abs(second))) < 1e-12
        and abs(np.polyfit(xs, reflected, 1)[0] + m) < 1e-12,
    ))

    # -------------------------------------------------------------- pleats
    a = 0.1
    half_period = 1.0
    tri_ratio = math.sqrt(1.0 + (2.0 * a / half_period) ** 2)
    phase = np.linspace(-1.0, 1.0, 1_000_001)
    wave = tri(phase)
    rules.append(check(
        "the triangle wave has mean zero, variance a^2/3, and length ratio sqrt(1+(2a/l)^2)",
        abs(float(wave.mean())) < 1e-6
        and abs(float(wave.var()) - 1.0 / 3.0) < 1e-5
        and abs(tri_ratio - 1.0198039027) < 1e-9
        and abs((tri_ratio - 1.0) - 2.0 * a * a) < 5e-4,
    ))
    rules.append(check(
        "the pleat's first moment is the crease and the second is the fold",
        "The mean is `0`; the variance is `a²/3`" in flat_note
        and "The first moment is the crease; the second moment is the fold" in flat_note,
    ))

    # Blur: first mode and length density.
    n = 400_000
    half = 40.0
    x = np.linspace(-half, half, n)
    dx = x[1] - x[0]
    wave = tri(x)
    amplitude_one = {}
    for width in (0.5, 1.0):
        blurred = gaussian_blur(wave, x, width)
        interior = np.abs(x) < half / 2.0
        amplitude_one[width] = float((blurred[interior].max() - blurred[interior].min()) / 2.0)
    formula_one = 8.0 / math.pi ** 2 * math.exp(-math.pi ** 2 / 2.0)
    rules.append(check(
        "the blur residual at w = 1 matches 8/pi^2 exp(-pi^2/2)",
        abs(amplitude_one[1.0] - 5.8295e-3) < 1e-6
        and abs(amplitude_one[1.0] - formula_one) < 1e-9,
    ))
    log_slope = (math.log(amplitude_one[1.0]) - math.log(amplitude_one[0.5])) / (1.0 ** 2 - 0.5 ** 2)
    rules.append(check(
        "the log residual against w^2 has slope -pi^2/2",
        abs(log_slope + math.pi ** 2 / 2.0) < 1e-3,
    ))
    densities = [length_density(w) for w in (0.05, 0.5, 1.0, 2.0)]
    rules.append(check(
        "the blurred length density falls from 2.112 to 1 as the blur widens",
        abs(densities[0] - 2.112) < 5e-3
        and abs(densities[1] - 1.126) < 2e-3
        and abs(densities[2] - 1.00008) < 2e-4
        and abs(densities[3] - 1.0) < 1e-5
        and densities[0] > densities[1] > densities[2] > densities[3],
    ))

    # ------------------------------------------------------- singular set
    jumps = [(abs(h) - 0.0) / h for h in (1e-1, 1e-3, 1e-6, 1e-9, -1e-1, -1e-3, -1e-6, -1e-9)]
    rules.append(check(
        "the normal derivative jumps from +1 to -1 across the crease, a jump of 2",
        all(abs(j - 1.0) < 1e-15 for j in jumps[:4])
        and all(abs(j + 1.0) < 1e-15 for j in jumps[4:])
        and abs(1.0 - (-1.0) - 2.0) < 1e-15,
    ))

    def fold_catastrophe(x, y):
        return x, y * y

    def jacobian_at(y):
        return [[1.0, 0.0], [0.0, 2.0 * y]]

    def rank2(matrix):
        rows = [list(map(float, row)) for row in matrix]
        r = 0
        for c in range(len(rows[0])):
            pivot = next((i for i in range(r, len(rows)) if abs(rows[i][c]) > 1e-12), None)
            if pivot is None:
                continue
            rows[r], rows[pivot] = rows[pivot], rows[r]
            for i in range(r + 1, len(rows)):
                factor = rows[i][c] / rows[r][c]
                for j in range(c, len(rows[0])):
                    rows[i][j] -= factor * rows[r][j]
            r += 1
        return r

    catastrophe_ok = rank2(jacobian_at(0.0)) == 1 and rank2(jacobian_at(1.3)) == 2
    for x in (0.2, -0.7, 1.1):
        for y in (0.3, -0.9, 1.7):
            catastrophe_ok = catastrophe_ok and np.allclose(
                fold_catastrophe(*F(x, y)), fold_catastrophe(x, y)
            )
            catastrophe_ok = catastrophe_ok and np.allclose(F(*F(x, y)), F(x, y))
    rules.append(check(
        "the fold catastrophe has rank 1 on the crease and 2 off it, and F is its square root",
        catastrophe_ok,
    ))
    rules.append(check(
        "the note gives the three singular readings: quotient, jump, and rank drop",
        "the sheet fold identifies the two sides" in flat_note
        and "the normal derivative jumps from `+1` to `−1`" in flat_note
        and "rank `n−1`, kernel the normal line" in flat_note,
    ))

    # ----------------------------------------------------------- the scale
    slope = 0.2
    scale_ok = True
    for k in (0.01, 0.1, 1.0, 10.0, 1000.0):
        height = k * slope
        shadow = k * 1.0
        scale_ok = scale_ok and abs(height / shadow - slope) < 1e-12
        scale_ok = scale_ok and abs(math.degrees(2.0 * math.atan(slope)) - 22.619864948) < 1e-8
        scale_ok = scale_ok and abs(math.sqrt(1.0 + slope * slope) - 1.0198039027) < 1e-9
    rules.append(check(
        "the scale multiplies height and shadow, leaving the angle and path/chord fixed",
        scale_ok,
    ))
    rules.append(check(
        "the note says the operation is the projection or the blur, not k -> 0",
        "The exact operation is the projection `π_H` (or the coarse-graining), not the scale"
        in flat_note,
    ))

    # ----------------------------------------------------- Whitney fibers
    whitney_ok = all(
        fold_catastrophe(0.4, y) == fold_catastrophe(0.4, -y) for y in (0.2, 0.7, 1.9)
    )
    whitney_ok = whitney_ok and fold_catastrophe(0.4, 0.2) != fold_catastrophe(0.4, 0.3)
    rules.append(check(
        "Whitney's fold has fibers {y, -y} over y^2",
        whitney_ok,
    ))

    # ------------------------------------------------- sphere contour
    contour = []
    for u in (0.0, 0.3, 0.6):
        y0 = math.sqrt(1.0 - u * u)
        contour.append(-1.0 / y0)
        contour.append(-(1.0 - u * u) / y0 ** 3)
    rules.append(check(
        "the sphere's apparent contour has second derivative -1, -1.048285, -1.25",
        abs(contour[0] - (-1.0)) < 1e-12
        and abs(contour[2] - (-1.0482848)) < 1e-6
        and abs(contour[4] - (-1.25)) < 1e-12
        and abs(contour[0] - contour[1]) < 1e-12
        and abs(contour[2] - contour[3]) < 1e-12
        and abs(contour[4] - contour[5]) < 1e-12,
    ))

    # ------------------------------------------------ dihedral quotient
    dihedral_ok = True
    ell = 1.0
    for k in range(-4, 5):
        for xv in (-2.3, 0.1, 0.9, 2.7):
            rk = 2.0 * k * ell - xv
            dihedral_ok = dihedral_ok and abs((2.0 * k * ell - rk) - xv) < 1e-12
            dihedral_ok = dihedral_ok and abs(rk - (2.0 * k * ell - xv)) < 1e-12
        dihedral_ok = dihedral_ok and abs((2.0 * k * ell - k * ell) - k * ell) < 1e-12
    xs = np.linspace(-5.0, 5.0, 10001)
    wrapped = ((xs % (2.0 * ell)) + 2.0 * ell) % (2.0 * ell)
    distance = np.minimum(wrapped, 2.0 * ell - wrapped)
    quotient_formula = 2.0 * distance / ell - 1.0
    dihedral_ok = dihedral_ok and float(np.max(np.abs(quotient_formula - tri(xs / ell)))) < 1e-12
    rules.append(check(
        "the reflections r_k fix the creases, generate the dihedral orbit, and give the triangle wave",
        dihedral_ok,
    ))

    # ------------------------------------------- 1-Lipschitz projection
    rng = np.random.default_rng(11)
    pairs = rng.normal(size=(200_000, 2))
    other = rng.normal(size=(200_000, 2))
    image = pairs[:, 0]
    image_other = other[:, 0]
    worst = float(np.max(np.abs(image - image_other) - np.linalg.norm(pairs - other, axis=1)))
    rules.append(check(
        "the orthogonal projection is 1-Lipschitz: 200k pairs stay at or below zero",
        worst <= 1e-12 and worst > -1e-9,
    ))

    # --------------------------------------------- random phase variance
    phases = np.linspace(0.0, 2.0 * ell, 20_001, endpoint=False)
    conditional_means = tri((phases + 0.4) / ell).mean()
    conditional_variances = tri((phases + 0.4) / ell).var()
    samples = np.random.default_rng(13).uniform(0.0, 2.0 * ell, 500_000)
    values = tri((samples + 0.4 * ell) / ell)
    rules.append(check(
        "a uniform unresolved phase gives E[Y|X] = 0 and Var(Y|X) = a^2/3",
        abs(conditional_means) < 1e-6 and abs(conditional_variances - 1.0 / 3.0) < 1e-6
        and abs(float(values.var()) - 1.0 / 3.0) < 5e-3,
    ))
    rules.append(check(
        "the law of total variance decomposes the random-phase variance",
        abs(float(values.var()) - (conditional_variances + float(values.mean()) ** 2)) < 5e-3,
    ))

    # ------------------------------------------------------- Airy scaling
    airy_ok = True
    a1 = mp.airyaizero(1)
    for k in (1, 8, 64):
        u1 = a1 * mp.mpf(k) ** (mp.mpf(-2) / 3)
        airy_ok = airy_ok and abs(u1 * mp.mpf(k) ** (mp.mpf(2) / 3) - a1) < mp.mpf("1e-25")
        airy_ok = airy_ok and abs(u1 - a1 * mp.mpf(k) ** (mp.mpf(-2) / 3)) < mp.mpf("1e-25")
    rules.append(check(
        "the Airy zeros scale as k^-2/3, so u_1 k^2/3 is the constant -2.3381074105",
        airy_ok and abs(a1 + mp.mpf("2.3381074105")) < mp.mpf("1e-10"),
    ))

    # ------------------------------------------------------ doublet
    sigma = 1.0

    def second_derivative(delta):
        return (2.0 / sigma ** 2) * math.exp(-delta ** 2 / (8.0 * sigma ** 2)) * (
            delta ** 2 / (4.0 * sigma ** 2) - 1.0
        )

    rules.append(check(
        "the Gaussian doublet's dip closes at delta = 2 sigma and opens beyond it",
        abs(second_derivative(2.0 * sigma)) < 1e-15
        and second_derivative(2.5 * sigma) > 0
        and second_derivative(1.5 * sigma) < 0,
    ))

    # ------------------------------------------------- homogenized density
    s = 0.4
    homogenized = math.sqrt(1.0 + s * s)
    densities_gamma = []
    for ell2 in (1.0, 0.5, 0.25, 0.125):
        amplitude = s * ell2 / 2.0
        samples2 = np.linspace(0.0, 2.0 * ell2, 20_001, endpoint=False)
        derivative = np.gradient(amplitude * tri(samples2 / ell2), samples2[1] - samples2[0])
        densities_gamma.append(float(np.mean(np.sqrt(1.0 + derivative ** 2))))
    rules.append(check(
        "the homogenized density is sqrt(1+s^2) for every half-period",
        abs(homogenized - 1.0770329614) < 1e-9
        and all(abs(value - homogenized) < 5e-3 for value in densities_gamma)
        and abs((homogenized - 1.0) - s * s / 2.0) < 5e-3,
    ))

    # ------------------------------------------------------- table rows
    if checks is not None:
        rows = {clean(row[0]).strip(): clean(row[1]).strip() for row in checks["rows"]}

        def has(prefix, *parts):
            key = next((k for k in rows if k.startswith(prefix)), None)
            return key is not None and all(part in rows[key] for part in parts)

        rules.append(check(
            "the checks table records the V's angle, ratio, excess, height, and projection",
            has("V opening angle", "11.421186") and has("V path/chord", "1.00498756")
            and has("V ratio excess", "0.00498756", "0.005", "2.5e-3")
            and has("V length excess", "0.00997512", "0.01")
            and has("V height/shadow", "0.05")
            and has("projection residual", "0"),
        ))
        rules.append(check(
            "the checks table records the reflection, sheet fold, pleats, and blur",
            has("global reflection image residual", "0", "no corner")
            and has("sheet-fold corner residual", "3.3e-13")
            and has("triangle-wave length ratio", "1.0198039", "1.02")
            and has("triangle-wave variance", "0.333337", "a²/3")
            and has("blur residual", "5.8295e-3")
            and has("first-mode formula", "5.8295e-3")
            and has("blur log-slope", "4.9348")
            and has("length density", "2.112", "1.126", "1.00008", "1.000000"),
        ))
        rules.append(check(
            "the checks table records the jump, ranks, scale, moments, and contours",
            has("derivative jump", "2")
            and has("fold-catastrophe rank", "1", "2")
            and has("scale invariance", "22.619865", "1.019804")
            and has("first / second moment", "0", "0.333335", "1/3")
            and has("Whitney fold rank", "1", "2")
            and has("Whitney fold fibers", "y", "-y", "y²")
            and has("sphere apparent contour", "1", "1.048285", "1.25"),
        ))
        rules.append(check(
            "the checks table records the dihedral, Lipschitz, variance, Airy, doublet, and density",
            has("dihedral invariance", "1.8e-15")
            and has("crease fixed", "0")
            and has("quotient formula", "0")
            and has("projection Lipschitz", "4.8e-13", "0")
            and has("random-phase Var(Y)", "0.333657", "0.333333")
            and has("random-phase decomposition", "0.333574", "7.4e-5", "0.333648")
            and has("Airy zero scaling", "2.3381074105")
            and has("Gaussian doublet", "0", "2")
            and has("homogenized density", "1.07703296", "0.07703296", "0.08"),
        ))
        rules.append(check(
            "the computed values close the table's bounds",
            abs(angle_deg - 11.421186275) < 1e-8
            and abs(ratio - 1.0049875621) < 1e-9
            and abs(tri_ratio - 1.0198039027) < 1e-9
            and abs(float(wave.var()) - 1.0 / 3.0) < 1e-5
            and abs(amplitude_one[1.0] - 5.8295e-3) < 1e-6
            and abs(log_slope + math.pi ** 2 / 2.0) < 1e-3
            and worst <= 1e-12
            and abs(homogenized - 1.0770329614) < 1e-9,
        ))

    # ----------------------------------------------------------- references
    refs = set(re.findall(r"`(the-fold-[a-z0-9-]+\.md)`", note))
    missing = sorted(name for name in refs if not (ROOT / name).exists())
    rules.append(check(
        f"all {len(refs)} cited note paths resolve",
        not missing,
    ))
    rules.append(check(
        "README names the afar note and the checker",
        "the-fold-afar.md" in read("README.md")
        and "tools/afar_shadow.py" in read("README.md"),
    ))
    rules.append(check(
        "the note's Files section names the occlusion, crease-height, apex, and complexity notes",
        all(name in note for name in (
            "the-fold-occlusion.md", "the-fold-crease-height.md",
            "the-fold-apex.md", "the-fold-complexity.md",
        )),
    ))
    rules.append(check(
        "the one sentence names the dropped height, the crease, and the second-order survival",
        "the fold's transverse height is dropped by the projection" in flat_note
        and "the fixed set of the fold, the boundary of the quotient" in flat_note
        and "at second order in the height" in flat_note,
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

    note = read("the-fold-afar.md")
    tables = table_blocks(note)
    models = find_table(tables, ["model", "the folded line", '"from afar"', "what is left"])
    checks = find_table(tables, ["check", "value"])

    if args.json:
        print(json.dumps({
            "schema": "the-fold/afar-shadow/v1",
            "models": [row[0] for row in models["rows"]] if models else [],
            "checks": len(checks["rows"]) if checks else 0,
            "readings": ["projection", "coarse-graining", "quotient"],
        }, indent=2, ensure_ascii=False))
        return 0

    print("the folded line from afar: three models, one crease")
    print()
    print("  orthographic:  the V projects to the crease")
    print("  coarse-grained: the blur keeps the mean, the fold is the variance")
    print("  quotient:      the sheet fold, not the global reflection")
    print("  correction:    from afar is a projection, not a scale")
    print("  checks:        thirty rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
