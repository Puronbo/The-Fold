#!/usr/bin/env python3
"""Audit that the Lean statements quoted in the Markdown match the Lean code.

Checks:
  1. Every `Fold.Name` cited in `the-fold-lean.md` names a real declaration
     in `Fold/`.
  2. The axiom table in `the-fold-lean.md` matches `proof-audit.json`
     (theorem name and axiom set).
  3. The calendar coefficients quoted in the Markdown match the Lean
     constants in `Fold/Arithmetic.lean`.

Run: python3 tools/lean_markdown_audit.py
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEAN_DIR = ROOT / "Fold"
LEAN_NOTE = ROOT / "the-fold-lean.md"
ARITH = ROOT / "Fold" / "Arithmetic.lean"
PROOF_AUDIT = ROOT / "proof-audit.json"

# False positives: Fold.f (field), Fold.lean (file).
FALSE_POSITIVES = {"f", "lean"}


def lean_declarations() -> set[str]:
    names = set()
    for path in LEAN_DIR.rglob("*.lean"):
        for line in path.read_text(encoding="utf-8").splitlines():
            m = re.match(
                r"\s*(?:@\[[^\]]*\]\s*)*"
                r"(?:private\s+|protected\s+|noncomputable\s+|scoped\s+)*"
                r"(?:theorem|lemma|def|structure|class|inductive|abbrev|instance)\s+"
                r"([A-Za-z0-9_']+)",
                line,
            )
            if m:
                names.add(m.group(1))
    return names


def check_lean_names() -> list[str]:
    errors = []
    text = LEAN_NOTE.read_text(encoding="utf-8")
    cited = set(re.findall(r"Fold\.([A-Za-z0-9_]+)", text))
    cited -= FALSE_POSITIVES
    decls = lean_declarations()
    for name in sorted(cited):
        if name not in decls:
            errors.append(f"cited Lean name does not exist: Fold.{name}")
    return errors


def parse_axiom_table() -> dict[str, str]:
    """Return {theorem short name: axiom string} from the-fold-lean.md."""
    text = LEAN_NOTE.read_text(encoding="utf-8")
    lines = text.splitlines()
    in_table = False
    result = {}
    for line in lines:
        if line.strip().startswith("| theorem | axioms |"):
            in_table = True
            continue
        if in_table:
            if not line.strip().startswith("|"):
                break
            if "---" in line:
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) != 2:
                continue
            name_cell, ax_cell = cells
            m = re.match(r"`Fold\.([A-Za-z0-9_]+)`", name_cell)
            if not m:
                continue
            result[m.group(1)] = ax_cell.strip().strip("`")
    return result


def check_axiom_table() -> list[str]:
    errors = []
    if not PROOF_AUDIT.exists():
        return ["proof-audit.json missing; run proof_audit.py first"]
    data = json.loads(PROOF_AUDIT.read_text(encoding="utf-8"))
    per = {t["name"]: t["axioms"] for t in data["per_theorem"]}
    quoted = parse_axiom_table()
    if not quoted:
        return ["could not parse axiom table in the-fold-lean.md"]
    for short, ax_str in quoted.items():
        full = "Fold." + short
        if full not in per:
            errors.append(f"axiom table cites unknown theorem: {full}")
            continue
        actual = per[full]
        # normalise: "none" <-> []
        if ax_str == "none":
            expected = []
        else:
            expected = [a.strip().strip("`").strip() for a in ax_str.split(",")]
            expected = [a for a in expected if a]
        if sorted(expected) != sorted(actual):
            errors.append(
                f"axiom mismatch for {full}: note says {expected}, "
                f"audit says {actual}"
            )
    return errors


def check_calendar_coefficients() -> list[str]:
    errors = []
    # Lean constants we expect to see quoted.
    lean_text = ARITH.read_text(encoding="utf-8")
    # Extract the numeric literals that are the calendar's claims.
    checks = [
        (56, "residue 56"),
        (146097, "Gregorian cycle"),
        (972518400, "Unix epoch seconds"),
        (1608, "Unix weeks"),
        (604800, "seconds per week"),
        (2451844, "Julian day number"),
        (99, "modulus"),
    ]
    note_text = LEAN_NOTE.read_text(encoding="utf-8")
    date_note = (ROOT / "the-fold-date-numbers.md").read_text(encoding="utf-8")
    combined = note_text + "\n" + date_note
    for value, label in checks:
        if str(value) not in lean_text:
            errors.append(f"Lean missing coefficient {value} ({label})")
        if str(value) not in combined:
            errors.append(f"Markdown missing coefficient {value} ({label})")
    # Also check the four date labels.
    for label in (10262000, 26102000, 20001026, 20002610):
        if str(label) not in lean_text:
            errors.append(f"Lean missing date label {label}")
        if str(label) not in combined:
            errors.append(f"Markdown missing date label {label}")
    return errors


def main() -> int:
    all_errors = []
    all_errors += check_lean_names()
    all_errors += check_axiom_table()
    all_errors += check_calendar_coefficients()

    if all_errors:
        for e in all_errors:
            print(f"  FAIL  {e}")
        print(f"\n{len(all_errors)} failure(s)")
        return 1
    print("  ok   Lean names cited in the-fold-lean.md all exist")
    print("  ok   axiom table matches proof-audit.json")
    print("  ok   calendar coefficients match between Lean and Markdown")
    print("\nLean/Markdown coefficient audit: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
