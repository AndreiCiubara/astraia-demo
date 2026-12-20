"""HTTP layer: one generic handler serves all five steps, because the steps are data."""

from __future__ import annotations

from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, url_for
from werkzeug.wrappers import Response

from . import report as reporting
from .disclosures import STEP_BY_NUMBER, STEPS
from .models import Report
from .validation import clean

bp = Blueprint("wizard", __name__)


@bp.get("/")
def index() -> str:
    current = Report.current()
    covered = [c for c in reporting.coverage(current.data or {}) if c.covered]
    return render_template(
        "index.html",
        report=current,
        steps=STEPS,
        covered=len(covered),
        total=len(reporting.coverage({})),
    )


@bp.route("/step/<int:number>", methods=["GET", "POST"])
def step(number: int) -> str | Response | tuple[str, int]:
    step = STEP_BY_NUMBER.get(number) or abort(404)
    current = Report.current()
    if request.method == "POST":
        result = clean(step, request.form)
        if not result.ok:
            flash("Controlla i campi evidenziati.", "error")
            return render_template("step.html", step=step, values=result.values, errors=result.errors), 422
        current.save_step(step, result.values)
        flash(step.saved_message, "success")
        return redirect(url_for("wizard.index"))

    values = current.section(step)
    values["company_name"] = current.company_name
    return render_template("step.html", step=step, values=values, errors={})


@bp.get("/report")
def report() -> str:
    current = Report.current()
    data = current.data or {}
    return render_template(
        "report.html",
        report=current,
        data=data,
        metrics=reporting.ghg_metrics(data),
        coverage=reporting.coverage(data),
    )


@bp.get("/report.json")
def report_json() -> Response:
    current = Report.current()
    return jsonify(reporting.export(current.company_name, current.report_year, current.data or {}))
