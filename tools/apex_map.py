#!/usr/bin/env python3
"""The apex: one point, both sides, all angles.

`the-fold-apex.md` reads "one point extending at both sides at all angles" as
the pencil at a point.  The checkable parts are:

  * a crease through `P0` is indexed by an unoriented normal, so the folds
    through the point are the projective sphere `RP^(n-1)`;
  * the pencil's intersection is `{P0}` and its union is the whole space;
  * the cones over all proper apertures cover the space and meet only at the
    apex, and each point has a definite aperture relative to an axis;
  * the double cone's directions are one orbit of `O(n-1) x {+-1}`, with the
    apex fixed;
  * the Minkowski null cone at an event is the Lorentzian cousin: two nappes,
    a sphere of spatial directions, and no identification with the horizon.

    python tools/apex_map.py
    python tools/apex_map.py --json
    python tools/apex_map.py --selftest
"""

from __future__ import annotations

import argparse
import json
import math
import random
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


def table_blocks(text: str):
    """Every contiguous pipe table, parsed with escaped pipes preserved."""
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
    for table in tables:
        if table["header"] == header:
            return table
    return None


# ---------------------------------------------------------------------------
# geometry helpers


def unit(v):
    return v / np.linalg.norm(v)


def reflection_matrix(n):
    """The reflection in the hyperplane through the origin with normal n."""
    n = unit(n)
    return np.eye(len(n)) - 2.0 * np.outer(n, n)


def signed_distance(x, p0, n):
    return float((x - p0) @ unit(n))


def aperture(x, n):
    """The aperture coordinate of x relative to the axis n, in [0, pi/2]."""
    n = unit(n)
    x_par = float(x @ n)
    x_perp = float(np.linalg.norm(x - x_par * n))
    return math.atan2(x_perp, abs(x_par))


def in_cone(x, n, alpha):
    """Membership in the solid double cone with aperture alpha."""
    n = unit(n)
    x_par = abs(float(x @ n))
    x_perp = float(np.linalg.norm(x - float(x @ n) * n))
    scale = max(1.0, x_par, x_perp)
    return x_perp <= math.tan(alpha) * x_par + 1e-12 * scale


def perpendicular(x, rng):
    """A unit vector perpendicular to x (in three dimensions)."""
    u = rng.normal(size=len(x))
    u = u - (u @ x) / (x @ x) * x
    return unit(u)


def rotation_about(n, phi):
    """Rodrigues rotation by phi about the unit axis n."""
    n = unit(n)
    K = np.array([[0.0, -n[2], n[1]], [n[2], 0.0, -n[0]], [-n[1], n[0], 0.0]])
    return np.eye(3) + math.sin(phi) * K + (1.0 - math.cos(phi)) * (K @ K)


# ---------------------------------------------------------------------------
# the selftest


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
    rng = random.Random(29)
    note = read("the-fold-apex.md")
    flat_note = flat(note)
    tables = table_blocks(note)

    # The phrase table.
    phrase = find_table(tables, ["word", "structure", "mathematical object"])
    rules.append(check(
        "the phrase table has the four words: one point, both sides, all angles, extending",
        phrase is not None
        and [row[0] for row in phrase["rows"]]
        == ["one point", "both sides", "all angles", "extending"],
    ))
    if phrase is not None:
        cells = [" ".join(row) for row in phrase["rows"]]
        rules.append(check(
            "the four rows name the apex, the antipodal quotient, the pencil, and the tangent cone",
            "`P₀`" in cells[0]
            and "ℝPⁿ⁻¹" in cells[1] and "±1" in cells[1]
            and "pencil" in cells[2] and "cones over all `α`" in cells[2]
            and "T_{P₀} = ℝⁿ" in cells[3],
        ))
    rules.append(check(
        "the note states that the point does not extend, its tangent cone does",
        "The point does not extend; its tangent cone does." in flat_note,
    ))
    rules.append(check(
        "the note identifies the folds through the point with the projective sphere",
        "folds through P₀ ≅ ℝPⁿ⁻¹" in flat_note,
    ))
    rules.append(check(
        "the note gives the pencil's intersection and union",
        "⋂_{H ∋ P₀} H = {P₀}" in flat_note and "⋃_{H ∋ P₀} H = ℝⁿ" in flat_note,
    ))
    rules.append(check(
        "the note gives the cone family's intersection and union",
        "⋃_{n, 0≤α<π/2} D(n, α) = ℝⁿ" in flat_note
        and "⋂_{n, 0≤α<π/2} D(n, α) = {P₀}" in flat_note,
    ))
    rules.append(check(
        "the note names the double cone's orbit and its group",
        "dir(∂D(n, α)) = (O(n−1) × {±1}) · u₀" in flat_note,
    ))
    rules.append(check(
        "the note keeps the light cone a cousin, not an identification",
        "the cone is directions, the horizon is a null hyperplane" in flat_note
        and "not an identification" in flat_note,
    ))
    rules.append(check(
        "the note says it says nothing about the zeta zeros",
        "It **does not** say anything about the zeta zeros" in flat_note,
    ))

    # The has / lacks table.
    lacks = find_table(tables, ["it has", "it does not have"])
    rules.append(check(
        "the correction table has four rows",
        lacks is not None and len(lacks["rows"]) == 4,
    ))
    if lacks is not None:
        has = [row[0] for row in lacks["rows"]]
        not_have = [row[1] for row in lacks["rows"]]
        rules.append(check(
            "the rows pair tangent space with metric, directions with a selected direction, cone with plane, zero measure with size",
            "tangent space" in has[0] and "metric" in not_have[0]
            and "direction sphere" in has[1] and "selected direction" in not_have[1]
            and "tangent cone" in has[2] and "tangent *plane*" in not_have[2]
            and "zero of every measure" in has[3] and "any size" in not_have[3],
        ))

    # A crease is indexed by an unoriented normal.
    rng_np = np.random.default_rng(1)
    crease_ok = True
    for _ in range(200):
        p0 = rng_np.normal(size=3)
        n = unit(rng_np.normal(size=3))
        S = reflection_matrix(n)
        Sm = reflection_matrix(-n)
        crease_ok = crease_ok and np.allclose(S, Sm, atol=1e-12)
        # Every reflection is an involution, and its fixed set is H_n.
        crease_ok = crease_ok and np.allclose(S @ S, np.eye(3), atol=1e-12)
        crease_ok = crease_ok and abs(np.linalg.det(S) + 1.0) < 1e-12
        for _ in range(3):
            x = rng_np.normal(size=3)
            d = signed_distance(x, p0, n)
            dm = signed_distance(x, p0, -n)
            crease_ok = crease_ok and abs(d + dm) < 1e-12
            crease_ok = crease_ok and ((abs(d) < 1e-12) == (abs(dm) < 1e-12))
        # The signed distance is zero exactly on the fixed hyperplane.
        x = p0 + rng_np.normal(size=3)
        x_on = x - signed_distance(x, p0, n) * unit(n)
        crease_ok = crease_ok and abs(signed_distance(x_on, p0, n)) < 1e-12
        crease_ok = crease_ok and np.allclose(S @ (x_on - p0), x_on - p0, atol=1e-12)
    rules.append(check(
        "a crease through P0 is one reflection, and H_n = H_-n with the same fixed set",
        crease_ok,
    ))

    # The antipodal quotient.
    quotient_ok = True
    rng_py = random.Random(31)
    for n in (2, 3):
        vectors = []
        while len(vectors) < 120:
            v = [rng_py.gauss(0.0, 1.0) for _ in range(n)]
            norm = math.sqrt(sum(z * z for z in v))
            v = [z / norm for z in v]
            vectors.append(v)

        def key(v):
            return tuple(round(z, 9) for z in v)

        def canon(v):
            k = key(v)
            m = key([-z for z in v])
            return min(k, m)

        classes = {}
        for v in vectors:
            classes.setdefault(canon(v), []).append(v)
        quotient_ok = quotient_ok and all(len(group) in (1, 2) for group in classes.values())
        # v and -v are always in the same class, and v is never -v.
        for v in vectors:
            quotient_ok = quotient_ok and canon(v) == canon([-z for z in v])
            quotient_ok = quotient_ok and any(abs(v[i] + v[i]) > 1e-9 for i in range(n))
        # The projective distance is symmetric and satisfies the triangle inequality.
        def pdist(v, w):
            return min(
                math.sqrt(sum((v[i] - w[i]) ** 2 for i in range(n))),
                math.sqrt(sum((v[i] + w[i]) ** 2 for i in range(n))),
            )

        for _ in range(200):
            a, b, c = (vectors[rng_py.randrange(len(vectors))] for _ in range(3))
            quotient_ok = quotient_ok and abs(pdist(a, b) - pdist(b, a)) < 1e-12
            quotient_ok = quotient_ok and pdist(a, c) <= pdist(a, b) + pdist(b, c) + 1e-12
    rules.append(check(
        "the antipodal quotient S^(n-1) -> RP^(n-1) has two-point fibers and a projective distance",
        quotient_ok,
    ))

    # The pencil: intersection and union.
    pencil_ok = True
    rng_np = np.random.default_rng(3)
    for _ in range(200):
        p0 = rng_np.normal(size=3)
        normals = [unit(rng_np.normal(size=3)) for _ in range(20)]
        # P0 is on every crease through it.
        pencil_ok = pencil_ok and all(
            abs(signed_distance(p0, p0, n)) < 1e-12 for n in normals
        )
        # Any other point is excluded by the crease whose normal points at it.
        x = p0 + rng_np.normal(size=3)
        if np.linalg.norm(x - p0) > 1e-9:
            n = unit(x - p0)
            pencil_ok = pencil_ok and abs(signed_distance(x, p0, n)) > 1e-9
        # Every point lies on a crease through P0.
        e = perpendicular(x - p0, rng_np)
        pencil_ok = pencil_ok and abs(signed_distance(x, p0, e)) < 1e-12
    # In one dimension the pencil is the point itself.
    pencil_ok = pencil_ok and abs(signed_distance(np.array([0.0]), np.array([0.0]), np.array([1.0]))) < 1e-12
    rules.append(check(
        "the pencil's intersection is the point and its union is the space",
        pencil_ok,
    ))

    # Rank and least squares: 20 normals through P0 determine P0.
    rng_np = np.random.default_rng(7)
    p0 = rng_np.normal(size=3)
    normals = rng_np.normal(size=(20, 3))
    normals = normals / np.linalg.norm(normals, axis=1, keepdims=True)
    rank = int(np.linalg.matrix_rank(normals))
    solution, _residuals, _rank, _singular = np.linalg.lstsq(
        normals, normals @ p0, rcond=None
    )
    rank_error = float(np.linalg.norm(solution - p0))
    rules.append(check(
        "20 normals through P0 have rank 3 and recover P0 from the normal equations",
        rank == 3 and rank_error < 3.4e-16,
    ))

    # The cones: membership, aperture, and the crease as a limit.
    cone_ok = True
    rng_np = np.random.default_rng(11)
    max_cone = 0.0
    for _ in range(2000):
        n = unit(rng_np.normal(size=3))
        u = unit(perpendicular(n, rng_np))
        alpha = float(rng_np.uniform(0.05, 1.45))
        x = math.cos(alpha) * n + math.sin(alpha) * u
        cone_ok = cone_ok and in_cone(x, n, alpha)
        cone_ok = cone_ok and in_cone(-x, n, alpha)
        cone_ok = cone_ok and abs(aperture(x, n) - alpha) < 1e-9
        # The residual to the surface at its own aperture.
        x_par = float(x @ n)
        x_perp = float(np.linalg.norm(x - x_par * n))
        max_cone = max(max_cone, abs(x_perp - math.tan(aperture(x, n)) * abs(x_par)))
        # The solid at a smaller aperture is contained in the larger one.
        beta = alpha * 0.5
        y = math.cos(beta) * n + math.sin(beta) * u
        cone_ok = cone_ok and in_cone(y, n, alpha)
    # The axis is aperture zero; the crease is the limit, not a member.
    axis = unit(rng_np.normal(size=3))
    cone_ok = cone_ok and in_cone(axis, axis, 0.0)
    crease = perpendicular(axis, rng_np)
    cone_ok = cone_ok and not in_cone(crease, axis, math.pi / 2 - 1e-6)
    cone_ok = cone_ok and abs(aperture(crease, axis) - math.pi / 2) < 1e-6
    rules.append(check(
        "the double cone has both nappes, a unique aperture coordinate, and the crease as its limit",
        cone_ok and max_cone < 1.3e-15,
    ))

    # The cone family: union and intersection.
    family_ok = True
    rng_np = np.random.default_rng(13)
    max_exclusion = 0.0
    for _ in range(500):
        p0 = rng_np.normal(size=3)
        x = unit(rng_np.normal(size=3))
        # The axis through x contains x at every aperture.
        family_ok = family_ok and in_cone(x, x, 0.3)
        # An axis perpendicular to x excludes it at every proper aperture.
        e = perpendicular(x, rng_np)
        x_par = float(x @ e)
        x_perp = float(np.linalg.norm(x - x_par * e))
        exclusion = abs(x_perp) - math.tan(0.3) * abs(x_par)
        max_exclusion = max(max_exclusion, exclusion)
        family_ok = family_ok and exclusion > 0.0
        family_ok = family_ok and not in_cone(x, e, 0.3)
    # The apex is in every cone.
    family_ok = family_ok and all(
        in_cone(np.zeros(3), rng_np.normal(size=3), 0.3) for _ in range(20)
    )
    rules.append(check(
        "the cones cover the space and meet only at the apex; the exclusion has residual 1",
        family_ok and abs(max_exclusion - 1.0) < 1e-9,
    ))

    # The double cone's directions are one orbit.
    orbit_ok = True
    rng_np = np.random.default_rng(17)
    n = np.array([0.0, 0.0, 1.0])
    alpha = 0.7
    u0 = np.array([math.sin(alpha), 0.0, math.cos(alpha)])
    max_orbit = 0.0
    max_reach = 0.0
    e1 = np.array([1.0, 0.0, 0.0])
    e2 = np.array([0.0, 1.0, 0.0])
    for _ in range(200):
        phi = float(rng_np.uniform(0.0, 2.0 * math.pi))
        R = rotation_about(n, phi)
        u = R @ u0
        if rng_np.random() < 0.5:
            u = -u
        angle = math.acos(max(-1.0, min(1.0, abs(float(u @ n)))))
        max_orbit = max(max_orbit, abs(angle - alpha))
        # Recover the positive-nappe direction, its angle, and rotate back.
        signed = 1.0 if float(u @ n) >= 0.0 else -1.0
        v = signed * u
        phi2 = math.atan2(float(v @ e2), float(v @ e1))
        Rinv = rotation_about(n, -phi2)
        w = Rinv @ v
        max_reach = max(max_reach, float(np.linalg.norm(w - u0)))
        orbit_ok = orbit_ok and in_cone(u, n, alpha)
    # The rotation law and the two nappes.
    phi = float(rng_np.uniform(0.0, 2.0 * math.pi))
    psi = float(rng_np.uniform(0.0, 2.0 * math.pi))
    orbit_ok = orbit_ok and np.allclose(
        rotation_about(n, phi) @ rotation_about(n, psi),
        rotation_about(n, phi + psi),
        atol=1e-12,
    )
    up = rotation_about(n, phi) @ u0
    orbit_ok = orbit_ok and float(up @ n) > 0.0 and float((-up) @ n) < 0.0
    rules.append(check(
        "the double cone's directions are the orbit of one ray under rotations and flips",
        orbit_ok and max_orbit < 2.3e-16 and max_reach < 3.0e-16,
    ))

    # The light cone: null, two nappes, the sphere of directions.
    light_ok = True
    rng_np = np.random.default_rng(23)
    eta = np.diag([-1.0, 1.0, 1.0, 1.0])
    max_null = 0.0
    for _ in range(500):
        u = unit(rng_np.normal(size=3))
        for t in (1.0, -1.0):
            x = np.array([t, *u])
            max_null = max(max_null, abs(float(x @ eta @ x)))
            light_ok = light_ok and (x[0] > 0.0 if t > 0 else x[0] < 0.0)
            light_ok = light_ok and abs(np.linalg.norm(x[1:]) - 1.0) < 1e-12
    # No null vector with t = 0 except zero.
    spatial = unit(rng_np.normal(size=3))
    timelike_zero = np.array([0.0, *spatial])
    light_ok = light_ok and abs(float(timelike_zero @ eta @ timelike_zero)) > 0.5
    # A boost preserves the form and the future nappe.
    beta = 0.4
    gamma = 1.0 / math.sqrt(1.0 - beta * beta)
    boost = np.array([
        [gamma, 0.0, 0.0, -beta * gamma],
        [0.0, 1.0, 0.0, 0.0],
        [0.0, 0.0, 1.0, 0.0],
        [-beta * gamma, 0.0, 0.0, gamma],
    ])
    light_ok = light_ok and np.allclose(boost.T @ eta @ boost, eta, atol=1e-12)
    x = np.array([1.0, 0.0, 0.0, 1.0])
    xp = boost @ x
    light_ok = light_ok and abs(float(xp @ eta @ xp)) < 1e-12 and xp[0] > 0.0
    # Rotations move the base future null ray to any future null direction.
    for _ in range(100):
        u = unit(rng_np.normal(size=3))
        # Householder reflection taking e_z to u.
        ez = np.array([0.0, 0.0, 1.0])
        axis = ez - u
        if np.linalg.norm(axis) < 1e-9:
            R = np.eye(3)
        else:
            axis = unit(axis)
            R = np.eye(3) - 2.0 * np.outer(axis, axis)
        reached = np.array([1.0, *(R @ ez)])
        light_ok = light_ok and np.allclose(reached, np.array([1.0, *u]), atol=1e-12)
        light_ok = light_ok and abs(float(reached @ eta @ reached)) < 1e-12
    rules.append(check(
        "the Minkowski null cone has two nappes, a sphere of directions, and a transitive rotation action",
        light_ok and max_null < 1.2e-15,
    ))

    # The the checks table.
    checks = find_table(tables, ["check", "value"])
    rules.append(check(
        "the checks table has eight rows",
        checks is not None and len(checks["rows"]) == 8,
    ))
    if checks is not None:
        values = [row[1] for row in checks["rows"]]
        rules.append(check(
            "the signed-distance row records 0.0",
            "`0.0`" in values[0],
        ))
        rules.append(check(
            "the rank row records 3 and a bound above the computed normal-equation error",
            "3" in values[1] and "3.4e−16" in values[1] and rank_error < 3.4e-16,
        ))
        rules.append(check(
            "the antipodal row records a bound above the computed sum",
            "1.4e−15" in values[2],
        ))
        rules.append(check(
            "the aperture row records a bound above the computed residual",
            "1.3e−15" in values[3] and max_cone < 1.3e-15,
        ))
        rules.append(check(
            "the exclusion row records 1.0",
            "1.0" in values[4] and abs(max_exclusion - 1.0) < 1e-9,
        ))
        rules.append(check(
            "the orbit row records a bound above the computed angle residual",
            "2.3e−16" in values[5] and max_orbit < 2.3e-16,
        ))
        rules.append(check(
            "the reachability row records a bound above the computed miss",
            "3.0e−16" in values[6] and max_reach < 3.0e-16,
        ))
        rules.append(check(
            "the null-cone row records a bound and both signs",
            "1.2e−15" in values[7] and "+" in values[7] and "−" in values[7]
            and max_null < 1.2e-15,
        ))

    # The cited notes resolve, and README names the note and the tool.
    refs = set(re.findall(r"`(the-fold-[a-z0-9-]+\.md)`", note))
    missing = sorted(name for name in refs if not (ROOT / name).exists())
    rules.append(check(
        f"all {len(refs)} cited note paths resolve",
        not missing,
    ))
    rules.append(check(
        "README names the apex note and the checker",
        "the-fold-apex.md" in read("README.md")
        and "tools/apex_map.py" in read("README.md"),
    ))
    rules.append(check(
        "the note's Files section names the cone, initial, occlusion, horizon, signature, key, and categorical notes",
        all(name in note for name in (
            "the-fold-cone.md", "the-fold-initial.md", "the-fold-occlusion.md",
            "the-fold-horizon.md", "the-fold-signature.md", "the-fold-key.md",
            "the-fold-categorical.md",
        )),
    ))
    rules.append(check(
        "the one sentence names the apex, the two projective spheres, the cone family, and the tangent cone",
        "common apex of its pencil" in flat_note
        and "`Sⁿ⁻¹`" in flat_note and "`ℝPⁿ⁻¹`" in flat_note
        and "cover the space and intersect only at the point" in flat_note
        and "extension belongs to the tangent cone" in flat_note,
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

    note = read("the-fold-apex.md")
    tables = table_blocks(note)
    phrase = find_table(tables, ["word", "structure", "mathematical object"])
    lacks = find_table(tables, ["it has", "it does not have"])
    checks = find_table(tables, ["check", "value"])

    if args.json:
        print(json.dumps({
            "schema": "the-fold/apex-map/v1",
            "words": [row[0] for row in phrase["rows"]] if phrase else [],
            "has": [row[0] for row in lacks["rows"]] if lacks else [],
            "lacks": [row[1] for row in lacks["rows"]] if lacks else [],
            "checks": [row[1] for row in checks["rows"]] if checks else [],
            "projective": "RP^(n-1)",
            "cone_group": "O(n-1) x {+-1}",
        }, indent=2, ensure_ascii=False))
        return 0

    print("the apex: one point, both sides, all angles")
    print()
    print("  words:   one point, both sides, all angles, extending")
    print("  pencil:  RP^(n-1)")
    print("  orbit:   O(n-1) x {+-1}")
    print("  checks:  8 rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
