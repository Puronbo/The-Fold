"""List the theorems that use Classical.choice.

Reads `proof-audit.json` (produced by `proof_audit.py`) and prints the
theorems whose axiom set includes `Classical.choice`.  This makes the
non-constructive uses of the Fold's proofs visible without a Lean build.

Run: python3 tools/classical_choice_audit.py
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    data = json.loads((ROOT / "proof-audit.json").read_text())
    classical = data.get("classical", [])
    print(f"theorems using Classical.choice: {len(classical)} of {data.get('theorems', '?')}")
    for name in classical:
        print(f"  {name}")
    print("note: necessity of each use is not decided here; some may be removable.")


if __name__ == "__main__":
    main()
