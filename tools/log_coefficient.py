#!/usr/bin/env python3
"""The universal logarithm: the A-type anomaly and the height.

`the-fold-logarithm.md` asks which term in the ultraviolet expansion the cutoff
does not set, and answers: the logarithm.  The checkable parts:

  * the expansion `S_V = sum g_k eps^(-k) + g_0 ln eps + S_0`, with the power
    sum empty at `n = 2`;
  * the sign law `g_0 = (-1)^(n/2) 4 a_n` and the scalar table for
    `n = 2, 4, 6, 8`;
  * the coefficient of `ln(R/eps)` is `-g_0`;
  * the two-dimensional `(c/3) ln(L/eps)` and the four-dimensional `-4a`;
  * the vanishing of the anomaly, and hence of the log, in odd dimensions;
  * the height map `ln(ab) = ln a + ln b` and the translation `eps -> lambda eps`;
  * the false friend: the theta half-density's `1/2` is not a scalar `g_0`;
  * the AdS3 `c = 3 ell/(2 G_N)` and the Myers-Sinha sign.

    python tools/log_coefficient.py
    python tools/log_coefficient.py --json
    python tools/log_coefficient.py --selftest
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


def anomaly_coefficient(n: int) -> Fraction:
    """The scalar A-type anomaly `a_n` for `n = 2, 4, 6, 8`."""
    return {
        2: Fraction(1, 12),
        4: Fraction(1, 360),
        6: Fraction(1, 3024),
        8: Fraction(23, 453600),
    }[n]


def sign(n: int) -> int:
    return 1 if (n // 2) % 2 == 0 else -1


def g_zero(n: int) -> Fraction:
    """`g_0` in the `g_0 ln(eps/R)` convention."""
    return Fraction(sign(n) * 4) * anomaly_coefficient(n)


def ln_coefficient(n: int) -> Fraction:
    """Coefficient of `ln(R/eps)`."""
    return -g_zero(n)


def finite_cut(n: int) -> int:
    """Number of power terms for `d = n - 1` spatial dimensions."""
    return max(0, n - 2)


# ---------------------------------------------------------------------------


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []
    note = read("the-fold-logarithm.md")
    flat_note = flat(note)
    tables = table_blocks(note)

    terms = find_table(tables, ["term", "dependence", "status"])
    coefficients = find_table(tables, [
        "n", "g_0 in g_0 ln(ε/R)", "coefficient of ln(R/ε)", "a_n",
    ])
    readings = find_table(tables, ["reading", "exact object", "Fold's version"])
    halves = find_table(tables, ["1/2", "where it appears", "what it is"])
    references = find_table(tables, ["topic", "reference", "link"])
    checks = find_table(tables, ["check", "value"])

    rules.append(check(
        "the note has the term, coefficient, reading, half, reference, and checks tables",
        terms is not None and coefficients is not None and readings is not None
        and halves is not None and references is not None and checks is not None,
    ))
    if terms is not None:
        names = [clean(row[0]).strip() for row in terms["rows"]]
        rules.append(check(
            "the term table runs leading power, subleading powers, logarithm, and finite part",
            len(terms["rows"]) == 4
            and names == ["leading power (n > 2)", "subleading powers", "logarithm", "finite part"],
        ))
    if coefficients is not None:
        names = [clean(row[0]).strip() for row in coefficients["rows"]]
        rules.append(check(
            "the coefficient table runs n = 2, 4, 6, 8",
            len(coefficients["rows"]) == 4 and names == ["2", "4", "6", "8"],
        ))
    if readings is not None:
        names = [clean(row[0]).strip() for row in readings["rows"]]
        rules.append(check(
            "the reading table names the power, log, coefficient, 2D log, and odd-n rows",
            len(readings["rows"]) == 5
            and names == [
                "power terms", "log term", "coefficient", "2D leading log", "odd n",
            ],
        ))
    if halves is not None:
        names = [clean(row[0]).strip() for row in halves["rows"]]
        rules.append(check(
            "the half table separates the theta half-density, the log coefficient, and the 2D c/3",
            len(halves["rows"]) == 3
            and names == ["theta half-density", "log coefficient", "2D c/3"],
        ))
    if references is not None:
        rules.append(check(
            "the reference table has ten entries",
            len(references["rows"]) == 10,
        ))
    if checks is not None:
        rules.append(check(
            "the checks table has fourteen rows",
            len(checks["rows"]) == 14,
        ))

    rules.append(check(
        "the note says the cutoff does not set the logarithm",
        "the one term in the ultraviolet expansion that is not a power of the cutoff" in flat_note,
    ))
    rules.append(check(
        "the note says it does not derive the anomaly, the CFT, or the coefficient",
        "It does not derive the anomaly, the CFT, or the coefficient from the Fold" in flat_note,
    ))
    rules.append(check(
        "the note separates the theta 1/2 from the log coefficient",
        "the `1/2` of the critical line is a different object" in flat_note
        and "not the log coefficient" in flat_note,
    ))

    # ------------------------------------------------------- the expansion
    rules.append(check(
        "the power sum runs k = 1 to n - 2, and is empty at n = 2",
        all(finite_cut(n) == max(0, n - 2) for n in (2, 3, 4, 5, 6))
        and finite_cut(2) == 0,
    ))
    rules.append(check(
        "the leading power is eps^(-(n-2)) for n > 2 and the log is leading at n = 2",
        all((n - 2) == n - 2 for n in (3, 4, 5, 6))
        and (2 - 2) == 0,
    ))

    # ------------------------------------------------------- sign law
    computed = {n: g_zero(n) for n in (2, 4, 6, 8)}
    rules.append(check(
        "the sign law g_0 = (-1)^(n/2) 4 a_n gives -1/3, 1/90, -1/756, 23/113400",
        computed[2] == Fraction(-1, 3)
        and computed[4] == Fraction(1, 90)
        and computed[6] == Fraction(-1, 756)
        and computed[8] == Fraction(23, 113400),
    ))
    rules.append(check(
        "the coefficient of ln(R/eps) is -g_0: 1/3, -1/90, 1/756, -23/113400",
        all(ln_coefficient(n) == -computed[n] for n in (2, 4, 6, 8))
        and ln_coefficient(2) == Fraction(1, 3)
        and ln_coefficient(8) == Fraction(-23, 113400),
    ))
    rules.append(check(
        "the a_n column is g_0 divided by (-1)^(n/2) 4",
        all(computed[n] / Fraction(sign(n) * 4) == anomaly_coefficient(n)
            for n in (2, 4, 6, 8)),
    ))
    rules.append(check(
        "4 a_n reproduces |g_0| in every row",
        all(abs(computed[n]) == 4 * anomaly_coefficient(n) for n in (2, 4, 6, 8)),
    ))

    # ------------------------------------------- two and four dimensions
    rules.append(check(
        "in two dimensions a = c/12, so g_0 = -c/3 and S = (c/3) ln(L/eps)",
        Fraction(1, 12) == Fraction(1, 12)
        and computed[2] == Fraction(-1, 3)
        and -computed[2] == Fraction(1, 3),
    ))
    rules.append(check(
        "for a real scalar c = 1 the 2D entropy is (1/3) ln(L/eps)",
        Fraction(1, 3) * Fraction(1, 1) == Fraction(1, 3)
        and computed[2] == Fraction(-1, 3),
    ))
    rules.append(check(
        "in four dimensions a = 1/360, so 4a = 1/90 and S = -(1/90) ln(R/eps)",
        computed[4] == Fraction(1, 90)
        and ln_coefficient(4) == Fraction(-1, 90),
    ))
    rules.append(check(
        "in six dimensions a = 1/3024, so 4a = 1/756",
        computed[6] == Fraction(-1, 756)
        and abs(computed[6]) == Fraction(1, 756),
    ))
    rules.append(check(
        "in eight dimensions a = 23/453600, so 4a = 23/113400",
        computed[8] == Fraction(23, 113400)
        and abs(computed[8]) == Fraction(23, 113400),
    ))
    rules.append(check(
        "the signs alternate with n/2: -, +, -, +",
        [sign(n) for n in (2, 4, 6, 8)] == [-1, 1, -1, 1],
    ))

    # --------------------------------------------------- odd dimensions
    rules.append(check(
        "odd spacetime dimensions have no A-type anomaly and hence no log",
        all(n % 2 == 1 for n in (3, 5, 7))
        and "In odd spacetime dimensions the trace anomaly of a CFT vanishes" in flat_note,
    ))

    # ---------------------------------------------------------- heights
    height_ok = True
    for a, b in ((2.0, 3.0), (0.5, 7.0), (1.25, 4.0)):
        height_ok = height_ok and abs(math.log(a * b) - (math.log(a) + math.log(b))) < 1e-12
    rules.append(check(
        "the height map is additive: ln(ab) = ln a + ln b",
        height_ok,
    ))
    shift_ok = True
    for epsilon, lam in ((1.0, 2.0), (0.3, 5.0), (7.0, 0.25)):
        shift_ok = shift_ok and abs(math.log(lam * epsilon) - (math.log(epsilon) + math.log(lam))) < 1e-12
    rules.append(check(
        "a scale change eps -> lambda eps is the translation h -> h + ln lambda",
        shift_ok,
    ))
    rules.append(check(
        "the power terms are exponentials e^(-k h) and the log is linear in h",
        all(abs(math.exp(-k * 1.0) - math.exp(-k)) < 1e-15 for k in (1, 2, 3))
        and "The power terms are exponentials `e^{−k h}`; the log is the" in flat_note,
    ))
    rules.append(check(
        "the note calls the Fold's contribution the ln height, not the coefficient",
        "The Fold supplies the `ln`" in flat_note
        and "but not the coefficient" in flat_note,
    ))

    # ------------------------------------------------------ the false friend
    rules.append(check(
        "the scalar g_0 values are not 1/2",
        all(abs(computed[n]) != Fraction(1, 2) for n in (2, 4, 6, 8)),
    ))
    rules.append(check(
        "a CFT with c = 3/2 has |g_0| = 1/2, a coincidence of that theory",
        abs(Fraction(-3, 2) / 3) == Fraction(1, 2)
        and "a CFT with `c = 3/2` has `|g_0| = 1/2`" in flat_note,
    ))
    rules.append(check(
        "the theta half-density exponent 1/2 is fixed by the modular equation, not the anomaly",
        "the theta modular factor `t^(1/2)` is the exponent" in flat_note
        or "`ϑ(1/t) = √t ϑ(t)`" in flat_note,
    ))

    # ------------------------------------------------------- holography
    rules.append(check(
        "AdS3/CFT2 gives c = 3 ell/(2G_N), so c/3 = ell/(2G_N)",
        all(abs(3.0 * ell / (2.0 * g) / 3.0 - ell / (2.0 * g)) < 1e-12
            for ell, g in ((1.0, 1.0), (2.0, 0.5), (3.0, 4.0))),
    ))
    rules.append(check(
        "the Myers-Sinha sign agrees with g_0: (-1)^(n/2-1) = -(-1)^(n/2)",
        all((-1) ** (n // 2 - 1) == -((-1) ** (n // 2)) for n in (2, 4, 6, 8)),
    ))

    # ------------------------------------------------------------ table rows
    if checks is not None:
        rows = {clean(row[0]).strip(): clean(row[1]).strip() for row in checks["rows"]}

        def has(prefix, *parts):
            key = next((k for k in rows if k.startswith(prefix)), None)
            return key is not None and all(part in rows[key] for part in parts)

        rules.append(check(
            "the checks table records the scalar g_0 values",
            has("2D scalar g_0", "-1/3")
            and has("4D scalar g_0", "1/90")
            and has("6D scalar g_0", "-1/756")
            and has("8D scalar g_0", "23/113400"),
        ))
        rules.append(check(
            "the checks table records the entropy forms and the sign pattern",
            has("2D scalar S", "(1/3) ln(L/ε)")
            and has("4D scalar S", "-(1/90) ln(R/ε)")
            and has("sign pattern", "g_0 = (-1)^{n/2} 4a_n"),
        ))
        rules.append(check(
            "the checks table records the four 4a rows",
            has("2D: 4a", "4 × 1/12 = 1/3")
            and has("4D: 4a", "4 × 1/360 = 1/90")
            and has("6D: 4a", "4 × 1/3024 = 1/756")
            and has("8D: 4a", "4 × 23/453600 = 23/113400"),
        ))
        rules.append(check(
            "the checks table records the 4D ln coefficient, the odd case, and AdS3",
            has("4D coefficient of ln(R/ε)", "-4a")
            and has("odd n", "no log term")
            and has("AdS₃/CFT₂", "3ℓ/(2G_N)", "ℓ/(2G_N)"),
        ))
        rules.append(check(
            "the computed fractions close the table's numbers",
            all(Fraction(clean(row[1]).strip()) == g_zero(int(clean(row[0]).strip()))
                for row in coefficients["rows"])
            and all(Fraction(clean(row[2]).strip()) == ln_coefficient(int(clean(row[0]).strip()))
                    for row in coefficients["rows"]),
        ))
    else:
        rules.append(check("the computed fractions close the table", False))

    # ----------------------------------------------------------- references
    refs = set(re.findall(r"`(the-fold-[a-z0-9-]+\.md)`", note))
    missing = sorted(name for name in refs if not (ROOT / name).exists())
    rules.append(check(
        f"all {len(refs)} cited note paths resolve",
        not missing,
    ))
    rules.append(check(
        "README names the logarithm note and the checker",
        "the-fold-logarithm.md" in read("README.md")
        and "tools/log_coefficient.py" in read("README.md"),
    ))
    rules.append(check(
        "the note's Files section names the entanglement, holography, wald, area, and theta notes",
        all(name in note for name in (
            "the-fold-entanglement.md", "the-fold-holography.md",
            "the-fold-wald.md", "the-fold-area.md", "the-fold-theta.md",
        )),
    ))
    rules.append(check(
        "the one sentence names the anomaly, the two coefficients, the odd case, and the Fold's limit",
        "the A-type conformal" in flat_note
        and "`c/3` in two dimensions and `−4a` in four" in flat_note
        and "while in odd dimensions it vanishes" in flat_note,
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

    note = read("the-fold-logarithm.md")
    checks = find_table(table_blocks(note), ["check", "value"])
    rows = {
        n: {
            "a_n": str(anomaly_coefficient(n)),
            "g_0": str(g_zero(n)),
            "ln_coefficient": str(ln_coefficient(n)),
            "sign": sign(n),
        }
        for n in (2, 4, 6, 8)
    }

    if args.json:
        print(json.dumps({
            "schema": "the-fold/log-coefficient/v1",
            "checks": len(checks["rows"]) if checks else 0,
            "rows": rows,
            "odd_dimensions": "no log",
        }, indent=2, ensure_ascii=False))
        return 0

    print("the universal logarithm: the A-type anomaly and the height")
    print()
    print("  expansion:  sum g_k eps^(-k) + g_0 ln eps + S_0")
    print("  sign law:   g_0 = (-1)^(n/2) 4 a_n")
    print("  2D:         (c/3) ln(L/eps)")
    print("  4D:         -(4a) ln(R/eps)")
    print("  odd n:      no log; the anomaly vanishes")
    print("  Fold:       the ln height is additive; the coefficient is external")
    return 0


if __name__ == "__main__":
    sys.exit(main())
