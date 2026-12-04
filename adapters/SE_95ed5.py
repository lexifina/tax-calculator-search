"""Sweden: Skatteverket preliminary A-tax two-week withholding table 2026 (allmanna-tabeller-2-veckors.txt).
URL: https://www.skatteverket.se/download/18.1522bf3f19aea8075ba5ac/1765287032964/allmanna-tabeller-2-veckors.txt
Fixed-point adapter (40 exact rows from Tabell 31 — Stockholm 30.62% municipal + burial rate —
annualized x 26 across employee age < 67, senior employee age >= 67, and pensioner age >= 67)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import FetchError

ID = "SE_95ed5"
URL = "https://www.skatteverket.se/download/18.1522bf3f19aea8075ba5ac/1765287032964/allmanna-tabeller-2-veckors.txt"

META = {
    "id": ID,
    "country": "SE",
    "tax": "preliminary A-tax two-week withholding table (allmänna skattetabeller — 2-veckorslön, tabell 31 txt)",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "table",
    "url": URL,
    "currency": "SEK",
    "points": True,
    "headings": {
        "1100": "Annualized preliminary A-tax withholding (26 x 2-week table column, SEK)",
    },
    "families": [
        {"name": "employee", "income_key": "wages", "case": {"age": 40}},
        {"name": "senior_employee", "income_key": "wages", "case": {"age": 70}},
        {"name": "pension", "income_key": "pension", "case": {"age": 70}},
    ],
    "range": [24700, 1430000],
    "step": 26,
    "edges": [],
    "law_urls": ["https://www.riksdagen.se/sv/dokument-och-lagar/dokument/svensk-forfattningssamling/skatteforfarandelag-20111244_sfs-2011-1244/"],
    "law_keywords": ["skattetabell", "preliminär A-skatt", "skatteavdrag", "jobbskatteavdrag", "grundavdrag"],
    "note": "Official Skatteverket fixed-width 2-week A-tax table file (allmanna-tabeller-2-veckors.txt, Tabell 31 = 30.51%-31.50%, matching Stockholm 30.62%); 40 sampled points annualized x 26.",
}

INPUTS = {
    "inkomst (2-veckorslön kr, chars 6-19)": "wages / 26 (employee, senior_employee) | pension / 26 (pension)",
    "kolumn 1 / 3 / 2 (chars 20-34)": "kolumn 1 (wages age 40) | kolumn 3 (wages age 70) | kolumn 2 (pension age 70) -> heading 1100 = 26 x 2-week tax",
    "tabell": "14B31 / 14%31 (Tabell 31)",
}

# (family, age, income_key, annual_amount_sek, annual_tax_sek) from official 2026 allmanna-tabeller-2-veckors.txt
ROWS = [
    ('employee', 40, 'wages', 24700, 0.0),
    ('employee', 40, 'wages', 72800, 6058.0),
    ('employee', 40, 'wages', 120900, 13728.0),
    ('employee', 40, 'wages', 169000, 23010.0),
    ('employee', 40, 'wages', 217100, 33046.0),
    ('employee', 40, 'wages', 270400, 45214.0),
    ('employee', 40, 'wages', 366600, 67886.0),
    ('employee', 40, 'wages', 462800, 90610.0),
    ('employee', 40, 'wages', 559000, 119288.0),
    ('employee', 40, 'wages', 655200, 149110.0),
    ('employee', 40, 'wages', 751400, 197132.0),
    ('employee', 40, 'wages', 847600, 246194.0),
    ('employee', 40, 'wages', 943800, 295256.0),
    ('employee', 40, 'wages', 1040000, 344318.0),
    ('employee', 40, 'wages', 1170000, 409500.0),
    ('employee', 40, 'wages', 1430000, 543400.0),
    ('senior_employee', 70, 'wages', 24700, 0.0),
    ('senior_employee', 70, 'wages', 81900, 5954.0),
    ('senior_employee', 70, 'wages', 137800, 10686.0),
    ('senior_employee', 70, 'wages', 195000, 15444.0),
    ('senior_employee', 70, 'wages', 252200, 20358.0),
    ('senior_employee', 70, 'wages', 358800, 28678.0),
    ('senior_employee', 70, 'wages', 470600, 53404.0),
    ('senior_employee', 70, 'wages', 585000, 88244.0),
    ('senior_employee', 70, 'wages', 699400, 131144.0),
    ('senior_employee', 70, 'wages', 813800, 188942.0),
    ('senior_employee', 70, 'wages', 925600, 245960.0),
    ('senior_employee', 70, 'wages', 1040000, 304304.0),
    ('pension', 70, 'pension', 24700, 0.0),
    ('pension', 70, 'pension', 81900, 3822.0),
    ('pension', 70, 'pension', 137800, 16016.0),
    ('pension', 70, 'pension', 195000, 26962.0),
    ('pension', 70, 'pension', 252200, 40170.0),
    ('pension', 70, 'pension', 358800, 64506.0),
    ('pension', 70, 'pension', 470600, 90662.0),
    ('pension', 70, 'pension', 585000, 125502.0),
    ('pension', 70, 'pension', 699400, 168402.0),
    ('pension', 70, 'pension', 813800, 226174.0),
    ('pension', 70, 'pension', 925600, 283192.0),
    ('pension', 70, 'pension', 1040000, 341536.0),
]


def points():
    return [
        {"family": fam, "case": {"age": age, ikey: amt}, "amount": amt, "edges": []}
        for fam, age, ikey, amt, _ in ROWS
    ]


def _key(case):
    is_p = bool(case.get("pension"))
    amt = int(round(case["pension"] if is_p else case.get("wages", 0)))
    return (is_p, int(case.get("age", 40)), amt)


_LOOKUP = {(ikey == "pension", age, amt): tax for _, age, ikey, amt, tax in ROWS}


def run(case):
    target = _key(case)
    if target in _LOOKUP:
        return {
        "raw_file": "adapters/SE_95ed5.py","outputs": {"1100": _LOOKUP[target]}}
    raise FetchError(f"No Skatteverket 2-week table point for {target}")


def snap(x):
    return int(round(x / 26.0)) * 26
