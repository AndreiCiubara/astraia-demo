import pytest

from astraia.disclosures import STEP_BY_NUMBER
from astraia.validation import NEGATIVE, NOT_INTEGER, NOT_NUMBER, REQUIRED, clean, parse_number

PROFILE = STEP_BY_NUMBER[1]
ENVIRONMENT = STEP_BY_NUMBER[3]


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("175", 175.0),
        ("175.5", 175.5),
        ("175,5", 175.5),
        ("16.100.000", 16_100_000.0),
        ("16,100,000", 16_100_000.0),
        ("16.100.000,50", 16_100_000.5),
        ("16,100,000.50", 16_100_000.5),
        ("€ 1 250", 1250.0),
    ],
)
def test_parse_number_reads_italian_and_english_notation(raw, expected):
    assert parse_number(raw) == expected


@pytest.mark.parametrize("raw", ["abc", "1,2,3", "nan", "inf", ""])
def test_parse_number_rejects_garbage(raw):
    with pytest.raises(ValueError, match="not a number"):
        parse_number(raw)


def test_required_field_and_blank_optionals():
    result = clean(PROFILE, {"company_name": "  ", "sede": "   "})
    assert result.errors == {"company_name": REQUIRED}
    assert result.values["sede"] is None


def test_text_is_trimmed_and_numbers_are_typed():
    result = clean(PROFILE, {"company_name": " Acme ", "dipendenti": "85", "fatturato": "16.100.000"})
    assert result.ok
    assert result.values["company_name"] == "Acme"
    assert result.values["dipendenti"] == 85
    assert isinstance(result.values["dipendenti"], int)
    assert result.values["fatturato"] == 16_100_000.0


def test_numeric_errors_keep_the_raw_input():
    result = clean(PROFILE, {"company_name": "Acme", "dipendenti": "85,5", "fatturato": "tanti"})
    assert result.errors == {"dipendenti": NOT_INTEGER, "fatturato": NOT_NUMBER}
    assert result.values["fatturato"] == "tanti"


def test_negative_emissions_are_rejected():
    result = clean(ENVIRONMENT, {"emissioni_scope1": "-3"})
    assert result.errors == {"emissioni_scope1": NEGATIVE}


def test_text_length_is_capped():
    result = clean(PROFILE, {"company_name": "x" * 201})
    assert "company_name" in result.errors
