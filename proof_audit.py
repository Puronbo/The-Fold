#!/usr/bin/env python3
"""Complete axiom census for the Fold library.

`Fold/Audit.lean` prints the axioms of 32 hand-picked theorems. The claim that
matters — "no proof in this library has a hole" — is about all of them. This
script discovers every theorem in `Fold/`, asks Lean for its axioms, and fails
if any one of them depends on `sorryAx`.

What it reports, per theorem: the axiom set, so the reader can see that the
only non-constructive steps are `propext`, `Quot.sound` and, where a proof
actually needs it, `Classical.choice`.

Usage:
    python proof_audit.py             # build the library, then audit it
    python proof_audit.py --no-build  # audit an already built library
    python proof_audit.py --json out.json

Exit status is 1 if any theorem depends on `sorryAx`, or if a discovered name
does not resolve. A gap cannot hide in a silent sample.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FOLD_DIR = ROOT / "Fold"
GENERATED = ROOT / ".lake" / "proof_audit.lean"
REPORT = ROOT / "proof-audit.json"

NAMESPACE_RE = re.compile(r"^\s*namespace\s+([A-Za-z0-9_'.]+)")
END_NAMED_RE = re.compile(r"^\s*end\s+([A-Za-z0-9_'.]+)\s*$")
END_BARE_RE = re.compile(r"^\s*end\s*$")
THEOREM_RE = re.compile(
    r"^\s*(?:@\[[^\]]*\]\s*)*"
    r"(?:private\s+|protected\s+|noncomputable\s+|scoped\s+)*"
    r"(?:theorem|lemma)\s+([A-Za-z0-9_'!?]+)"
)
AXIOM_LINE_RE = re.compile(r"'([^']+)' depends on axioms: \[([^\]]*)\]")
NO_AXIOM_LINE_RE = re.compile(r"'([^']+)' does not depend on any axioms")


def discover(path: Path) -> list[tuple[str, str, int]]:
    """Return (fully qualified name, source file, line) for each theorem."""
    found: list[tuple[str, str, int]] = []
    stack: list[str] = []
    in_block = False
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        stripped = line.strip()
        if in_block:
            # `/-- ... -/` docstrings and `/- ... -/` comments can continue over
            # many lines and can contain the word "theorem".
            if "-/" in stripped:
                in_block = False
            continue
        if stripped.startswith("--"):
            continue
        if stripped.startswith("/-"):
            if "-/" not in stripped[2:]:
                in_block = True
            continue
        match = NAMESPACE_RE.match(line)
        if match:
            stack.append(match.group(1))
            continue
        match = END_NAMED_RE.match(line)
        if match and match.group(1) in stack:
            while stack and stack.pop() != match.group(1):
                pass
            continue
        if END_BARE_RE.match(line):
            if stack:
                stack.pop()
            continue
        match = THEOREM_RE.match(line)
        if match:
            name = match.group(1)
            qualified = ".".join([*stack, name]) if stack else name
            found.append((qualified, str(path.relative_to(ROOT)), line_no))
    return found


def build() -> None:
    print("building Fold ...", flush=True)
    result = subprocess.run(
        ["lake", "build"], cwd=ROOT, capture_output=True, text=True
    )
    if result.returncode != 0:
        sys.stdout.write(result.stdout[-4000:])
        sys.stderr.write(result.stderr[-4000:])
        raise SystemExit("lake build failed; fix the library before auditing it")
    print("build ok", flush=True)


def audit(names: list[str]) -> tuple[dict[str, list[str]], list[str]]:
    GENERATED.parent.mkdir(parents=True, exist_ok=True)
    body = "\n".join(f"#print axioms {name}" for name in names)
    GENERATED.write_text(f"import Fold\n\n{body}\n", encoding="utf-8")
    print(f"asking Lean for {len(names)} axiom sets ...", flush=True)
    result = subprocess.run(
        ["lake", "env", "lean", str(GENERATED.relative_to(ROOT))],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    output = result.stdout + result.stderr

    axioms: dict[str, list[str]] = {}
    for line in output.splitlines():
        match = AXIOM_LINE_RE.search(line)
        if match:
            raw = match.group(2).strip()
            axioms[match.group(1)] = [a.strip() for a in raw.split(",") if a.strip()]
            continue
        match = NO_AXIOM_LINE_RE.search(line)
        if match:
            axioms[match.group(1)] = []

    unresolved = [name for name in names if name not in axioms]
    errors = [line for line in output.splitlines() if line.startswith("error:")]
    if unresolved and errors:
        print("\n".join(errors[:10]))
    return axioms, unresolved


def main() -> int:
    arguments = sys.argv[1:]
    do_build = "--no-build" not in arguments
    report_path = REPORT
    if "--json" in arguments:
        report_path = Path(arguments[arguments.index("--json") + 1])

    sources = sorted(FOLD_DIR.rglob("*.lean"))
    discovered = [item for path in sources for item in discover(path)]

    if do_build:
        build()

    names = [name for name, _, _ in discovered]
    axioms, unresolved = audit(names)

    with_holes = sorted(n for n, a in axioms.items() if "sorryAx" in a)
    classical = sorted(n for n, a in axioms.items() if "Classical.choice" in a)
    sets: dict[str, int] = {}
    for value in axioms.values():
        key = ", ".join(value) if value else "none"
        sets[key] = sets.get(key, 0) + 1

    payload = {
        "toolchain": (ROOT / "lean-toolchain").read_text(encoding="utf-8").strip(),
        "files": len(sources),
        "theorems": len(discovered),
        "audited": len(axioms),
        "unresolved": unresolved,
        "holes": with_holes,
        "classical": classical,
        "axiom_sets": dict(sorted(sets.items(), key=lambda kv: -kv[1])),
        "per_theorem": [
            {"name": n, "axioms": axioms[n], "file": f, "line": l}
            for n, f, l in discovered
            if n in axioms
        ],
    }
    report_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    print()
    print(f"theorems discovered   {len(discovered)} in {len(sources)} files")
    print(f"axiom sets returned   {len(axioms)}")
    print(f"depends on sorryAx    {len(with_holes)}")
    print(f"uses Classical.choice {len(classical)}")
    for key, count in payload["axiom_sets"].items():
        print(f"  {count:4d}  {key}")
    if with_holes:
        print("\nholes:")
        for name in with_holes:
            print(f"  {name}")
    if unresolved:
        print(f"\nunresolved names ({len(unresolved)}):")
        for name in unresolved[:20]:
            print(f"  {name}")
    print(f"\nwrote {report_path.relative_to(ROOT)}")

    return 1 if (with_holes or unresolved) else 0


if __name__ == "__main__":
    raise SystemExit(main())
