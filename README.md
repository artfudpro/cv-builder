# CV Builder

Build a clean, professional CV from a simple data file — no word processor, no design tool, no fuss.

Write your CV once as a YAML (or JSON) file, then generate a **print-ready HTML page** and a **PDF** from it with one command. Change the data, re-run, and both outputs update. Your CV lives in version control as plain text, so it is easy to review, diff, and keep up to date.

## Features

- **Simple data format** — name, title, contact, summary, experience, education, skills, projects, languages. Only the name is required.
- **HTML output** — a single self-contained file (inline CSS, zero external dependencies) that opens in any browser and prints cleanly.
- **PDF output** — generated with ReportLab, with the same content as the HTML.
- **Three themes** — `professional` (default), `modern`, and `minimal`.
- **Forgiving input** — missing optional sections are simply left out; a file with just a name still builds.

## Install

Requires Python 3.9+.

```bash
git clone https://github.com/artfudpro/cv-builder.git
cd cv-builder
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Quick start

```bash
# Build both HTML and PDF from the example CV
python -m cv_builder build examples/alex-example.yaml --output output

# Open the result
open output/alex-example.html   # or double-click it
open output/alex-example.pdf
```

## The data-file format

A CV is a YAML (or JSON) mapping. Only `name` is required; everything else is optional.

```yaml
name: Alex Example
title: Frontend Developer

contact:
  email: alex@example.com
  phone: +1 555 010 2030
  location: Springfield
  website: https://example.com
  linkedin: https://linkedin.com/in/alexexample
  github: https://github.com/alexexample

summary: >
  Frontend developer with 4 years of experience building fast,
  accessible web applications with React and TypeScript.

experience:
  - role: Frontend Developer
    company: Example Corp
    location: Springfield
    start: "2022-01"
    end: Present
    bullets:
      - Built the customer dashboard used by 40,000 monthly users.
      - Led the migration to React hooks and TypeScript.

education:
  - degree: BSc Computer Science
    school: Example University
    start: "2016"
    end: "2020"
    details:
      - Graduated with honours.

skills:
  Languages:
    - JavaScript
    - TypeScript
  Tools:
    - Git
    - Docker

projects:
  - name: Skill Showcase
    description: A demo app in five frontend frameworks.
    technologies:
      - React
      - Vue
    link: https://example.com/skill-showcase

languages:
  - language: English
    level: Native
  - language: Spanish
    level: Intermediate
```

Notes:

- `start` / `end` are free-form strings — `"2022-01"`, `"2020"`, or `"Present"` all work. Omit `end` and it defaults to `Present`.
- `skills` can also be a flat list (`skills: [Python, Git]`).
- The same file works as JSON — just use a `.json` extension.
- See [`examples/alex-example.yaml`](examples/alex-example.yaml) for a complete working example (fictional person), and [`examples/alex-example.html`](examples/alex-example.html) for the HTML it produces.

## Usage

```
python -m cv_builder build <data.yaml> [--output dir] [--format html|pdf|both] [--theme NAME]
```

| Option | Default | Description |
| --- | --- | --- |
| `data.yaml` | — | Path to your CV data file (`.yaml`, `.yml`, or `.json`). |
| `--output`, `-o` | `output/` | Directory for the generated files. |
| `--format`, `-f` | `both` | `html`, `pdf`, or `both`. |
| `--theme` | `professional` | HTML theme: `professional`, `modern`, or `minimal`. (PDF always uses the professional layout.) |

Output files are named after the person, e.g. `output/alex-example.html` and `output/alex-example.pdf`.

Examples:

```bash
# HTML only, modern theme
python -m cv_builder build my-cv.yaml --format html --theme modern

# PDF only, into a specific folder
python -m cv_builder build my-cv.yaml --format pdf --output ~/Documents
```

## How to get a PDF

Three ways, in order of preference:

1. **Built-in (recommended):** `python -m cv_builder build my-cv.yaml --format pdf` — generates a real PDF with ReportLab. Requires `pip install -r requirements.txt`.
2. **From the HTML:** open the generated `.html` file in any browser and use *Print → Save as PDF*. The page has print styles (`@page` margins, no link underlines) so this looks clean.
3. **If ReportLab cannot be installed:** the HTML route above still works — the tool never fakes a PDF.

## Tests

```bash
python -m unittest discover -s tests -v
```

The tests load the example CV, check the HTML contains the key content, verify a real PDF is produced (valid `%PDF-` header), and build a minimal CV with only a name to confirm missing sections don't crash anything.

## Project layout

```
cv-builder/
├── cv_builder/
│   ├── __init__.py    # version
│   ├── __main__.py    # `python -m cv_builder` entry point
│   ├── cli.py         # argument parsing and the `build` command
│   ├── data.py        # YAML/JSON loading and validation
│   ├── html.py        # HTML rendering + themes
│   └── pdf.py         # PDF rendering (ReportLab)
├── examples/
│   ├── alex-example.yaml   # fictional example CV
│   └── alex-example.html   # HTML generated from it
├── tests/
│   ├── test_build.py
│   └── minimal.yaml        # minimal CV fixture
├── requirements.txt
└── README.md
```

## License

MIT — see [LICENSE](LICENSE).
