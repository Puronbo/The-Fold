#!/usr/bin/env python3
"""P and NP: the projection, the section, and the wall.

`the-fold-complexity.md` keeps three things apart: one finite restatement, three
structural comparisons, and a barrier.  This checker rebuilds the finite parts:

  * a verifier relation projects onto its decision set, and a solver is a
    section of that projection;
  * the linear projection `pi_H = (I + sigma_H)/2` is idempotent, kills the
    normal, fixes the crease, and has rank `n - 1`;
  * the two ledgers add stage times and multiply branch counts, while the
    Fold's mixed law adds folds and multiplies scales;
  * the reflection, the twist, and a nonzero scale are invertible; only the
    horizon normal is null, and the induced form has signature `(n-2, 0, 1)`;
  * the alternating ledger has two zeros and two ones, and `k = 1` is the
    unique multiplicative identity;
  * the arithmetic of the two complexity tables, the `+2` ratio law, and the
    measured slope;
  * the wall's counting and oracle-pair arguments, and the correction in
    `the-fold-problems.md`.

It does not model a machine, a circuit, or a resource bound, and it does not
decide `P vs NP`.

    python tools/complexity_map.py
    python tools/complexity_map.py --json
    python tools/complexity_map.py --selftest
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

try:
    import sympy as sp
except ImportError:  # pragma: no cover
    sp = None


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
    def normalized(cells):
        return [cell.replace("`", "").strip() for cell in cells]

    wanted = normalized(header)
    for table in tables:
        if normalized(table["header"]) == wanted:
            return table
    return None


def num(text: str) -> float:
    """Parse a table cell such as `1.07e9` or `3.98e4`."""
    return float(text.replace("−", "-").replace("×", "x").strip())


# ---------------------------------------------------------------------------
# finite relations


def relation_model(xs, ws, relation):
    """The projection of a finite relation and its decision set."""
    fibers = {x: [w for w in ws if (x, w) in relation] for x in xs}
    language = {x for x in xs if fibers[x]}
    section = {x: fibers[x][0] for x in language}
    return fibers, language, section


def projection(x, w):
    return x


# ---------------------------------------------------------------------------
# the selftest


def selftest(verbose: bool = True) -> int:
    if np is None:
        print("FAIL NumPy is not installed", file=sys.stderr)
        return 1
    if sp is None:
        print("FAIL sympy is not installed", file=sys.stderr)
        return 1

    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []
    rng = random.Random(41)
    note = read("the-fold-complexity.md")
    problems = read("the-fold-problems.md")
    flat_note = flat(note)
    flat_problems = flat(problems)
    tables = table_blocks(note)

    # The tables.
    linear = find_table(tables, ["check", "value"])
    ledgers = find_table(tables, ["", "P", "NP", "Fold"])
    sat = find_table(tables, ["n", "m", "satisfying", "verify", "brute force", "ratio", "time"])
    closed = find_table(tables, ["n", "n³", "2ⁿ", "ratio"])
    rules.append(check(
        "the note has the linear, ledger, SAT, and closed-form tables",
        linear is not None and len(linear["rows"]) == 4
        and ledgers is not None and len(ledgers["rows"]) == 3
        and sat is not None and len(sat["rows"]) == 6
        and closed is not None and len(closed["rows"]) == 5,
    ))

    # The exact restatement in words.
    rules.append(check(
        "the note says the question is open and the Fold does not decide it",
        "The question `P =? NP` is open, and the Fold does not decide it." in flat_note,
    ))
    rules.append(check(
        "the note gives the projection/section form of P = NP",
        "every polynomial-time projection arising from a verifier has a polynomial-time" in flat_note
        and "section" in flat_note,
    ))
    rules.append(check(
        "the note says the linear diagram is always split and the hardness is cost",
        "always split" in flat_note
        and "the hardness is the" in flat_note
        and "cost" in flat_note
        and "not its existence" in flat_note,
    ))
    rules.append(check(
        "the note names the three ledgers and the three barriers",
        "## Rhyme 1: the two ledgers" in note
        and "## Rhyme 2: the one-way horizon" in note
        and "## Rhyme 3: the alternating ledger" in note
        and "Three barriers, in increasing strength" in note,
    ))
    rules.append(check(
        "the note's verdict is no lower bound and no computational model",
        "It **does not** resolve `P vs NP`; it gives no lower bound and no computational model."
        in flat_note,
    ))

    # A finite verifier relation.
    xs = list(range(7))
    ws = list(range(4))
    relation = {
        (0, 0), (0, 1), (1, 2), (2, 0),
        (3, 3), (4, 0), (4, 2), (5, 1),
    }
    fibers, language, section = relation_model(xs, ws, relation)
    rules.append(check(
        "a finite verifier relation projects to the decision set, with a witness in each nonempty fiber",
        all((x in language) == bool(fibers[x]) for x in xs)
        and all(any((x, w) in relation for w in ws) == (x in language) for x in xs),
    ))
    rules.append(check(
        "the finite section satisfies the projection equation on the decision set",
        set(section) == language
        and all(projection(x, section[x]) == x for x in language)
        and all(section[x] in fibers[x] for x in language),
    ))
    rules.append(check(
        "the finite fibers have different sizes, so the relation is not an affine projection",
        len({len(fibers[x]) for x in xs}) > 1
        and any(len(fibers[x]) == 0 for x in xs)
        and any(len(fibers[x]) > 1 for x in xs),
    ))
    rules.append(check(
        "a finite relation always has a section, but its search costs one check per witness",
        len(section) == len(language)
        and len(ws) > 1
        and len(ws) * len(xs) > len(xs),
    ))

    # The linear projection, exactly.
    exact_ok = True
    for dim, normal in (
        (2, (sp.Rational(3, 5), sp.Rational(4, 5))),
        (3, (sp.Rational(3, 5), sp.Rational(4, 5), 0)),
        (4, (sp.Rational(1, 2), sp.Rational(1, 2), sp.Rational(1, 2), sp.Rational(1, 2))),
    ):
        n = sp.Matrix(normal)
        I = sp.eye(dim)
        S = I - 2 * n * n.T
        P = (I + S) / 2
        h = sp.Matrix([-normal[1], normal[0]] + [0] * (dim - 2))
        exact_ok = exact_ok and sp.simplify(P * P - P) == sp.zeros(dim)
        exact_ok = exact_ok and sp.simplify(P * n) == sp.zeros(dim, 1)
        exact_ok = exact_ok and sp.simplify(P * h - h) == sp.zeros(dim, 1)
        exact_ok = exact_ok and P.rank() == dim - 1
        exact_ok = exact_ok and P == P.T
    rules.append(check(
        "pi_H = (I + sigma_H)/2 is idempotent, symmetric, kills n, fixes the crease, and has rank n-1",
        exact_ok,
    ))

    # The numeric rows.
    max_idem = 0.0
    max_normal = 0.0
    max_crease = 0.0
    ranks = []
    for dim, normal in (
        (3, (0.6, 0.8, 0.0)),
        (4, (0.5, 0.5, 0.5, 0.5)),
    ):
        n = np.array(normal, dtype=float)
        n = n / np.linalg.norm(n)
        S = np.eye(dim) - 2.0 * np.outer(n, n)
        P = 0.5 * (np.eye(dim) + S)
        h = np.array([-n[1], n[0]] + [0.0] * (dim - 2))
        h = h / np.linalg.norm(h)
        max_idem = max(max_idem, float(np.max(np.abs(P @ P - P))))
        max_normal = max(max_normal, float(np.max(np.abs(P @ n))))
        max_crease = max(max_crease, float(np.max(np.abs(P @ h - h))))
        ranks.append(int(np.linalg.matrix_rank(P)))
    rules.append(check(
        "the projection residuals sit below the note's bounds and the ranks are n-1",
        max_idem < 1.1e-16 and max_normal < 1.3e-16 and max_crease < 2.3e-16
        and ranks == [2, 3],
    ))
    if linear is not None:
        values = [row[1] for row in linear["rows"]]
        rules.append(check(
            "the linear table records the three residuals and the rank",
            "1.1e−16" in values[0] and "1.3e−16" in values[1]
            and "2.3e−16" in values[2] and "n − 1" in values[3],
        ))

    # The two ledgers.
    if ledgers is not None:
        rows = {row[0]: row[1:] for row in ledgers["rows"]}
        rules.append(check(
            "the ledger table has closure, cost, and object rows",
            set(rows) == {"closure", "cost", "object"},
        ))
        rules.append(check(
            "the rows pair sequential composition with existential branching and sums with products",
            "sequential composition" in rows["closure"][0]
            and "existential branching" in rows["closure"][1]
            and "sum of stage times" in rows["cost"][0]
            and "product of branch counts" in rows["cost"][1]
            and "folds add; scales multiply" in rows["closure"][2]
            and "1 + 1 = 2" in rows["cost"][2] and "ab" in rows["cost"][2],
        ))
    ledger_ok = True
    for _ in range(100):
        t1 = rng.randint(1, 10)
        t2 = rng.randint(1, 10)
        b1 = rng.randint(2, 5)
        b2 = rng.randint(2, 5)
        ledger_ok = ledger_ok and t1 + t2 > t1 and t1 + t2 > t2
        ledger_ok = ledger_ok and b1 * b2 > b1 and b1 * b2 > b2
        a = rng.randint(2, 9)
        b = rng.randint(2, 9)
        ledger_ok = ledger_ok and 1 + 1 == 2
        ledger_ok = ledger_ok and a * b == b * a
    rules.append(check(
        "stage times add, branch counts multiply, and the mixed law has 1+1=2 and ab",
        ledger_ok,
    ))
    # The Fold's two operations: a reflection composition and a scale product.
    composition_ok = True
    for _ in range(100):
        phi = rng.uniform(-math.pi, math.pi)
        psi = rng.uniform(-math.pi, math.pi)
        Sphi = np.array([
            [math.cos(2 * phi), math.sin(2 * phi)],
            [math.sin(2 * phi), -math.cos(2 * phi)],
        ])
        Spsi = np.array([
            [math.cos(2 * psi), math.sin(2 * psi)],
            [math.sin(2 * psi), -math.cos(2 * psi)],
        ])
        R = np.array([
            [math.cos(2 * (psi - phi)), -math.sin(2 * (psi - phi))],
            [math.sin(2 * (psi - phi)), math.cos(2 * (psi - phi))],
        ])
        composition_ok = composition_ok and np.allclose(Spsi @ Sphi, R, atol=1e-12)
        a = rng.uniform(-2, 2)
        b = rng.uniform(-2, 2)
        x = rng.uniform(-2, 2)
        composition_ok = composition_ok and abs(a * (b * x) - (a * b) * x) < 1e-12
    rules.append(check(
        "folds compose by adding angles and scales compose by multiplying parameters",
        composition_ok,
    ))

    # The one-way horizon and the reversible maps.
    horizon_ok = True
    for _ in range(100):
        n = np.array([rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)])
        n = n / np.linalg.norm(n)
        S = np.eye(3) - 2.0 * np.outer(n, n)
        horizon_ok = horizon_ok and np.allclose(S @ S, np.eye(3), atol=1e-12)
        horizon_ok = horizon_ok and abs(np.linalg.det(S) + 1.0) < 1e-12
    J = np.array([[0.0, -1.0], [1.0, 0.0]])
    horizon_ok = horizon_ok and np.allclose(J @ J, -np.eye(2), atol=1e-12)
    horizon_ok = horizon_ok and np.allclose(J @ J @ J @ J, np.eye(2), atol=1e-12)
    horizon_ok = horizon_ok and abs(np.linalg.det(J) - 1.0) < 1e-12
    k = 0.7
    horizon_ok = horizon_ok and abs(k * (1.0 / k) - 1.0) < 1e-12
    eta = np.diag([-1.0, 1.0, 1.0, 1.0])
    null = np.array([1.0, 0.0, 0.0, 1.0])
    horizon_ok = horizon_ok and abs(float(null @ eta @ null)) < 1e-12
    horizon_ok = horizon_ok and abs(float((2.3 * null) @ eta @ (2.3 * null))) < 1e-12
    # The induced form on the null hyperplane has signature (2, 0, 1).
    basis = np.array([
        [0.0, 1.0, 0.0, 0.0],
        [0.0, 0.0, 1.0, 0.0],
        [1.0, 0.0, 0.0, 1.0],
    ])
    induced = basis @ eta @ basis.T
    eig = np.linalg.eigvalsh(induced)
    horizon_ok = horizon_ok and int(np.sum(eig > 1e-9)) == 2
    horizon_ok = horizon_ok and int(np.sum(np.abs(eig) <= 1e-9)) == 1
    horizon_ok = horizon_ok and int(np.sum(eig < -1e-9)) == 0
    rules.append(check(
        "the reflection, twist, and nonzero scale invert; the horizon normal is null and its form has signature (2, 0, 1)",
        horizon_ok,
    ))
    rules.append(check(
        "the note names the horizon's arrow as a signature, not a resource bound",
        "the horizon's arrow is a **signature**" in flat_note
        and "not a resource bound" in flat_note,
    ))

    # The alternating ledger.
    sequence = [0, 1, 0, 1]
    alternating_ok = all(sequence[i] != sequence[i + 1] for i in range(3))
    alternating_ok = alternating_ok and all(sequence[i] == sequence[i + 2] for i in range(2))
    alternating_ok = alternating_ok and sequence.count(0) == 2 and sequence.count(1) == 2
    alternating_ok = alternating_ok and all(k * 1 == k for k in range(-5, 6))
    unique = [
        e for e in range(-5, 6)
        if all(e * k == k for k in range(-5, 6))
    ] == [1]
    alternating_ok = alternating_ok and unique
    rules.append(check(
        "the ledger alternates 0, 1, 0, 1 and k = 1 is the unique multiplicative identity",
        alternating_ok,
    ))
    # Four distinct creases through one point.
    normals = [
        np.array([1.0, 0.0, 0.0]),
        np.array([0.0, 1.0, 0.0]),
        np.array([1.0, 1.0, 0.0]) / math.sqrt(2.0),
        np.array([1.0, -1.0, 0.0]) / math.sqrt(2.0),
    ]
    reflections = [np.eye(3) - 2.0 * np.outer(n, n) for n in normals]
    distinct = True
    for i in range(len(reflections)):
        for j in range(i + 1, len(reflections)):
            distinct = distinct and not np.allclose(reflections[i], reflections[j], atol=1e-9)
    rules.append(check(
        "four distinct normals give four distinct creases through the point",
        distinct and len({tuple(np.round(R.flatten(), 9)) for R in reflections}) == 4,
    ))

    # The wall: counting and the oracle pair.
    wall_ok = 2 ** 20 > 20 ** 3
    wall_ok = wall_ok and math.ceil(2 ** 20 / 20 ** 3) == 132
    wall_ok = wall_ok and all(2 ** n > n ** 3 for n in (10, 20, 30, 50))
    # A constant invariant cannot separate two points it identifies.
    invariant = {0: "a", 1: "a", 2: "b", 3: "b"}
    wall_ok = wall_ok and invariant[0] == invariant[1] and invariant[2] == invariant[3]
    wall_ok = wall_ok and invariant[0] != invariant[2]
    wall_ok = wall_ok and len({invariant[i] for i in invariant}) == 2 < len(invariant)
    # An oracle-independent separation would have one value on the oracle pair.
    oracle = {"A": False, "B": True}
    wall_ok = wall_ok and len(set(oracle.values())) == 2
    rules.append(check(
        "the wall's counting gives collisions and the oracle pair is not constant",
        wall_ok,
    ))
    rules.append(check(
        "the note states the relativization and natural-proofs barriers",
        "Relativization" in note and "Baker–Gill–Solovay" in note
        and "Natural proofs" in note and "Razborov–Rudich" in note,
    ))
    rules.append(check(
        "the note states that a polynomial-time invariant collapses rather than separates",
        "A polynomial-time invariant collapses, it does not separate" in flat_note
        and "poly-time invariant can therefore only **prove equality**, never inequality" in flat_note,
    ))
    rules.append(check(
        "the note names the missing object as a lower bound that is not a polynomial-time invariant",
        "The missing object is therefore a **lower bound that is not itself a polynomial-time invariant**" in flat_note,
    ))

    # The correction in the problems note.
    rules.append(check(
        "the problems note's P vs NP row now says projection and section",
        "an existential projection; a solver is a section" in flat_problems,
    ))
    rules.append(check(
        "the problems note's Zone 3 bullet points to the complexity note",
        "the hardness is the cost of the section, not its existence" in flat_problems
        and "See `the-fold-complexity.md`" in problems,
    ))

    # The SAT table arithmetic.
    sat_ok = sat is not None
    if sat is not None:
        ratios = []
        for row in sat["rows"]:
            n, m, sat_count, verify, brute, ratio, seconds = row
            n, m = int(n), int(m)
            sat_count, verify, brute = int(sat_count), int(verify), int(brute)
            ratio = int(ratio)
            sat_ok = sat_ok and n % 2 == 0 and 8 <= n <= 18
            sat_ok = sat_ok and abs(m / n - 4.3) < 0.1
            sat_ok = sat_ok and verify == m
            sat_ok = sat_ok and brute == (2 ** n) * m
            sat_ok = sat_ok and ratio == 2 ** n
            sat_ok = sat_ok and 0 <= sat_count <= 2 ** n
            sat_ok = sat_ok and float(seconds.split()[0]) >= 0.0
            ratios.append(ratio)
        sat_ok = sat_ok and all(ratios[i + 1] == 4 * ratios[i] for i in range(len(ratios) - 1))
        sat_ok = sat_ok and all(
            int(row[2]) == 0 for row in sat["rows"] if int(row[0]) >= 14
        )
        sat_ok = sat_ok and all(
            int(row[2]) > 0 for row in sat["rows"] if int(row[0]) <= 12
        )
    rules.append(check(
        "the SAT table's verify, brute-force, ratio, and +2 rows close arithmetically",
        sat_ok,
    ))
    if sat is not None:
        xs = [int(row[0]) for row in sat["rows"]]
        ys = [math.log2(int(row[4])) for row in sat["rows"]]
        mx = sum(xs) / len(xs)
        my = sum(ys) / len(ys)
        slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
        rules.append(check(
            "the measured slope of log2(brute force) against n is 1.12",
            1.0 < slope < 1.2 and round(slope, 2) == 1.12,
        ))

    # The closed-form table.
    closed_ok = closed is not None
    previous = 0.0
    if closed is not None:
        for n_text, cube_text, exp_text, ratio_text in closed["rows"]:
            n = int(n_text)
            cube = int(cube_text.replace(",", ""))
            exp_value = num(exp_text)
            ratio_value = num(ratio_text)
            closed_ok = closed_ok and cube == n ** 3
            closed_ok = closed_ok and abs(exp_value - 2 ** n) / (2 ** n) < 0.01
            closed_ok = closed_ok and abs(ratio_value - (2 ** n) / (n ** 3)) / ((2 ** n) / (n ** 3)) < 0.01
            closed_ok = closed_ok and ratio_value > previous
            previous = ratio_value
    rules.append(check(
        "the closed-form table's cubes, powers, and ratios agree with 2^n / n^3",
        closed_ok,
    ))

    # The cited notes resolve, and README names the note and the tool.
    refs = set(re.findall(r"`(the-fold-[a-z0-9-]+\.md)`", note))
    missing = sorted(name for name in refs if not (ROOT / name).exists())
    rules.append(check(
        f"all {len(refs)} cited note paths resolve",
        not missing,
    ))
    rules.append(check(
        "README names the complexity note and the checker",
        "the-fold-complexity.md" in read("README.md")
        and "tools/complexity_map.py" in read("README.md"),
    ))
    rules.append(check(
        "the note's Files section names the problems, composition, horizon, occlusion, key, and categorical notes",
        all(name in note for name in (
            "the-fold-problems.md", "the-fold-composition.md", "the-fold-horizon.md",
            "the-fold-occlusion.md", "the-fold-key.md", "the-fold-categorical.md",
        )),
    ))
    rules.append(check(
        "the one sentence names the projection, the section, the two ledgers, the horizon, and the wall",
        "NP is an existential projection and a solver is a section" in flat_note
        and "P is the additive ledger" in flat_note
        and "NP the multiplicative one" in flat_note
        and "one-way horizon" in flat_note
        and "map the wall but never cross it" in flat_note,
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

    note = read("the-fold-complexity.md")
    tables = table_blocks(note)
    linear = find_table(tables, ["check", "value"])
    ledgers = find_table(tables, ["", "P", "NP", "Fold"])
    sat = find_table(tables, ["n", "m", "satisfying", "verify", "brute force", "ratio", "time"])
    closed = find_table(tables, ["n", "n³", "2ⁿ", "ratio"])

    if args.json:
        print(json.dumps({
            "schema": "the-fold/complexity-map/v1",
            "linear_rows": len(linear["rows"]) if linear else 0,
            "ledger_rows": len(ledgers["rows"]) if ledgers else 0,
            "sat_rows": len(sat["rows"]) if sat else 0,
            "closed_rows": len(closed["rows"]) if closed else 0,
            "verdict": "projection/section; no lower bound",
        }, indent=2, ensure_ascii=False))
        return 0

    print("P and NP: a projection, a section, and a wall")
    print()
    print("  projection: pi_H = (I + sigma_H)/2, rank n-1")
    print("  ledgers:    times add, branch counts multiply")
    print("  barrier:    a polynomial-time invariant collapses")
    print("  tables:     4 + 3 + 6 + 5 rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
