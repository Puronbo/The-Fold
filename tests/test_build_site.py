"""Tests for the static site builder.

The builder must turn the notes into pages with no external asset and no
script, and it must be deterministic, because the deploy workflow compares
the built folder against nothing but itself.
"""
import tempfile
import unittest
from pathlib import Path

from tools.build_site import (
    build,
    is_current,
    main,
    output_name,
    render_markdown,
)


class RenderTests(unittest.TestCase):
    def test_heading_levels(self):
        html = render_markdown("# Title\n\n## Part\n", "note.md")
        self.assertIn('<h2 id="title">Title</h2>', html)
        self.assertIn('<h3 id="part">Part</h3>', html)

    def test_paragraph_and_bold(self):
        html = render_markdown("a **strong** claim\n", "note.md")
        self.assertIn("<p>a <strong>strong</strong> claim</p>", html)

    def test_inline_code_is_not_formatted(self):
        html = render_markdown("use `a * b` here\n", "note.md")
        self.assertIn("<code>a * b</code>", html)

    def test_fenced_code_is_literal_and_escaped(self):
        html = render_markdown("```\n| a | b |\n<x>\n```\n", "note.md")
        self.assertIn("<pre><code>| a | b |\n&lt;x&gt;</code></pre>", html)
        self.assertNotIn("<table>", html)

    def test_fenced_code_language_is_kept(self):
        html = render_markdown("```python\nx = 1\n```\n", "note.md")
        self.assertIn('class="language-python"', html)

    def test_table_becomes_a_table(self):
        html = render_markdown("| a | b |\n|---|---|\n| 1 | 2 |\n", "note.md")
        self.assertIn("<th>a</th>", html)
        self.assertIn("<td>1</td>", html)
        self.assertNotIn("|---|", html)

    def test_unordered_and_ordered_lists(self):
        html = render_markdown("- one\n- two\n\n1. first\n", "note.md")
        self.assertIn("<ul>", html)
        self.assertIn("<li>one</li>", html)
        self.assertIn("<li>two</li>", html)
        self.assertIn("<ol>", html)
        self.assertIn("<li>first</li>", html)
        self.assertLess(html.index("<ul>"), html.index("</ul>"))
        self.assertLess(html.index("<ol>"), html.index("</ol>"))

    def test_blockquote(self):
        html = render_markdown("> a map, not a key\n", "note.md")
        self.assertIn("<blockquote><p>a map, not a key</p></blockquote>", html)

    def test_rule(self):
        self.assertIn("<hr>", render_markdown("---\n", "note.md"))

    def test_html_in_the_note_is_escaped(self):
        html = render_markdown("<script>x</script>\n", "note.md")
        self.assertIn("&lt;script&gt;", html)
        self.assertNotIn("<script>", html)

    def test_markdown_link_is_rewritten(self):
        html = render_markdown("[key](the-fold-key.md)\n", "note.md")
        self.assertIn('<a href="the-fold-key.html">key</a>', html)

    def test_nested_link_is_flattened(self):
        html = render_markdown("[ml](ml/README.md)\n", "note.md")
        self.assertIn('<a href="ml-README.html">ml</a>', html)

    def test_external_link_is_kept(self):
        html = render_markdown("[site](https://example.org/x.md)\n", "note.md")
        self.assertIn('href="https://example.org/x.md"', html)

    def test_output_names(self):
        self.assertEqual(output_name("README.md"), "README.html")
        self.assertEqual(output_name("ml/README.md"), "ml-README.html")


class BuildTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name) / "corpus"
        self.root.mkdir()
        (self.root / "the-fold-key.md").write_text(
            "# The key\n\nSee [the note](the-fold-note.md).\n", encoding="utf-8"
        )
        (self.root / "the-fold-note.md").write_text(
            "# The note\n\n| a | b |\n|---|---|\n| 1 | 2 |\n", encoding="utf-8"
        )
        (self.root / "README.md").write_text("# Contents\n\nthe index\n", encoding="utf-8")
        (self.root / "ml").mkdir()
        (self.root / "ml" / "README.md").write_text("# Machine learning\n", encoding="utf-8")
        (self.root / "model.html").write_text("<html>model</html>\n", encoding="utf-8")
        (self.root / "the-fold.pdf").write_bytes(b"%PDF-1.4 fake\n")
        self.out = Path(self.temporary.name) / "site"

    def test_build_writes_a_page_per_note(self):
        build(self.out, self.root)
        for name in ("the-fold-key.html", "the-fold-note.html", "README.html", "ml-README.html"):
            self.assertTrue((self.out / name).exists(), name)

    def test_models_and_paper_are_copied(self):
        build(self.out, self.root)
        self.assertEqual((self.out / "model.html").read_text(), "<html>model</html>\n")
        self.assertTrue((self.out / "the-fold.pdf").exists())

    def test_index_lists_the_note_title(self):
        build(self.out, self.root)
        index = (self.out / "index.html").read_text()
        self.assertIn("The key", index)
        self.assertIn("Machine learning", index)
        self.assertIn('href="model.html"', index)

    def test_page_has_no_external_asset(self):
        build(self.out, self.root)
        page = (self.out / "the-fold-note.html").read_text()
        self.assertNotIn("<script", page)
        self.assertNotIn("http://", page)
        self.assertNotIn("https://", page)

    def test_build_is_deterministic(self):
        build(self.out, self.root)
        first = {p.name: p.read_bytes() for p in self.out.rglob("*") if p.is_file()}
        build(self.out, self.root)
        second = {p.name: p.read_bytes() for p in self.out.rglob("*") if p.is_file()}
        self.assertEqual(first, second)

    def test_is_current_detects_drift(self):
        build(self.out, self.root)
        self.assertTrue(is_current(self.out, self.root))
        (self.out / "the-fold-key.html").write_text("stale", encoding="utf-8")
        self.assertFalse(is_current(self.out, self.root))

    def test_cli_check_reports_a_missing_site(self):
        self.assertEqual(main(["--out", str(self.out), "--check"]), 1)

    def test_cli_build_then_check(self):
        self.assertEqual(main(["--out", str(self.out)]), 0)
        self.assertEqual(main(["--out", str(self.out), "--check"]), 0)


if __name__ == "__main__":
    unittest.main()
