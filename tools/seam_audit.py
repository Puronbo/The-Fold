#!/usr/bin/env python3
"""Audit, mine, and assemble the seam ledger.

The ledger is `tools/seams.md`: one fenced `seam` block per patch, with the
fields of `the-fold-seam.md`.  A patch is a note; `after` names the patch it
attaches to; `transition` is the sentence both sides accept.

    python tools/seam_audit.py                 # audit and report
    python tools/seam_audit.py --strict        # warnings are failures too
    python tools/seam_audit.py --closed        # fail while any seam is open
    python tools/seam_audit.py --json          # machine-readable report
    python tools/seam_audit.py --mine --force  # rebuild the draft ledger from the corpus
    python tools/seam_audit.py --assemble      # write tools/seam_cover.md
    python tools/seam_audit.py --selftest      # nine checks: valid, corrupt, split

Structural errors: a missing or unknown patch, a duplicate, a cycle, a dead
`after`, a frozen patch without evidence, a frozen patch whose falsifier is
still `OPEN`, a missing or stale assembled cover, or a note absent from the
ledger.  Open seams are reported, not failed; `--strict` keeps them visible
without pretending the book is closed.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEDGER = ROOT / "tools" / "seams.md"
COVER = ROOT / "tools" / "seam_cover.md"
ZONES = ("exact", "reformulation", "rhyme", "false friend")
STATUSES = ("frozen", "hypothesis", "open")
REQUIRED = ("patch", "page", "zone", "after", "transition", "evidence", "breaks-if", "status")
BLOCK = re.compile(r"```seam\s*\r?\n(.*?)```", re.DOTALL)
FIELD = re.compile(r"^([a-z][a-z-]*):[ \t]?(.*)$")
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


def is_open(value: str) -> bool:
    """True for the placeholder `OPEN: ...`, but not for a real sentence."""
    return bool(re.match(r"^OPEN\b", value.strip()))

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


@dataclass
class Entry:
    patch: str
    page: str = ""
    zone: str = ""
    after: str = "none"
    transition: str = ""
    evidence: str = "none"
    breaks_if: str = ""
    status: str = "open"
    line: int = 0

    @property
    def evidence_paths(self) -> list[str]:
        if self.evidence.strip().lower() in ("", "none"):
            return []
        paths: list[str] = []
        for part in self.evidence.split(","):
            cleaned = part.strip().strip("`").strip('"').replace("\\", "/")
            if cleaned.startswith("./"):
                cleaned = cleaned[2:]
            if cleaned:
                paths.append(cleaned)
        return paths


@dataclass
class Result:
    entries: list[Entry] = field(default_factory=list)
    order: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    roots: list[str] = field(default_factory=list)
    components: int = 0

    @property
    def frozen(self) -> int:
        return sum(1 for e in self.entries if e.status == "frozen")

    @property
    def hypothesis(self) -> int:
        return sum(1 for e in self.entries if e.status == "hypothesis")

    @property
    def open(self) -> int:
        return sum(1 for e in self.entries if e.status == "open")


# ------------------------------------------------------------------ parsing
def parse_ledger(text: str) -> tuple[list[Entry], list[str]]:
    entries: list[Entry] = []
    errors: list[str] = []
    for match in BLOCK.finditer(text):
        fields: dict[str, str] = {}
        last: str | None = None
        line = text[: match.start()].count("\n") + 2
        for raw in match.group(1).splitlines():
            if not raw.strip():
                continue
            found = FIELD.match(raw)
            if found:
                last = found.group(1).lower()
                fields[last] = found.group(2).strip()
            elif last:
                fields[last] = (fields[last] + " " + raw.strip()).strip()
        missing = [key for key in REQUIRED if key not in fields]
        if missing:
            errors.append(f"seam at line {line}: missing {', '.join(missing)}")
            continue
        unknown = sorted(set(fields) - set(REQUIRED))
        if unknown:
            errors.append(f"seam at line {line}: unknown field {', '.join(unknown)}")
            continue
        entries.append(
            Entry(
                patch=fields["patch"].strip().removesuffix(".md"),
                page=fields["page"].strip(),
                zone=fields["zone"].strip().lower(),
                after=fields["after"].strip().removesuffix(".md") or "none",
                transition=fields["transition"].strip(),
                evidence=fields["evidence"].strip(),
                breaks_if=fields["breaks-if"].strip(),
                status=fields["status"].strip().lower(),
                line=line,
            )
        )
    return entries, errors


# ------------------------------------------------------------------ corpus
def load_corpus() -> tuple[list[str], dict[str, str], dict[str, Path]]:
    """Return README order, page descriptions, and note paths."""
    readme = (ROOT / "README.md").read_text(encoding="utf-8", errors="replace")
    order: list[str] = []
    pages: dict[str, str] = {}
    section = ""
    for line in readme.splitlines():
        if line.startswith("## "):
            section = line[3:].strip().lower()
            continue
        if line.startswith("### "):
            section = line[4:].strip().lower()
            continue
        stripped = line.strip()
        if section == "research notes" and stripped.startswith("- `"):
            found = re.match(r"- `([^`]+)`\s*(?:-|\u2014)\s*(.*)", stripped)
            if found:
                name = found.group(1)
                order.append(name)
                pages[name] = clean_page(found.group(2))
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if len(cells) != 2:
            continue
        first, second = cells
        if section == "contents" and first.startswith("`") and first.endswith(".md`"):
            name = first.strip("`")
            order.append(name)
            pages[name] = clean_page(second)

    notes = {
        path.name: path
        for path in sorted(ROOT.glob("*.md"))
        if path.name != "README.md"
    }
    order = [name for name in order if name in notes]
    deduped: list[str] = []
    for name in order:
        if name not in deduped:
            deduped.append(name)
    order = deduped
    order += [name for name in sorted(notes) if name not in order]
    for name in notes:
        pages.setdefault(name, "")
    return order, pages, notes


def clean_page(text: str) -> str:
    text = text.strip()
    for prefix in (
        "follow-up note: ", "method note: ", "closing note: ",
        "formal core: ", "research note: ",
    ):
        if text.lower().startswith(prefix):
            text = text[len(prefix):]
    return text.rstrip(" .")


def zone_of(path: Path) -> str:
    try:
        import fold_lint

        zmap = fold_lint.zone_counts([path]).get(path.name)
    except Exception:
        return "unlabelled"
    if zmap is None:
        return "unlabelled"
    counts = Counter(zmap.claims) + Counter(zmap.prose)
    if not counts:
        return "unlabelled"
    best = max(counts.values())
    for zone in ZONES:
        if counts.get(zone) == best:
            return zone
    return "unlabelled"


def evidence_of(text: str) -> str:
    found: list[str] = []
    for raw in re.findall(r"`([^`\n]+)`", text):
        raw = raw.strip()
        if raw in found:
            continue
        if re.match(r"^(Fold/|tools/|tests/|agi/).+\.(lean|py|html)$", raw) and (ROOT / raw).exists():
            found.append(raw)
        elif re.match(r"^[A-Za-z0-9_-]+\.html$", raw) and (ROOT / raw).exists():
            found.append(raw)
        if len(found) == 3:
            break
    return ", ".join(found) if found else "none"


def transition_of(text: str, earlier: set[str], after: str) -> str | None:
    try:
        import fold_lint

        sentences = fold_lint.paragraph_sentences(text)
    except Exception:
        return None
    best: tuple[int, str] | None = None
    for _lineno, shown, _masked in sentences:
        targets = [Path(t.split("#")[0]).name for t in LINK.findall(shown)]
        targets += [t for t in re.findall(r"`([^`\n]+?\.md)`", shown)]
        targets = [t for t in targets if t in earlier]
        if not targets:
            continue
        sentence = LINK.sub(lambda m: m.group(0).split("]")[0].lstrip("["), shown)
        sentence = re.sub(r"\s+", " ", sentence).strip()
        if len(sentence) < 40 or re.match(r"^(see|cf\.|compare)\b", sentence, re.I):
            continue
        rank = 0 if after in targets else 1
        if best is None or rank < best[0]:
            best = (rank, sentence)
        if rank == 0:
            break
    if best is None:
        return None
    sentence = best[1]
    if len(sentence) > 300:
        cut = sentence.rfind(". ", 0, 300)
        if cut > 80:
            sentence = sentence[: cut + 1]
        else:
            space = sentence.rfind(" ", 0, 300)
            sentence = sentence[: space if space > 80 else 300].rstrip() + "..."
    return sentence if sentence[-1] in ".!?" else sentence + "."


def mine(target: Path = LEDGER) -> int:
    order, pages, notes = load_corpus()
    lines = [
        "# Seam ledger",
        "",
        "> Draft mined from the corpus by `python tools/seam_audit.py --mine`.",
        "> The `transition` of a frozen patch is a contract, not a citation: replace",
        "> the mined sentence before freezing, and give the patch a real `breaks-if`.",
        "",
    ]
    hypothesis = opened = 0
    for index, name in enumerate(order):
        path = notes[name]
        text = path.read_text(encoding="utf-8", errors="replace")
        after = order[index - 1] if index else "none"
        earlier = set(order[:index])
        transition = transition_of(text, earlier, after)
        evidence = evidence_of(text)
        zone = zone_of(path)
        status = "hypothesis" if transition else "open"
        if status == "hypothesis":
            hypothesis += 1
        else:
            opened += 1
        lines += [
            "```seam",
            f"patch: {name.removesuffix('.md')}",
            f"page: {pages.get(name) or 'OPEN: no page description in the README.'}",
            f"zone: {zone}",
            f"after: {after.removesuffix('.md') if after != 'none' else 'none'}",
            f"transition: {transition or 'OPEN: no sentence links this page to an earlier patch.'}",
            f"evidence: {evidence}",
            "breaks-if: OPEN: no counterexample registered.",
            f"status: {status}",
            "```",
            "",
        ]
    target.write_text("\n".join(lines), encoding="utf-8")
    print(f"mined {len(order)} patches -> {target}")
    print(f"  hypothesis {hypothesis}   open {opened}")
    if target.resolve() == LEDGER.resolve():
        print("  the assembled cover is now stale: run --assemble")
    return 0


# ------------------------------------------------------------------ validation
def validate(entries: list[Entry], order: list[str], notes: dict[str, Path]) -> Result:
    result = Result(entries=entries)
    note_paths = {name.removesuffix(".md"): path for name, path in notes.items()}
    by_id: dict[str, Entry] = {}
    for entry in entries:
        if entry.patch in by_id:
            result.errors.append(f"duplicate patch: {entry.patch}")
        by_id[entry.patch] = entry
        if entry.patch not in note_paths:
            result.errors.append(f"patch is not a note: {entry.patch}")
        if entry.zone not in (*ZONES, "unlabelled"):
            result.errors.append(f"{entry.patch}: unknown zone {entry.zone!r}")
        if entry.status not in STATUSES:
            result.errors.append(f"{entry.patch}: unknown status {entry.status!r}")
        if not entry.page or is_open(entry.page):
            result.warnings.append(f"{entry.patch}: page is open")
        if entry.status == "frozen":
            if entry.evidence.strip().lower() in ("", "none"):
                result.errors.append(f"{entry.patch}: frozen without evidence")
            if not entry.page.strip() or is_open(entry.page):
                result.errors.append(f"{entry.patch}: frozen without a page")
            if not entry.transition.strip() or is_open(entry.transition):
                result.errors.append(f"{entry.patch}: frozen with an open transition")
            if not entry.breaks_if.strip() or is_open(entry.breaks_if):
                result.errors.append(f"{entry.patch}: frozen without a counterexample")
            if entry.zone not in ZONES:
                result.errors.append(f"{entry.patch}: frozen without a zone")
        elif entry.status == "hypothesis":
            if not entry.transition.strip() or is_open(entry.transition):
                result.errors.append(f"{entry.patch}: hypothesis with an open transition")
        for path in entry.evidence_paths:
            target = ROOT / path
            try:
                target.resolve().relative_to(ROOT.resolve())
            except (ValueError, OSError):
                result.errors.append(f"{entry.patch}: evidence outside the repository: {path}")
                continue
            if not target.exists():
                result.errors.append(f"{entry.patch}: evidence does not exist: {path}")

    for entry in entries:
        if entry.after != "none":
            if entry.after not in by_id:
                result.errors.append(f"{entry.patch}: after unknown patch {entry.after}")
            elif entry.after == entry.patch:
                result.errors.append(f"{entry.patch}: after itself")

    missing = [name for name in order if name.removesuffix(".md") not in by_id]
    for name in missing:
        result.errors.append(f"note absent from the ledger: {name}")

    # cycles and components
    safe: set[str] = set()
    reported: set[frozenset[str]] = set()
    for start in by_id:
        if start in safe:
            continue
        path: list[str] = []
        index: dict[str, int] = {}
        node = start
        while node in by_id and node not in safe:
            if node in index:
                cycle = path[index[node]:]
                key = frozenset(cycle)
                if key not in reported:
                    reported.add(key)
                    result.errors.append("cycle through " + " -> ".join(cycle + [node]))
                break
            index[node] = len(path)
            path.append(node)
            node = by_id[node].after
        else:
            safe.update(path)
            continue
        if node not in by_id:
            safe.update(path)

    children: dict[str, list[str]] = {}
    for entry in entries:
        children.setdefault(entry.after, []).append(entry.patch)
    order_index = {name.removesuffix(".md"): i for i, name in enumerate(order)}
    result.roots = sorted(children.get("none", []), key=lambda n: order_index.get(n, 10**6))
    seen: set[str] = set()

    def visit(start: str) -> None:
        stack = [start]
        while stack:
            name = stack.pop()
            if name in seen:
                continue
            seen.add(name)
            result.order.append(name)
            kids = sorted(children.get(name, []), key=lambda n: order_index.get(n, 10**6))
            stack.extend(reversed(kids))

    for root in result.roots:
        visit(root)
    result.components = len(result.roots)
    remaining = [name for name in by_id if name not in seen]
    while remaining:
        result.components += 1
        visit(remaining[0])
        remaining = [name for name in by_id if name not in seen]
    if result.components > 1:
        result.warnings.append(f"{result.components} disconnected components of the seam graph")
    if not result.roots:
        result.errors.append("no root patch (every patch has an `after`)")

    # zone agreement with the note's own labelling
    for entry in entries:
        if entry.status != "frozen" or entry.zone not in ZONES:
            continue
        path = note_paths.get(entry.patch)
        if path is None:
            continue
        actual = zone_of(path)
        if actual != "unlabelled" and actual != entry.zone:
            result.warnings.append(
                f"{entry.patch}: seam zone {entry.zone!r} but the note reads {actual!r}"
            )
    return result


def normalise(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def audit(ledger: Path = LEDGER, check_cover: bool = True) -> Result:
    order, _pages, notes = load_corpus()
    if not ledger.exists():
        result = Result()
        result.errors.append(f"no ledger at {ledger} (run --mine)")
        return result
    entries, errors = parse_ledger(ledger.read_text(encoding="utf-8", errors="replace"))
    result = validate(entries, order, notes)
    result.errors = errors + result.errors
    if not check_cover or ledger.resolve() != LEDGER.resolve() or result.errors:
        return result
    if not COVER.exists():
        result.errors.append("no assembled cover: run --assemble")
        return result
    try:
        if normalise(COVER.read_text(encoding="utf-8", errors="replace")) != render_cover(result):
            result.errors.append("assembled cover is stale: run --assemble")
    except OSError as exc:
        result.errors.append(f"could not read the assembled cover: {exc}")
    return result


# ------------------------------------------------------------------ assembly
def render_cover(result: Result) -> str:
    by_id = {entry.patch: entry for entry in result.entries}
    lines = [
        "# The Fold: assembled cover",
        "",
        "> Generated from the seam ledger by `tools/seam_audit.py --assemble`.",
        "> Edit the ledger, not this file. The spine is what closed; the rest is the work queue.",
        "",
        "## Spine",
        "",
    ]
    spine = [name for name in result.order if by_id[name].status == "frozen"]
    for number, name in enumerate(spine, 1):
        entry = by_id[name]
        lines.append(f"{number}. **{entry.page or entry.patch}** - {entry.transition}")
    if not spine:
        lines += ["_No frozen seam yet: the cover has no load-bearing spine._"]
    lines += ["", "## Hypothesis sections", ""]
    hypothesis = [name for name in result.order if by_id[name].status == "hypothesis"]
    for name in hypothesis:
        entry = by_id[name]
        lines.append(f"- **{entry.page or entry.patch}** - {entry.transition}")
    if not hypothesis:
        lines.append("_None._")
    lines += ["", "## Open seams", ""]
    opened = [name for name in result.order if by_id[name].status == "open"]
    for name in opened:
        lines.append(f"- {by_id[name].page or by_id[name].patch}")
    if not opened:
        lines.append("_None: every patch states a transition._")
    lines += [
        "",
        "## Ledger",
        "",
        f"- patches: {len(result.entries)} "
        f"({result.frozen} frozen, {result.hypothesis} hypothesis, {result.open} open)",
        f"- roots: {len(result.roots)}; components: {result.components}",
        "",
    ]
    return "\n".join(lines)


def assemble(result: Result, target: Path | str = COVER, quiet: bool = False) -> int:
    if result.errors:
        for error in result.errors:
            print(f"  FAIL {error}", file=sys.stderr)
        print("  refusing to assemble a broken ledger", file=sys.stderr)
        return 1
    if not result.entries:
        print("  refusing to assemble an empty ledger", file=sys.stderr)
        return 1
    text = render_cover(result)
    if target == "-":
        print(text)
    else:
        Path(target).write_text(text, encoding="utf-8")
        if not quiet:
            print(f"wrote {target}")
    return 0


# ------------------------------------------------------------------ selftest
def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    notes = {"a.md": ROOT / "check.py", "b.md": ROOT / "check.py"}
    order = ["a.md", "b.md"]

    def entry(**kw: str) -> Entry:
        base = dict(
            patch="a", page="the first page", zone="exact", after="none",
            transition="The first page states the condition the second inherits.",
            evidence="check.py", breaks_if="the condition stops holding.", status="frozen",
        )
        base.update(kw)
        return Entry(**base)  # type: ignore[arg-type]

    def fails(name: str, entries: list[Entry], need: str) -> bool:
        got = validate(entries, order, notes)
        hit = any(need in item for item in got.errors)
        say(f"  {'ok  ' if hit else 'FAIL'} {name}")
        return hit

    good = [entry(), entry(patch="b", after="a", page="the second page")]
    result = validate(good, order, notes)
    ok_good = not result.errors and result.components <= 2
    say(f"  {'ok  ' if ok_good else 'FAIL'} valid ledger passes")
    rules = [ok_good]
    rules.append(fails("duplicate patch", [entry(), entry()], "duplicate patch"))
    rules.append(fails("unknown after", [entry(patch="b", after="zzz")], "after unknown"))
    rules.append(fails("cycle", [entry(after="b"), entry(patch="b", after="a")], "cycle"))
    rules.append(fails("frozen without evidence", [entry(evidence="none")], "frozen without evidence"))
    rules.append(fails("frozen with default breaker", [entry(breaks_if="OPEN: none")], "without a counterexample"))
    rules.append(fails("missing note", [entry()], "note absent"))

    _parsed, parse_errors = parse_ledger(
        "```seam\npatch: a\npage: p\nzone: exact\nafter: none\n"
        "transition: t\nevidence: none\nbreaks-if: b\nstatus: open\nsurplus: x\n```\n"
    )
    unknown_ok = not _parsed and any("unknown field" in item for item in parse_errors)
    say(f"  {'ok  ' if unknown_ok else 'FAIL'} unknown field")
    rules.append(unknown_ok)

    two_roots = validate([entry(), entry(patch="b", page="the second page")], order, notes)
    multi_ok = any("2 disconnected" in item for item in two_roots.warnings)
    say(f"  {'ok  ' if multi_ok else 'FAIL'} two roots, two components")
    rules.append(multi_ok)

    say(f"selftest: {len(rules)} checks")
    return 0 if all(rules) else 1


# ------------------------------------------------------------------ report
def report(result: Result, strict: bool, closed: bool = False) -> int:
    print(f"  seams: {len(result.entries)} patches "
          f"({result.frozen} frozen, {result.hypothesis} hypothesis, {result.open} open)")
    print(f"  seams: {len(result.roots)} root(s), {result.components} component(s)")
    for warning in result.warnings:
        print(f"  warn {warning}")
    for error in result.errors:
        print(f"  FAIL {error}")
    if strict and result.warnings:
        return 1
    if closed and (result.open or result.hypothesis):
        print(f"  closed: not yet ({result.open} open, {result.hypothesis} hypothesis)")
        return 1
    return 1 if result.errors else 0


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, OSError):
        pass
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", type=Path, default=LEDGER)
    parser.add_argument("--mine", action="store_true", help="rebuild the draft ledger")
    parser.add_argument("--force", action="store_true",
                        help="allow --mine to overwrite a curated ledger")
    parser.add_argument("--assemble", nargs="?", const=str(COVER), metavar="PATH")
    parser.add_argument("--strict", action="store_true", help="warnings are failures")
    parser.add_argument("--closed", action="store_true",
                        help="fail unless every seam is frozen")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args(argv)

    if args.selftest:
        return selftest()
    if args.mine:
        if args.ledger.exists() and not args.force:
            print(f"refusing to overwrite {args.ledger}; pass --force to re-mine")
            return 1
        return mine(args.ledger)
    result = audit(args.ledger, check_cover=not args.assemble)
    if args.assemble:
        if args.ledger.resolve() != LEDGER.resolve() and Path(args.assemble).resolve() == COVER.resolve():
            print("refusing to write the curated cover from a custom ledger", file=sys.stderr)
            return 1
        code = assemble(result, args.assemble, quiet=args.json)
        if code:
            return code
    if args.json:
        print(json.dumps({
            "patches": len(result.entries),
            "frozen": result.frozen,
            "hypothesis": result.hypothesis,
            "open": result.open,
            "roots": result.roots,
            "components": result.components,
            "order": result.order,
            "entries": [
                {
                    "patch": entry.patch,
                    "page": entry.page,
                    "zone": entry.zone,
                    "after": entry.after,
                    "transition": entry.transition,
                    "evidence": entry.evidence,
                    "breaks_if": entry.breaks_if,
                    "status": entry.status,
                    "line": entry.line,
                }
                for entry in result.entries
            ],
            "errors": result.errors,
            "warnings": result.warnings,
            "closed": not (result.open or result.hypothesis),
        }, indent=2))
        closed_fail = args.closed and (result.open or result.hypothesis)
        return 1 if result.errors or (args.strict and result.warnings) or closed_fail else 0
    return report(result, args.strict, args.closed)


if __name__ == "__main__":
    sys.exit(main())
