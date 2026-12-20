"""Form validation for wizard steps. Pure: takes a mapping of strings, returns values or errors."""

from __future__ import annotations

import math
import re
from collections.abc import Mapping
from dataclasses import dataclass, field

from .disclosures import Field, Kind, Step

Value = str | int | float | None

REQUIRED = "Campo obbligatorio."
TOO_LONG = "Testo troppo lungo (massimo {limit} caratteri)."
NOT_INTEGER = "Inserisci un numero intero, senza decimali."
NOT_NUMBER = "Inserisci un numero valido, ad esempio 175 o 175,5."
NEGATIVE = "Il valore non può essere negativo."

_THOUSANDS_DOTS = re.compile(r"^\d{1,3}(\.\d{3})+$")
_THOUSANDS_COMMAS = re.compile(r"^\d{1,3}(,\d{3}){2,}$")


@dataclass
class Cleaned:
    values: dict[str, Value] = field(default_factory=dict)
    errors: dict[str, str] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return not self.errors


def parse_number(raw: str) -> float:
    """Parse a number written the Italian or the English way.

    Accepts "175", "175.5", "175,5", "16.100.000", "16,100,000" and "16,100,000.50". A lone group
    of three digits after a dot ("1.234") reads as thousands, as an Italian user means it.
    Raises ValueError for anything else.
    """
    text = raw.strip().replace(" ", "").replace("\u00a0", "").replace("€", "")
    if _THOUSANDS_DOTS.match(text):
        text = text.replace(".", "")
    elif _THOUSANDS_COMMAS.match(text):
        text = text.replace(",", "")
    elif "," in text and "." in text:
        # Whichever separator comes last is the decimal one.
        if text.rfind(",") > text.rfind("."):
            text = text.replace(".", "").replace(",", ".")
        else:
            text = text.replace(",", "")
    elif text.count(",") == 1:
        text = text.replace(",", ".")
    try:
        value = float(text)
    except ValueError:
        value = math.nan
    if not math.isfinite(value):
        raise ValueError(f"not a number: {raw!r}")
    return value


def clean_field(f: Field, raw: str | None) -> tuple[Value, str | None]:
    text = (raw or "").strip()
    if not text:
        return None, REQUIRED if f.required else None
    if not f.kind.numeric:
        if len(text) > f.max_length:
            return text, TOO_LONG.format(limit=f.max_length)
        return text, None
    try:
        number = parse_number(text)
    except ValueError:
        return text, NOT_NUMBER
    if number < 0:
        return text, NEGATIVE
    if f.kind is Kind.INTEGER:
        if not number.is_integer():
            return text, NOT_INTEGER
        return int(number), None
    return number, None


def clean(step: Step, form: Mapping[str, str]) -> Cleaned:
    """Validate every field of `step`. On error, `values` keeps the raw input for re-display."""
    result = Cleaned()
    for f in step.fields:
        value, error = clean_field(f, form.get(f.key))
        result.values[f.key] = value
        if error:
            result.errors[f.key] = error
    return result
