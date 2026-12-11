"""Load and validate CV data files (YAML or JSON).

The data format is a plain mapping, e.g.:

    name: Alex Example
    title: Frontend Developer
    contact:
      email: alex@example.com
      phone: +1 555 010 2030
      location: Springfield
      website: https://example.com
      linkedin: https://linkedin.com/in/alexexample
      github: https://github.com/alexexample
    summary: Short professional summary.
    experience:
      - role: Frontend Developer
        company: Example Corp
        location: Springfield
        start: "2022-01"
        end: Present
        bullets:
          - Did something useful.
    education:
      - degree: BSc Computer Science
        school: Example University
        start: "2016"
        end: "2020"
    skills:
      JavaScript: [React, Vue, TypeScript]
      Tools: [Git, Docker]
    projects:
      - name: Cool Project
        description: What it does.
        technologies: [Python, React]
        link: https://example.com/cool-project
    languages:
      - language: English
        level: Native
      - language: Spanish
        level: Intermediate

Only ``name`` is required. Every other section is optional, so a minimal
file with just a name still builds.
"""

from __future__ import annotations

import json
from pathlib import Path

import yaml

REQUIRED_FIELDS = ("name",)

# Optional top-level sections and the fields each entry may carry.
# Unknown keys are ignored (with a warning in the CLI), never fatal.
_EXPERIENCE_FIELDS = {"role", "company", "location", "start", "end", "bullets"}
_EDUCATION_FIELDS = {"degree", "school", "location", "start", "end", "details"}
_PROJECT_FIELDS = {"name", "description", "technologies", "link"}
_LANGUAGE_FIELDS = {"language", "level"}
_CONTACT_FIELDS = {"email", "phone", "location", "website", "linkedin", "github"}


class CVDataError(ValueError):
    """Raised when a CV data file is missing, malformed, or invalid."""


def load_cv(path: str | Path) -> dict:
    """Load a CV data file (YAML or JSON) and return a normalised dict.

    Raises:
        CVDataError: if the file cannot be read, parsed, or is invalid.
    """
    path = Path(path)
    if not path.is_file():
        raise CVDataError(f"Data file not found: {path}")

    text = path.read_text(encoding="utf-8")
    suffix = path.suffix.lower()
    try:
        if suffix == ".json":
            raw = json.loads(text)
        else:
            # YAML is a superset of JSON, so .yaml/.yml (and anything else)
            # goes through the YAML parser.
            raw = yaml.safe_load(text)
    except (yaml.YAMLError, json.JSONDecodeError) as exc:
        raise CVDataError(f"Could not parse {path}: {exc}") from exc

    if raw is None:
        raw = {}
    if not isinstance(raw, dict):
        raise CVDataError(
            f"CV data must be a mapping at the top level, got {type(raw).__name__}"
        )
    return _normalise(raw)


def _normalise(data: dict) -> dict:
    """Validate required fields and normalise optional sections."""
    missing = [f for f in REQUIRED_FIELDS if not data.get(f)]
    if missing:
        raise CVDataError(f"Missing required field(s): {', '.join(missing)}")

    cv: dict = {
        "name": str(data["name"]).strip(),
        "title": str(data.get("title") or "").strip(),
        "contact": _contact(data.get("contact") or {}),
        "summary": str(data.get("summary") or "").strip(),
        "experience": _entries(data.get("experience") or [], _EXPERIENCE_FIELDS, "experience"),
        "education": _entries(data.get("education") or [], _EDUCATION_FIELDS, "education"),
        "skills": _skills(data.get("skills") or {}),
        "projects": _entries(data.get("projects") or [], _PROJECT_FIELDS, "projects"),
        "languages": _entries(data.get("languages") or [], _LANGUAGE_FIELDS, "languages"),
    }
    return cv


def _contact(raw) -> dict:
    if not isinstance(raw, dict):
        raise CVDataError("`contact` must be a mapping")
    contact = {}
    for key in _CONTACT_FIELDS:
        value = raw.get(key)
        if value is not None:
            contact[key] = str(value).strip()
    return contact


def _entries(raw, allowed: set, section: str) -> list[dict]:
    if raw is None:
        return []
    if not isinstance(raw, list):
        raise CVDataError(f"`{section}` must be a list")
    entries = []
    for item in raw:
        if not isinstance(item, dict):
            raise CVDataError(f"Each `{section}` entry must be a mapping")
        entry = {}
        for key, value in item.items():
            if key not in allowed:
                continue  # ignore unknown keys
            if key in ("bullets", "technologies", "details"):
                entry[key] = [str(v) for v in value] if isinstance(value, list) else [str(value)]
            elif value is not None:
                entry[key] = str(value).strip()
        entries.append(entry)
    return entries


def _skills(raw) -> dict[str, list[str]]:
    """Accept skills as a mapping of group -> list, or a flat list."""
    if raw is None:
        return {}
    if isinstance(raw, list):
        return {"Skills": [str(s) for s in raw]}
    if isinstance(raw, dict):
        skills = {}
        for group, items in raw.items():
            if isinstance(items, list):
                skills[str(group)] = [str(i) for i in items]
            elif items is not None:
                skills[str(group)] = [str(items)]
        return skills
    raise CVDataError("`skills` must be a mapping or a list")


def date_range(entry: dict) -> str:
    """Format a start/end pair as e.g. 'Jan 2022 – Present'."""
    start = entry.get("start", "")
    end = entry.get("end", "") or "Present"
    if start and end:
        return f"{start} – {end}"
    return start or end
