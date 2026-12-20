# Astraia

Guided sustainability reporting for small and mid-sized companies. Banks, customers and investors increasingly ask SMEs for sustainability data in the vocabulary of the European Sustainability Reporting Standards (ESRS). Astraia turns the standards into five guided steps, maps every answer to the ESRS disclosure requirement it supports, and assembles a structured report with key metrics, an ESRS content index and a machine-readable export.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/hero-dark.svg">
  <img alt="Animated diagram: the five wizard steps fill in one after another; each of the 23 answers flows to its ESRS disclosure requirement and then into its section of the generated report, which ends with GHG metrics and a 13 of 13 ESRS index." src="docs/assets/hero-light.svg">
</picture>

<sub>Rendered by <code>python scripts/render_hero.py</code> from the wizard schema itself: rows are the fields in <code>astraia/disclosures.py</code>, pills are the ESRS requirements they map to, and the numbers are computed by <code>astraia/report.py</code> from the demo company.</sub>

## What it does

| Step                          | Collects                                                         | ESRS requirements          |
| ----------------------------- | ---------------------------------------------------------------- | -------------------------- |
| 1 · Company profile           | Legal name, HQ, sector, markets, headcount, revenue, mission     | SBM-1                      |
| 2 · Strategy and governance   | Business model, sustainability governance, double materiality    | SBM-1 · GOV-1 · IRO-1      |
| 3 · Environment               | Scope 1 and 2 emissions, mitigation actions, targets, waste, packaging | E1-3 · E1-4 · E1-6 · E5-5 |
| 4 · Social                    | Workforce, health and safety, training, suppliers, communities   | S1-6 · S1-13 · S1-14 · S2-1 · S3-1 |
| 5 · Governance                | Business conduct policies, CEO letter                            | G1-1                       |

From the answers, Astraia produces:

- **The report** (`/report`): four sections following the ESRS structure, with the CEO letter on top.
- **Key metrics:** Scope 1 + 2 emissions, GHG intensity per million euro of revenue (the intensity metric of E1-6, restricted to the scopes collected), and emissions per employee.
- **An ESRS content index:** every requirement the wizard covers, with how many of its datapoints have an answer.
- **A JSON export** (`/report.json`): answers grouped by standard and disclosure requirement, with units, ready for another system to consume.

Numbers can be typed the Italian way or the English way (`16.100.000`, `175,5`, `16,100,000.50`), and invalid input is returned to the form with a message next to the field.

| Dashboard                                     | Guided form, each field tagged with its requirement | Generated report                        |
| --------------------------------------------- | ------------------------------------------- | --------------------------------------- |
| ![Dashboard](docs/dashboard.png)              | ![Form](docs/form.png)                      | ![Report](docs/report.png)              |

## Design

```mermaid
flowchart LR
  schema["disclosures.py<br/>steps · fields · ESRS mapping"] --> validation["validation.py<br/>parse and check input"]
  schema --> report["report.py<br/>metrics · coverage · export"]
  schema --> views["views.py<br/>one handler for every step"]
  validation --> views
  report --> views
  views --> models["models.py<br/>Report: one JSON column"]
  models --> db[("SQLite")]
  views --> templates["templates<br/>generic step form · report"]
```

- **The wizard is data.** Every question is a `Field` in `disclosures.py`, carrying its label, help text, type, unit and ESRS requirement. The routes, the form, validation, the report, the JSON export and the figure above are all derived from it. Adding a disclosure means adding one `Field`, with no new route, template or migration.
- **A pure core.** `disclosures`, `validation` and `report` import neither Flask nor the database, so they are tested as plain functions.
- **One JSON document per report.** Each step writes its own section of a JSON column. Storage keys are unchanged from the first prototype, so existing reports still load, including numbers they stored as strings.
- **Safe by default.** Every form carries a per-session CSRF token. Free text is HTML-escaped before line breaks are added. Responses set `nosniff`, frame-deny and same-origin referrer headers. The app warns at startup if it is running with the development secret key.

## Run it

Requires Python 3.11 or later.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
flask --app astraia demo   # optional: fill the report with a fictional company
flask --app astraia run    # http://127.0.0.1:5000
```

| Variable               | Default                       | Purpose                                     |
| ---------------------- | ----------------------------- | ------------------------------------------- |
| `ASTRAIA_SECRET_KEY`   | a development key, with a warning | Signs the session and the CSRF token    |
| `ASTRAIA_DATABASE_URL` | `instance/astraia.db` (SQLite) | Any SQLAlchemy URL                       |
| `ASTRAIA_INSTANCE_PATH` | `./instance`                 | Where the default database lives           |

## Development

```bash
pytest                         # 48 tests: schema, parsing, metrics, export, views, CSRF, escaping
ruff check . && ruff format --check .
python scripts/render_hero.py  # regenerate the figure above
```

CI runs ruff and the test suite on Python 3.11, 3.12 and 3.13 for every pull request.

```
src/astraia/
├── __init__.py       app factory, filters, security headers
├── disclosures.py    the five steps, their fields and the ESRS mapping
├── validation.py     input parsing and validation
├── report.py         GHG metrics, ESRS coverage, JSON export, Italian number formatting
├── models.py         the Report model
├── views.py          dashboard, generic step handler, report, export
├── csrf.py           per-session CSRF tokens
├── cli.py            `flask --app astraia demo`
├── templates/        layout, dashboard, step form, report
└── static/
tests/                pytest suite
scripts/              render_hero.py
```

## Status and scope

A working prototype, first built in 2025, with the interface in Italian. The ESRS mapping is indicative: it shows a first-time reporter where each answer belongs, not whether the disclosure is complete, and it is not legal advice. Natural next steps are Scope 3 emissions, more datapoints per requirement, several reports per company, PDF output and digital tagging of the export.
