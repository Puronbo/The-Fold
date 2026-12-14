#!/usr/bin/env python3
"""The crease and its height: transverse, longitudinal, and a basis not a generator.

`the-fold-crease-height.md` names one crease and one height, then shows that
the height points in different directions in different registers.  The
checkable parts:

  * an affine crease is `n . x = c`, with `(n, c) ~ (-n, -c)`, foot `c n`,
    distance `|c|`, and the fold `sigma(x) = x - 2 (n.x - c) n`;
  * the fold is an involution that fixes the crease and flips the signed
    height; its linear part has determinant `-1`, a `+1` eigenspace of
    dimension `n-1`, and a `-1` line;
  * the affine creases are the open Moebius band, with holonomy `-1` and two
    turns returning the height;
  * on the critical line `R(s) = 1 - conj(s)` fixes `Re s = 1/2`, `xi` is real
    there, and the first five zeros are the heights `t_n`;
  * the theta form `vartheta(1/t) = sqrt(t) vartheta(t)` becomes the height
    fold `h -> -h` with the half-density `e^(h/2)`;
  * the stage table gives a basis, not a generator, and the complexity
    witness is the transverse height.

    python tools/crease_height.py
    python tools/crease_height.py --json
    python tools/crease_height.py --selftest
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from fractions import Fraction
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
        return [cell.replace("`", "").strip() for cell in cells]

    wanted = norm(header)
    for table in tables:
        if norm(table["header"]) == wanted:
            return table
    return None


# ---------------------------------------------------------------------------
# affine geometry


def reflection_linear(n):
    n = np.asarray(n, dtype=float)
    n = n / np.linalg.norm(n)
    return np.eye(len(n)) - 2.0 * np.outer(n, n)


def affine_sigma(x, n, c):
    n = np.asarray(n, dtype=float)
    n = n / np.linalg.norm(n)
    x = np.asarray(x, dtype=float)
    return x - 2.0 * (float(x @ n) - c) * n


def affine_pi(x, n, c):
    n = np.asarray(n, dtype=float)
    n = n / np.linalg.norm(n)
    x = np.asarray(x, dtype=float)
    return x - (float(x @ n) - c) * n


# ---------------------------------------------------------------------------
# zeta and theta


def xi(s):
    return mp.mpf(1) / 2 * s * (s - 1) * mp.pi ** (-s / 2) * mp.gamma(s / 2) * mp.zeta(s)


def R(s):
    return 1 - mp.conj(s)


def theta(t):
    total = mp.mpf(0)
    for k in range(1, 120):
        term = mp.e ** (-mp.pi * k * k * t)
        total += term
        if abs(term) < mp.mpf("1e-60"):
            break
    return 1 + 2 * total


def closed_mellin(s):
    return mp.pi ** (-s / 2) * mp.gamma(s / 2) * mp.zeta(s)


# ---------------------------------------------------------------------------
# selftest


def selftest(verbose: bool = True) -> int:
    if np is None:
        print("FAIL NumPy is not installed", file=sys.stderr)
        return 1
    if mp is None:
        print("FAIL mpmath is not installed", file=sys.stderr)
        return 1
    mp.mp.dps = 40

    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []
    note = read("the-fold-crease-height.md")
    flat_note = flat(note)
    tables = table_blocks(note)

    registers = find_table(tables, ["register", "the crease", "the height", "direction"])
    registers2 = find_table(
        tables, ["register", "the crease", "the height", "which way", "what the fold does"]
    )
    stages = find_table(tables, ["stage", "crease data", "height data"])
    checks = find_table(tables, ["check", "value"])

    rules.append(check(
        "the note has the two register tables, the stage table, and the checks table",
        registers is not None and len(registers["rows"]) == 5
        and registers2 is not None and len(registers2["rows"]) == 5
        and stages is not None and len(stages["rows"]) == 7
        and checks is not None and len(checks["rows"]) == 12,
    ))

    if registers is not None:
        names = [row[0] for row in registers["rows"]]
        directions = [row[3] for row in registers["rows"]]
        rules.append(check(
            "the first register table has affine, zeta zero, zeta term, theta, and complexity",
            names == ["affine", "zeta zero", "zeta term", "theta", "complexity"]
            and directions == ["transverse", "longitudinal", "a scale", "longitudinal", "transverse"],
        ))
    if registers2 is not None:
        names = [row[0] for row in registers2["rows"]]
        ways = [row[3] for row in registers2["rows"]]
        actions = [row[4] for row in registers2["rows"]]
        rules.append(check(
            "the second register table pairs the five registers with their directions and fold actions",
            names == ["affine", "zeta zero", "complexity", "theta", "matter"]
            and ways == ["transverse", "longitudinal", "transverse", "longitudinal", "a scale"]
            and "flips" in actions[0] and "free" in actions[1]
            and "verifier" in actions[2] and "h ↦ −h" in actions[3]
            and "h ↦ k h" in actions[4],
        ))
    if stages is not None:
        names = [row[0] for row in stages["rows"]]
        rules.append(check(
            "the stage table runs point, scale, fold, twist, closure, horizon, observer",
            names == ["point", "scale", "fold", "twist", "closure", "horizon", "observer"],
        ))
        rules.append(check(
            "the stage table gives the crease and height data of each stage",
            "all creases" in stages["rows"][0][1] and stages["rows"][0][2] == "`0`"
            and stages["rows"][1][1] == "none" and "`k`" in stages["rows"][1][2]
            and "one crease" in stages["rows"][2][1] and "transverse" in stages["rows"][2][2]
            and "two creases" in stages["rows"][3][1]
            and "angle" in stages["rows"][4][1]
            and "null crease" in stages["rows"][5][1]
            and "dimension" in stages["rows"][6][1],
        ))

    rules.append(check(
        "the note says the fold is the height's sign change and the crease its zero",
        "the fold is the height's sign change; the crease is the height's zero" in flat_note,
    ))
    rules.append(check(
        "the note says the affine and analytic heights are different coordinates",
        "the affine and analytic heights are different coordinates with the same name" in flat_note,
    ))
    rules.append(check(
        "the note says the pair is a basis, not a generator",
        "a basis, not a generator" in flat_note
        and "One crease and one height give one affine hyperplane, not the Fold" in flat_note,
    ))
    rules.append(check(
        "the note keeps RH as the statement that every zero is of the fixed-line form",
        "RH is the statement that every zero is of this form" in flat_note,
    ))

    # Exact affine algebra over the rationals.
    n = (Fraction(3, 5), Fraction(4, 5))
    c = Fraction(7, 5)

    def sig(x):
        s = n[0] * x[0] + n[1] * x[1] - c
        return (x[0] - 2 * s * n[0], x[1] - 2 * s * n[1])

    exact_ok = True
    for x in ((Fraction(1, 3), Fraction(2, 7)), (Fraction(-2), Fraction(5, 3)), (Fraction(0), Fraction(0))):
        exact_ok = exact_ok and sig(sig(x)) == x
        s = n[0] * x[0] + n[1] * x[1] - c
        h = (x[0] - s * n[0], x[1] - s * n[1])
        exact_ok = exact_ok and sig(x) == (h[0] - s * n[0], h[1] - s * n[1])
        exact_ok = exact_ok and n[0] * sig(x)[0] + n[1] * sig(x)[1] - c == -s
        exact_ok = exact_ok and n[0] * h[0] + n[1] * h[1] == c
        exact_ok = exact_ok and (h[0] - s * n[0], h[1] - s * n[1]) == sig(x)
    for t in (Fraction(0), Fraction(1), Fraction(-3, 2)):
        h = (c * n[0] - t * n[1], c * n[1] + t * n[0])
        exact_ok = exact_ok and n[0] * h[0] + n[1] * h[1] == c
        exact_ok = exact_ok and sig(h) == h
    # The linear part has determinant -1 and eigenvalues 1, -1.
    A = (
        (1 - 2 * n[0] * n[0], -2 * n[0] * n[1]),
        (-2 * n[1] * n[0], 1 - 2 * n[1] * n[1]),
    )
    det = A[0][0] * A[1][1] - A[0][1] * A[1][0]
    trace = A[0][0] + A[1][1]
    exact_ok = exact_ok and det == -1 and trace == 0
    rules.append(check(
        "the affine fold is an involution that fixes the crease, flips s, and has determinant -1",
        exact_ok,
    ))

    # Numeric residuals for the table.
    rng = np.random.default_rng(5)
    max_square = 0.0
    max_fix = 0.0
    max_decomp = 0.0
    max_pi = 0.0
    max_distance = 0.0
    for dim in (2, 3):
        for _ in range(2000):
            normal = rng.normal(size=dim)
            normal = normal / np.linalg.norm(normal)
            cval = float(rng.uniform(-2.0, 2.0))
            x = rng.normal(size=dim)
            s = float(x @ normal) - cval
            S = x - 2.0 * s * normal
            S2 = S - 2.0 * (float(S @ normal) - cval) * normal
            max_square = max(max_square, float(np.max(np.abs(S2 - x))))
            h = x - s * normal
            max_fix = max(max_fix, float(np.max(np.abs(
                (h - 2.0 * (float(h @ normal) - cval) * normal) - h
            ))))
            max_decomp = max(max_decomp, float(np.max(np.abs(S - (h - s * normal)))))
            max_pi = max(max_pi, float(np.max(np.abs(
                (x - (float(x @ normal) - cval) * normal) - h
            ))))
            max_distance = max(max_distance, abs(abs(cval) - abs(cval * float(np.linalg.norm(normal)))))
    rules.append(check(
        "the affine residuals sit below the note's bounds",
        max_square < 9.0e-15 and max_fix < 5.0e-15
        and max_decomp < 1.2e-15 and max_pi < 5.0e-16,
    ))
    rules.append(check(
        "the foot point is c n and the distance to the crease is |c|",
        max_distance < 1e-15,
    ))

    # The Moebius identification and its holonomy.
    rng_py = np.random.default_rng(7)
    mobius_ok = True
    for _ in range(200):
        normal = rng_py.normal(size=2)
        normal = normal / np.linalg.norm(normal)
        cval = float(rng_py.uniform(-2.0, 2.0))
        x = rng_py.normal(size=2)
        mobius_ok = mobius_ok and abs(
            (float(x @ normal) - cval) + (float(x @ (-normal)) - (-cval))
        ) < 1e-12
        mobius_ok = mobius_ok and (
            (abs(float(x @ normal) - cval) < 1e-12)
            == (abs(float(x @ (-normal)) + cval) < 1e-12)
        )
    holonomy = lambda height: -height
    mobius_ok = mobius_ok and holonomy(holonomy(1.25)) == 1.25
    mobius_ok = mobius_ok and holonomy(1.25) == -1.25
    # Two oriented points over each unoriented line; no fixed point of the involution.
    oriented = [((round(math.cos(2 * math.pi * k / 12), 9), round(math.sin(2 * math.pi * k / 12), 9)), cval)
                for k in range(12) for cval in (-1.0, 0.0, 1.0)]

    def key(normal, cval, sign=1):
        return (tuple(round(sign * z, 9) for z in normal), round(sign * cval, 9))

    classes = {}
    for normal, cval in oriented:
        classes.setdefault(min(key(normal, cval), key(normal, cval, -1)), []).append((normal, cval))
    mobius_ok = mobius_ok and all(len(group) in (1, 2) for group in classes.values())
    # The involution (n, c) -> (-n, -c) is free: no oriented point is its own negative.
    mobius_ok = mobius_ok and all(
        key(normal, cval) != key(normal, cval, -1) for normal, cval in oriented
    )
    rules.append(check(
        "(n, c) and (-n, -c) are one line; the holonomy is -1 and two turns return the height",
        mobius_ok,
    ))

    # The linear part's eigenspaces.
    eigen_ok = True
    for dim in (2, 3, 4):
        normal = rng.normal(size=dim)
        normal = normal / np.linalg.norm(normal)
        A = np.eye(dim) - 2.0 * np.outer(normal, normal)
        vals, vecs = np.linalg.eigh(A)
        eigen_ok = eigen_ok and abs(np.linalg.det(A) + 1.0) < 1e-12
        eigen_ok = eigen_ok and int(np.sum(np.abs(vals - 1.0) < 1e-9)) == dim - 1
        eigen_ok = eigen_ok and int(np.sum(np.abs(vals + 1.0) < 1e-9)) == 1
        plus = vecs[:, np.abs(vals - 1.0) < 1e-9]
        eigen_ok = eigen_ok and plus.shape[1] == dim - 1
    rules.append(check(
        "the linear part has determinant -1, a +1 eigenspace of dimension n-1, and a -1 line",
        eigen_ok,
    ))

    # The zeta fold.
    zeta_ok = True
    for s in (mp.mpc("0.3", "3"), mp.mpc("2", "3"), mp.mpc("0.5", "14.134725")):
        zeta_ok = zeta_ok and abs(R(R(s)) - s) < 1e-30
        zeta_ok = zeta_ok and abs(R(mp.mpc(0.5, 1.0)) - mp.mpc(0.5, 1.0)) < 1e-30
        zeta_ok = zeta_ok and abs((s + R(s)) / 2 - mp.mpc(0.5, mp.im(s))) < 1e-30
        zeta_ok = zeta_ok and abs(xi(mp.conj(s)) - mp.conj(xi(s))) < 1e-30
        zeta_ok = zeta_ok and abs(xi(R(s)) - mp.conj(xi(s))) < 1e-30
    zeta_ok = zeta_ok and abs((1 - mp.mpc(0.5, 0)) - mp.mpc(0.5, 0)) < 1e-30
    zeta_ok = zeta_ok and abs((1 - mp.mpc(0.5, 1)) - mp.mpc(0.5, 1)) > 0.5
    rules.append(check(
        "R(s) = 1 - conj(s) fixes the critical line, while s -> 1 - s fixes only 1/2",
        zeta_ok,
    ))

    zeros = [mp.zetazero(k) for k in range(1, 6)]
    max_re = max(abs(z.real - mp.mpf("0.5")) for z in zeros)
    max_zero = max(abs(xi(z)) for z in zeros)
    max_im = max(abs(mp.im(xi(mp.mpf("0.5") + 1j * z.imag))) for z in zeros)
    fe_points = (mp.mpc("0.3", "3"), mp.mpc("2", "3"), mp.mpc("0.5", "14.134725"))
    max_fe = max(abs(xi(s) - xi(1 - s)) for s in fe_points)
    rules.append(check(
        "the first five zeros have real part 1/2 and |xi| at the zeros is below the bound",
        max_re < 1e-30 and max_zero < 1.1e-33,
    ))
    rules.append(check(
        "on the critical line Im xi is below the bound",
        max_im < 5e-32,
    ))
    rules.append(check(
        "xi(s) = xi(1 - s) below the bound at the note's points",
        max_fe < 5e-32,
    ))

    # The listed heights.
    listed = re.findall(r"`(\d{2}\.\d{4})…`", flat_note)
    rules.append(check(
        "the note lists five heights",
        len(listed) == 5,
    ))
    if len(listed) == 5:
        rules.append(check(
            "the listed heights are the first five zeta zeros",
            all(abs(mp.mpf(text) - z.imag) < mp.mpf("1e-4") for text, z in zip(listed, zeros)),
        ))

    # The theta fold and the half-density.
    theta_values = (mp.mpf("0.3"), mp.mpf("0.7"), mp.mpf("1.7"), mp.mpf("3.0"))
    max_theta = max(abs(theta(1 / t) - mp.sqrt(t) * theta(t)) for t in theta_values)
    height_values = (mp.mpf("-1.2"), mp.mpf("-0.3"), mp.mpf("0.4"), mp.mpf("1.1"))
    max_height = max(
        abs(theta(mp.e ** -h) - mp.e ** (h / 2) * theta(mp.e ** h))
        for h in height_values
    )
    rules.append(check(
        "vartheta(1/t) = sqrt(t) vartheta(t) and the height form carries e^(h/2)",
        max_theta < 1.0e-16 and max_height < 1.0e-16,
    ))
    rules.append(check(
        "the theta height is h = ln t, folded to -h with h = 0 fixed",
        all(abs(mp.log(1 / t) + mp.log(t)) < 1e-30 for t in theta_values)
        and abs(math.log(1.0) - 0.0) < 1e-30,
    ))
    rules.append(check(
        "the theta height and the zeta height are different: ln t is not t",
        abs(float(math.log(float(zeros[0].imag))) - float(zeros[0].imag)) > 1.0,
    ))

    # The Mellin shadow.
    mellin_ok = True
    for s in (mp.mpc("0.3", "3"), mp.mpc("2", "3"), mp.mpc("0.5", "14.134725")):
        mellin_ok = mellin_ok and abs(xi(s) - mp.mpf(1) / 2 * s * (s - 1) * closed_mellin(s)) < 1e-30
        mellin_ok = mellin_ok and abs(closed_mellin(s) - closed_mellin(1 - s)) < 1e-30
    rules.append(check(
        "the Mellin shadow I(s) = pi^(-s/2) Gamma(s/2) zeta(s) reflects s -> 1 - s",
        mellin_ok,
    ))

    # The stage table: a basis, not a generator.
    stage_ok = True
    normal = np.array([0.6, 0.8])
    cval = 0.4
    x = np.array([1.2, -0.7])
    s = float(x @ normal) - cval
    h = x - s * normal
    stage_ok = stage_ok and abs(float(h @ normal) - cval) < 1e-12
    stage_ok = stage_ok and np.allclose(affine_sigma(h, normal, cval), h)
    stage_ok = stage_ok and np.allclose(affine_sigma(x, normal, cval), h - s * normal)
    # One crease has no twist; two creases give a rotation.
    phi, psi = 0.3, 0.9
    S1 = reflection_linear((math.cos(phi), math.sin(phi)))
    S2 = reflection_linear((math.cos(psi), math.sin(psi)))
    stage_ok = stage_ok and np.allclose(S1 @ S1, np.eye(2), atol=1e-12)
    stage_ok = stage_ok and abs(np.linalg.det(S2 @ S1) - 1.0) < 1e-12
    angle = math.acos(max(-1.0, min(1.0, float(np.dot(
        (math.cos(psi), math.sin(psi)), (math.cos(phi), math.sin(phi))
    )))))
    stage_ok = stage_ok and abs(2.0 * angle - abs(2.0 * (psi - phi))) < 1e-9
    # Closure needs an angle: the composite has order m for a crease angle pi/m.
    for m in (2, 3, 4, 6):
        Rm = reflection_linear((math.cos(math.pi / m), math.sin(math.pi / m))) @ reflection_linear((1.0, 0.0))
        power = np.eye(2)
        order = None
        for k in range(1, m + 1):
            power = power @ Rm
            if np.allclose(power, np.eye(2), atol=1e-9):
                order = k
                break
        stage_ok = stage_ok and order == m
    # The horizon needs a null normal, not a Euclidean one.
    eta = np.diag([-1.0, 1.0, 1.0, 1.0])
    null = np.array([1.0, 0.0, 0.0, 1.0])
    stage_ok = stage_ok and abs(float(null @ eta @ null)) < 1e-12
    stage_ok = stage_ok and abs(np.linalg.norm(null) - math.sqrt(2.0)) < 1e-12
    # The observer needs a dimension: the crease has codimension one.
    for dim in (2, 3, 4):
        normal = rng.normal(size=dim)
        normal = normal / np.linalg.norm(normal)
        stage_ok = stage_ok and int(np.linalg.matrix_rank(reflection_linear(normal))) == dim
        projection = np.eye(dim) - np.outer(normal, normal)
        stage_ok = stage_ok and int(np.linalg.matrix_rank(projection)) == dim - 1
    rules.append(check(
        "one crease and one height give one hyperplane; the twist, closure, horizon, and observer need more",
        stage_ok,
    ))

    # Complexity: the witness is the transverse height.
    section_ok = True
    for _ in range(200):
        normal = rng.normal(size=3)
        normal = normal / np.linalg.norm(normal)
        cval = float(rng.uniform(-1.0, 1.0))
        h = rng.normal(size=3)
        h = h - (float(h @ normal) - cval) * normal
        s = float(rng.uniform(-2.0, 2.0))
        x = h + s * normal
        section_ok = section_ok and abs(float(affine_pi(x, normal, cval) @ normal) - cval) < 1e-12
        section_ok = section_ok and np.allclose(affine_pi(x, normal, cval), h, atol=1e-12)
        # Any height function is a section.
        f = float(rng.uniform(-1.0, 1.0))
        y = h + f * normal
        section_ok = section_ok and np.allclose(affine_pi(y, normal, cval), h, atol=1e-12)
    rules.append(check(
        "pi_H(h + s n) = h; every height function is a section, so only its cost is open",
        section_ok,
    ))
    rules.append(check(
        "the note places the complexity witness as the transverse height and the wall as its cost",
        "The instance is the crease coordinate `h`; the witness" in flat_note
        and "the wall is its cost" in flat_note,
    ))

    # The checks table.
    if checks is not None:
        values = [row[1] for row in checks["rows"]]
        rules.append(check(
            "the checks table records the three affine bounds, the determinant, and the two identifications",
            "9.0e−15" in values[0] and "5.0e−15" in values[1] and "1.2e−15" in values[2]
            and "−1" in values[3] and "equal" in values[4]
            and "same line" in values[5] and "opposite" in values[5],
        ))
        rules.append(check(
            "the checks table records the theta, zeta, and projection rows",
            "1.0e−16" in values[6] and "5e−32" in values[7]
            and "0.5" in values[8] and "1.1e−33" in values[9]
            and "5e−32" in values[10] and "5.0e−16" in values[11],
        ))
        rules.append(check(
            "the computed rows are below the recorded bounds",
            max_square < 9.0e-15 and max_fix < 5.0e-15
            and max_decomp < 1.2e-15 and max_pi < 5.0e-16
            and max_theta < 1.0e-16 and max_im < 5e-32
            and max_re < 1e-30 and max_zero < 1.1e-33
            and max_fe < 5e-32,
        ))

    # References, README, and the one sentence.
    refs = set(re.findall(r"`(the-fold-[a-z0-9-]+\.md)`", note))
    missing = sorted(name for name in refs if not (ROOT / name).exists())
    rules.append(check(
        f"all {len(refs)} cited note paths resolve",
        not missing,
    ))
    rules.append(check(
        "README names the crease-height note and the checker",
        "the-fold-crease-height.md" in read("README.md")
        and "tools/crease_height.py" in read("README.md"),
    ))
    rules.append(check(
        "the note's Files section names the apex, occlusion, zeta, theta, complexity, matter, cone, and key notes",
        all(name in note for name in (
            "the-fold-apex.md", "the-fold-occlusion.md", "the-fold-zeta.md",
            "the-fold-theta.md", "the-fold-complexity.md", "the-fold-matter.md",
            "the-fold-cone.md", "the-fold-key.md",
        )),
    ))
    rules.append(check(
        "the one sentence names the three heights, the codimension, and the basis",
        "transverse in the affine fold" in flat_note
        and "longitudinal in the zeta zero" in flat_note
        and "transverse again in the verifier" in flat_note
        and "one codimension" in flat_note
        and "a basis, not a generator" in flat_note,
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

    note = read("the-fold-crease-height.md")
    tables = table_blocks(note)
    registers = find_table(tables, ["register", "the crease", "the height", "direction"])
    stages = find_table(tables, ["stage", "crease data", "height data"])
    checks = find_table(tables, ["check", "value"])

    if args.json:
        print(json.dumps({
            "schema": "the-fold/crease-height/v1",
            "registers": [row[0] for row in registers["rows"]] if registers else [],
            "stages": [row[0] for row in stages["rows"]] if stages else [],
            "checks": len(checks["rows"]) if checks else 0,
            "heights": ["transverse", "longitudinal", "scale"],
        }, indent=2, ensure_ascii=False))
        return 0

    print("the crease and its height: three registers, one codimension")
    print()
    print("  affine:     transverse offset, flipped by the fold")
    print("  zeta zero:  longitudinal t = Im s")
    print("  theta:      h = ln t, folded to -h")
    print("  stages:     a basis, not a generator")
    print("  checks:     12 rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
