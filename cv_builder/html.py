"""Render a CV dict as a standalone, printable HTML page.

The output is a single self-contained HTML file: all CSS is inline, there
are no external dependencies (no fonts, no scripts, no images), so the file
works offline and prints cleanly from any browser (File > Print > Save as
PDF also works as a fallback PDF route).

Three themes are available: ``professional`` (default), ``modern`` and
``minimal``.
"""

from __future__ import annotations

import html as html_lib

from .data import date_range

THEMES = ("professional", "modern", "minimal")

_BASE_CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: Georgia, 'Times New Roman', serif; color: #1a1a1a;
       line-height: 1.5; background: #fff; }
.page { max-width: 820px; margin: 0 auto; padding: 48px 56px; }
header { border-bottom: 2px solid {accent}; padding-bottom: 16px; margin-bottom: 24px; }
h1 { font-size: 32px; letter-spacing: 0.5px; color: {heading}; }
h1 + .title { font-size: 18px; color: {accent}; margin-top: 4px; }
.contact { margin-top: 10px; font-size: 13.5px; color: #444; }
.contact span + span::before { content: " \\2022  "; color: #999; }
.contact a { color: {accent}; text-decoration: none; }
section { margin-bottom: 24px; }
h2 { font-size: 13px; text-transform: uppercase; letter-spacing: 1.6px;
     color: {accent}; border-bottom: 1px solid #ddd; padding-bottom: 4px;
     margin-bottom: 12px; }
.entry { margin-bottom: 16px; }
.entry-head { display: flex; justify-content: space-between; gap: 16px; }
.entry-head .left { font-weight: bold; }
.entry-head .dates { font-size: 13.5px; color: #555; white-space: nowrap; }
.entry .sub { font-style: italic; color: #444; margin-top: 1px; }
ul { margin: 6px 0 0 20px; }
li { margin-bottom: 3px; }
.skills-grid { display: grid; grid-template-columns: 160px 1fr; row-gap: 6px; }
.skills-grid dt { font-weight: bold; }
.skills-grid dd { color: #333; }
.languages li { list-style: none; margin-left: -20px; }
a { color: {accent}; }
@media print {
  body { font-size: 11.5pt; }
  .page { max-width: none; padding: 0; }
  a { text-decoration: none; color: inherit; }
  section { break-inside: avoid; }
}
@page { margin: 18mm 16mm; }
"""

_THEME_OVERRIDES = {
    "professional": {"accent": "#1f4e79", "heading": "#111111"},
    "modern": {
        "accent": "#0f766e",
        "heading": "#0f172a",
        # Modern theme: sans-serif body, coloured name block.
        "extra": """
body { font-family: 'Helvetica Neue', Arial, sans-serif; }
header { background: #0f766e; color: #fff; padding: 28px 32px;
         border-bottom: none; margin: -48px -56px 24px; }
h1, h1 + .title { color: #fff; }
.contact { color: #d7f0ec; }
.contact a { color: #fff; text-decoration: underline; }
""",
    },
    "minimal": {
        "accent": "#333333",
        "heading": "#111111",
        "extra": """
body { font-family: 'Helvetica Neue', Arial, sans-serif; }
h1 { font-size: 28px; font-weight: 400; }
h2 { border-bottom: none; color: #777; }
header { border-bottom: 1px solid #ccc; }
""",
    },
}


def _css(theme: str) -> str:
    overrides = _THEME_OVERRIDES[theme]
    css = _BASE_CSS.replace("{accent}", overrides["accent"]).replace("{heading}", overrides["heading"])
    return css + overrides.get("extra", "")


def _esc(text: str) -> str:
    return html_lib.escape(text, quote=True)


def _contact_line(contact: dict) -> str:
    parts = []
    order = ("email", "phone", "location", "website", "linkedin", "github")
    for key in order:
        value = contact.get(key)
        if not value:
            continue
        if key in ("website", "linkedin", "github") and value.startswith("http"):
            label = value.replace("https://", "").replace("http://", "")
            parts.append(f'<span><a href="{_esc(value)}">{_esc(label)}</a></span>')
        elif key == "email":
            parts.append(f'<span><a href="mailto:{_esc(value)}">{_esc(value)}</a></span>')
        else:
            parts.append(f"<span>{_esc(value)}</span>")
    return f'<div class="contact">{"".join(parts)}</div>' if parts else ""


def _section(title: str, body: str) -> str:
    return f'<section><h2>{_esc(title)}</h2>\n{body}</section>' if body.strip() else ""


def render_html(cv: dict, theme: str = "professional") -> str:
    """Render the normalised CV dict to a full HTML document string."""
    if theme not in THEMES:
        raise ValueError(f"Unknown theme {theme!r}; choose from {', '.join(THEMES)}")

    sections: list[str] = []

    if cv["summary"]:
        sections.append(_section("Summary", f"<p>{_esc(cv['summary'])}</p>"))

    if cv["experience"]:
        blocks = []
        for job in cv["experience"]:
            head = f'<div class="left">{_esc(job.get("role", ""))}'
            if job.get("company"):
                head += f' &mdash; {_esc(job["company"])}'
            head += "</div>"
            dates = _esc(date_range(job))
            sub = job.get("location", "")
            bullets = "".join(f"<li>{_esc(b)}</li>" for b in job.get("bullets", []))
            blocks.append(
                f'<div class="entry"><div class="entry-head">{head}'
                f'<div class="dates">{dates}</div></div>'
                + (f'<div class="sub">{_esc(sub)}</div>' if sub else "")
                + (f"<ul>{bullets}</ul>" if bullets else "")
                + "</div>"
            )
        sections.append(_section("Experience", "\n".join(blocks)))

    if cv["education"]:
        blocks = []
        for edu in cv["education"]:
            head = f'<div class="left">{_esc(edu.get("degree", ""))}'
            if edu.get("school"):
                head += f' &mdash; {_esc(edu["school"])}'
            head += "</div>"
            dates = _esc(date_range(edu))
            details = "".join(f"<li>{_esc(d)}</li>" for d in edu.get("details", []))
            sub = edu.get("location", "")
            blocks.append(
                f'<div class="entry"><div class="entry-head">{head}'
                f'<div class="dates">{dates}</div></div>'
                + (f'<div class="sub">{_esc(sub)}</div>' if sub else "")
                + (f"<ul>{details}</ul>" if details else "")
                + "</div>"
            )
        sections.append(_section("Education", "\n".join(blocks)))

    if cv["skills"]:
        rows = "".join(
            f"<dt>{_esc(group)}</dt><dd>{_esc(', '.join(items))}</dd>"
            for group, items in cv["skills"].items()
        )
        sections.append(_section("Skills", f'<dl class="skills-grid">{rows}</dl>'))

    if cv["projects"]:
        blocks = []
        for proj in cv["projects"]:
            name = _esc(proj.get("name", ""))
            if proj.get("link"):
                name = f'<a href="{_esc(proj["link"])}">{name}</a>'
            tech = f' <span class="sub">({_esc(", ".join(proj.get("technologies", [])))})</span>' \
                if proj.get("technologies") else ""
            desc = f"<p>{_esc(proj['description'])}</p>" if proj.get("description") else ""
            blocks.append(f'<div class="entry"><div class="left">{name}{tech}</div>{desc}</div>')
        sections.append(_section("Projects", "\n".join(blocks)))

    if cv["languages"]:
        items = "".join(
            f"<li><strong>{_esc(lang.get('language', ''))}</strong>"
            + (f" &mdash; {_esc(lang['level'])}" if lang.get("level") else "")
            + "</li>"
            for lang in cv["languages"]
        )
        sections.append(_section("Languages", f'<ul class="languages">{items}</ul>'))

    title = _esc(cv["name"])
    if cv["title"]:
        title += f" &mdash; {_esc(cv['title'])}"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
{_css(theme)}
</style>
</head>
<body>
<div class="page">
<header>
<h1>{_esc(cv["name"])}</h1>
{('<div class="title">' + _esc(cv["title"]) + "</div>") if cv["title"] else ""}
{_contact_line(cv["contact"])}
</header>
{chr(10).join(sections)}
</div>
</body>
</html>
"""
