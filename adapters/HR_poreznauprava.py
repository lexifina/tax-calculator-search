"""Croatia: Porezna uprava — Primjeri izračuna poreza na dohodak za mlade (2025).

URL: https://kalkulator.porezna-uprava.hr/pdf/Primjeri_izracuna_za_mlade.pdf
Official worked examples of annual PIT assessment and employee pension contributions
(MIO I + II stup, 20%) for young employees up to age 25 (100% PIT reduction) and
ages 26 to 30 (50% PIT reduction), illustrated for Grad Samobor (18% / 27% rates) in 2025.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import FetchError, fetch

ID = "HR_poreznauprava"
URL = "https://kalkulator.porezna-uprava.hr/pdf/Primjeri_izracuna_za_mlade.pdf"
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "raw", ID)
PDF_PATH = os.path.join(RAW_DIR, "Primjeri_izracuna_za_mlade.pdf")
TXT_PATH = os.path.join(RAW_DIR, "examples_2025.txt")

FAMILIES = [
    {
        "name": "single_u25",
        "label": "Radnik do 25 g. (100% umanjenja, Grad Samobor)",
        "income_key": "wages",
        "case": {"age": 24, "married": False, "children": []},
    },
    {
        "name": "single_26_30",
        "label": "Radnik od 26 do 30 g. (50% umanjenja, Grad Samobor)",
        "income_key": "wages",
        "case": {"age": 28, "married": False, "children": []},
    },
]

META = {
    "id": ID,
    "country": "HR",
    "tax": "Personal Income Tax (Porez na dohodak — godišnji obračun za mlade)",
    "tax_year": "2025",
    "model_year": 2025,
    "kind": "pdf-example",
    "url": URL,
    "currency": "EUR",
    "points": True,
    "headings": {
        "1100": "Ukupna porezna obveza (nakon umanjenja za mlade, Grad Samobor 18%/27%)",
        "2100": "Ukupni doprinosi iz plaće (MIO I + II stup, 20%)",
    },
    "families": FAMILIES,
    "range": [9000, 32000],
    "step": 1000,
    "edges": [9000, 16000, 24000, 32000],
    "note": (
        "8 official 2025 worked examples from Porezna uprava PDF (Grad Samobor municipal PIT "
        "rates 18% / 27%): 4 gross annual wages (9,000; 16,000; 24,000; 32,000 EUR) for "
        "employees aged <=25 (100% reduction) and 26-30 (50% reduction)."
    ),
}

INPUTS = {
    "Bruto plaća (EUR godišnje)": "wages",
    "Dob radnika (do 25 g. / od 26 do 30 g.)": "age",
}

# Published 2025 worked examples in Primjeri_izracuna_za_mlade.pdf (p. 2, 2025 tables)
PUBLISHED_2025 = [
    ("single_u25", 24, 9000, 0.00, 1680.00),
    ("single_u25", 24, 16000, 0.00, 3200.00),
    ("single_u25", 24, 24000, 0.00, 4800.00),
    ("single_u25", 24, 32000, 0.00, 6400.00),
    ("single_26_30", 28, 9000, 0.00, 1680.00),
    ("single_26_30", 28, 16000, 504.00, 3200.00),
    ("single_26_30", 28, 24000, 1008.00, 4800.00),
    ("single_26_30", 28, 32000, 1656.00, 6400.00),
]


def _ensure_source():
    if os.path.exists(TXT_PATH) and os.path.getsize(TXT_PATH) > 100:
        return TXT_PATH
    if os.path.exists(PDF_PATH) and os.path.getsize(PDF_PATH) > 100:
        return PDF_PATH
    os.makedirs(RAW_DIR, exist_ok=True)
    body, _ = fetch(URL)
    with open(PDF_PATH, "wb") as f:
        f.write(body if isinstance(body, bytes) else body.encode("utf-8"))
    return PDF_PATH


def points():
    return [
        {
            "family": fam,
            "case": {"age": age, "married": False, "children": [], "wages": wages, "ext": {"lowerRate": 1800, "higherRate": 2700}},
            "amount": wages,
            "edges": [],
        }
        for fam, age, wages, _, _ in PUBLISHED_2025
    ]


def _key(case):
    return (
        int(case.get("age", 40)),
        bool(case.get("married", False)),
        len(case.get("children") or []),
        int(round(case.get("wages", 0))),
    )


def run(case):
    src = _ensure_source()
    target = _key(case)
    for fam, age, wages, pit, soc in PUBLISHED_2025:
        if (age, False, 0, wages) == target:
            return {
                "outputs": {"1100": pit, "2100": soc},
                "raw_file": f"raw/{ID}/{os.path.basename(src)}",
            }
    raise FetchError(f"No HR_poreznauprava 2025 worked example for case={case}")


def snap(x):
    return round(float(x), 2)
