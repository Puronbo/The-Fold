#!/usr/bin/env python3
"""Machine-readable build plan for the seam ledger.

The auditor answers "is the ledger consistent?".  This script answers "what
does a model build next, and how does it prove the patch is done?".  It reads
the same ledger and emits a stable JSON document, so another model can take a
work order without reading this repository's prose.

    python tools/seam_build.py                 # the whole build plan, as JSON
    python tools/seam_build.py --next          # the next ready work order
    python tools/seam_build.py --work PATCH    # one named work order
    python tools/seam_build.py --next --prompt # the work order as plain text
    python tools/seam_build.py --write         # write tools/build_plan.json
    python tools/seam_build.py --sync          # cover + plan from the ledger
    python tools/seam_build.py --check         # both generated files are current
    python tools/seam_build.py --record PATCH --status frozen \
        --transition "..." --evidence "..." --breaks-if "..."
    python tools/seam_build.py --selftest      # six checks on the scheduler

A patch is *ready* when it is not frozen.  A seam is a local contract, so a
patch can be frozen while an earlier one is still a hypothesis; the ledger
already does this.  The plan's order is the ledger's order, so `--next` is
the first unfinished patch.  `--next --offset N` takes the Nth ready patch,
which lets several models build disjoint patches without coordinating on
prose.  `--record` writes only the named `seam` block, refuses a ledger that
would not validate, then regenerates the cover and the plan in one step.

Generated files are `tools/seam_cover.md` and `tools/build_plan.json`; edit
`tools/seams.md`, never the generated pair.
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import seam_audit

PLAN = ROOT / "tools" / "build_plan.json"
SCHEMA = "the-fold/seam-build-plan/v1"
WORK_SCHEMA = "the-fold/seam-work-order/v1"
RECORD_SCHEMA = "the-fold/seam-record/v1"
LEDGER_NAME = "tools/seams.md"
COVER_NAME = "tools/seam_cover.md"

GATE = [
    {"name": "audit", "run": "python tools/seam_audit.py --strict", "required": True},
    {"name": "check", "run": "python check.py", "required": True},
    {"name": "plan", "run": "python tools/seam_build.py --check", "required": True},
    {"name": "tests", "run": "python -m unittest discover -s tests", "required": True},
    {"name": "lean", "run": "lake build", "required": True},
]

ACCEPTANCE = [
    "the patch names an existing note listed in README.md",
    "the page states one claim, not a summary",
    "the transition is one sentence: what the parent supplies, what this patch adds",
    "the evidence is a repository path that exists",
    "the evidence can fail when the claim is false",
    "breaks-if names a concrete counterexample, not an OPEN placeholder",
    "python tools/seam_audit.py --strict exits 0",
    "python check.py exits 0",
]


# ------------------------------------------------------------------ scheduler
def ancestors(by_id: dict[str, seam_audit.Entry], patch: str) -> list[str]:
    """The chain from the root to this patch's parent, in build order."""
    chain: list[str] = []
    seen: set[str] = set()
    node = by_id[patch].after
    while node != "none" and node in by_id and node not in seen:
        seen.add(node)
        chain.append(node)
        node = by_id[node].after
    chain.reverse()
    return chain


def build_plan(result: seam_audit.Result) -> dict:
    by_id = {entry.patch: entry for entry in result.entries}
    children: dict[str, list[str]] = {}
    for entry in result.entries:
        if entry.after != "none":
            children.setdefault(entry.after, []).append(entry.patch)
    order_index = {patch: index for index, patch in enumerate(result.order)}
    items: list[dict] = []
    for index, patch in enumerate(result.order, 1):
        entry = by_id[patch]
        chain = ancestors(by_id, patch)
        ready = entry.status != "frozen"
        items.append({
            "index": index,
            "patch": patch,
            "note": patch + ".md",
            "status": entry.status,
            "zone": entry.zone,
            "page": entry.page,
            "after": None if entry.after == "none" else entry.after,
            "ancestors": chain,
            "children": sorted(
                children.get(patch, []), key=lambda name: order_index.get(name, 10**6)
            ),
            "evidence": entry.evidence_paths,
            "transition": entry.transition,
            "breaks_if": entry.breaks_if,
            "ready": ready,
        })
    ready = [item for item in items if item["ready"]]
    counts = {
        "patches": len(items),
        "frozen": sum(1 for item in items if item["status"] == "frozen"),
        "hypothesis": sum(1 for item in items if item["status"] == "hypothesis"),
        "open": sum(1 for item in items if item["status"] == "open"),
        "ready": len(ready),
    }
    return {
        "schema": SCHEMA,
        "ok": not result.errors,
        "ledger": LEDGER_NAME,
        "cover": COVER_NAME,
        "counts": counts,
        "gate": GATE,
        "next": ready[0]["patch"] if ready else None,
        "items": items,
        "errors": result.errors,
        "warnings": result.warnings,
    }


def render_plan(plan: dict) -> str:
    return json.dumps(plan, indent=2, ensure_ascii=False) + "\n"


# ------------------------------------------------------------------ work order
def _task(item: dict) -> str:
    if item["status"] == "frozen":
        return "This patch is frozen. Use it as a model; there is no work to do."
    if item["status"] == "hypothesis":
        return (
            "The transition is a hypothesis. Rewrite it as a contract both sides accept, "
            "attach evidence that can fail, name the counterexample, and record the patch "
            "as frozen."
        )
    return (
        "Write the page claim and a transition sentence that attaches this note to its "
        "parent, then supply one evidence path and one counterexample, and record the "
        "patch as frozen."
    )


def _prompt(item: dict, total: int, plan: dict) -> str:
    parent = item["after"] or "none (this is the root)"
    page = item["page"] or "OPEN: no page description"
    transition = item["transition"] or "OPEN: no transition written"
    evidence = ", ".join(item["evidence"]) or "none"
    breaks_if = item["breaks_if"] or "OPEN: no counterexample registered"
    record = [
        "python", "tools/seam_build.py", "--record", item["patch"],
        "--status", "frozen",
        "--page", page,
        "--transition", transition,
        "--evidence", evidence,
        "--breaks-if", breaks_if,
    ]
    lines = [
        "You are building one patch of The Fold, a patch-by-patch book.",
        "",
        f"Patch: {item['patch']} (note: {item['note']})",
        f"Position: {item['index']} of {total}, after {parent}",
        f"Zone: {item['zone']}",
        f"Status: {item['status']}",
        "",
        f"Page claim: {page}",
        f"Transition: {transition}",
        f"Evidence: {evidence}",
        f"Counterexample: {breaks_if}",
        "",
        "Task: " + _task(item),
        "",
        "Acceptance:",
        *[f"- {rule}" for rule in ACCEPTANCE],
        "",
        "Record with the work order's `record` array (exact argv, no shell quoting). "
        "It writes only this block and regenerates the cover and plan:",
        "  " + json.dumps(record, ensure_ascii=False),
        "Then run: python check.py",
        "",
        "Rules:",
        "- Edit only this patch's `seam` block, through --record; do not edit other blocks.",
        "- Do not edit tools/seam_cover.md or tools/build_plan.json; both are generated.",
        "- Keep the transition to one sentence: what the parent supplies, what this patch adds.",
        "- Use only repository paths that already exist as evidence.",
        "- A frozen patch needs a real page, transition, evidence, zone, and counterexample.",
    ]
    return "\n".join(line for line in lines if line is not None)


def work_order(plan: dict, patch: str | None) -> dict | None:
    if patch is None:
        return None
    item = next((candidate for candidate in plan["items"] if candidate["patch"] == patch), None)
    if item is None:
        return None
    if item["status"] == "frozen":
        ok, reason = False, "already frozen"
    elif plan["errors"]:
        ok, reason = False, "the ledger does not validate"
    else:
        ok, reason = True, ""
    return {
        "schema": WORK_SCHEMA,
        "ok": ok,
        "reason": reason,
        "patch": item["patch"],
        "note": item["note"],
        "index": item["index"],
        "status": item["status"],
        "zone": item["zone"],
        "page": item["page"],
        "after": item["after"],
        "ancestors": item["ancestors"],
        "children": item["children"],
        "evidence": item["evidence"],
        "transition": item["transition"],
        "breaks_if": item["breaks_if"],
        "task": _task(item),
        "acceptance": ACCEPTANCE,
        "record": [
            "python", "tools/seam_build.py", "--record", item["patch"],
            "--status", "frozen",
            "--page", item["page"],
            "--transition", item["transition"],
            "--evidence", ", ".join(item["evidence"]) or "none",
            "--breaks-if", item["breaks_if"],
        ],
        "gate": plan["gate"],
        "prompt": _prompt(item, plan["counts"]["patches"], plan),
    }


# ------------------------------------------------------------------ record
def splice(text: str, entry: seam_audit.Entry) -> str:
    """Replace one `seam` block, leaving every other byte alone."""
    replacement = "\n".join([
        "```seam",
        f"patch: {entry.patch}",
        f"page: {entry.page}",
        f"zone: {entry.zone}",
        f"after: {entry.after}",
        f"transition: {entry.transition}",
        f"evidence: {entry.evidence}",
        f"breaks-if: {entry.breaks_if}",
        f"status: {entry.status}",
        "```",
    ])
    for match in seam_audit.BLOCK.finditer(text):
        parsed, _errors = seam_audit.parse_ledger(match.group(0))
        if len(parsed) == 1 and parsed[0].patch == entry.patch:
            return text[: match.start()] + replacement + text[match.end():]
    raise KeyError(entry.patch)


def _dump(payload: dict, code: int) -> int:
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    return code


def _fail(errors: list[str], **extra: object) -> int:
    payload = {"schema": RECORD_SCHEMA, "ok": False, "errors": errors}
    payload.update(extra)
    return _dump(payload, 1)


def record(args: argparse.Namespace) -> int:
    result = seam_audit.audit(check_cover=False)
    if result.errors:
        return _fail(result.errors, patch=args.record)
    by_id = {entry.patch: entry for entry in result.entries}
    current = by_id.get(args.record)
    if current is None:
        return _fail([f"no patch named {args.record!r} in {LEDGER_NAME}"], patch=args.record)

    status = (args.status or current.status).strip().lower()
    if status not in seam_audit.STATUSES:
        return _fail([f"unknown status {status!r}; expected one of {', '.join(seam_audit.STATUSES)}"])
    rank = {"open": 0, "hypothesis": 1, "frozen": 2}
    if rank[status] < rank[current.status] and not args.force:
        return _fail([
            f"{args.record} is {current.status}; refusing to move it back to {status} "
            "without --force"
        ])

    zone = (args.zone or current.zone).strip().lower()
    after = (args.after or current.after).strip().removesuffix(".md") or "none"
    entry = seam_audit.Entry(
        patch=current.patch,
        page=args.page if args.page is not None else current.page,
        zone=zone,
        after=after,
        transition=(
            args.transition if args.transition is not None else current.transition
        ),
        evidence=args.evidence if args.evidence is not None else current.evidence,
        breaks_if=(
            args.breaks_if if args.breaks_if is not None else current.breaks_if
        ),
        status=status,
        line=current.line,
    )

    for name, value in (
        ("page", entry.page), ("transition", entry.transition),
        ("evidence", entry.evidence), ("breaks-if", entry.breaks_if),
    ):
        if "```" in value:
            return _fail([f"{name} may not contain a code fence"], patch=args.record)

    raw = seam_audit.LEDGER.read_bytes().decode("utf-8", errors="replace")
    crlf = "\r\n" in raw
    text = raw.replace("\r\n", "\n").replace("\r", "\n")
    try:
        updated = splice(text, entry)
    except KeyError:
        return _fail([f"could not find the `seam` block for {args.record}"], patch=args.record)

    entries, parse_errors = seam_audit.parse_ledger(updated)
    order, _pages, notes = seam_audit.load_corpus()
    fresh = seam_audit.validate(entries, order, notes)
    errors = parse_errors + fresh.errors
    if errors:
        return _fail(errors, patch=args.record)

    temporary = seam_audit.LEDGER.with_name(seam_audit.LEDGER.name + ".tmp")
    temporary.write_text(updated, encoding="utf-8", newline="\r\n" if crlf else "\n")
    temporary.replace(seam_audit.LEDGER)

    cover_code = seam_audit.assemble(fresh, seam_audit.COVER, quiet=True)
    if cover_code:
        return _fail(["the ledger validated but the cover could not be written"])
    write_plan(fresh)
    final = seam_audit.audit()
    plan = build_plan(final)
    return _dump({
        "schema": RECORD_SCHEMA,
        "ok": not final.errors,
        "patch": args.record,
        "status": status,
        "counts": plan["counts"],
        "next": plan["next"],
        "wrote": [LEDGER_NAME, COVER_NAME, "tools/build_plan.json"],
        "warnings": final.warnings,
        "errors": final.errors,
    }, 1 if final.errors else 0)


# ------------------------------------------------------------------ generated
def write_plan(result: seam_audit.Result, path: Path | str = PLAN) -> None:
    Path(path).write_text(render_plan(build_plan(result)), encoding="utf-8", newline="\n")


def plan_file_errors(path: Path | str, plan: dict) -> list[str]:
    target = Path(path)
    if not target.exists():
        return [f"no build plan at {target} (run python tools/seam_build.py --write)"]
    current = target.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
    if current != render_plan(plan):
        return ["build plan is stale: run python tools/seam_build.py --sync"]
    return []


def check(path: Path | str = PLAN) -> list[str]:
    result = seam_audit.audit()
    if result.errors:
        return result.errors
    return plan_file_errors(path, build_plan(result))


def sync(quiet: bool = True) -> int:
    result = seam_audit.audit(check_cover=False)
    if result.errors:
        return _fail(result.errors)
    if seam_audit.assemble(result, seam_audit.COVER, quiet=quiet):
        return _fail(["could not write the assembled cover"])
    write_plan(result)
    final = seam_audit.audit()
    plan = build_plan(final)
    return _dump({
        "schema": RECORD_SCHEMA,
        "ok": not final.errors,
        "counts": plan["counts"],
        "next": plan["next"],
        "wrote": [COVER_NAME, "tools/build_plan.json"],
        "warnings": final.warnings,
        "errors": final.errors,
    }, 1 if final.errors else 0)


# ------------------------------------------------------------------ selftest
def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def entry(patch: str, after: str, status: str) -> seam_audit.Entry:
        return seam_audit.Entry(
            patch=patch,
            page=f"page {patch}",
            zone="exact",
            after=after,
            transition=f"The {patch} page inherits the condition from {after}.",
            evidence="check.py",
            breaks_if="the condition stops holding.",
            status=status,
        )

    chain = seam_audit.Result(
        entries=[entry("a", "none", "frozen"), entry("b", "a", "open"),
                 entry("c", "b", "hypothesis")],
        order=["a", "b", "c"],
        roots=["a"],
        components=1,
    )
    plan = build_plan(chain)
    scheduler = (
        plan["next"] == "b"
        and plan["items"][0]["children"] == ["b"]
        and next(i for i in plan["items"] if i["patch"] == "b")["ready"]
        and next(i for i in plan["items"] if i["patch"] == "c")["ready"]
    )
    say(f"  {'ok  ' if scheduler else 'FAIL'} scheduler picks the first ready patch")
    rules = [scheduler]

    chain.entries[1].status = "frozen"
    plan = build_plan(chain)
    advance = plan["next"] == "c" and not work_order(plan, "b")["ok"]
    say(f"  {'ok  ' if advance else 'FAIL'} freezing a patch advances the plan")
    rules.append(advance)

    round_trip = json.loads(render_plan(plan)) == plan
    say(f"  {'ok  ' if round_trip else 'FAIL'} plan round-trips through JSON")
    rules.append(round_trip)

    text = (
        "```seam\npatch: a\npage: pa\nzone: exact\nafter: none\n"
        "transition: ta\nevidence: none\nbreaks-if: OPEN: none\nstatus: open\n```\n\n"
        "```seam\npatch: b\npage: pb\nzone: exact\nafter: a\n"
        "transition: tb\nevidence: none\nbreaks-if: OPEN: none\nstatus: open\n```\n"
    )
    new = seam_audit.Entry(
        patch="b", page="pb2", zone="rhyme", after="a", transition="tb2",
        evidence="check.py", breaks_if="cb", status="frozen",
    )
    parsed, errors = seam_audit.parse_ledger(splice(text, new))
    spliced = (
        not errors
        and [item.patch for item in parsed] == ["a", "b"]
        and parsed[1].transition == "tb2"
        and parsed[0].transition == "ta"
    )
    say(f"  {'ok  ' if spliced else 'FAIL'} record rewrites one block")
    rules.append(spliced)

    with tempfile.TemporaryDirectory() as directory:
        target = Path(directory) / "plan.json"
        fresh = plan_file_errors(target, plan)
        target.write_text(render_plan(plan), encoding="utf-8", newline="\n")
        current = plan_file_errors(target, plan)
        target.write_text(render_plan(plan) + "\n", encoding="utf-8", newline="\n")
        stale = plan_file_errors(target, plan)
    plan_rules = bool(fresh) and not current and bool(stale)
    say(f"  {'ok  ' if plan_rules else 'FAIL'} plan check catches missing and stale files")
    rules.append(plan_rules)

    work = work_order(plan, "c")
    shaped = (
        work["schema"] == WORK_SCHEMA
        and work["ok"]
        and work["record"][:3] == ["python", "tools/seam_build.py", "--record"]
        and "Acceptance:" in work["prompt"]
    )
    say(f"  {'ok  ' if shaped else 'FAIL'} work order carries a record command")
    rules.append(shaped)

    say(f"selftest: {len(rules)} checks")
    return 0 if all(rules) else 1


# ------------------------------------------------------------------ main
def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, OSError):
        pass

    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--next", action="store_true", help="the next ready work order")
    action.add_argument("--work", metavar="PATCH", help="one named work order")
    action.add_argument("--write", nargs="?", const=str(PLAN), metavar="PATH",
                        help="write the build plan (default tools/build_plan.json)")
    action.add_argument("--sync", action="store_true", help="regenerate cover and plan")
    action.add_argument("--check", action="store_true", help="generated files are current")
    action.add_argument("--record", metavar="PATCH", help="update one seam block")
    action.add_argument("--selftest", action="store_true")
    parser.add_argument("--prompt", action="store_true",
                        help="with --next or --work, print the prompt as text")
    parser.add_argument("--offset", type=int, default=0,
                        help="with --next, take the Nth ready patch (default 0)")
    parser.add_argument("--status", help="frozen, hypothesis, or open")
    parser.add_argument("--page")
    parser.add_argument("--zone")
    parser.add_argument("--after")
    parser.add_argument("--transition")
    parser.add_argument("--evidence", help="comma-separated repository paths")
    parser.add_argument("--breaks-if", dest="breaks_if")
    parser.add_argument("--force", action="store_true", help="allow unfreezing a patch")
    args = parser.parse_args(argv)

    if args.selftest:
        return selftest()

    if args.record is None and any(
        value is not None for value in (
            args.status, args.page, args.zone, args.after,
            args.transition, args.evidence, args.breaks_if,
        )
    ):
        parser.error("--status/--page/--zone/--after/--transition/--evidence/--breaks-if "
                     "require --record")

    if args.record is not None:
        return record(args)

    result = seam_audit.audit()

    if args.check:
        errors = check()
        return _dump({"schema": RECORD_SCHEMA, "ok": not errors, "errors": errors},
                     1 if errors else 0)

    if args.sync:
        return sync()

    if args.write is not None:
        if result.errors:
            return _dump({"schema": RECORD_SCHEMA, "ok": False, "errors": result.errors}, 1)
        write_plan(result, args.write)
        return _dump({
            "schema": RECORD_SCHEMA,
            "ok": True,
            "errors": [],
            "wrote": [str(Path(args.write))],
            "counts": build_plan(result)["counts"],
        }, 0)

    if args.next or args.work:
        if result.errors:
            return _dump({"schema": RECORD_SCHEMA, "ok": False, "errors": result.errors}, 1)
        plan = build_plan(result)
        if args.next:
            ready = [item["patch"] for item in plan["items"] if item["ready"]]
            target = ready[args.offset] if 0 <= args.offset < len(ready) else None
        else:
            target = args.work
        order = work_order(plan, target)
        if order is None:
            complete = args.next and plan["counts"]["ready"] == 0 and args.offset == 0
            reason = (
                "every patch is frozen" if complete
                else (
                    f"no ready patch at offset {args.offset}"
                    if args.next else f"no patch named {args.work!r}"
                )
            )
            payload = {
                "schema": WORK_SCHEMA,
                "ok": complete,
                "work": None,
                "reason": reason,
                "errors": [] if complete else [reason],
                "counts": plan["counts"],
            }
            return _dump(payload, 0 if complete else 1)
        if args.prompt:
            print(order["prompt"])
            return 0 if order["ok"] else 1
        return _dump(order, 0 if order["ok"] else 1)

    return _dump(build_plan(result), 0 if not result.errors else 1)


if __name__ == "__main__":
    sys.exit(main())
