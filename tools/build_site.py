#!/usr/bin/env python3
"""Build the Fold's static site from the notes and the models.

The corpus is a directory of Markdown notes, nine standalone HTML models and
one PDF.  This script turns that into a folder that a static host can serve
with no build service, no JavaScript and no network:

    site/index.html        the entry page, with links and the zone counts
    site/<note>.html       one page per Markdown note
    site/ml-README.html    nested notes are flattened with a dash
    site/*.html            the nine models, copied unchanged
    site/the-fold.pdf      the paper, copied unchanged

Standard library only.  The output is deterministic: the same input gives
byte-identical files, which is what `--check` relies on.

    python3 tools/build_site.py            # build into site/
    python3 tools/build_site.py --check    # fail if site/ is out of date
    python3 tools/build_site.py --out DIR  # build somewhere else
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT = ROOT / "site"

TITLE = "The Fold"

STYLE = """
:root { color-scheme: light dark; }
body { margin: 0 auto; max-width: 46rem; padding: 2rem 1.25rem 4rem;
       font: 16px/1.6 -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }
h1, h2, h3, h4 { line-height: 1.25; margin-top: 2rem; }
h1 { font-size: 1.6rem; }
h2 { font-size: 1.3rem; }
h3 { font-size: 1.1rem; }
code, pre { font-family: ui-monospace, "SF Mono", Menlo, Consolas, monospace; font-size: 0.92em; }
pre { padding: 0.9rem 1rem; overflow-x: auto; border: 1px solid #8884; border-radius: 6px; }
code { padding: 0.1em 0.3em; border: 1px solid #8883; border-radius: 4px; }
pre code { border: 0; padding: 0; }
table { border-collapse: collapse; width: 100%; margin: 1rem 0; font-size: 0.94em; }
th, td { border: 1px solid #8884; padding: 0.4rem 0.6rem; text-align: left; vertical-align: top; }
blockquote { margin: 1rem 0; padding: 0.2rem 1rem; border-left: 3px solid #8886; }
nav { font-size: 0.9em; margin-bottom: 2rem; }
footer { margin-top: 3rem; font-size: 0.85em; opacity: 0.75; }
ul.index { padding-left: 1.2rem; }
""".strip()


# ------------------------------------------------------------------ escaping


def escape(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def slug(text: str) -> str:
    cleaned = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return cleaned or "section"


# ------------------------------------------------------------- link targets


def output_name(relative: str) -> str:
    """`ml/README.md` -> `ml-README.html`; nested paths are flattened."""
    return relative.replace("/", "-")[:-3] + ".html" if relative.endswith(".md") else relative


LINK_RE = re.compile(r"\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


def resolver(relative: str):
    base = Path(relative).parent

    def resolve(target: str) -> str:
        if not target or "://" in target or target.startswith(("mailto:", "#")):
            return target
        anchor = ""
        if "#" in target:
            target, anchor = target.split("#", 1)
            anchor = "#" + anchor
        joined = (base / target).as_posix() if base != Path(".") else target
        joined = joined.lstrip("./")
        if joined.endswith(".md"):
            return output_name(joined) + anchor
        return target + anchor

    return resolve


# -------------------------------------------------------------- inline pass


def inline(text: str, resolve) -> str:
    """Backticks first, so code is never formatted; then links and bold."""
    out: list[str] = []
    for index, chunk in enumerate(text.split("`")):
        if index % 2 == 1:
            out.append(f"<code>{escape(chunk)}</code>")
            continue
        piece = escape(chunk)
        piece = LINK_RE.sub(
            lambda m: f'<a href="{escape(resolve(m.group(2)))}">{m.group(1)}</a>', piece
        )
        piece = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", piece)
        out.append(piece)
    return "".join(out)


# --------------------------------------------------------------- block pass


FENCE_RE = re.compile(r"^\s*(```+|~~~+)\s*([A-Za-z0-9_+-]*)\s*$")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
RULE_RE = re.compile(r"^\s*(?:-{3,}|\*{3,}|_{3,})\s*$")
UL_RE = re.compile(r"^\s*[-*+]\s+(.*)$")
OL_RE = re.compile(r"^\s*\d+[.)]\s+(.*)$")
QUOTE_RE = re.compile(r"^\s*>\s?(.*)$")
SEPARATOR_RE = re.compile(r"^\s*\|?[\s:|-]+\|[\s:|-]*$")


def split_row(line: str) -> list[str]:
    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|"):
        text = text[:-1]
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", text)]


def render_markdown(text: str, relative: str) -> str:
    resolve = resolver(relative)
    lines = text.splitlines()
    html: list[str] = []
    paragraph: list[str] = []
    items: list[str] = []
    list_tag = ""
    table: list[str] = []
    index = 0

    def flush_paragraph() -> None:
        if paragraph:
            body = " ".join(paragraph).strip()
            if body:
                html.append(f"<p>{inline(body, resolve)}</p>")
            paragraph.clear()

    def flush_list() -> None:
        nonlocal list_tag
        if items:
            html.append(f"<{list_tag}>")
            html.extend(f"<li>{inline(item, resolve)}</li>" for item in items)
            html.append(f"</{list_tag}>")
            items.clear()
        list_tag = ""

    def flush_table() -> None:
        if not table:
            return
        header = split_row(table[0])
        html.append("<table>")
        html.append("<thead><tr>" + "".join(f"<th>{inline(c, resolve)}</th>" for c in header) + "</tr></thead>")
        html.append("<tbody>")
        for row in table[2:]:
            cells = split_row(row)
            html.append(
                "<tr>" + "".join(f"<td>{inline(c, resolve)}</td>" for c in cells) + "</tr>"
            )
        html.append("</tbody></table>")
        table.clear()

    def flush_all() -> None:
        flush_paragraph()
        flush_list()
        flush_table()

    while index < len(lines):
        line = lines[index]
        fence = FENCE_RE.match(line)
        if fence:
            flush_all()
            marker = fence.group(1)
            language = fence.group(2)
            body: list[str] = []
            index += 1
            while index < len(lines) and not lines[index].strip().startswith(marker):
                body.append(lines[index])
                index += 1
            index += 1
            attribute = f' class="language-{language}"' if language else ""
            html.append(f"<pre><code{attribute}>{escape(chr(10).join(body))}</code></pre>")
            continue

        if not line.strip():
            flush_all()
            index += 1
            continue

        heading = HEADING_RE.match(line)
        if heading:
            flush_all()
            level = min(len(heading.group(1)) + 1, 6)
            title = heading.group(2)
            html.append(f'<h{level} id="{slug(re.sub(r"[`*]", "", title))}">{inline(title, resolve)}</h{level}>')
            index += 1
            continue

        if RULE_RE.match(line) and not table:
            flush_all()
            html.append("<hr>")
            index += 1
            continue

        if line.lstrip().startswith("|") and not table:
            nxt = lines[index + 1] if index + 1 < len(lines) else ""
            if SEPARATOR_RE.match(nxt) and "|" in nxt:
                flush_all()
                table.append(line)
                table.append(nxt)
                index += 2
                while index < len(lines) and lines[index].lstrip().startswith("|"):
                    table.append(lines[index])
                    index += 1
                flush_table()
                continue
            if SEPARATOR_RE.match(nxt):
                flush_all()
                table.append(line)
                table.append(nxt)
                index += 2
                while index < len(lines) and lines[index].lstrip().startswith("|"):
                    table.append(lines[index])
                    index += 1
                flush_table()
                continue

        unordered = UL_RE.match(line)
        ordered = OL_RE.match(line)
        if unordered or ordered:
            flush_paragraph()
            if table:
                flush_table()
            tag = "ul" if unordered else "ol"
            if list_tag and list_tag != tag:
                flush_list()
            list_tag = tag
            items.append((unordered or ordered).group(1))
            index += 1
            continue

        quoted = QUOTE_RE.match(line)
        if quoted:
            flush_all()
            html.append(f"<blockquote><p>{inline(quoted.group(1), resolve)}</p></blockquote>")
            index += 1
            continue

        if items:
            flush_list()
        if table:
            flush_table()
        paragraph.append(line.strip())
        index += 1

    flush_all()
    return "\n".join(html)


# ------------------------------------------------------------------- pages


def page(title: str, body: str, nav: bool = True) -> str:
    back = '<nav><a href="index.html">The Fold</a></nav>' if nav else ""
    return (
        "<!doctype html>\n"
        '<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{escape(title)}</title>\n<style>\n{STYLE}\n</style>\n</head>\n<body>\n"
        f"{back}\n{body}\n"
        '<footer>Built from the corpus by <code>tools/build_site.py</code>. '
        "No external assets, no scripts.</footer>\n</body>\n</html>\n"
    )


def zone_summary() -> str:
    """The zone counts, from the linter, when it can be imported."""
    try:
        sys.path.insert(0, str(ROOT))
        import fold_lint  # type: ignore

        maps = fold_lint.zone_counts(fold_lint.default_docs())
    except Exception:
        return ""
    totals: dict[str, int] = {}
    for zmap in maps.values():
        for zone, count in zmap.claims.items():
            totals[zone] = totals.get(zone, 0) + count
        for zone, count in zmap.prose.items():
            totals[zone] = totals.get(zone, 0) + count
    if not totals:
        return ""
    rows = "".join(
        f"<tr><td>{escape(zone)}</td><td>{count}</td></tr>" for zone, count in sorted(totals.items())
    )
    return (
        "<h2>What the corpus labels</h2>\n"
        "<p>Every claim carries one of four labels. These counts come from "
        "<code>fold_lint.py</code> at build time.</p>\n"
        f"<table><thead><tr><th>zone</th><th>labels</th></tr></thead><tbody>{rows}</tbody></table>"
    )


def first_heading(text: str, fallback: str) -> str:
    """The note's own title, for the index, with the Markdown stripped."""
    for line in text.splitlines():
        match = re.match(r"^#\s+(.*?)\s*$", line)
        if match:
            return re.sub(r"[`*]", "", match.group(1))
    return fallback


def build(out: Path, root: Path = ROOT) -> list[Path]:
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    (out / ".nojekyll").write_text("", encoding="utf-8")

    notes = sorted(root.glob("*.md")) + sorted(root.glob("*/README.md"))
    written: list[Path] = []
    entries: list[tuple[str, str]] = []

    for note in notes:
        relative = note.relative_to(root).as_posix()
        target = out / output_name(relative)
        text = note.read_text(encoding="utf-8")
        body = render_markdown(text, relative)
        heading = "The Fold" if note.name == "README.md" and relative == "README.md" else relative
        target.write_text(page(heading, body), encoding="utf-8")
        written.append(target)
        label = first_heading(text, relative)
        entries.append((label if relative != "README.md" else "Contents and how to read", output_name(relative)))

    for model in sorted(root.glob("*.html")):
        shutil.copyfile(model, out / model.name)
        written.append(out / model.name)

    paper = root / "the-fold.pdf"
    if paper.exists():
        shutil.copyfile(paper, out / paper.name)
        written.append(out / paper.name)

    models = "".join(
        f'<li><a href="{escape(m.name)}">{escape(m.stem)}</a></li>'
        for m in sorted(root.glob("*.html"))
    )
    note_items = "".join(
        f'<li><a href="{escape(target)}">{escape(name)}</a></li>' for name, target in entries
    )
    body = (
        "<h1>The Fold</h1>\n"
        "<p>Scale, twist, collapse, and what is left at the centre. "
        "This site is generated from the note corpus and needs no service.</p>\n"
        f'<p><a href="the-fold.pdf">The paper</a> &middot; '
        f'<a href="{escape(output_name("README.md"))}">How to read the corpus</a></p>\n'
        f"{zone_summary()}\n"
        f"<h2>Notes</h2>\n<ul class=\"index\">{note_items}</ul>\n"
        f"<h2>Models</h2>\n<ul class=\"index\">{models}</ul>\n"
    )
    index = out / "index.html"
    index.write_text(page(TITLE, body, nav=False), encoding="utf-8")
    written.append(index)
    return written


def is_current(out: Path, root: Path = ROOT) -> bool:
    """True when `out` is byte-identical to a fresh build."""
    if not out.exists():
        return False
    with tempfile.TemporaryDirectory() as temporary:
        fresh = Path(temporary) / "site"
        build(fresh, root)
        for path in sorted(fresh.rglob("*")):
            if path.is_dir():
                continue
            mirror = out / path.relative_to(fresh)
            if not mirror.exists() or mirror.read_bytes() != path.read_bytes():
                return False
        fresh_names = {p.relative_to(fresh) for p in fresh.rglob("*") if p.is_file()}
        out_names = {p.relative_to(out) for p in out.rglob("*") if p.is_file()}
        return fresh_names == out_names


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", default=str(DEFAULT_OUT), help="output directory")
    parser.add_argument(
        "--check", action="store_true", help="fail if the output is out of date"
    )
    arguments = parser.parse_args(argv)
    out = Path(arguments.out)

    if arguments.check:
        if is_current(out):
            print(f"site: {out.name}/ is up to date")
            return 0
        print(f"site: {out.name}/ is out of date; run python3 tools/build_site.py")
        return 1

    written = build(out)
    print(f"site: wrote {len(written)} files to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
