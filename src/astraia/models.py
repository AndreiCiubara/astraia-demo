"""Persistence. One `Report` row holds every answer in a JSON column, one section per step."""

from __future__ import annotations

from typing import Any

from flask_sqlalchemy import SQLAlchemy

from .disclosures import STEPS, Step

db = SQLAlchemy()


def _empty_data() -> dict[str, dict[str, Any]]:
    return {step.data_key: {} for step in STEPS}


def _no_steps_done() -> dict[str, bool]:
    return {step.flag: False for step in STEPS}


class Report(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    company_name = db.Column(db.String(200), default="La Tua Azienda")
    report_year = db.Column(db.Integer, default=2025)
    data = db.Column(db.JSON, default=_empty_data)
    steps_completed = db.Column(db.JSON, default=_no_steps_done)

    @classmethod
    def current(cls) -> Report:
        """The report being edited. Astraia is single-report for now; the first row is it."""
        report = db.session.execute(db.select(cls).order_by(cls.id).limit(1)).scalar_one_or_none()
        if report is None:
            report = cls()
            db.session.add(report)
            db.session.commit()
        return report

    def section(self, step: Step) -> dict[str, Any]:
        return dict((self.data or {}).get(step.data_key) or {})

    def is_done(self, step: Step) -> bool:
        return bool((self.steps_completed or {}).get(step.flag))

    @property
    def progress(self) -> int:
        """Completed steps as a whole percentage."""
        return round(100 * sum(self.is_done(step) for step in STEPS) / len(STEPS))

    def save_step(self, step: Step, values: dict[str, Any]) -> None:
        """Store a validated step and mark it complete.

        JSON columns only notice reassignment, not in-place mutation, so both dicts are copied.
        """
        values = dict(values)
        if "company_name" in values:
            self.company_name = values.pop("company_name")
        self.data = {**(self.data or {}), step.data_key: values}
        self.steps_completed = {**(self.steps_completed or {}), step.flag: True}
        db.session.commit()
