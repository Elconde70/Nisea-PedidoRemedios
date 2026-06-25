import re
import unicodedata

UNIT_ALIASES = {
    "miligramos": "mg",
    "miligramo": "mg",
    "mgs": "mg",
    "mg": "mg",
    "gramos": "g",
    "gramo": "g",
    "gr": "g",
    "g": "g",
    "mililitros": "ml",
    "mililitro": "ml",
    "ml": "ml",
    "ui": "ui",
    "iu": "ui",
}


def collapse_spaces(value):
    return re.sub(r"\s+", " ", str(value or "").strip())


def strip_accents(value):
    normalized = unicodedata.normalize("NFKD", value)
    return "".join(char for char in normalized if not unicodedata.combining(char))


def normalize_name(value):
    return strip_accents(collapse_spaces(value)).casefold()


def normalize_email(value):
    return collapse_spaces(value).casefold()


def normalize_unit(value):
    raw = strip_accents(collapse_spaces(value)).casefold().replace(".", "")
    return UNIT_ALIASES.get(raw, raw)
