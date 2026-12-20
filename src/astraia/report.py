"""Everything derived from a report's answers. Pure: no Flask, no database.

- `ghg_metrics`: Scope 1 + 2 total and the intensity ratios ESRS E1-6 asks for.
- `coverage`: which ESRS disclosure requirements already have at least one answer.
- `export`: the whole report as JSON, grouped by ESRS standard and disclosure requirement.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from .disclosures import STEPS, Disclosure, Field, Step, disclosures

Data = Mapping[str, Mapping[str, Any]]


def answer(data: Data, step: Step, f: Field, company_name: str | None = None) -> Any:
    """The stored answer for a field, or None. `company_name` lives on the report itself."""
    if f.key == "company_name":
        return company_name
    value = (data.get(step.data_key) or {}).get(f.key)
    return None if value in ("", None) else value


def as_number(value: Any) -> float | None:
    """Numbers from current reports are floats; reports from the first prototype stored strings."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, int | float):
        return float(value)
    try:
        return float(str(value).replace(",", "."))
    except ValueError:
        return None


@dataclass(frozen=True)
class GhgMetrics:
    scope1: float | None
    scope2: float | None
    revenue: float | None
    employees: float | None

    @property
    def total(self) -> float | None:
        """Scope 1 + 2 in tCO2e. Scope 3 is not collected yet, so this is not E1-6's 'total'."""
        if self.scope1 is None and self.scope2 is None:
            return None
        return (self.scope1 or 0.0) + (self.scope2 or 0.0)

    @property
    def intensity_per_meur(self) -> float | None:
        """tCO2e per million euro of revenue: E1-6's intensity metric, restricted to Scope 1 + 2."""
        if self.total is None or not self.revenue:
            return None
        return self.total / (self.revenue / 1_000_000)

    @property
    def per_employee(self) -> float | None:
        if self.total is None or not self.employees:
            return None
        return self.total / self.employees


def ghg_metrics(data: Data) -> GhgMetrics:
    env = data.get("environment") or {}
    profile = data.get("profile") or {}
    return GhgMetrics(
        scope1=as_number(env.get("emissioni_scope1")),
        scope2=as_number(env.get("emissioni_scope2")),
        revenue=as_number(profile.get("fatturato")),
        employees=as_number(profile.get("dipendenti")),
    )


@dataclass(frozen=True)
class Coverage:
    disclosure: Disclosure
    answered: int
    fields: int

    @property
    def covered(self) -> bool:
        return self.answered > 0


def coverage(data: Data) -> list[Coverage]:
    """For each disclosure requirement in the wizard, how many of its fields have an answer."""
    counts: dict[str, list[int]] = {d.code: [0, 0] for d in disclosures()}
    for step in STEPS:
        for f in step.fields:
            if f.disclosure is None:
                continue
            counts[f.disclosure.code][1] += 1
            if answer(data, step, f) is not None:
                counts[f.disclosure.code][0] += 1
    return [Coverage(d, *counts[d.code]) for d in disclosures()]


def export(company_name: str, year: int, data: Data) -> dict[str, Any]:
    """The report as plain JSON: answers grouped by ESRS standard, then disclosure requirement."""
    standards: dict[str, dict[str, Any]] = {}
    unmapped: dict[str, Any] = {}
    for step in STEPS:
        for f in step.fields:
            value = answer(data, step, f, company_name)
            if f.kind.numeric:
                value = as_number(value)
            item = {"name": f.name, "value": value, **({"unit": f.unit} if f.unit else {})}
            if f.disclosure is None:
                unmapped[f.key] = item
                continue
            d = f.disclosure
            dr = standards.setdefault(d.standard, {}).setdefault(
                d.code, {"title": d.title, "pillar": d.pillar.value, "datapoints": {}}
            )
            dr["datapoints"][f.key] = item
    metrics = ghg_metrics(data)
    return {
        "company": company_name,
        "reporting_year": year,
        "esrs": standards,
        "other": unmapped,
        "metrics": {
            "ghg_scope_1_2_tco2e": metrics.total,
            "ghg_intensity_tco2e_per_meur": metrics.intensity_per_meur,
            "ghg_per_employee_tco2e": metrics.per_employee,
        },
        "coverage": {c.disclosure.code: {"answered": c.answered, "of": c.fields} for c in coverage(data)},
    }


# --- Formatting (Italian conventions: 16.100.000 and 175,5) -------------------------------


def format_number(value: Any, decimals: int = 1) -> str:
    number = as_number(value)
    if number is None:
        return "" if value is None else str(value)
    digits = 0 if number.is_integer() else decimals
    text = f"{number:,.{digits}f}"
    return text.replace(",", "\u2009").replace(".", ",").replace("\u2009", ".")


def format_money(value: Any) -> str:
    number = as_number(value)
    return "" if number is None else f"€ {format_number(round(number), 0)}"


def format_input(value: Any) -> str:
    """A stored answer as it goes back into a form field: numbers without separators or rounding."""
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    number = as_number(value)
    if number is None:
        return str(value)
    return str(int(number)) if number.is_integer() else repr(number).replace(".", ",")
