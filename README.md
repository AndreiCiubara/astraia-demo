# Astraia: guided CSRD sustainability reporting

**Astraia** helps small and mid-sized companies produce their first sustainability report under the EU
**Corporate Sustainability Reporting Directive (CSRD)**. Instead of facing a 100-page standard, the user
goes through five guided steps, and Astraia assembles the answers into a structured report.

![Dashboard](docs/dashboard.png)

## How it works

| Step | Collects | ESRS area |
|---|---|---|
| 1 · Company profile | HQ, sector, markets, headcount, revenue, mission | General disclosures |
| 2 · Strategy & governance | Business model, sustainability governance, materiality analysis | ESRS 2 |
| 3 · Environment | Scope 1 & 2 emissions, mitigation policies, climate targets, waste, packaging | E1 · E5 |
| 4 · Social | Workforce composition, health & safety, training, suppliers, local communities | S1 · S2 · S3 |
| 5 · Governance | Business conduct, CEO letter | G1 |

A progress bar tracks completion. At any point `/report` renders the report from whatever has been
filled in so far.

![Generated report](docs/report.png)

## Design choices

- **One JSON document per report.** Every step writes into its own section of a single `JSON` column
  (SQLAlchemy), so adding a disclosure means adding a form field, not a migration.
- **Server-rendered, no JavaScript framework.** Flask + Jinja templates keep the prototype small and easy to audit.
- **Safe rendering of free text.** Multi-line answers are HTML-escaped before line breaks are added
  (`nl2br` filter), so form input can't inject markup into the report.

## Run it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python app.py            # http://127.0.0.1:5000
```

The SQLite database (`astraia_guided.db`) is created on first start. Set `ASTRAIA_SECRET_KEY` for
anything beyond local use, and `FLASK_DEBUG=1` to enable the debugger.

## Project layout

```
app.py              Flask app: model, routes for the five steps and the report
templates/          Jinja templates (layout, dashboard, one per step, report)
static/styles.css   Styling
docs/               Screenshots
```

## Status

Prototype built in 2025 (UI in Italian). Next steps would be ESRS datapoint coverage, multiple
reports per company, and PDF/XBRL export.
