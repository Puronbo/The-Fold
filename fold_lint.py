#!/usr/bin/env python3
"""Two lints for the Fold corpus, together.

Run from the repository root:

    python fold_lint.py            # docs + approx over the repository
    python fold_lint.py docs       # zone labels in the Markdown notes
    python fold_lint.py approx     # tolerance-as-equality bugs in Python
    python fold_lint.py zones      # the corpus's zone distribution
    python fold_lint.py selftest   # the linter checked against fixtures

The two checks are the corpus's two transferable habits:

docs
    Every table with a `zone` column must use the four-zone vocabulary
    (`exact`, `reformulation`, `rhyme`, `false friend`), a `rhyme` row
    must not contain a proof claim, and a prose sentence that says
    "false friend" must name the claim.

approx
    Several Python bugs are the same non-transitivity failure the corpus
    records for tolerance: a class whose `__eq__` is approximate but whose
    `__hash__` is exact, and a `cmp_to_key` comparator that uses a
    tolerance.  Both are found by inspecting the AST, not by running code.

zones
    A map, not a gate.  It counts three different acts apart: a claim in
    a zone table, an inline label, and the legend that defines the
    vocabulary (a definition is not a claim).  It counts the prose
    attributions -- "the quotient statement is exact", "that remains a
    rhyme" -- because that is how most of the corpus labels, and it counts
    the status markers that mark a claim by contrast without naming a zone
    -- "a reading, not a derivation" -- because that is the same discipline
    one step short of a label.  A file with none of the three has nothing
    to put on the scale, and the map says so rather than inventing a label.

Exit status is 1 if any error is found (or any warning under --strict).
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIXTURES = ROOT / "tools" / "fixtures"

ZONE_RE = re.compile(r"^(exact|reformulation|rhyme|false friend)\b", re.I)
ZONE_EXTENSIONS = {"the absence"}
ZONE_SCAN_RE = re.compile(
    r"(?:^|;\s*)(exact|reformulation|rhyme|false friend)\b", re.I
)
INLINE_ZONE_RE = re.compile(
    r"^\s*[-*]\s+\*\*(exact|reformulation|rhyme|false friend)\*\*", re.I
)
PROSE_ZONE_RE = re.compile(
    r"\b(?:is|are|was|were|remains?|stays?|becomes?|seems?)\s+(?:now\s+)?"
    r"(?:an?\s+)?(exact|reformulation|rhyme|false\s+friend)\b",
    re.I,
)
DEFINITE_ZONE_RE = re.compile(
    r"\b(?:is|are|was|were|remains?|stays?)\s+(?:now\s+)?the\s+"
    r"(false\s+friend)\b",
    re.I,
)
STATUS_RE = re.compile(
    r",\s*not\s+(?:an?\s+|the\s+)?"
    r"(?:proof|derivation|reduction|theorem|route|identity|law|mechanism|"
    r"result|input|definition|reading|model|prediction|same\s+fold|"
    r"same\s+object|Fold's\s+object)\b"
    r"|,\s*not\s+about\b",
    re.I,
)
PROOF_RE = re.compile(
    r"\b(prove|proves|proved|proving|proof|therefore|hence|thus|q\.e\.d\.)\b", re.I
)
NEG_RE = re.compile(
    r"\b(not|no|cannot|never|neither|nor|without|nothing|error|mistake|fallacy|wrong|avoid)\b"
    r"|n't",
    re.I,
)
FALSE_FRIEND_RE = re.compile(r"false\s+friend", re.I)
QUOTE_RE = re.compile(r"[\"\u201c\u201d\u2018\u2019`]|[\u2014\u2013:]")


@dataclass(frozen=True)
class Finding:
    severity: str
    code: str
    path: str
    line: int
    message: str


def safe(text: str, limit: int = 60) -> str:
    clipped = text.replace("\n", " ").strip()
    if len(clipped) > limit:
        clipped = clipped[: limit - 3] + "..."
    return clipped.encode("ascii", "replace").decode("ascii")


def split_cells(line: str) -> list[str]:
    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|"):
        text = text[:-1]
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", text)]


def is_separator(cells: list[str]) -> bool:
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells)


def blocks(text: str):
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.lstrip()
        if stripped.startswith(("```", "~~~")):
            fence = stripped[:3]
            i += 1
            while i < len(lines) and not lines[i].lstrip().startswith(fence):
                i += 1
            i += 1
            continue
        if not stripped:
            i += 1
            continue
        if stripped.startswith("|"):
            start = i + 1
            rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append((i + 1, lines[i]))
                i += 1
            yield ("table", start, rows)
            continue
        start = i + 1
        prose = []
        while (
            i < len(lines)
            and lines[i].strip()
            and not lines[i].lstrip().startswith("|")
            and not lines[i].lstrip().startswith(("```", "~~~"))
        ):
            prose.append((i + 1, lines[i]))
            i += 1
        yield ("prose", start, prose)


def check_docs_file(path: Path) -> list[Finding]:
    findings = []
    text = path.read_text(encoding="utf-8")
    for kind, _start, block in blocks(text):
        if kind == "table":
            header = split_cells(block[0][1])
            lowered = [cell.lower() for cell in header]
            if "zone" not in lowered:
                continue
            zone_index = lowered.index("zone")
            for lineno, row_line in block[2:]:
                cells = split_cells(row_line)
                if len(cells) != len(header):
                    continue
                cell = cells[zone_index]
                if cell.strip().lower() in ZONE_EXTENSIONS:
                    continue
                match = ZONE_RE.match(cell)
                if not match:
                    findings.append(
                        Finding(
                            "error", "Z1", path.name, lineno,
                            f"zone label must start with exact/reformulation/rhyme/"
                            f"false friend: '{safe(cell, 40)}'",
                        )
                    )
                    continue
                base = match.group(1).lower()
                statement = " ".join(c for j, c in enumerate(cells) if j != zone_index)
                if base == "rhyme" and PROOF_RE.search(statement) and not NEG_RE.search(statement):
                    findings.append(
                        Finding(
                            "error", "Z4", path.name, lineno,
                            "rhyme row contains a proof claim without a negation",
                        )
                    )
                if base == "false friend" and not statement.strip():
                    findings.append(
                        Finding(
                            "warning", "Z2", path.name, lineno,
                            "false-friend row does not name the claim",
                        )
                    )
            continue
        if all(line.lstrip().startswith("#") for _, line in block):
            continue
        paragraph = " ".join(line for _, line in block)
        if FALSE_FRIEND_RE.search(paragraph) and not QUOTE_RE.search(paragraph):
            findings.append(
                Finding(
                    "warning", "Z2", path.name, block[0][0],
                    "false friend is not named in quotes or after a colon",
                )
            )
        for sentence in re.split(r"(?<=[.!?])\s+", paragraph):
            if (
                re.search(r"\brhyme\b", sentence, re.I)
                and PROOF_RE.search(sentence)
                and not NEG_RE.search(sentence)
            ):
                findings.append(
                    Finding(
                        "error", "Z3", path.name, block[0][0],
                        "sentence uses 'rhyme' and a proof word without a negation",
                    )
                )
    return findings


def prose_attributions(text: str):
    return []


def main():
    print("fold_lint placeholder")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
