import pytest

from astraia.cli import DEMO
from astraia.report import as_number, coverage, export, format_input, format_money, format_number, ghg_metrics

DATA = {
    "profile": {"dipendenti": 85, "fatturato": 16_100_000.0},
    "environment": {"emissioni_scope1": 175.0, "emissioni_scope2": 230.0},
}


def test_ghg_metrics():
    m = ghg_metrics(DATA)
    assert m.total == 405.0
    assert m.intensity_per_meur == pytest.approx(405 / 16.1)
    assert m.per_employee == pytest.approx(405 / 85)


def test_ghg_metrics_with_missing_inputs():
    assert ghg_metrics({}).total is None
    only_scope1 = ghg_metrics({"environment": {"emissioni_scope1": 10}})
    assert only_scope1.total == 10
    assert only_scope1.intensity_per_meur is None
    assert ghg_metrics({**DATA, "profile": {"fatturato": 0}}).intensity_per_meur is None


def test_reports_from_the_first_prototype_stored_strings():
    legacy = {
        "profile": {"fatturato": "16100000"},
        "environment": {"emissioni_scope1": "175", "emissioni_scope2": ""},
    }
    m = ghg_metrics(legacy)
    assert m.total == 175
    assert m.revenue == 16_100_000
    assert as_number("not a number") is None


def test_coverage_counts_answers_per_disclosure():
    by_code = {c.disclosure.code: c for c in coverage(DATA)}
    assert by_code["E1-6"].answered == by_code["E1-6"].fields == 2
    assert by_code["SBM-1"].answered == 2
    assert by_code["SBM-1"].fields == 7  # six profile fields plus the business model in step 2
    assert not by_code["G1-1"].covered


def test_export_groups_answers_by_standard_and_disclosure():
    out = export("Acme", 2025, DATA)
    assert out["company"] == "Acme"
    e16 = out["esrs"]["E1"]["E1-6"]
    assert e16["title"] == "Gross Scopes 1, 2, 3 and Total GHG emissions"
    assert e16["datapoints"]["emissioni_scope1"] == {
        "name": "Scope 1 GHG emissions",
        "value": 175.0,
        "unit": "tCO2e",
    }
    assert out["other"]["company_name"]["value"] == "Acme"
    assert out["metrics"]["ghg_scope_1_2_tco2e"] == 405.0
    assert out["coverage"]["E1-6"] == {"answered": 2, "of": 2}


@pytest.mark.parametrize(
    ("value", "text"),
    [(16_100_000, "16.100.000"), (175.5, "175,5"), (25.155, "25,2"), (None, ""), ("abc", "abc")],
)
def test_format_number_uses_italian_separators(value, text):
    assert format_number(value) == text


def test_format_money_and_input():
    assert format_money(16_100_000.4) == "€ 16.100.000"
    assert format_input(175.5) == "175,5"
    assert format_input(16_100_000.0) == "16100000"
    assert format_input(None) == ""


def test_demo_data_covers_every_disclosure():
    data = {k: {f: v for f, v in fields.items() if f != "company_name"} for k, fields in DEMO.items()}
    assert all(c.covered for c in coverage(data))
