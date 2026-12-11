"""Render a CV dict as a PDF using ReportLab (Platypus).

No HTML rendering is involved: the PDF is built directly from the same
normalised data, so HTML and PDF output always agree on content.
"""

from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from xml.sax.saxutils import escape as _xml_escape

from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from .data import date_range


def _P(text: str, style, **kwargs):
    """Paragraph with XML-escaped text (user data may contain & or <)."""
    return Paragraph(_xml_escape(text), style, **kwargs)

ACCENT = colors.HexColor("#1f4e79")
DARK = colors.HexColor("#1a1a1a")
GREY = colors.HexColor("#555555")
LIGHT_GREY = colors.HexColor("#dddddd")


def _styles() -> dict[str, ParagraphStyle]:
    base = ParagraphStyle("base", fontName="Helvetica", fontSize=10.5,
                          leading=15, textColor=DARK)
    return {
        "name": ParagraphStyle("name", parent=base, fontName="Helvetica-Bold",
                               fontSize=24, leading=28),
        "title": ParagraphStyle("title", parent=base, fontSize=13, leading=17,
                                textColor=ACCENT),
        "contact": ParagraphStyle("contact", parent=base, fontSize=9.5,
                                  leading=13, textColor=GREY),
        "h2": ParagraphStyle("h2", parent=base, fontName="Helvetica-Bold",
                             fontSize=11, leading=14, textColor=ACCENT,
                             spaceBefore=14, spaceAfter=4),
        "body": base,
        "entry_head": ParagraphStyle("entry_head", parent=base,
                                     fontName="Helvetica-Bold", fontSize=10.5,
                                     leading=14),
        "dates": ParagraphStyle("dates", parent=base, fontSize=9.5,
                                leading=14, textColor=GREY, alignment=2),
        "sub": ParagraphStyle("sub", parent=base, fontName="Helvetica-Oblique",
                              fontSize=10, leading=13, textColor=GREY),
        "bullet": ParagraphStyle("bullet", parent=base, leftIndent=14,
                                 bulletIndent=4, spaceAfter=2),
        "skill_group": ParagraphStyle("skill_group", parent=base,
                                      fontName="Helvetica-Bold", fontSize=10.5,
                                      leading=14),
        "skill_items": ParagraphStyle("skill_items", parent=base,
                                      fontSize=10.5, leading=14),
    }


def _section_title(story: list, styles: dict, title: str) -> None:
    story.append(_P(title.upper(), styles["h2"]))
    story.append(HRFlowable(width="100%", thickness=0.6, color=LIGHT_GREY,
                            spaceAfter=6, spaceBefore=0))


def _entry_table(story: list, styles: dict, left: str, dates: str) -> None:
    table = Table(
        [[_P(left, styles["entry_head"]), _P(dates, styles["dates"])]],
        colWidths=[130 * mm, 40 * mm],
    )
    table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
    ]))
    story.append(table)


def render_pdf(cv: dict, output_path: str | Path) -> Path:
    """Write the CV as a PDF to ``output_path`` and return its Path."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    styles = _styles()
    story: list = []

    # Header
    story.append(_P(cv["name"], styles["name"]))
    if cv["title"]:
        story.append(_P(cv["title"], styles["title"]))
    if cv["contact"]:
        contact = "  •  ".join(
            str(v) for v in cv["contact"].values() if v
        )
        story.append(Spacer(1, 3))
        story.append(_P(contact, styles["contact"]))
    story.append(Spacer(1, 4))
    story.append(HRFlowable(width="100%", thickness=1.2, color=ACCENT,
                            spaceAfter=4, spaceBefore=0))

    if cv["summary"]:
        _section_title(story, styles, "Summary")
        story.append(_P(cv["summary"], styles["body"]))

    if cv["experience"]:
        _section_title(story, styles, "Experience")
        for job in cv["experience"]:
            left = job.get("role", "")
            if job.get("company"):
                left += f" — {job['company']}"
            _entry_table(story, styles, left, date_range(job))
            if job.get("location"):
                story.append(_P(job["location"], styles["sub"]))
            for bullet in job.get("bullets", []):
                story.append(_P(bullet, styles["bullet"], bulletText="•"))
            story.append(Spacer(1, 4))

    if cv["education"]:
        _section_title(story, styles, "Education")
        for edu in cv["education"]:
            left = edu.get("degree", "")
            if edu.get("school"):
                left += f" — {edu['school']}"
            _entry_table(story, styles, left, date_range(edu))
            if edu.get("location"):
                story.append(_P(edu["location"], styles["sub"]))
            for detail in edu.get("details", []):
                story.append(_P(detail, styles["bullet"], bulletText="•"))
            story.append(Spacer(1, 4))

    if cv["skills"]:
        _section_title(story, styles, "Skills")
        rows = [
            [_P(group, styles["skill_group"]),
             _P(", ".join(items), styles["skill_items"])]
            for group, items in cv["skills"].items()
        ]
        table = Table(rows, colWidths=[40 * mm, 130 * mm])
        table.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 1),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
        ]))
        story.append(table)

    if cv["projects"]:
        _section_title(story, styles, "Projects")
        for proj in cv["projects"]:
            name = proj.get("name", "")
            if proj.get("technologies"):
                name += f" ({', '.join(proj['technologies'])})"
            story.append(_P(name, styles["entry_head"]))
            if proj.get("description"):
                story.append(_P(proj["description"], styles["body"]))
            if proj.get("link"):
                story.append(_P(proj["link"], styles["contact"]))
            story.append(Spacer(1, 4))

    if cv["languages"]:
        _section_title(story, styles, "Languages")
        for lang in cv["languages"]:
            text = lang.get("language", "")
            if lang.get("level"):
                text += f" — {lang['level']}"
            story.append(_P(text, styles["bullet"], bulletText="•"))

    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title=f"{cv['name']} — CV",
        author=cv["name"],
    )
    doc.build(story)
    return output_path
