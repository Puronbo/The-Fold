#!/usr/bin/env python3
"""Structural checks for the Fold corpus.

Run from the repository root:

    python check.py

Checks, in order:

1. exactly nine HTML models;
2. the paper is six pages;
3. every Markdown note is listed in the README contents;
4. every relative link and backticked filename resolves;
5. every Markdown table has a consistent column count;
6. the docs and Python lints in `fold_lint.py`;
7. the zone map quoted in the README matches the one computed from the notes.

Exit status is 1 if any check fails.
"""

from __future__ import annotations

import re
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HTML_EXPECTED = 9
PDF_PAGES_EXPECTED = 6

failures: list[str] = []
notes: list[str] = []


def fail(message: str) -> None:
    failures.append(message)


def ok(message: str) -> None:
    notes.append(message)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


# ---------------------------------------------------------------- HTML count

html_files = sorted(ROOT.glob("*.html"))
if len(html_files) != HTML_EXPECTED:
    fail(f"HTML models: expected {HTML_EXPECTED}, found {len(html_files)}")
else:
    ok(f"HTML models: {len(html_files)}")


# ---------------------------------------------------------------- PDF pages

def pdf_page_count(path: Path) -> int | None:
    try:
        from pypdf import PdfReader  # type: ignore

        return len(PdfReader(str(path)).pages)
    except Exception:
        pass
    try:
        from PyPDF2 import PdfReader  # type: ignore

        return len(PdfReader(str(path)).pages)
    except Exception:
        pass
    try:
        raw = path.read_bytes()
    except OSError:
        return None
    # Most PDFs store page dictionaries in compressed object streams, so a
    # byte scan of the raw file finds nothing.  Inflate each FlateDecode
    # stream and count the page objects there as well.
    pattern = re.compile(rb"/Type\s*/Page(?![s])")
    total = len(pattern.findall(raw))
    for match in re.finditer(rb"stream\r?\n", raw):
        start = match.end()
        end = raw.find(b"endstream", start)
        if end < 0:
            continue
        payload = raw[start:end].rstrip(b"\r\n")
        try:
            total += len(pattern.findall(zlib.decompress(payload)))
        except zlib.error:
            continue
    return total or None


pdf = ROOT / "the-fold.pdf"
if not pdf.exists():
    fail("the-fold.pdf: missing")
else:
    pages = pdf_page_count(pdf)
    if pages is None:
        fail("the-fold.pdf: could not determine page count")
    elif pages != PDF_PAGES_EXPECTED:
        fail(f"the-fold.pdf: expected {PDF_PAGES_EXPECTED} pages, found {pages}")
    else:
        ok(f"paper: {pages} pages")


# ---------------------------------------------------------------- README index

readme = ROOT / "README.md"
readme_text = read_text(readme) if readme.exists() else ""
md_files = sorted(p for p in ROOT.glob("*.md") if p.name != "README.md")

for path in md_files:
    if f"`{path.name}`" not in readme_text:
        fail(f"README contents: `{path.name}` is not listed")

ok(f"Markdown notes: {len(md_files)} checked against the README")


# ---------------------------------------------------------------- links

LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
BACKTICK_RE = re.compile(r"`([A-Za-z0-9._-]+\.(?:md|html|pdf|tex|py))`")


def check_links(path: Path) -> None:
    text = read_text(path)
    for raw in LINK_RE.findall(text):
        target = raw.strip().strip("<>").split("#", 1)[0].split(" ", 1)[0]
        if not target or "://" in target or target.startswith(("mailto:", "#")):
            continue
        if not target.lower().endswith((".md", ".html", ".pdf", ".tex")):
            continue
        if not (path.parent / target).exists():
            fail(f"{path.name}: link target not found: {target}")
    for name in BACKTICK_RE.findall(text):
        if not (path.parent / name).exists():
            fail(f"{path.name}: backticked file not found: {name}")


for path in [readme, *md_files]:
    check_links(path)

ok("links: checked")


# ---------------------------------------------------------------- tables

FENCE = re.compile(r"^\s*(```|~~~)")


def split_cells(line: str) -> list[str]:
    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|"):
        text = text[:-1]
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", text)]


def is_separator(cells: list[str]) -> bool:
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells)


def check_tables(path: Path) -> None:
    lines = read_text(path).splitlines()
    in_fence = False
    block: list[tuple[int, str]] = []
    start = 0

    def flush() -> None:
        nonlocal block
        if not block:
            return
        header = split_cells(block[0][1])
        if len(block) < 2 or not is_separator(split_cells(block[1][1])):
            fail(f"{path.name}:{block[0][0]}: table has no separator row")
            block = []
            return
        for lineno, line in block[2:]:
            row = split_cells(line)
            if len(row) != len(header):
                fail(
                    f"{path.name}:{lineno}: table row has {len(row)} cells, "
                    f"header has {len(header)}"
                )
        block = []

    for index, line in enumerate(lines, start=1):
        if FENCE.match(line):
            flush()
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if line.lstrip().startswith("|"):
            if not block:
                start = index
            block.append((index, line))
        else:
            flush()
    flush()


for path in [readme, *md_files]:
    check_tables(path)

ok("tables: checked")


# ---------------------------------------------------------------- lints

try:
    import fold_lint

    lint_findings = fold_lint.run_docs(fold_lint.default_docs())
    lint_findings += fold_lint.run_approx(fold_lint.default_approx())
    lint_errors = [f for f in lint_findings if f.severity == "error"]
    for finding in lint_errors:
        fail(
            f"lint {finding.path}:{finding.line}: "
            f"[{finding.code}] {finding.message}"
        )
    ok(
        f"lint: {len(lint_errors)} error(s), "
        f"{len(lint_findings) - len(lint_errors)} warning(s)"
    )
except Exception as exc:  # a broken linter should still report
    fail(f"lint: could not run fold_lint: {exc}")


# ------------------------------------------------------- README zone map

ZONE_ROW_RE = re.compile(
    r"^\s*(exact|reformulation|rhyme|false friend|the absence|"
    r"without tables|no zone language|total|legend[^\d]*)\s+(\d+)"
)
MARK_ROW_RE = re.compile(r"^\s*([a-zA-Z']+)\s+(\d+)")


def quoted_zone_map() -> tuple[dict[str, int], dict[str, int], dict[str, int]]:
    """Read the blocks quoted in the README's Checks section."""
    table: dict[str, int] = {}
    prose: dict[str, int] = {}
    marks: dict[str, int] = {}
    bucket: dict[str, int] | None = None
    inside = False
    for line in read_text(readme).splitlines():
        if line.lstrip().startswith("```"):
            inside = not inside
            bucket = None  # each fenced block starts with no bucket
            continue
        if not inside:
            continue
        if "prose attributions" in line:
            bucket = prose
            continue
        if "status markers" in line:
            bucket = marks
            continue
        if bucket is None:
            if line.lstrip().startswith("zone map"):
                bucket = table
            continue
        match = ZONE_ROW_RE.match(line)
        if match:
            key = (
                "legend"
                if match.group(1).startswith("legend")
                else match.group(1).strip()
            )
            bucket[key] = int(match.group(2))
            continue
        if bucket is marks:
            match = MARK_ROW_RE.match(line)
            if match:
                bucket[match.group(1).strip()] = int(match.group(2))
    return table, prose, marks


try:
    import fold_lint as _zones

    docs = _zones.default_docs()
    maps = _zones.zone_counts(docs)
    table_totals: dict[str, int] = {}
    prose_totals: dict[str, int] = {}
    legend_total = 0
    tagged = 0
    for zmap in maps.values():
        tagged += 1 if zmap.claims else 0
        legend_total += sum(zmap.legend.values())
        for zone, count in zmap.claims.items():
            table_totals[zone] = table_totals.get(zone, 0) + count
        for zone, count in zmap.prose.items():
            prose_totals[zone] = prose_totals.get(zone, 0) + count

    expected_table = dict(table_totals)
    expected_table["without tables"] = len(docs) - tagged
    expected_table["legend"] = legend_total
    expected_prose = dict(prose_totals)
    expected_prose["total"] = sum(prose_totals.values())
    mark_files = sum(1 for zmap in maps.values() if zmap.marks)
    mark_total = sum(zmap.marks for zmap in maps.values())
    expected_marks = {"total": mark_total}
    objects = _zones.marker_objects(docs)
    named = [(obj, n) for obj, n in objects.items() if n >= 2]
    for obj, n in named:
        expected_marks[obj] = n
    other = mark_total - sum(n for _, n in named)
    if other:
        expected_marks["other"] = other
    silent = sum(1 for zmap in maps.values() if not (zmap.claims or zmap.prose or zmap.marks))
    if silent:
        expected_marks["no zone language"] = silent

    quoted_table, quoted_prose, quoted_marks = quoted_zone_map()
    before = len(failures)
    for label, expected, quoted in (
        ("table", expected_table, quoted_table),
        ("prose", expected_prose, quoted_prose),
        ("marks", expected_marks, quoted_marks),
    ):
        if not quoted:
            if expected:
                fail(f"README zone map: no {label} block found in the Checks section")
            continue
        for key in sorted(set(expected) | set(quoted)):
            if expected.get(key) != quoted.get(key):
                fail(
                    f"README zone map: {label} '{key}' says {quoted.get(key)}, "
                    f"computed {expected.get(key)}"
                )
    if len(failures) == before:
        ok("README zone map: quoted counts match")
except Exception as exc:
    fail(f"README zone map: could not check: {exc}")


# ---------------------------------------------------------------- seams

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import seam_audit

    seam = seam_audit.audit()
    for message in seam.errors:
        fail(message)
    if not seam.errors:
        ok(
            f"seams: {len(seam.entries)} patches "
            f"({seam.frozen} frozen, {seam.hypothesis} hypothesis, {seam.open} open)"
        )
    if seam_audit.selftest(verbose=False) != 0:
        fail("seams: the auditor's own selftest failed")
    else:
        ok("seams: auditor selftest")

except Exception as exc:
    fail(f"seams: could not run seam_audit: {exc}")

try:
    import seam_build

    plan_errors = seam_build.check()
    for message in plan_errors:
        fail(f"build plan: {message}")
    if not plan_errors:
        ok("build plan: generated plan matches the ledger")
    if seam_build.selftest(verbose=False) != 0:
        fail("build plan: the scheduler's own selftest failed")
    else:
        ok("build plan: scheduler selftest")
except Exception as exc:
    fail(f"build plan: could not run seam_build: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import first_steps

    if first_steps.selftest(verbose=False) != 0:
        fail("first steps: the probability selftest failed")
    else:
        ok("first steps: exact doubling pushforwards")
except Exception as exc:
    fail(f"first steps: could not run first_steps: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import signature_ladder

    if signature_ladder.selftest(verbose=False) != 0:
        fail("signature ladder: the inertia selftest failed")
    else:
        ok("signature ladder: exact inertia of the four operators")
except Exception as exc:
    fail(f"signature ladder: could not run signature_ladder: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import height_law

    if height_law.selftest(verbose=False) != 0:
        fail("height law: the exponent selftest failed")
    else:
        ok("height law: exponents, limits, and the 60-degree cone")
except Exception as exc:
    fail(f"height law: could not run height_law: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import closure_ladder

    if closure_ladder.selftest(verbose=False) != 0:
        fail("closure ladder: the closure selftest failed")
    else:
        ok("closure ladder: integer rotations and the five lattice survivors")
except Exception as exc:
    fail(f"closure ladder: could not run closure_ladder: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import horizon_columns

    if horizon_columns.selftest(verbose=False) != 0:
        fail("horizon columns: the horizon selftest failed")
    else:
        ok("horizon columns: exponents and the fixed-mass values")
except Exception as exc:
    fail(f"horizon columns: could not run horizon_columns: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import area_measure

    if area_measure.selftest(verbose=False) != 0:
        fail("area measure: the area selftest failed")
    else:
        ok("area measure: null rank, mode exponent, and Bekenstein saturation")
except Exception as exc:
    fail(f"area measure: could not run area_measure: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import loop_period

    if loop_period.selftest(verbose=False) != 0:
        fail("loop period: the loop selftest failed")
    else:
        ok("loop period: the winding, the real scale, and the twist")
except Exception as exc:
    fail(f"loop period: could not run loop_period: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import midpoint_law

    if midpoint_law.selftest(verbose=False) != 0:
        fail("midpoint law: the midpoint selftest failed")
    else:
        ok("midpoint law: the identity, the collapse, and the crease")
except Exception as exc:
    fail(f"midpoint law: could not run midpoint_law: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import division_law

    if division_law.selftest(verbose=False) != 0:
        fail("division law: the division selftest failed")
    else:
        ok("division law: the ownership, the pairing, and the two evolutions")
except Exception as exc:
    fail(f"division law: could not run division_law: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import invariant_ring

    if invariant_ring.selftest(verbose=False) != 0:
        fail("invariant ring: the invariants selftest failed")
    else:
        ok("invariant ring: the orbit meeting point, the ring, and the cross-ratio")
except Exception as exc:
    fail(f"invariant ring: could not run invariant_ring: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import cone_range

    if cone_range.selftest(verbose=False) != 0:
        fail("cone range: the cone selftest failed")
    else:
        ok("cone range: the formulas, the chart, the overlap, and the fold group")
except Exception as exc:
    fail(f"cone range: could not run cone_range: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import hexagon_gap

    if hexagon_gap.selftest(verbose=False) != 0:
        fail("hexagon gap: the hexagon selftest failed")
    else:
        ok("hexagon gap: the dihedral group, the defect, and the Dirac spectrum")
except Exception as exc:
    fail(f"hexagon gap: could not run hexagon_gap: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import initial_parameters

    if initial_parameters.selftest(verbose=False) != 0:
        fail("initial parameters: the root selftest failed")
    else:
        ok("initial parameters: dimension, datum, and scale")
except Exception as exc:
    fail(f"initial parameters: could not run initial_parameters: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import sign_table

    if sign_table.selftest(verbose=False) != 0:
        fail("sign table: the sign selftest failed")
    else:
        ok("sign table: the characters, the kernels, the gap, and w1")
except Exception as exc:
    fail(f"sign table: could not run sign_table: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import integer_bend

    if integer_bend.selftest(verbose=False) != 0:
        fail("integer bend: the bent-line selftest failed")
    else:
        ok("integer bend: the creases, the clock, and the tent map")
except Exception as exc:
    fail(f"integer bend: could not run integer_bend: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import friction_ledger

    if friction_ledger.selftest(verbose=False) != 0:
        fail("friction ledger: the friction selftest failed")
    else:
        ok("friction ledger: the contact laws, the two ledgers, and the spin")
except Exception as exc:
    fail(f"friction ledger: could not run friction_ledger: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import crease_network

    if crease_network.selftest(verbose=False) != 0:
        fail("crease network: the network selftest failed")
    else:
        ok("crease network: the zeros, the hexagon, the splitting, and the sums")
except Exception as exc:
    fail(f"crease network: could not run crease_network: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import discriminant_ladder

    if discriminant_ladder.selftest(verbose=False) != 0:
        fail("discriminant ladder: the discriminant selftest failed")
    else:
        ok("discriminant ladder: the real/complex fibres, A_k, and the strata")
except Exception as exc:
    fail(f"discriminant ladder: could not run discriminant_ladder: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import realization_limits

    if realization_limits.selftest(verbose=False) != 0:
        fail("realization limits: the realization selftest failed")
    else:
        ok("realization limits: the measured table and the four ceilings")
except Exception as exc:
    fail(f"realization limits: could not run realization_limits: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import premise_gate

    if premise_gate.selftest(verbose=False) != 0:
        fail("premise gate: the gate selftest failed")
    else:
        ok("premise gate: the criterion, the type, the ledger, and the adjunctions")
except Exception as exc:
    fail(f"premise gate: could not run premise_gate: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import value_meters

    if value_meters.selftest(verbose=False) != 0:
        fail("value meters: the value selftest failed")
    else:
        ok("value meters: completeness, the seven meters, and the citation count")
except Exception as exc:
    fail(f"value meters: could not run value_meters: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import theorem_ledger

    if theorem_ledger.selftest(verbose=False) != 0:
        fail("theorem ledger: the ledger selftest failed")
    else:
        ok("theorem ledger: the twelve rows, the six that close, and the numbers")
except Exception as exc:
    fail(f"theorem ledger: could not run theorem_ledger: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import void_map

    if void_map.selftest(verbose=False) != 0:
        fail("void map: the void selftest failed")
    else:
        ok("void map: the ten words, the six hosts, and the death split")
except Exception as exc:
    fail(f"void map: could not run void_map: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import occlusion

    if occlusion.selftest(verbose=False) != 0:
        fail("occlusion: the occlusion selftest failed")
    else:
        ok("occlusion: the fold, the projection, the metric, and the twist")
except Exception as exc:
    fail(f"occlusion: could not run occlusion: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import zeta_crease

    if zeta_crease.selftest(verbose=False) != 0:
        fail("zeta crease: the zeta selftest failed")
    else:
        ok("zeta crease: the term, the fold, the zeros, and the formula")
except Exception as exc:
    fail(f"zeta crease: could not run zeta_crease: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import facet_count

    if facet_count.selftest(verbose=False) != 0:
        fail("facet count: the facet selftest failed")
    else:
        ok("facet count: the codimension of each zero")
except Exception as exc:
    fail(f"facet count: could not run facet_count: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import theta_fold

    if theta_fold.selftest(verbose=False) != 0:
        fail("theta fold: the theta selftest failed")
    else:
        ok("theta fold: the modular relation, the Mellin shadow, and the exponent 1/2")
except Exception as exc:
    fail(f"theta fold: could not run theta_fold: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import pipeline_zeros

    if pipeline_zeros.selftest(verbose=False) != 0:
        fail("pipeline zeros: the pipeline selftest failed")
    else:
        ok("pipeline zeros: the eight stages, five kinds, two gaps")
except Exception as exc:
    fail(f"pipeline zeros: could not run pipeline_zeros: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import problem_map

    if problem_map.selftest(verbose=False) != 0:
        fail("problem map: the map selftest failed")
    else:
        ok("problem map: the zones, the finite rows, and the hole field")
except Exception as exc:
    fail(f"problem map: could not run problem_map: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import categorical_map

    if categorical_map.selftest(verbose=False) != 0:
        fail("categorical map: the categorical selftest failed")
    else:
        ok("categorical map: the arrow category, Yoneda, duality, looping, and the Fold")
except Exception as exc:
    fail(f"categorical map: could not run categorical_map: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import composition_law

    if composition_law.selftest(verbose=False) != 0:
        fail("composition law: the composition selftest failed")
    else:
        ok("composition law: folds add, parameters multiply, and the two conditions")
except Exception as exc:
    fail(f"composition law: could not run composition_law: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import apex_map

    if apex_map.selftest(verbose=False) != 0:
        fail("apex map: the apex selftest failed")
    else:
        ok("apex map: the pencil, the cone family, the orbit, and the null cone")
except Exception as exc:
    fail(f"apex map: could not run apex_map: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import complexity_map

    if complexity_map.selftest(verbose=False) != 0:
        fail("complexity map: the complexity selftest failed")
    else:
        ok("complexity map: the projection, the ledgers, and the wall")
except Exception as exc:
    fail(f"complexity map: could not run complexity_map: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import crease_height

    if crease_height.selftest(verbose=False) != 0:
        fail("crease height: the crease-height selftest failed")
    else:
        ok("crease height: the affine crease, the two heights, and the stage table")
except Exception as exc:
    fail(f"crease height: could not run crease_height: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import afar_shadow

    if afar_shadow.selftest(verbose=False) != 0:
        fail("afar shadow: the afar selftest failed")
    else:
        ok("afar shadow: the V, the pleats, the singular line, and the projection")
except Exception as exc:
    fail(f"afar shadow: could not run afar_shadow: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import sampling_dual

    if sampling_dual.selftest(verbose=False) != 0:
        fail("sampling dual: the sampling selftest failed")
    else:
        ok("sampling dual: the alias, the Nyquist bound, the window, and the horizon")
except Exception as exc:
    fail(f"sampling dual: could not run sampling_dual: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import clock_law

    if clock_law.selftest(verbose=False) != 0:
        fail("clock law: the clock selftest failed")
    else:
        ok("clock law: surface gravity, the Euclidean period, and the k-law")
except Exception as exc:
    fail(f"clock law: could not run clock_law: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import orifice_cone

    if orifice_cone.selftest(verbose=False) != 0:
        fail("orifice cone: the orifice selftest failed")
    else:
        ok("orifice cone: the Euclidean cone, the tip, and the null horizon")
except Exception as exc:
    fail(f"orifice cone: could not run orifice_cone: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import unruh_thermometer

    if unruh_thermometer.selftest(verbose=False) != 0:
        fail("unruh thermometer: the unruh selftest failed")
    else:
        ok("unruh thermometer: acceleration, the Unruh period, and the equivalence split")
except Exception as exc:
    fail(f"unruh thermometer: could not run unruh_thermometer: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import wedge_entropy

    if wedge_entropy.selftest(verbose=False) != 0:
        fail("wedge entropy: the wedge selftest failed")
    else:
        ok("wedge entropy: the wedge, the modular flow, the area law, and the mode count")
except Exception as exc:
    fail(f"wedge entropy: could not run wedge_entropy: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import holographic_rt

    if holographic_rt.selftest(verbose=False) != 0:
        fail("holographic rt: the holography selftest failed")
    else:
        ok("holographic rt: the dimension count, the shared 1/4G_N, and the species scaling")
except Exception as exc:
    fail(f"holographic rt: could not run holographic_rt: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import wald_entropy

    if wald_entropy.selftest(verbose=False) != 0:
        fail("wald entropy: the wald selftest failed")
    else:
        ok("wald entropy: the Noether charge, the Einstein-Hilbert normalization, and f(R)")
except Exception as exc:
    fail(f"wald entropy: could not run wald_entropy: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import log_coefficient

    if log_coefficient.selftest(verbose=False) != 0:
        fail("log coefficient: the logarithm selftest failed")
    else:
        ok("log coefficient: the sign law, the scalar table, and the height")
except Exception as exc:
    fail(f"log coefficient: could not run log_coefficient: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import engineering_scale

    if engineering_scale.selftest(verbose=False) != 0:
        fail("engineering scale: the engineering selftest failed")
    else:
        ok("engineering scale: similitude, the square-cube law, and the closure")
except Exception as exc:
    fail(f"engineering scale: could not run engineering_scale: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import chart_loop

    if chart_loop.selftest(verbose=False) != 0:
        fail("chart loop: the chart selftest failed")
    else:
        ok("chart loop: the calendar, the chart, and the revision loop")
except Exception as exc:
    fail(f"chart loop: could not run chart_loop: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import seam_sheet

    if seam_sheet.selftest(verbose=False) != 0:
        fail("seam sheet: the seam sheet selftest failed")
    else:
        ok("seam sheet: the ledger's fields, root, evidence, and cover counts")
except Exception as exc:
    fail(f"seam sheet: could not run seam_sheet: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import zenodo_record

    if zenodo_record.selftest(verbose=False) != 0:
        fail("zenodo record: the manifest selftest failed")
    else:
        ok("zenodo record: manifest, boundaries, and citations")
except Exception as exc:
    fail(f"zenodo record: could not run zenodo_record: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import prime_afterimage

    if prime_afterimage.selftest(verbose=False) != 0:
        fail("prime afterimage: the afterimage selftest failed")
    else:
        ok("prime afterimage: the memory path, the afterimage, and the selector")
except Exception as exc:
    fail(f"prime afterimage: could not run prime_afterimage: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import char2_frobenius_closure

    if char2_frobenius_closure.selftest(verbose=False) != 0:
        fail("char2 frobenius closure: the candidate selftest failed")
    else:
        ok("char2 frobenius closure: the dimensions, the kernel, and the stated gaps")
except Exception as exc:
    fail(f"char2 frobenius closure: could not run char2_frobenius_closure: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import char2_second_frobenius

    if char2_second_frobenius.selftest(verbose=False) != 0:
        fail("char2 second frobenius: the construction selftest failed")
    else:
        ok("char2 second frobenius: the fourth powers, the kernel, and the open equality")
except Exception as exc:
    fail(f"char2 second frobenius: could not run char2_second_frobenius: {exc}")

try:
    sys.path.insert(0, str(ROOT / "tools"))
    import char2_hopf_ideal_length

    if char2_hopf_ideal_length.selftest(verbose=False) != 0:
        fail("char2 hopf ideal length: the ideal selftest failed")
    else:
        ok("char2 hopf ideal length: the fourth-power ideal and the candidate rank")
except Exception as exc:
    fail(f"char2 hopf ideal length: could not run char2_hopf_ideal_length: {exc}")


# ---------------------------------------------------------------- report

for message in notes:
    print(f"  ok   {message}")
for message in failures:
    print(f"  FAIL {message}")

if failures:
    print(f"\n{len(failures)} failure(s)")
    sys.exit(1)
print("\nall checks passed")
