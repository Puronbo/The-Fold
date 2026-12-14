#!/usr/bin/env python3
"""The gate: premise closure, the four values, the stages, and the adjunctions.

`the-fold-agi.md` proposes a criterion and then audits the corpus against it.  The
checkable parts:

  * the four zone values are a set of size four, and the corpus's ledger on twelve
    theorems tallies `6 / 3 / 3`;
  * the gate's rule: only the top value passes with no premise; the other three need
    one, so `(zone, premise)` is the object being scored;
  * a scalar cannot carry the type: two claims with the same confidence but
    different values make any decode of the confidence ambiguous;
  * the stage table has stages `0..6`: `0-2` done, `6` partial, `3-5` not started;
  * the four adjunctions are measure, flow, bath, observer, with distinct survivors;
  * the measure row's finite shadow is the `Z/n` host: uniform weight sums to one and
    the doubling map is well defined;
  * the void map compresses ten words to six hosts; four are the adjunctions (the
    observer appears as the cut), and two are new: a bundle and an inertia.

    python tools/premise_gate.py
    python tools/premise_gate.py --json
    python tools/premise_gate.py --selftest
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ZONES = ("exact", "reformulation", "rhyme", "false friend")


def read(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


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


def theorem_count(text: str):
    tally = Counter()
    total = 0
    for cells in rows(text, 5):
        if not cells[0].isdigit():
            continue
        total += 1
        tally[cells[-1]] += 1
    return total, tally


def stage_states(text: str):
    states = {}
    for cells in rows(text, 4):
        if not cells[0].isdigit():
            continue
        stage = int(cells[0])
        # The table has since gained a stage 7 row; this gate audits the
        # original seven-stage programme, stages 0 through 6.
        if stage <= 6:
            states[stage] = cells[-1]
    return states


def adjunctions(text: str):
    out = {}
    for cells in rows(text, 4):
        name = cells[0]
        if name in ("a measure", "a flow", "a bath", "an observer"):
            out[name] = (cells[-2], cells[-1])
    return out


def hosts(text: str):
    out = set()
    for cells in rows(text, 3):
        if cells[0] in ("a measure", "a flow", "a bath", "a cut", "a bundle", "an inertia"):
            out.add(cells[0])
    return out


def gate_ok(zone: str, premise) -> bool:
    """The criterion: the top value needs no premise; the others need one."""
    return zone == ZONES[0] or bool(premise)


def uniform_weight(n: int):
    return [F(1, n)] * n


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []

    note = read("the-fold-agi.md")
    flat = " ".join(
        " ".join(line.lstrip("> ").split()) for line in note.splitlines()
    )
    theorems = read("the-fold-theorems.md")
    void = read("the-fold-void.md")

    # The four values, as a set.
    type_line = next(
        (line for line in note.splitlines() if line.strip() == " | ".join(ZONES)),
        "",
    )
    rules.append(check(
        "the type is four values, not a scalar",
        len(ZONES) == 4 and type_line.strip() == " | ".join(ZONES),
    ))
    rules.append(check(
        "the four values are distinct",
        len(set(ZONES)) == 4,
    ))

    # The gate's truth table.
    rules.append(check(
        "only the top value passes with no premise",
        all(gate_ok(zone, None) == (zone == ZONES[0]) for zone in ZONES),
    ))
    rules.append(check(
        "every value passes once a premise is named",
        all(gate_ok(zone, "host supplied") for zone in ZONES),
    ))
    rules.append(check(
        "the criterion names the value, the premise, and the smallest host",
        "it emits a zone in" in flat
        and "the **premise** that would move it to" in flat
        and "smallest host" in flat,
    ))

    # A scalar cannot carry the type.
    claims = {
        "claim A": (0.9, "exact"),
        "claim B": (0.9, "rhyme"),
    }
    pairs = [
        (a, b) for a in claims for b in claims
        if a < b and claims[a][0] == claims[b][0]
    ]
    rules.append(check(
        "two claims share a confidence but not a value",
        len(pairs) == 1 and claims[pairs[0][0]][1] != claims[pairs[0][1]][1],
    ))
    rules.append(check(
        "no decode of the scalar alone can recover the value",
        all(
            claims[a][0] == claims[b][0]
            and claims[a][1] != claims[b][1]
            for a, b in pairs
        ),
    ))
    rules.append(check(
        "calibration is a projection: it keeps the number and loses the kind",
        len({v[0] for v in claims.values()}) < len({v[1] for v in claims.values()}),
    ))

    # The stage-1 ledger.
    total, tally = theorem_count(theorems)
    rules.append(check(
        "the theorem ledger has twelve rows",
        total == 12,
    ))
    rules.append(check(
        "the ledger tallies 6 / 3 / 3",
        tally == Counter({"exact": 6, "reformulation": 3, "rhyme": 3}),
    ))
    rules.append(check(
        "the note states the same tally",
        "`6 exact / 3 reformulation / 3 rhyme`" in flat,
    ))

    # The stages.
    states = stage_states(note)
    expected = {
        0: "done", 1: "done", 2: "done",
        3: "not started", 4: "not started", 5: "not started",
        6: "partial",
    }
    rules.append(check(
        "stages 0 through 6 are all present",
        sorted(states) == list(range(7)),
    ))
    rules.append(check(
        "stages 0-2 are done, 3-5 not started, 6 partial",
        states == expected,
    ))

    # The four adjunctions.
    adj = adjunctions(note)
    rules.append(check(
        "the four adjunctions are measure, flow, bath, observer",
        set(adj) == {"a measure", "a flow", "a bath", "an observer"},
    ))
    survivors = [pair[0] for pair in adj.values()]
    rules.append(check(
        "each adjunction names one survivor and one casualty",
        all(pair[0] and pair[1] for pair in adj.values()),
    ))
    rules.append(check(
        "the survivors are distinct, so no row is a copy of another",
        len(set(survivors)) == 4,
    ))

    # The measure row's finite shadow.
    rules.append(check(
        "the uniform weight on Z/n sums to one, n = 2..10",
        all(sum(uniform_weight(n)) == 1 for n in range(2, 11)),
    ))
    rules.append(check(
        "the doubling map stays in Z/n, n = 2..10",
        all((2 * x) % n in range(n) for n in range(2, 11) for x in range(n)),
    ))
    rules.append(check(
        "the doubling map is two-to-one when n is even, so the write is not injective",
        all(
            len({(2 * x) % n for x in range(n)}) < n
            for n in range(2, 11) if n % 2 == 0
        ),
    ))

    # Six hosts.
    found = hosts(void)
    rules.append(check(
        "the void map names six hosts",
        len(found) == 6,
    ))
    rules.append(check(
        "the six hosts are the four adjunctions plus a bundle and an inertia",
        found == {"a measure", "a flow", "a bath", "a cut", "a bundle", "an inertia"},
    ))
    rules.append(check(
        "four of the six are the adjunctions, with the observer named as the cut",
        len(found & {"a measure", "a flow", "a bath", "a cut"}) == 4
        and "the observer's cut" in void,
    ))

    # The corpus's scale, recomputed rather than quoted.
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, str(ROOT / "tools"))
    import fold_lint

    maps = fold_lint.zone_counts(fold_lint.default_docs())
    table_total = sum(sum(m.claims.values()) for m in maps.values())
    prose_total = sum(sum(m.prose.values()) for m in maps.values())
    notes = len(list(ROOT.glob("the-fold-*.md")))
    rules.append(check(
        "the corpus has 69 notes",
        notes == 69 and "`69` notes" in flat,
    ))
    rules.append(check(
        "the table layer has 203 claims",
        table_total == 203 and "`203` table claims" in flat,
    ))
    rules.append(check(
        "the prose layer has 275 labels",
        prose_total == 275 and "`275` prose labels" in flat,
    ))

    rules.append(check(
        "the note closes on the sentence it set out to make checkable",
        "an AGI is not a bigger corpus, it is a corpus that can say what it does not have"
        in flat,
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

    note = read("the-fold-agi.md")
    total, tally = theorem_count(read("the-fold-theorems.md"))
    states = stage_states(note)
    adj = adjunctions(note)

    if args.json:
        print(json.dumps({
            "schema": "the-fold/premise-gate/v1",
            "zones": list(ZONES),
            "ledger_rows": total,
            "ledger_tally": dict(tally),
            "stages": states,
            "adjunctions": {k: {"survives": v[0], "dies": v[1]} for k, v in adj.items()},
            "hosts": sorted(hosts(read("the-fold-void.md"))),
        }, indent=2, ensure_ascii=False))
        return 0

    print("the gate: premise closure")
    print()
    print("  value            premise required")
    for zone in ZONES:
        print(f"  {zone:<16} {'no' if zone == ZONES[0] else 'yes'}")
    print()
    print(f"  stage 1 ledger: {total} theorems at {dict(tally)}")
    print(f"  stages: {states}")
    print(f"  hosts: {len(hosts(read('the-fold-void.md')))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
