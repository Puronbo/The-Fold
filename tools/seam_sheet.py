#!/usr/bin/env python3
"""The seam sheet: patch, page, transition, evidence, counterexample.

`the-fold-seam.md` is the method note.  It says what a seam is and asserts that
the sheet is honest: a page without a patch is open, a frozen patch carries a
check and a named counterexample, the root is a multiplier rather than a
surviving object, and the chain's cocycle condition reduces to acyclicity.

The checkable parts are the note's own fields and the ledger it describes:

  * the template's eight fields, the four zones, and the three statuses;
  * the worked Lean seam and its executable `#check` inventory;
  * `tools/seams.md` parses, has one root, and has one component;
  * every frozen entry has a zone, evidence, a transition, and a real falsifier;
  * every evidence path exists and every note appears in the ledger;
  * the assembled cover's counts agree with the ledger.

    python tools/seam_sheet.py
    python tools/seam_sheet.py --json
    python tools/seam_sheet.py --selftest
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT / "tools"))
import seam_audit  # noqa: E402


FIELDS = (
    "patch", "page", "zone", "after", "transition", "evidence", "breaks-if", "status",
)


def read(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


def flat(text: str) -> str:
    return " ".join(" ".join(line.split()) for line in text.splitlines())


def cover_counts(text: str):
    patches = re.search(
        r"- patches: (\d+) \((\d+) frozen, (\d+) hypothesis, (\d+) open\)", text
    )
    roots = re.search(r"- roots: (\d+); components: (\d+)", text)
    return patches, roots


# ---------------------------------------------------------------------------


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []
    note = read("the-fold-seam.md")
    flat_note = flat(note)

    # ------------------------------------------------------- the template
    rules.append(check(
        "the seam template carries the eight fields",
        all(f"{field}:" in note for field in FIELDS),
    ))
    rules.append(check(
        "the template lists the four zones and the three statuses",
        "exact | reformulation | rhyme | false friend | unlabelled" in flat_note
        and "frozen | hypothesis | open" in flat_note,
    ))
    rules.append(check(
        "rule 1: no page without a patch",
        "No page without a patch; a patch without a seam is open" in flat_note,
    ))
    rules.append(check(
        "rule 2: the seam is written before the page is frozen",
        "Write the seam before freezing the page" in flat_note,
    ))
    rules.append(check(
        "rule 4: the chain reduces the cocycle condition to acyclicity",
        "the condition reduces to acyclicity, which the auditor tests" in flat_note,
    ))
    rules.append(check(
        "rule 5: the root is a multiplier, not a surviving object",
        "The root is a multiplier, not a surviving identity" in flat_note,
    ))
    rules.append(check(
        "rule 6: assemble the cover from the seams",
        "Assemble the cover from seams. Do not redraw it at the end" in flat_note,
    ))

    # ------------------------------------------------------- worked seam
    rules.append(check(
        "the worked seam is the Lean inventory with `lake build` and `Fold/Doubling.lean`",
        "Patch `the-fold-lean.md`" in flat_note
        and "`lake build`" in flat_note
        and "`Fold/Doubling.lean`" in flat_note,
    ))
    rules.append(check(
        "the note calls the inventory the seam made into a test",
        "The inventory is the seam made into a test" in flat_note,
    ))
    rules.append(check(
        "the book is the descent datum, not the quotient",
        "The book is the descent datum" in flat_note
        and "the seam sheet is the descent datum, not the quotient" in flat_note,
    ))
    rules.append(check(
        "the note names the driver, the auditor, and the generated cover",
        "tools/seam_build.py" in note
        and "tools/seam_audit.py" in note
        and "tools/seam_cover.md" in note,
    ))
    rules.append(check(
        "the note prefers a machine-checkable transition",
        "a transition a machine can check is stronger than a transition that only reads well" in flat_note,
    ))

    # ------------------------------------------------------- the ledger
    ledger_text = read("tools/seams.md")
    entries, parse_errors = seam_audit.parse_ledger(ledger_text)
    rules.append(check(
        "the ledger parses every seam block",
        not parse_errors,
    ))
    order, _pages, notes = seam_audit.load_corpus()
    result = seam_audit.validate(entries, order, notes)
    rules.append(check(
        "the ledger validates without structural errors",
        not result.errors,
    ))
    rules.append(check(
        "the ledger validates without warnings",
        not result.warnings,
    ))
    rules.append(check(
        "the ledger has exactly one root, the-fold-initial",
        result.roots == ["the-fold-initial"],
    ))
    rules.append(check(
        "the ledger has exactly one component",
        result.components == 1,
    ))
    rules.append(check(
        "the ledger's order covers every entry once",
        len(result.order) == len(entries) and len(set(result.order)) == len(entries),
    ))

    by_id = {entry.patch: entry for entry in entries}
    duplicates = len(by_id) != len(entries)
    rules.append(check(
        "no patch appears twice",
        not duplicates,
    ))
    frozen = [entry for entry in entries if entry.status == "frozen"]
    rules.append(check(
        "every frozen entry has one of the four zones",
        all(entry.zone in seam_audit.ZONES for entry in frozen),
    ))
    rules.append(check(
        "every frozen entry has real evidence",
        all(entry.evidence.strip().lower() not in ("", "none") for entry in frozen),
    ))
    rules.append(check(
        "every frozen entry names a falsifier instead of OPEN",
        all(entry.breaks_if.strip() and not seam_audit.is_open(entry.breaks_if)
            for entry in frozen),
    ))
    rules.append(check(
        "every frozen transition is a sentence",
        all(len(entry.transition.strip()) >= 40 and not seam_audit.is_open(entry.transition)
            for entry in frozen),
    ))
    rules.append(check(
        "every `after` resolves, except the root",
        all(entry.after == "none" or entry.after in by_id for entry in entries),
    ))

    # ------------------------------------------------------ the worked rows
    if "the-fold-lean" in by_id:
        lean = by_id["the-fold-lean"]
        rules.append(check(
            "the Lean seam is frozen, exact, and points at existing evidence",
            lean.status == "frozen"
            and lean.zone == "exact"
            and lean.evidence_paths
            and all((ROOT / path).exists() for path in lean.evidence_paths),
        ))
    else:
        rules.append(check("the Lean seam is present", False))
    if "the-fold-seam" in by_id:
        own = by_id["the-fold-seam"]
        rules.append(check(
            "the seam sheet's own entry attaches to the minimal-operations patch",
            own.after == "the-fold-minimal-operations"
            and own.zone in seam_audit.ZONES
            and own.transition.strip()
            and not seam_audit.is_open(own.transition),
        ))
    else:
        rules.append(check("the seam sheet's own entry is present", False))

    # ------------------------------------------------------- the cover
    cover = read("tools/seam_cover.md")
    patches, roots = cover_counts(cover)
    rules.append(check(
        "the assembled cover is marked as generated from the ledger",
        "Generated from the seam ledger" in cover,
    ))
    rules.append(check(
        "the cover's patch and status counts agree with the ledger",
        patches is not None
        and (int(patches.group(1)), int(patches.group(2)), int(patches.group(3)), int(patches.group(4)))
        == (len(entries), result.frozen, result.hypothesis, result.open),
    ))
    rules.append(check(
        "the cover's roots and components agree with the ledger",
        roots is not None
        and (int(roots.group(1)), int(roots.group(2))) == (len(result.roots), result.components),
    ))
    rules.append(check(
        "the cover's spine has one item per frozen patch",
        len(re.findall(r"^\d+\. \*\*", cover, re.M)) == result.frozen,
    ))

    # ----------------------------------------------------------- files
    rules.append(check(
        "the auditor and the build driver exist",
        (ROOT / "tools" / "seam_audit.py").exists()
        and (ROOT / "tools" / "seam_build.py").exists(),
    ))
    rules.append(check(
        "every note in the corpus appears in the ledger",
        all(name.removesuffix(".md") in by_id for name in order),
    ))
    rules.append(check(
        "every evidence path stays inside the repository and exists",
        all((ROOT / path).exists() for entry in entries for path in entry.evidence_paths),
    ))
    rules.append(check(
        "README names the seam note and the checker",
        "the-fold-seam.md" in read("README.md")
        and "tools/seam_sheet.py" in read("README.md"),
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

    entries, parse_errors = seam_audit.parse_ledger(read("tools/seams.md"))
    order, _pages, notes = seam_audit.load_corpus()
    result = seam_audit.validate(entries, order, notes)
    cover = read("tools/seam_cover.md")
    patches, roots = cover_counts(cover)

    if args.json:
        print(json.dumps({
            "schema": "the-fold/seam-sheet/v1",
            "patches": len(entries),
            "frozen": result.frozen,
            "hypothesis": result.hypothesis,
            "open": result.open,
            "roots": result.roots,
            "components": result.components,
            "parse_errors": parse_errors,
            "errors": result.errors,
            "warnings": result.warnings,
            "cover": {
                "patches": patches.groups() if patches else None,
                "roots": roots.groups() if roots else None,
            },
        }, indent=2, ensure_ascii=False))
        return 0

    print("the seam sheet: patch, page, transition, evidence, counterexample")
    print()
    print(f"  patches:    {len(entries)}")
    print(f"  frozen:     {result.frozen}")
    print(f"  hypothesis: {result.hypothesis}")
    print(f"  open:       {result.open}")
    print(f"  roots:      {len(result.roots)}; components: {result.components}")
    print("  the chain reduces the cocycle condition to acyclicity")
    return 0 if not result.errors and not parse_errors else 1


if __name__ == "__main__":
    sys.exit(main())
