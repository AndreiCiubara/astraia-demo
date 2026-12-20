import re
from pathlib import Path

from astraia.disclosures import STEP_BY_NUMBER, STEPS, Kind, disclosures

TEMPLATES = Path(__file__).parents[1] / "src" / "astraia" / "templates"


def test_steps_are_numbered_one_to_five():
    assert [s.number for s in STEPS] == [1, 2, 3, 4, 5]
    assert set(STEP_BY_NUMBER) == {1, 2, 3, 4, 5}


def test_storage_keys_match_the_first_prototype():
    # Reports saved before the rewrite must keep loading.
    assert [s.data_key for s in STEPS] == ["profile", "strategy", "environment", "social", "governance"]
    keys = [f.key for s in STEPS for f in s.fields]
    assert len(keys) == len(set(keys)) == 23


def test_disclosure_codes_are_well_formed_and_consistent():
    pattern = re.compile(r"^(SBM|GOV|IRO)-\d$|^(E\d|S\d|G\d)-\d{1,2}$")
    for d in disclosures():
        assert pattern.match(d.code), d.code
        assert d.standard == "ESRS 2" or d.code.startswith(d.standard + "-")


def test_every_mapped_field_appears_in_the_report_template():
    report = (TEMPLATES / "report.html").read_text()
    for step in STEPS:
        for f in step.fields:
            if f.key == "company_name":
                assert "report.company_name" in report
            else:
                assert re.search(rf"\b{step.data_key}\.{f.key}\b", report), f.key


def test_numeric_fields_carry_units_where_they_need_them():
    numeric = {f.key: f for s in STEPS for f in s.fields if f.kind.numeric}
    assert set(numeric) == {"dipendenti", "fatturato", "emissioni_scope1", "emissioni_scope2"}
    assert numeric["fatturato"].unit == "EUR"
    assert numeric["emissioni_scope1"].unit == numeric["emissioni_scope2"].unit == "tCO2e"
    assert numeric["dipendenti"].kind is Kind.INTEGER


def test_disclosures_follow_the_order_of_the_standards():
    assert [d.code for d in disclosures()] == [
        "GOV-1",
        "SBM-1",
        "IRO-1",
        "E1-3",
        "E1-4",
        "E1-6",
        "E5-5",
        "S1-6",
        "S1-13",
        "S1-14",
        "S2-1",
        "S3-1",
        "G1-1",
    ]
