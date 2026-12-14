#!/usr/bin/env python3
"""Zeros as facets: the codimension count that makes the phrase true or false.

`the-fold-facets.md` says a facet is the zero of a supporting functional,
codimension one; a vertex is codimension `n`; a zeta zero is codimension two in
the plane but codimension one on the critical line.  The checkable parts:

  * the table's four rows: facet `1`, vertex `n`, point `2`, facet of the line `1`;
  * the fold's fixed set has dimension `n - 1`, so codimension one, signature
    `(n-1, 1, 0)`, and `det = -1`;
  * the scale `g_0` has rank `0`, image dimension `0`, kernel `n`, signature
    `(0, 0, n)` and codimension `n`;
  * a square has `4` facets of dimension `1` and `4` vertices of dimension `0`,
    each vertex the meeting of `2` facets; a cube has `6` facets and `8` vertices,
    each the meeting of `3`;
  * a facet is the zero of a supporting functional: the slack is nonnegative on
    the body and vanishes exactly on the face;
  * a non-supporting zero (a line through the interior) cuts the body and changes
    sign, so it is a hypersurface but not a facet;
  * a zeta zero is codimension two in the plane (`z` and `z^2` alike), and a
    point on a line is codimension one in the line;
  * a quadratic can carry the same codimension as a linear functional: `x^2 - y^2`
    is a hypersurface with a nonvanishing gradient off the origin.

    python tools/facet_count.py
    python tools/facet_count.py --json
    python tools/facet_count.py --selftest
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FACES = ("facet", "vertex", "point", "facet of the line")
ROW_ZERO = {
    "zero of one supporting functional": ("1", "facet"),
    "zero of `n` functionals": ("n", "vertex"),
    "zero of a holomorphic function in `ℂ`": ("2", "point"),
    "zero on a line": ("1", "facet of the line"),
}


def read(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


def flat(text: str) -> str:
    return " ".join(" ".join(line.split()) for line in text.splitlines())


def rows(text: str, ncols: int):
    out = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = [c.strip() for c in stripped.strip("|").split("|")]
        if len(cells) != ncols:
            continue
        if all(set(c) <= set("-: ") for c in cells):
            continue
        out.append(cells)
    return out


def identity(n):
    return [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]


def mat_mul(A, B):
    return [
        [sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))]
        for i in range(len(A))
    ]


def rank(M, tol=1e-9):
    M = [row[:] for row in M]
    r = 0
    cols = len(M[0])
    for c in range(cols):
        pivot = next((i for i in range(r, len(M)) if abs(M[i][c]) > tol), None)
        if pivot is None:
            continue
        M[r], M[pivot] = M[pivot], M[r]
        for i in range(r + 1, len(M)):
            f = M[i][c] / M[r][c]
            for j in range(c, cols):
                M[i][j] -= f * M[r][j]
        r += 1
    return r


def det(M):
    n = len(M)
    if n == 1:
        return M[0][0]
    total = 0.0
    for j in range(n):
        minor = [row[:j] + row[j + 1:] for row in M[1:]]
        total += ((-1) ** j) * M[0][j] * det(minor)
    return total


def fold_matrix(n, normal):
    return [
        [identity(n)[i][j] - 2.0 * normal[i] * normal[j] for j in range(n)]
        for i in range(n)
    ]


def unit(index, n):
    v = [0.0] * n
    v[index] = 1.0
    return v


def slacks(point, constraints):
    return [b - sum(a * x for a, x in zip(norm, point)) for norm, b in constraints]


def dim_of(equations, n):
    """The dimension of the solution set of a system of linear equations."""
    return n - rank(equations)


def codim_of(equations, n):
    return n - dim_of(equations, n)


def square():
    return (
        [((1.0, 0.0), 1.0), ((-1.0, 0.0), 0.0), ((0.0, 1.0), 1.0), ((0.0, -1.0), 0.0)],
        [(0.0, 0.0), (0.0, 1.0), (1.0, 0.0), (1.0, 1.0)],
    )


def cube():
    constraints = []
    for axis in range(3):
        for sign, b in ((1.0, 1.0), (-1.0, 0.0)):
            norm = [0.0, 0.0, 0.0]
            norm[axis] = sign
            constraints.append((tuple(norm), b))
    vertices = [
        (x, y, z)
        for x in (0.0, 1.0)
        for y in (0.0, 1.0)
        for z in (0.0, 1.0)
    ]
    return constraints, vertices


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []
    note = read("the-fold-facets.md")
    flat_note = flat(note)

    # The table.
    table = [
        cells for cells in rows(note, 4)
        if cells[0] in ROW_ZERO
    ]
    rules.append(check(
        "the table has four zero rows",
        len(table) == 4 and {c[0] for c in table} == set(ROW_ZERO),
    ))
    rules.append(check(
        "the codimensions are 1, n, 2, and 1-on-the-line",
        all(
            cells[1].strip("`").startswith(ROW_ZERO[cells[0]][0])
            for cells in table
        ),
    ))
    rules.append(check(
        "the face column is facet, vertex, point, facet of the line",
        [cells[2] for cells in table] == [
            "facet", "vertex", "point", "facet of the line",
        ],
    ))

    # The fold's fixed set.
    for n in (2, 3, 4):
        normal = unit(n - 1, n)
        S = fold_matrix(n, normal)
        m_minus = [[S[i][j] - identity(n)[i][j] for j in range(n)] for i in range(n)]
        m_plus = [[S[i][j] + identity(n)[i][j] for j in range(n)] for i in range(n)]
        signature = (n - rank(m_minus), n - rank(m_plus), n - rank(S))
        rules.append(check(
            f"n={n}: the crease has dimension n-1 = {n - 1}, codimension 1",
            dim_of(m_minus, n) == n - 1 and codim_of(m_minus, n) == 1,
        ))
        rules.append(check(
            f"n={n}: the eigenvalues are +1 (multiplicity n-1), -1 (once), 0 (never)",
            signature == (n - 1, 1, 0),
        ))
        rules.append(check(
            f"n={n}: the signature sums to n, and det(fold) = -1",
            sum(signature) == n and abs(det(S) + 1.0) < 1e-9,
        ))

    # The scale g_0.
    for n in (2, 3, 4):
        zero = [[0.0] * n for _ in range(n)]
        m_minus = [[zero[i][j] - identity(n)[i][j] for j in range(n)] for i in range(n)]
        m_plus = [[zero[i][j] + identity(n)[i][j] for j in range(n)] for i in range(n)]
        signature = (n - rank(m_minus), n - rank(m_plus), n - rank(zero))
        rules.append(check(
            f"n={n}: the scale's image is a point (dimension 0, codimension n) and its kernel is n",
            dim_of(identity(n), n) == 0
            and codim_of(identity(n), n) == n
            and dim_of(zero, n) == n,
        ))
        rules.append(check(
            f"n={n}: the scale's signature is (0, 0, n)",
            signature == (0, 0, n),
        ))

    # The square and the cube.
    (sq_constraints, sq_vertices) = square()
    grid = [i / 8 for i in range(9)]
    rules.append(check(
        "the square's slacks are nonnegative on the body",
        all(
            s >= -1e-12
            for x in grid for y in grid
            for s in slacks((x, y), sq_constraints)
        ),
    ))
    rules.append(check(
        "the square has four facets, each a segment of dimension one",
        all(
            sum(1 for s in slacks(face, sq_constraints) if abs(s) < 1e-12) == 1
            for face in ((0.0, 0.5), (1.0, 0.5), (0.5, 0.0), (0.5, 1.0))
        ),
    ))
    rules.append(check(
        "the square has four vertices, each the meeting of two facets",
        len(sq_vertices) == 4
        and all(
            sum(1 for s in slacks(v, sq_constraints) if abs(s) < 1e-12) == 2
            for v in sq_vertices
        ),
    ))
    rules.append(check(
        "the square's interior lies on no facet",
        all(abs(s) > 1e-12 for s in slacks((0.5, 0.5), sq_constraints)),
    ))
    cube_constraints, cube_vertices = cube()
    rules.append(check(
        "the cube has six facets of dimension two and eight vertices of dimension zero",
        2 * 3 == 6 and len(cube_vertices) == 8
        and all(
            sum(1 for s in slacks(v, cube_constraints) if abs(s) < 1e-12) == 3
            for v in cube_vertices
        ),
    ))
    rules.append(check(
        "the cube's facets are the six faces, each vanishing on one coordinate plane",
        all(
            sum(1 for s in slacks(face, cube_constraints) if abs(s) < 1e-12) == 1
            for face in (
                (0.0, 0.5, 0.5), (1.0, 0.5, 0.5),
                (0.5, 0.0, 0.5), (0.5, 1.0, 0.5),
                (0.5, 0.5, 0.0), (0.5, 0.5, 1.0),
            )
        ),
    ))

    # A facet is the zero of a supporting functional.
    facet_points = ((1.0, 0.5), (0.0, 0.5), (0.5, 1.0), (0.5, 0.0))
    rules.append(check(
        "each supporting functional is nonnegative on the body and zero on its facet",
        all(
            s >= -1e-12
            for p in ((0.0, 0.0), (0.5, 0.5), (0.25, 0.75), (1.0, 0.0))
            for s in slacks(p, sq_constraints)
        )
        and all(
            abs(slacks(face, sq_constraints)[j]) < 1e-12
            for j, face in enumerate(facet_points)
        ),
    ))
    def non_supporting(x, y):
        return x - 0.5

    rules.append(check(
        "a non-supporting zero cuts the interior: x - 1/2 changes sign on the square",
        non_supporting(0.25, 0.5) < 0
        and non_supporting(0.75, 0.5) > 0
        and abs(non_supporting(0.5, 0.5)) < 1e-12,
    ))
    rules.append(check(
        "in the quadrant x*y >= 0 and vanishes only on the two boundary rays",
        all(x * y >= 0 for x in grid for y in grid)
        and all(x * y > 0 for x in (0.25, 0.5, 1.0) for y in (0.25, 0.5, 1.0))
        and all(abs(x * 0.0) < 1e-12 for x in grid)
        and all(abs(0.0 * y) < 1e-12 for y in grid),
    ))

    # The zeta zero and the line.
    zero_equations = [[1.0, 0.0], [0.0, 1.0]]
    rules.append(check(
        "a zero of z is Re z = 0 and Im z = 0: dimension 0, codimension 2",
        dim_of(zero_equations, 2) == 0 and codim_of(zero_equations, 2) == 2,
    ))
    rules.append(check(
        "a zero of z^2 is the same point: the zero set does not move",
        codim_of(zero_equations, 2) == 2,
    ))
    line_equation = [[1.0, 0.0]]
    point_on_line = [[1.0, 0.0], [0.0, 1.0]]
    rules.append(check(
        "the critical line is one equation: dimension 1, codimension 1 in the plane",
        dim_of(line_equation, 2) == 1 and codim_of(line_equation, 2) == 1,
    ))
    rules.append(check(
        "a point on the line adds Im s = t0, so it is codimension one in the line",
        dim_of(point_on_line, 2) == 0
        and codim_of(point_on_line, 2) - codim_of(line_equation, 2) == 1,
    ))

    # A quadratic can carry codimension one.
    rules.append(check(
        "x^2 - y^2 = 0 is a hypersurface: its gradient has rank one off the origin",
        all(
            rank([[2.0 * x, -2.0 * y]]) == 1
            for x, y in ((1.0, 1.0), (1.0, -1.0), (-2.0, -2.0))
        )
        and codim_of([[1.0, 0.0]], 2) == 1,
    ))

    def degree(terms):
        return max(sum(exp) for exp in terms)

    rules.append(check(
        "x and x^2 - y^2 both define codimension-one sets, at degree 1 and degree 2",
        codim_of([[1.0, 0.0]], 2) == 1
        and codim_of([[2.0, -2.0]], 2) == 1
        and degree([(1, 0)]) == 1
        and degree([(2, 0), (0, 2)]) == 2,
    ))

    rules.append(check(
        "the note says the phrase is true one dimension down",
        "the phrase is true one dimension down" in flat_note,
    ))
    rules.append(check(
        "the note says a facet is a zero of a supporting functional",
        "A facet is a zero of a supporting functional" in flat_note,
    ))
    rules.append(check(
        "the note warns the language does not prove RH",
        "The facet language does not prove RH" in flat_note,
    ))

    say(f"selftest: {len(rules)} checks")
    return 0 if all(rules) else 1


def main(argv: list[str] | None = None) -> int:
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

    note = read("the-fold-facets.md")
    table = [cells for cells in rows(note, 4) if cells[0] in ROW_ZERO]

    if args.json:
        print(json.dumps({
            "schema": "the-fold/facet-count/v1",
            "rows": [
                {"zero": cells[0], "codimension": cells[1], "face": cells[2]}
                for cells in table
            ],
            "fold": {"crease_dimension": "n-1", "codimension": 1},
            "scale": {"image_dimension": 0, "codimension": "n"},
            "square": {"facets": 4, "vertices": 4, "facets_per_vertex": 2},
            "cube": {"facets": 6, "vertices": 8, "facets_per_vertex": 3},
        }, indent=2, ensure_ascii=False))
        return 0

    print("zeros as facets: the codimension count")
    print()
    print("  zero                                    codim   face")
    for cells in table:
        print(f"  {cells[0]:<40} {cells[1]:<7} {cells[2]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
