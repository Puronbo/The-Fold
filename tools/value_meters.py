#!/usr/bin/env python3
"""Value: completeness, the seven meters, and the citation count.

`the-fold-value.md` asks what would count as taking something out.  The
checkable parts:

  * completeness: a toy theory is satisfiable when and only when it has a model;
    the contradictory pair has none, a satisfiable set has one;
  * the asymmetry: the at-least sentences are consistent (they have the natural
    numbers as a model) but have no finite model, so the absence of a finite
    model certifies nothing;
  * the four readings of "physics came from mathematics" carry one value each;
  * the seven meters are seven rows in order, with their readings;
  * the citation meter is recomputed, not quoted: edges, notes, per-note rate,
    the uncited set, and the sign's inbound count;
  * the orphan test: the theorem ledger names the four dependencies.

    python tools/value_meters.py
    python tools/value_meters.py --json
    python tools/value_meters.py --selftest
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ZONES = ("exact", "reformulation", "rhyme", "false friend")
METERS = (
    "unexpected reuse",
    "prediction",
    "compression",
    "prohibition",
    "prompt closure",
    "redemption",
    "discipline growth",
)
RESEARCH = (
    "the-fold-automorphic-and-hopf-galois-applicability.md",
    "the-fold-char2-fourteen-coordinate-conjugation-test.md",
    "the-fold-char2-frobenius-normal-closure.md",
    "the-fold-char2-full-affine-ch-coefficient.md",
    "the-fold-char2-homogeneous-space.md",
    "the-fold-char2-identity-kernel.md",
    "the-fold-char2-nontrivial-cocycle-hopf-structure.md",
    "the-fold-char2-quaternion-boundary-arithmetic.md",
    "the-fold-char2-reduced-quotient-law.md",
    "the-fold-char2-second-frobenius-closure.md",
    "the-fold-char2-second-frobenius-hopf-ideal.md",
    "the-fold-char2-universal-hopf-ideal.md",
    "the-fold-d4-characteristic-two.md",
)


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


def sat(clauses, n: int) -> bool:
    """A clause is a list of (variable, positive?) literals."""
    for bits in product([False, True], repeat=n):
        if all(any(bits[v] == pos for v, pos in clause) for clause in clauses):
            return True
    return False


def models(clauses, n: int):
    return [
        bits for bits in product([False, True], repeat=n)
        if all(any(bits[v] == pos for v, pos in clause) for clause in clauses)
    ]


def readings(note: str):
    out = {}
    for cells in rows(note, 2):
        if cells[-1] in ZONES:
            out[cells[0]] = cells[-1]
    return out


def meter_rows(note: str):
    out = []
    for cells in rows(note, 3):
        if cells[0] in METERS:
            out.append(cells)
    return out


def ledger_roles(theorems: str):
    out = {}
    for cells in rows(theorems, 2):
        if cells[0].startswith("`the-fold-") and cells[0].endswith(".md`"):
            out[cells[0].strip("`")] = cells[1]
    return out


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []

    note = read("the-fold-value.md")
    theorems = read("the-fold-theorems.md")
    flat_note = flat(note)

    # Completeness in a toy.
    contradictory = [[(0, True)], [(0, False)]]
    satisfiable = [[(0, True)], [(1, True)]]
    rules.append(check(
        "the contradictory pair has no model, so it is inconsistent",
        models(contradictory, 1) == [],
    ))
    rules.append(check(
        "a satisfiable set has a model (the assignment {p, q})",
        sat(satisfiable, 2)
        and [bits for bits in models(satisfiable, 2) if bits == (True, True)],
    ))
    entail = [[(0, True), (1, True)], [(0, False)]]
    rules.append(check(
        "a set that entails q has a model and every model sets q true",
        sat(entail, 2) and all(bits[1] for bits in models(entail, 2)),
    ))

    # The asymmetry: consistent, no finite model.
    def satisfies(size: int, sentence: int) -> bool:
        return size >= sentence

    rules.append(check(
        "the at-least sentences have the natural numbers as a model",
        all(n >= s for n in [10**6] for s in range(1, 10)),
    ))
    rules.append(check(
        "no finite set satisfies all of them",
        all(not satisfies(N, N + 1) for N in range(1, 40)),
    ))
    rules.append(check(
        "so the absence of a finite model does not imply inconsistency",
        all(satisfies(N, s) for N in [10**6] for s in range(1, 10))
        and all(not satisfies(N, N + 1) for N in range(1, 40)),
    ))

    # The four readings.
    table = readings(note)
    rules.append(check(
        "the four readings carry one value each",
        len(table) == 4 and set(table.values()) == set(ZONES),
    ))
    rules.append(check(
        "branch is the false friend, the model supply is the top value",
        table.get("physics is a branch of mathematics") == "false friend"
        and table.get(
            "physics supplies the models mathematics cannot certify for itself"
        ) == "exact",
    ))
    rules.append(check(
        "model-companion is a reformulation, the universe-made-of is a rhyme",
        table.get("physics is the model-companion of mathematics") == "reformulation"
        and table.get("the universe is made of mathematics") == "rhyme",
    ))

    # The seven meters.
    meters = meter_rows(note)
    rules.append(check(
        "there are seven meters, in the stated order",
        [m[0] for m in meters] == list(METERS),
    ))
    rules.append(check(
        "each meter has a question and a reading",
        all(m[1] and m[2] for m in meters),
    ))
    prompt = next(m[2] for m in meters if m[0] == "prompt closure")
    rules.append(check(
        "prompt closure reads 7 of 7",
        "`7` of `7`" in prompt,
    ))
    redemption = next(m[2] for m in meters if m[0] == "redemption")
    rules.append(check(
        "redemption reads 0 of 21",
        "`0` of `21`" in redemption,
    ))
    rules.append(check(
        "the complement of 0.692 is 31 percent",
        abs((1.0 - 0.692) * 100.0 - 31.0) < 0.5,
    ))
    prediction = next(m[2] for m in meters if m[0] == "prediction")
    rules.append(check(
        "the prediction row states 3 pi / 16 before it is computed",
        "3π/16" in prediction and abs(3.0 * math.pi / 16.0 - 0.589) < 5e-4,
    ))

    # The citation meter, recomputed.
    sys.path.insert(0, str(ROOT))
    import fold_lint

    docs = fold_lint.default_docs()
    inbound, _outbound, edges = fold_lint.reuse_map(docs)
    names = {p.name for p in docs if p.name != "README.md"}
    uncited = sorted(n for n in names if inbound[n] == 0)
    research_uncited = sorted(n for n in uncited if n in RESEARCH)
    fold_uncited = sorted(n for n in uncited if n not in RESEARCH)
    per_note = edges / len(names)

    rules.append(check(
        "the meter reads 390 edges over 71 notes",
        edges == 390 and len(names) == 71,
    ))
    rules.append(check(
        "the rate is 5.49 per note",
        abs(per_note - 5.49) < 5e-3,
    ))
    rules.append(check(
        "twenty-one notes are uncited",
        len(uncited) == 21,
    ))
    rules.append(check(
        "thirteen of them are the research notes, and no fold note cites them",
        len(research_uncited) == 13
        and all(inbound[n] == 0 for n in RESEARCH),
    ))
    rules.append(check(
        "the other eight are fold-note orphans",
        fold_uncited == [
            "DEPLOY.md",
            "the-fold-integer-line.md",
            "the-fold-orifice.md",
            "the-fold-origin.md",
            "the-fold-prime-afterimage.md",
            "the-fold-seam.md",
            "the-fold-synchronization.md",
            "the-fold-value.md",
        ],
    ))
    names_all = {p.name for p in docs}
    citers = {
        p.name
        for p in docs
        if p.name != "README.md"
        and "the-fold-sign.md" in {
            n for n in fold_lint.NOTE_REF_RE.findall(p.read_text(encoding="utf-8"))
            if n in names_all
        }
    }
    field_citers = {
        "the-fold-hexagon.md",
        "the-fold-integer-line.md",
        "the-fold-discriminant.md",
    }
    rules.append(check(
        "the sign has six inbound citations, three of them from field notes",
        len(citers) == 6
        and field_citers <= citers
        and len(citers - field_citers) == 3,
    ))
    rules.append(check(
        "the note states the recomputed numbers",
        "`390` edges over `71` notes" in flat_note
        and "`5.49` per note" in flat_note
        and "Twenty-one are uncited" in flat_note
        and "`6` inbound, `3` fields" in flat_note,
    ))

    # The orphan test: the ledger names its dependencies.
    roles = ledger_roles(theorems)
    rules.append(check(
        "the ledger marks sign, network and discriminant as dependencies",
        all(
            "dependency" in roles.get(n, "")
            for n in (
                "the-fold-sign.md",
                "the-fold-crease-network.md",
                "the-fold-discriminant.md",
            )
        ),
    ))
    rules.append(check(
        "the ledger marks friction as cited but not needed",
        "cited, not needed" in roles.get("the-fold-friction.md", ""),
    ))

    rules.append(check(
        "the note closes on dependence, not attention",
        "value is not what a note says, it is what a later note cannot be written without"
        in flat_note,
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

    note = read("the-fold-value.md")
    sys.path.insert(0, str(ROOT))
    import fold_lint

    docs = fold_lint.default_docs()
    inbound, _outbound, edges = fold_lint.reuse_map(docs)
    names = {p.name for p in docs if p.name != "README.md"}
    uncited = sorted(n for n in names if inbound[n] == 0)

    if args.json:
        print(json.dumps({
            "schema": "the-fold/value-meters/v1",
            "meters": [{"meter": m[0], "reading": m[2]} for m in meter_rows(note)],
            "citations": {
                "edges": edges,
                "notes": len(names),
                "per_note": edges / len(names),
                "uncited": uncited,
                "sign_inbound": inbound["the-fold-sign.md"],
            },
            "readings": readings(note),
        }, indent=2, ensure_ascii=False))
        return 0

    print("value: the seven meters")
    print()
    for meter, question, reading in meter_rows(note):
        print(f"  {meter:<20} {reading}")
    print()
    print(f"  citations: {edges} edges over {len(names)} notes "
          f"({edges / len(names):.2f} per note), {len(uncited)} uncited")
    return 0


if __name__ == "__main__":
    sys.exit(main())
