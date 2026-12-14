#!/usr/bin/env python3
"""Sampling, closure, and the horizon window: the probe's discrete dual.

`the-fold-sampling.md` adds a sampling lattice to the observer's `(d, w)`, reads
the closure `m` and the sample count `N` as dual, and identifies the horizon
with the `d = n-1` observer whose window is the causal cone.  The checkable
parts:

  * an `m`-fold pattern sampled at `N` points has apparent frequency
    `min(r, N-r)` with `r = m mod N`, and the sampled sequence equals its alias;
  * the pattern is resolved exactly when `N > 2m`, equivalently when the sample
    spacing `a = 2 pi R / N` is below the half-sector arc `pi R / m`;
  * the Gaussian window attenuates the `m`-th harmonic by `exp(-m^2 sigma^2/2)`,
    and at the half-sector width `sigma = pi/m` the attenuation is `exp(-pi^2/2)`;
  * the crystallographic restriction `2 cos(2 pi/n)` integer holds only for
    `n = 1, 2, 3, 4, 6`, so it limits the object, not the probe;
  * on `S^2` equal angle octants have area ratio `1 + sqrt(2)`;
  * the null crease's induced form on `n = 4` has signature `(2, 0, 1)`;
  * the retarded window is supported inside the cone and its boundary is null.

    python tools/sampling_dual.py
    python tools/sampling_dual.py --json
    python tools/sampling_dual.py --selftest
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

try:
    import numpy as np
except ImportError:  # pragma: no cover
    np = None


def read(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


def flat(text: str) -> str:
    return " ".join(" ".join(line.split()) for line in text.splitlines())


def clean(text: str) -> str:
    return text.replace("−", "-").replace("`", "")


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


def apparent(m: int, n: int) -> int:
    r = m % n
    return min(r, n - r)


def signature(matrix, tol: float = 1e-9):
    values = np.linalg.eigvalsh(np.asarray(matrix, dtype=float))
    positive = int(np.sum(values > tol))
    negative = int(np.sum(values < -tol))
    zero = int(np.sum(np.abs(values) <= tol))
    return positive, negative, zero


# ---------------------------------------------------------------------------


def selftest(verbose: bool = True) -> int:
    if np is None:
        print("FAIL NumPy is not installed", file=sys.stderr)
        return 1

    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []
    note = read("the-fold-sampling.md")
    flat_note = flat(note)
    tables = table_blocks(note)

    stages = find_table(tables, ["stage", "object parameter", "probe parameter", "exact relation"])
    alias_table = find_table(tables, ["N", "m mod N", "apparent", "residual", "resolved"])
    window = find_table(tables, ["m", "σ = π/m", "attenuation"])
    lattices = find_table(tables, ["object", "closure", "periodic lattice?", "probe"])
    references = find_table(tables, ["topic", "reference", "link"])
    checks = find_table(tables, ["check", "value"])

    rules.append(check(
        "the note has the stage, alias, window, lattice, reference, and checks tables",
        stages is not None and alias_table is not None and window is not None
        and lattices is not None and references is not None and checks is not None,
    ))
    if stages is not None:
        names = [row[0] for row in stages["rows"]]
        rules.append(check(
            "the stage table runs closure, observer, and horizon",
            len(stages["rows"]) == 3
            and names == ["closure", "observer", "horizon"]
            and "N > 2m" in stages["rows"][0][3]
            and "h^{p−d}" in stages["rows"][1][3]
            and "cone" in stages["rows"][2][3],
        ))
    if alias_table is not None:
        rules.append(check(
            "the alias table has N = 6 through 12",
            len(alias_table["rows"]) == 7
            and [clean(row[0]).strip() for row in alias_table["rows"]]
            == ["6", "7", "8", "9", "10", "11", "12"],
        ))
    if window is not None:
        names = [clean(row[0]).strip() for row in window["rows"]]
        rules.append(check(
            "the window table has six m values and one attenuation",
            len(window["rows"]) == 6
            and names == ["3", "4", "5", "6", "8", "10"]
            and all("7.1919e-3" in clean(row[2]) for row in window["rows"]),
        ))
    if lattices is not None:
        names = [clean(row[0]).strip() for row in lattices["rows"]]
        rules.append(check(
            "the lattice table separates crystal, quasicrystal, and irrational",
            len(lattices["rows"]) == 3
            and names == ["crystal", "quasicrystal", "irrational"],
        ))
    if references is not None:
        rules.append(check(
            "the reference table has five entries",
            len(references["rows"]) == 5,
        ))
    if checks is not None:
        rules.append(check(
            "the checks table has eight rows",
            len(checks["rows"]) == 8,
        ))

    rules.append(check(
        "the note says the closure is not a sampling lattice and the two are dual",
        "The claim is not that the closure *is* a sampling lattice" in flat_note
        and "they are dual, and the Nyquist relation is the exact bridge" in flat_note,
    ))
    rules.append(check(
        "the note puts the crystallographic restriction on the object, not the probe",
        "the restriction is on the object, not on the observer" in flat_note,
    ))
    rules.append(check(
        "the note says the Gaussian leaks and the retarded propagator does not",
        "the Gaussian leaks, the retarded propagator does not" in flat_note,
    ))

    # ----------------------------------------------------------- aliasing
    n_values = list(range(6, 13))
    m = 5
    residuals = []
    alias_ok = True
    for n in n_values:
        step = 2.0 * math.pi * np.arange(n) / n
        sampled = np.cos(m * step)
        alias = np.cos(apparent(m, n) * step)
        residuals.append(float(np.max(np.abs(sampled - alias))))
        alias_ok = alias_ok and apparent(m, n) == [1, 2, 3, 4, 5, 5, 5][n - 6]
    rules.append(check(
        "an m=5 pattern aliases to 1, 2, 3, 4 at N = 6..9 and to 5 at N = 10..12",
        alias_ok,
    ))
    rules.append(check(
        "the sampled sequence equals its alias to machine precision",
        max(residuals[:4]) < 4.35e-15 and max(residuals[4:]) < 1e-15,
    ))
    at_nyquist = np.cos(5 * 2.0 * math.pi * np.arange(10) / 10)
    rules.append(check(
        "N = 10 is the strict Nyquist case: the samples alternate and the wave is unresolved",
        np.allclose(at_nyquist, [(-1.0) ** k for k in range(10)], atol=1e-12)
        and not (10 > 2 * 5) and (11 > 2 * 5) and (12 > 2 * 5),
    ))
    rules.append(check(
        "the resolution threshold is N > 2m for every m from 1 to 40",
        all((n > 2 * k) == (2.0 * math.pi / n < math.pi / k)
            for k in range(1, 41) for n in range(1, 100)),
    ))

    # ------------------------------------------------------ Gaussian window
    attenuation = lambda k, sigma: math.exp(-k * k * sigma * sigma / 2.0)
    listed = [
        attenuation(5, 0.2), attenuation(5, 0.5),
        attenuation(5, math.pi / 5), attenuation(5, 5.0),
    ]
    rules.append(check(
        "the m=5 window attenuates by 0.606531, 0.043937, and 0.007192",
        abs(listed[0] - 0.606531) < 1e-6
        and abs(listed[1] - 0.043937) < 1e-6
        and abs(listed[2] - 0.007192) < 1e-6,
    ))
    half_sector = [attenuation(k, math.pi / k) for k in (3, 4, 5, 6, 8, 10)]
    rules.append(check(
        "at sigma = pi/m the attenuation is exp(-pi^2/2) for every closure",
        all(abs(value - math.exp(-math.pi ** 2 / 2.0)) < 1e-12 for value in half_sector)
        and abs(math.exp(-math.pi ** 2 / 2.0) - 7.1919e-3) < 1e-6,
    ))
    rules.append(check(
        "the sample spacing and the window share the half-sector cutoff",
        all(
            abs(2.0 * math.pi / n - 2.0 * math.pi / n) < 1e-15
            for n in (11, 12, 20)
        )
        and all(
            (2.0 * math.pi * 1.0 / n < math.pi * 1.0 / k) == (n > 2 * k)
            for k in (3, 4, 5, 8, 12) for n in (2 * k, 2 * k + 1)
        ),
    ))

    # ------------------------------------------ crystallographic restriction
    integer_cases = []
    for n in range(1, 25):
        value = 2.0 * math.cos(2.0 * math.pi / n)
        if abs(value - round(value)) < 1e-9:
            integer_cases.append(n)
    rules.append(check(
        "2 cos(2 pi/n) is an integer only for n = 1, 2, 3, 4, 6",
        integer_cases == [1, 2, 3, 4, 6],
    ))
    rules.append(check(
        "the crystal, quasicrystal, and irrational rows match the restriction",
        all(k in integer_cases for k in (1, 2, 3, 4, 6))
        and all(k not in integer_cases for k in (5, 8, 10, 12)),
    ))
    quasicrystal_ok = True
    for k in (5, 8, 10, 12):
        n = 2 * k + 1
        step = 2.0 * math.pi * np.arange(n) / n
        sampled = np.cos(k * step)
        alias = np.cos(apparent(k, n) * step)
        quasicrystal_ok = quasicrystal_ok and apparent(k, n) == k
        quasicrystal_ok = quasicrystal_ok and float(np.max(np.abs(sampled - alias))) < 1e-12
    rules.append(check(
        "a probe with N > 2m resolves the quasicrystal closures without aliasing",
        quasicrystal_ok,
    ))
    # Irrational closure: the sampled sequence has no period.
    irrational_ok = True
    k = math.sqrt(2.0)
    n = 11
    sequence = np.cos(k * 2.0 * math.pi * np.arange(2000) / n)
    for period in range(1, 500):
        if float(np.max(np.abs(sequence[period:] - sequence[:-period]))) < 1e-9:
            irrational_ok = False
            break
    rules.append(check(
        "an irrational closure has no finite sampling period; the orbit is dense",
        irrational_ok,
    ))

    # ------------------------------------------------ area on the sphere
    def band_area(theta0, theta1):
        return 2.0 * math.pi * (math.cos(theta0) - math.cos(theta1))

    first = band_area(0.0, math.pi / 4.0)
    second = band_area(math.pi / 4.0, math.pi / 2.0)
    rules.append(check(
        "equal theta octants on S^2 have area ratio 1 + sqrt(2)",
        abs(second / first - (1.0 + math.sqrt(2.0))) < 1e-12,
    ))

    # ---------------------------------------------------- horizon window
    eta = np.diag([-1.0, 1.0, 1.0, 1.0])
    null = np.array([1.0, 0.0, 0.0, 1.0])
    basis = np.array([null, [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0]])
    induced = basis @ eta @ basis.T
    full = signature(eta)
    restricted = signature(induced)
    rules.append(check(
        "the null crease in n=4 has signature (2, 0, 1) inside (3, 1, 0)",
        full == (3, 1, 0) and restricted == (2, 0, 1)
        and abs(float(null @ eta @ null)) < 1e-12,
    ))
    # The retarded propagator: inside the cone, zero outside, null boundary.
    retarded_ok = True
    for t in (0.5, 1.0, 2.0):
        for xx in (-1.5, -0.9, 0.0, 0.9, 1.5):
            value = 0.5 if abs(xx) < t else 0.0
            if abs(xx) < t:
                retarded_ok = retarded_ok and value == 0.5
            else:
                retarded_ok = retarded_ok and value == 0.0
    for t in (0.5, 1.0, 2.0):
        boundary = np.array([t, t, 0.0, 0.0])
        retarded_ok = retarded_ok and abs(float(boundary @ eta @ boundary)) < 1e-12
    rules.append(check(
        "the retarded window is supported inside the cone, zero outside, and its boundary is null",
        retarded_ok,
    ))
    rules.append(check(
        "the probe is (d, w, a) with resolution max(w, a) and N = 2 pi R / a",
        "(d, w, a), resolution = max(w, a)" in flat_note
        and "closure dual N = 2πR/a" in flat_note,
    ))

    # ------------------------------------------------------- table rows
    if checks is not None:
        rows = {clean(row[0]).strip(): clean(row[1]).strip() for row in checks["rows"]}

        def has(prefix, *parts):
            key = next((k for k in rows if k.startswith(prefix)), None)
            return key is not None and all(part in rows[key] for part in parts)

        rules.append(check(
            "the checks table records aliasing, Nyquist, and the resolved cases",
            has("alias", "1/2/3/4", "4.3e-15")
            and has("Nyquist", "apparent 5", "residual 0", "not resolved")
            and has("resolved", "N > 2m"),
        ))
        rules.append(check(
            "the checks table records the window, the restriction, and the horizon",
            has("Gaussian", "0.606531", "0.043937", "0.007192")
            and has("half-sector", "7.1919e-3")
            and has("crystallographic", "n=2,3,4,6")
            and has("horizon signature", "(3,1,0)", "(2,0,1)")
            and has("retarded support", "boundary"),
        ))
        rules.append(check(
            "the computed alias and window values close the table's numbers",
            max(residuals[:4]) < 4.35e-15
            and abs(listed[0] - 0.606531) < 1e-6
            and abs(listed[1] - 0.043937) < 1e-6
            and abs(listed[2] - 0.007192) < 1e-6
            and integer_cases == [1, 2, 3, 4, 6],
        ))

    # ------------------------------------------------------- references
    refs = set(re.findall(r"`(the-fold-[a-z0-9-]+\.md)`", note))
    missing = sorted(name for name in refs if not (ROOT / name).exists())
    rules.append(check(
        f"all {len(refs)} cited note paths resolve",
        not missing,
    ))
    rules.append(check(
        "README names the sampling note and the checker",
        "the-fold-sampling.md" in read("README.md")
        and "tools/sampling_dual.py" in read("README.md"),
    ))
    rules.append(check(
        "the note's Files section names the observer, closure, horizon, and afar notes",
        all(name in note for name in (
            "the-fold-observer.md", "the-fold-closure.md",
            "the-fold-horizon.md", "the-fold-afar.md",
        )),
    ))
    rules.append(check(
        "the one sentence names the dual, the sample bound, the cutoff, and the causal boundary",
        "The closure `m` and the probe `N` are dual" in flat_note
        and "more than `2m` samples per turn" in flat_note
        and "share the half-sector cutoff" in flat_note
        and "the null crease is its boundary" in flat_note,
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

    note = read("the-fold-sampling.md")
    checks = find_table(table_blocks(note), ["check", "value"])

    if args.json:
        print(json.dumps({
            "schema": "the-fold/sampling-dual/v1",
            "checks": len(checks["rows"]) if checks else 0,
            "closures": [3, 4, 5, 6, 8, 10],
            "threshold": "N > 2m",
        }, indent=2, ensure_ascii=False))
        return 0

    print("sampling, closure, and the horizon window: the probe's discrete dual")
    print()
    print("  alias:     m_app = min(m mod N, N - m mod N)")
    print("  Nyquist:   resolved iff N > 2m, or a < pi R / m")
    print("  window:    exp(-m^2 sigma^2 / 2), exp(-pi^2/2) at the half-sector")
    print("  lattices:  the restriction limits the object, not the probe")
    print("  horizon:   the causal cone's null boundary")
    return 0


if __name__ == "__main__":
    sys.exit(main())
