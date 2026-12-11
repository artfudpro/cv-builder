"""Command-line interface for CV Builder.

Usage:
    python -m cv_builder build <data.yaml> [--output dir] [--format html|pdf|both] [--theme NAME]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .data import CVDataError, load_cv
from .html import THEMES, render_html
from .pdf import render_pdf


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cv-builder",
        description="Build a clean, professional CV (HTML and/or PDF) from a YAML or JSON data file.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    build = sub.add_parser("build", help="Build a CV from a data file.")
    build.add_argument("data", type=Path, help="Path to the CV data file (.yaml, .yml or .json).")
    build.add_argument(
        "--output", "-o", type=Path, default=Path("output"),
        help="Directory to write the output files into (default: ./output).",
    )
    build.add_argument(
        "--format", "-f", choices=("html", "pdf", "both"), default="both",
        help="Which output(s) to generate (default: both).",
    )
    build.add_argument(
        "--theme", choices=THEMES, default="professional",
        help="HTML theme: professional (default), modern, or minimal. "
             "PDF output always uses the professional layout.",
    )
    return parser


def _slug(name: str) -> str:
    """Turn a name into a safe file stem, e.g. 'Alex Example' -> 'alex-example'."""
    slug = "".join(c.lower() if c.isalnum() else "-" for c in name.strip())
    slug = "-".join(part for part in slug.split("-") if part)
    return slug or "cv"


def cmd_build(args: argparse.Namespace) -> int:
    try:
        cv = load_cv(args.data)
    except CVDataError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"Error: cannot read {args.data}: {exc}", file=sys.stderr)
        return 1

    output_dir: Path = args.output
    output_dir.mkdir(parents=True, exist_ok=True)
    stem = _slug(cv["name"])
    made: list[str] = []

    if args.format in ("html", "both"):
        html_path = output_dir / f"{stem}.html"
        html_path.write_text(render_html(cv, theme=args.theme), encoding="utf-8")
        made.append(str(html_path))

    if args.format in ("pdf", "both"):
        try:
            pdf_path = render_pdf(cv, output_dir / f"{stem}.pdf")
        except ImportError as exc:
            print(
                "Error: PDF generation needs ReportLab. "
                f"Install it with: pip install -r requirements.txt ({exc})",
                file=sys.stderr,
            )
            return 1
        made.append(str(pdf_path))

    for path in made:
        print(f"Wrote {path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "build":
        return cmd_build(args)
    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
