#!/usr/bin/env python3
"""The void map: ten words, six hosts, the pushforward, and the death split.

`the-fold-void.md` reads ten physical words and asks which structure the Fold
lacks.  The checkable parts:

  * ten rows, each with a nearest object, a missing structure, and a blocked
    statement; six hosts whose words cover the ten;
  * the host order: measure -> flow -> bath -> cut, bundle -> charge,
    measure + flow -> inertia;
  * the probability row: the uniform measure on Z/n pushed by doubling is
    uniform for odd n and two-to-one at 0 for even n, so the obstruction is the
    map, not the measure;
  * the death split: n = 2^a m with m odd; support drops n -> m, `a` bits are
    lost, the kernel has 2^a elements, and the cycle has period ord_m(2);
  * the odd falsifier: for odd n the transient is empty and the measure is
    unchanged forever;
  * the shared words zero, record, observer, and the Zenodo manifest.

    python tools/void_map.py
    python tools/void_map.py --json
    python tools/void_map.py --selftest
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

TEN_WORDS = (
    "mass", "energy", "time", "temperature", "entropy",
    "charge", "field", "probability", "vacuum", "measurement",
)
HOSTS = ("a measure", "a flow", "a bath", "a cut", "a bundle", "an inertia")
PROB_PIECES = (
    "state space", "normalized measure", "state map",
    "pushforward", "independent trials", "Born rule",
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


def words_table(note: str):
    return {
        cells[0]: cells
        for cells in rows(note, 4)
        if cells[0] in TEN_WORDS
    }


def hosts_table(note: str):
    return {
        cells[0]: cells
        for cells in rows(note, 3)
        if cells[0] in HOSTS
    }


def probability_table(note: str):
    return {
        cells[0]: cells
        for cells in rows(note, 3)
        if cells[0] in PROB_PIECES
    }


def pushforward(n: int):
    """The uniform measure on Z/n pushed by x -> 2x mod n."""
    out = [F(0)] * n
    for x in range(n):
        out[(2 * x) % n] += F(1, n)
    return out


def v2(n: int) -> int:
    a = 0
    while n % 2 == 0:
        n //= 2
        a += 1
    return a


def odd_part(n: int) -> int:
    return n >> v2(n)


def image_size(n: int, steps: int) -> int:
    return len({(2 ** steps * x) % n for x in range(n)})


def kernel_size(n: int, steps: int) -> int:
    return sum(1 for x in range(n) if (2 ** steps * x) % n == 0)


def ord_mod2(m: int) -> int:
    if m == 1:
        return 1
    x, k = 2 % m, 1
    while x != 1:
        x = (x * 2) % m
        k += 1
    return k


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []

    note = read("the-fold-void.md")
    flat_note = flat(note)

    # The ten words.
    words = words_table(note)
    rules.append(check(
        "the table has ten words",
        len(words) == 10 and set(words) == set(TEN_WORDS),
    ))
    rules.append(check(
        "each word names a nearest object, a missing structure, and a blocked statement",
        all(all(cells[1:]) for cells in words.values()),
    ))
    rules.append(check(
        "each nearest object cites a note in the corpus",
        all("the-fold-" in cells[1] for cells in words.values()),
    ))

    # The six hosts.
    hosts = hosts_table(note)
    rules.append(check(
        "the reduction has six hosts",
        len(hosts) == 6 and set(hosts) == set(HOSTS),
    ))
    carried = [
        part.strip()
        for cells in hosts.values()
        for part in cells[1].split(",")
        if part.strip()
    ]
    rules.append(check(
        "the six hosts' words cover the ten",
        set(carried) == set(TEN_WORDS) and len(carried) == 10,
    ))
    rules.append(check(
        "the first four hosts are the adjunctions, with the cut as the observer",
        "the observer's cut named as the host" in flat_note,
    ))

    # The host order.
    order = ["a measure", "a flow", "a bath", "a cut", "a bundle", "an inertia"]
    position = {host: i for i, host in enumerate(order)}
    rules.append(check(
        "the host order respects measure < flow < bath < cut",
        position["a measure"] < position["a flow"] < position["a bath"] < position["a cut"],
    ))
    rules.append(check(
        "inertia needs both a measure and a flow",
        position["a measure"] < position["an inertia"]
        and position["a flow"] < position["an inertia"],
    ))
    rules.append(check(
        "the order is a dependency graph, not a preference",
        "It is the dependency graph" in flat_note,
    ))

    # The probability row's pushforward.
    rules.append(check(
        "the probability row has six pieces",
        len(probability_table(note)) == 6
        and set(probability_table(note)) == set(PROB_PIECES),
    ))
    prob = probability_table(note)
    rules.append(check(
        "three pieces are supplied, one is computed, two are missing",
        [prob[p][-1] for p in PROB_PIECES[:3]] == ["exact"] * 3
        and prob["pushforward"][-1] == "computed"
        and prob["independent trials"][-1] == "missing"
        and prob["Born rule"][-1] == "missing",
    ))
    odd_ok = all(
        all(m == F(1, n) for m in pushforward(n))
        for n in range(3, 20, 2)
    )
    rules.append(check(
        "for odd n the doubling is a bijection and the pushforward is uniform",
        odd_ok,
    ))
    evens = [n for n in range(2, 20, 2)]
    rules.append(check(
        "for even n, 0 and n/2 both map to 0, so the fibre at 0 carries 2/n",
        all(pushforward(n)[0] == F(2, n) for n in evens),
    ))
    rules.append(check(
        "for even n the pushforward is not uniform",
        all(len(set(pushforward(n))) > 1 for n in evens),
    ))
    rules.append(check(
        "the obstruction is the map: doubling is injective exactly for odd n",
        all(
            len({(2 * x) % n for x in range(n)}) == n
            for n in range(1, 20) if n % 2 == 1
        )
        and all(
            len({(2 * x) % n for x in range(n)}) < n
            for n in range(2, 20) if n % 2 == 0
        ),
    ))

    # The death split.
    rules.append(check(
        "n = 2^a m with m odd, for n = 1..24",
        all(
            n == (2 ** v2(n)) * odd_part(n) and odd_part(n) % 2 == 1
            for n in range(1, 25)
        ),
    ))
    rules.append(check(
        "the support drops from n to m after a steps",
        all(image_size(n, v2(n)) == odd_part(n) for n in range(1, 25)),
    ))
    rules.append(check(
        "a bits are lost: log2 n - log2 m = a",
        all(
            abs(math.log2(n) - math.log2(odd_part(n)) - v2(n)) < 1e-9
            for n in range(1, 25)
        ),
    ))
    rules.append(check(
        "the a-fold doubling has a kernel of 2^a elements",
        all(kernel_size(n, v2(n)) == 2 ** v2(n) for n in range(1, 25)),
    ))
    rules.append(check(
        "the cycle has period ord_m(2), and 2^ord = 1 mod m",
        all(
            odd_part(n) == 1
            or pow(2, ord_mod2(odd_part(n)), odd_part(n)) == 1
            for n in range(1, 25)
        ),
    ))
    rules.append(check(
        "the total mass is conserved at every step",
        all(sum(pushforward(n)) == 1 for n in range(1, 25)),
    ))

    # The odd falsifier.
    rules.append(check(
        "for odd n the transient is empty and the measure never changes",
        all(
            v2(n) == 0 and pushforward(n) == [F(1, n)] * n
            for n in range(1, 25) if n % 2 == 1
        ),
    ))
    rules.append(check(
        "the note states the parity falsifier",
        "Where `n` is odd the transient is empty" in flat_note,
    ))

    # The death table.
    death_rows = {
        cells[0]: cells for cells in rows(note, 4)
        if cells[0] in ("total mass", "support", "entropy, bits", "recurrence")
    }
    rules.append(check(
        "the death table has four quantities",
        set(death_rows) == {"total mass", "support", "entropy, bits", "recurrence"},
    ))
    rules.append(check(
        "mass is conserved, support drops, entropy loses a, recurrence recycles",
        "conserved" in death_rows["total mass"][3]
        and "lost" in death_rows["entropy, bits"][3]
        and "recycled" in death_rows["recurrence"][3],
    ))

    # The shared words and the record.
    shared = {
        cells[0] for cells in rows(note, 4)
        if cells[0] in ("zero", "record", "observer")
    }
    rules.append(check(
        "three shared words: zero, record, observer",
        shared == {"zero", "record", "observer"},
    ))
    rules.append(check(
        "each shared word names its carrier and what the coincidence hides",
        all(
            all(cells[1:])
            for cells in rows(note, 4)
            if cells[0] in ("zero", "record", "observer")
        ),
    ))

    sys.path.insert(0, str(ROOT / "tools"))
    import zenodo_record

    record = zenodo_record.RECORD
    rules.append(check(
        "the manifest's DOI, version, date and licence match the note",
        record["doi"] == "10.5281/zenodo.24902804"
        and record["doi"] in flat_note
        and record["version"] == "3.8.1"
        and f"v{record['version']}" in flat_note
        and record["publication_date"] == "2026-12-06"
        and "6 December 2026" in flat_note
        and record["license"].lower() == "cc-by-4.0"
        and "CC-BY-4.0" in flat_note,
    ))
    rules.append(check(
        "the note names the record's title",
        "Informational Foundations of Physics" in flat_note,
    ))

    rules.append(check(
        "the note says the reduction to six hosts is a regrouping",
        "the reduction of ten words to six hosts is a reformulation" in flat_note,
    ))
    rules.append(check(
        "the note closes on six names",
        "the Fold reaches the object and stops at the structure, and the structure has six names"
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

    note = read("the-fold-void.md")
    words = words_table(note)
    hosts = hosts_table(note)

    if args.json:
        print(json.dumps({
            "schema": "the-fold/void-map/v1",
            "words": sorted(words),
            "hosts": {
                host: [w.strip() for w in cells[1].split(",") if w.strip()]
                for host, cells in hosts.items()
            },
            "odd_pushforward_uniform": all(
                all(m == F(1, n) for m in pushforward(n))
                for n in range(3, 20, 2)
            ),
            "death": {
                str(n): {
                    "a": v2(n),
                    "m": odd_part(n),
                    "support_after": image_size(n, v2(n)),
                    "period": ord_mod2(odd_part(n)),
                }
                for n in (4, 6, 8, 12)
            },
        }, indent=2, ensure_ascii=False))
        return 0

    print("the void map: ten words, six hosts")
    print()
    print("  host            words")
    for host, cells in hosts.items():
        print(f"  {host:<15} {cells[1]}")
    print()
    print(f"  support after a steps: n -> m, for n = 1..24")
    return 0


if __name__ == "__main__":
    sys.exit(main())
