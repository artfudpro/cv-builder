"""Tests for cv-builder. Run with: python -m unittest discover -s tests -v"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cv_builder.data import CVDataError, load_cv
from cv_builder.html import render_html
from cv_builder.pdf import render_pdf


class TestLoadCV(unittest.TestCase):
    def test_example_loads(self):
        cv = load_cv(Path(__file__).parent.parent / "examples" / "alex-example.yaml")
        self.assertEqual(cv["name"], "Alex Example")
        self.assertEqual(len(cv["experience"]), 2)
        self.assertEqual(len(cv["education"]), 1)
        self.assertIn("React", cv["skills"]["Frameworks"])

    def test_minimal_loads(self):
        cv = load_cv(Path(__file__).parent / "minimal.yaml")
        self.assertEqual(cv["name"], "Sam Minimal")
        self.assertEqual(cv["experience"], [])
        self.assertEqual(cv["skills"], {})

    def test_missing_name_raises(self):
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as f:
            f.write("title: Nobody\n")
            path = f.name
        with self.assertRaises(CVDataError):
            load_cv(path)

    def test_missing_file_raises(self):
        with self.assertRaises(CVDataError):
            load_cv("does-not-exist.yaml")


class TestRender(unittest.TestCase):
    def setUp(self):
        self.cv = load_cv(Path(__file__).parent.parent / "examples" / "alex-example.yaml")
        self.minimal = load_cv(Path(__file__).parent / "minimal.yaml")

    def test_html_contains_key_content(self):
        html = render_html(self.cv)
        for needle in ("Alex Example", "Frontend Developer", "Example Corp",
                       "Startup Studio", "React", "BSc Computer Science",
                       "Skill Showcase", "English"):
            self.assertIn(needle, html)
        self.assertIn("<!DOCTYPE html>", html)
        self.assertIn("@media print", html)

    def test_html_themes(self):
        for theme in ("professional", "modern", "minimal"):
            html = render_html(self.cv, theme=theme)
            self.assertIn("Alex Example", html)

    def test_html_minimal_does_not_crash(self):
        html = render_html(self.minimal)
        self.assertIn("Sam Minimal", html)

    def test_pdf_is_valid(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "alex-example.pdf"
            render_pdf(self.cv, out)
            self.assertTrue(out.exists())
            self.assertGreater(out.stat().st_size, 1000)
            self.assertEqual(out.read_bytes()[:5], b"%PDF-")

    def test_pdf_minimal_does_not_crash(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "sam-minimal.pdf"
            render_pdf(self.minimal, out)
            self.assertEqual(out.read_bytes()[:5], b"%PDF-")


if __name__ == "__main__":
    unittest.main()
