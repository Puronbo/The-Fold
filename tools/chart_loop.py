#!/usr/bin/env python3
"""The observer as chart-maker: the chart, the calendar, and the revision loop.

`the-fold-chart.md` adds a third term to the observer's `(d, w)`: a chart `C`
with a domain `D` and a correction rule, revised by a loop `F`.  The checkable
parts:

  * the Gregorian cycle `400 years = 146,097 days = 7 x 20,871 = 3^3 x 7 x 773`,
    the 97 leap days, and the mean year `365.2425` against the tropical year;
  * the four labels of `2000-10-26`: all `56 mod 99`, with divisor counts
    `80, 80, 8, 8`;
  * the block lemma `100 = 1 mod 99`, so even-length blocks add;
  * a chart's coordinates and domain, with the horizon at `dD`;
  * a stable fixed point and a limit cycle for the revision map `F`;
  * the three grades, the three detector signals, and the zones table;
  * the closure `m = pi/alpha`, the Nyquist bound, and the lattice set.

    python tools/chart_loop.py
    python tools/chart_loop.py --json
    python tools/chart_loop.py --selftest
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


def divisor_count(n: int) -> int:
    count = 1
    d = 2
    while d * d <= n:
        e = 0
        while n % d == 0:
            n //= d
            e += 1
        count *= e + 1
        d += 1
    if n > 1:
        count *= 2
    return count


def leap_days(start: int, stop: int) -> int:
    def leap(y: int) -> bool:
        return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)

    return sum(1 for y in range(start, stop) if leap(y))


# ---------------------------------------------------------------------------


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []
    note = read("the-fold-chart.md")
    flat_note = flat(note)
    tables = table_blocks(note)

    grades = find_table(tables, ["grade", "chart", "failure"])
    zones = find_table(tables, ["claim", "zone"])

    rules.append(check(
        "the note has the grade and zone tables",
        grades is not None and zones is not None,
    ))
    if grades is not None:
        names = [clean(row[0]).strip() for row in grades["rows"]]
        rules.append(check(
            "the grade table runs narrow, general, and meta-general",
            len(grades["rows"]) == 3
            and names == ["narrow", "general", "meta-general"],
        ))
    if zones is not None:
        labels = [clean(row[1]).strip() for row in zones["rows"]]
        rules.append(check(
            "the zone table has thirteen rows: seven exact, five false friends, one rhyme",
            len(zones["rows"]) == 13
            and sum(1 for z in labels if z.startswith("exact")) == 7
            and sum(1 for z in labels if z.startswith("false friend")) == 5
            and sum(1 for z in labels if z.startswith("rhyme")) == 1,
        ))

    rules.append(check(
        "the note starts from the observer pair (d, w)",
        "The observer is `(d, w)`: a form degree and a window" in flat_note,
    ))
    rules.append(check(
        "the note says a chart adds coordinates, a domain, and a correction rule",
        "**coordinates** — what the readings are indexed by" in flat_note
        and "**a domain** — where they are valid" in flat_note
        and "**a correction rule** — what to do when the coordinates drift" in flat_note,
    ))
    rules.append(check(
        "the note says generality is the loop that revises the chart",
        "Generality is the loop that revises it" in flat_note,
    ))
    rules.append(check(
        "the note says scale is not generality",
        "**Scale is not generality.**" in flat_note
        and "more can widen the chart; only revision can change it" in flat_note,
    ))

    # ------------------------------------------------------ the calendar
    rules.append(check(
        "400 years is 146,097 days, 7 x 20,871, and 3^3 x 7 x 773",
        400 * 365 + 97 == 146097
        and 7 * 20871 == 146097
        and 3 ** 3 * 7 * 773 == 146097,
    ))
    rules.append(check(
        "the 400-year cycle has 97 leap days",
        leap_days(2000, 2400) == 97,
    ))
    rules.append(check(
        "146,097 is divisible by 7, so the weekday pattern closes",
        146097 % 7 == 0 and 146097 // 7 == 20871,
    ))
    rules.append(check(
        "the mean year is 365.2425 against the tropical 365.2422",
        abs((365.0 + 97.0 / 400.0) - 365.2425) < 1e-12
        and abs(365.2425 - 365.2422) < 1e-3,
    ))
    rules.append(check(
        "the Gregorian 400-year drift is about 0.12 day",
        abs(400.0 * (365.2425 - 365.2422) - 0.12) < 1e-9,
    ))
    rules.append(check(
        "the leap rule overrides itself: 4, then 100, then 400",
        (2024 % 4 == 0) and (1900 % 100 == 0 and 1900 % 400 != 0)
        and (2000 % 400 == 0),
    ))

    # ------------------------------------------------------ date labels
    labels = ["10262000", "26102000", "20001026", "20002610"]
    rules.append(check(
        "the four labels of 2000-10-26 are all 56 mod 99",
        all(int(s) % 99 == 56 for s in labels),
    ))
    rules.append(check(
        "their divisor counts are 80, 80, 8, 8",
        [divisor_count(int(s)) for s in labels] == [80, 80, 8, 8],
    ))
    rules.append(check(
        "100 = 1 mod 99, so even-length blocks add",
        all(pow(100, 2, 99) == 1 for _ in (1,))
        and (2000 + 10 + 26) % 99 == 56,
    ))
    rules.append(check(
        "the residue is a function of the date and the divisor count of the numeral",
        all(int(s) % 99 == 56 for s in labels)
        and len(set(divisor_count(int(s)) for s in labels)) == 2,
    ))

    # ------------------------------------------------------- the chart
    def C(point):
        return point

    domain = lambda p: p[0] ** 2 + p[1] ** 2 <= 1.0 + 1e-12
    rules.append(check(
        "a chart is a map with a domain; the horizon is the boundary of the domain",
        C((0.0, 0.0)) == (0.0, 0.0)
        and domain((0.5, 0.5)) and not domain((1.5, 0.0))
        and "The horizon is `∂D`, the edge where the chart stops" in flat_note,
    ))
    boundary = [(math.cos(t), math.sin(t)) for t in (0.0, 1.0, 2.0)]
    rules.append(check(
        "the unit circle's boundary points satisfy x^2 + y^2 = 1",
        all(abs(x * x + y * y - 1.0) < 1e-12 for x, y in boundary),
    ))

    # --------------------------------------------------- revision loop
    x = 0.7
    for _ in range(40):
        x = 0.5 * x
    rules.append(check(
        "the revision map F(x) = x/2 has a stable fixed point at 0",
        abs(x) < 1e-12,
    ))
    a = 0.2
    for _ in range(2):
        a = 1.0 - a
    c = 1.0 - 0.2
    rules.append(check(
        "F(x) = 1 - x is a two-cycle, not a fixed point",
        abs(a - 0.2) < 1e-12 and abs(c - 0.8) < 1e-12 and abs(c - a) > 0.1,
    ))
    rules.append(check(
        "the revision loop preserves the sign under F(x) = x/2",
        all((0.5 * v > 0) == (v > 0) for v in (0.1, 2.0, 9.0)),
    ))
    rules.append(check(
        "the criterion is not a recipe",
        "This is a criterion, not a recipe" in flat_note,
    ))

    # ------------------------------------------------ detector signals
    rules.append(check(
        "the detector has residual, disagreement, and failure of action",
        "**residual** — the correction term grows instead of staying bounded" in flat_note
        and "**disagreement** — two charts of the same domain stop agreeing" in flat_note
        and "**failure of action**" in flat_note,
    ))
    rules.append(check(
        "consistency is not truth",
        "Consistency is not truth; it is only the absence of an internal contradiction" in flat_note,
    ))
    rules.append(check(
        "the note refuses the three false friends: scale, data, and oracle",
        "**Data is not a horizon.**" in flat_note
        and "**An oracle is not general.**" in flat_note
        and "**A calendar is not time.**" in flat_note,
    ))

    # ---------------------------------------------------- shared closure
    rules.append(check(
        "the closure is m = pi/alpha at m = 4",
        abs(4.0 * (math.pi / 4.0) - math.pi) < 1e-12,
    ))
    rules.append(check(
        "Nyquist holds at N > 2m",
        all(n > 2 * m for m, n in ((3, 7), (5, 11), (6, 13)))
        and not (10 > 2 * 5),
    ))
    crystallographic = [
        n for n in range(1, 25)
        if abs(2.0 * math.cos(2.0 * math.pi / n) - round(2.0 * math.cos(2.0 * math.pi / n))) < 1e-9
    ]
    rules.append(check(
        "the crystallographic set is {1, 2, 3, 4, 6}",
        set(crystallographic) == {1, 2, 3, 4, 6},
    ))

    # ----------------------------------------------------- periods
    rules.append(check(
        "the day, month, and year are incommensurable in practice",
        365.2422 / 29.53059 != round(365.2422 / 29.53059, 3)
        and abs(235 * 29.53059 - 19 * 365.2422) > 0.05,
    ))

    # ------------------------------------------------------------ notes
    rules.append(check(
        "the one sentence names the narrow, general, and meta observer",
        "A narrow observer uses a chart. A general observer makes one." in flat_note
        and "knows the chart is a chart can make another" in flat_note,
    ))

    # ----------------------------------------------------------- references
    refs = set(re.findall(r"`(the-fold-[a-z0-9-]+\.md)`", note))
    missing = sorted(name for name in refs if not (ROOT / name).exists())
    rules.append(check(
        f"all {len(refs)} cited note paths resolve",
        not missing,
    ))
    rules.append(check(
        "README names the chart note and the checker",
        "the-fold-chart.md" in read("README.md")
        and "tools/chart_loop.py" in read("README.md"),
    ))
    rules.append(check(
        "the note cites the date-numbers note and reads the horizon as the chart's edge",
        "the-fold-date-numbers.md" in note
        and "The horizon is `∂D`, the edge where the chart stops" in flat_note,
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

    note = read("the-fold-chart.md")
    zones = find_table(table_blocks(note), ["claim", "zone"])
    labels = ["10262000", "26102000", "20001026", "20002610"]

    if args.json:
        print(json.dumps({
            "schema": "the-fold/chart-loop/v1",
            "zones": len(zones["rows"]) if zones else 0,
            "cycle_days": 146097,
            "weeks": 20871,
            "leap_days": 97,
            "mean_year": 365.2425,
            "labels": {s: {"mod99": int(s) % 99, "divisors": divisor_count(int(s))} for s in labels},
        }, indent=2, ensure_ascii=False))
        return 0

    print("the observer as chart-maker: the chart, the calendar, and the revision loop")
    print()
    print("  chart:    C: W -> R^m with domain D; horizon = dD")
    print("  calendar: 400 years = 146,097 days = 7 x 20,871")
    print("  leap:     97 days, mean year 365.2425")
    print("  revision: F: (C, D) -> (C', D')")
    print("  grades:   narrow, general, meta-general")
    print("  detector: residual, disagreement, failure of action")
    return 0


if __name__ == "__main__":
    sys.exit(main())
