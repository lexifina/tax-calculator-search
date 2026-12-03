"""Switzerland (Genève / GE): Barèmes 2027 de perception de l'impôt à la source (fichier ASCII).
URL: https://www.ge.ch/document/baremes-2027-perception-impot-source-format-ascii
Download: https://www.ge.ch/document/45604/telecharger (tar27ge.txt, ESTV standard 0601 format).
Fixed-point adapter. Source saved once: raw/CH_gebaremes2010/tar27ge.txt.
Heading 1100 (cantonal, communal, and direct federal income tax withheld at source).
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = "CH_gebaremes2010"
URL = "https://www.ge.ch/document/baremes-2027-perception-impot-source-format-ascii"
RAW_FILE = "tar27ge.txt"

META = {
    "id": ID,
    "country": "CH",
    "tax": "Genève Impôt à la source sur le revenu du travail (barèmes ASCII 2027)",
    "tax_year": "2027",
    "model_year": 2026,
    "kind": "table",
    "points": True,
    "currency": "CHF",
    "url": URL,
    "headings": {"1100": "Impôt à la source annuel (cantonal, communal et fédéral direct)"},
    "families": [
        {"name": "single", "income_key": "wages", "case": {"age": 40, "married": False, "children": [], "region": "GE"}},
        {"name": "single_1child", "income_key": "wages", "case": {"age": 40, "married": False, "children": [8], "region": "GE"}},
        {"name": "married_0children", "income_key": "wages", "case": {"age": 40, "married": True, "children": [], "region": "GE"}},
        {"name": "married_2children", "income_key": "wages", "case": {"age": 40, "married": True, "children": [6, 10], "region": "GE"}},
    ],
    "range": [0, 240000],
    "step": 12000,
    "edges": [29400, 51000, 72600, 99000],
}

INPUTS = {
    "revenu brut annuel": "wages (divided by 12 to look up monthly ESTV 0601 bracket)",
    "barème": "A0N (single), H1N (single_1child), B0N (married_0children), B2N (married_2children)",
    "canton": "region = GE",
}

_TARIFFS = None


def _load_tariffs():
    global _TARIFFS
    if _TARIFFS is not None:
        return _TARIFFS
    path = os.path.join(F.raw_dir(ID), RAW_FILE)
    data = {}
    with open(path, encoding="latin1") as f:
        for line in f:
            if not line.startswith("0601GE"):
                continue
            code = line[6:16].strip()
            if code not in ("A0N", "H1N", "B0N", "B2N"):
                continue
            start = int(line[24:33]) / 100.0
            mintax = int(line[45:54]) / 100.0
            rate_pct = int(line[54:59]) / 100.0
            data.setdefault(code, []).append((start, mintax, rate_pct))
    for code in data:
        data[code].sort(key=lambda x: x[0])
    _TARIFFS = data
    return _TARIFFS


def lookup_annual_tax(code, annual_wage):
    if annual_wage <= 0:
        return 0.0
    monthly = annual_wage / 12.0
    rows = _load_tariffs()[code]
    chosen = rows[0]
    for row in rows:
        if row[0] <= monthly + 1e-9:
            chosen = row
        else:
            break
    _, mintax, rate_pct = chosen
    monthly_tax = max(mintax, monthly * rate_pct / 100.0)
    return round(monthly_tax * 12.0, 2)


W_POINTS = [0, 12000, 24000, 30000, 36000, 48000, 60000, 72000, 84000, 96000, 120000, 150000, 180000, 240000]
FAM_CODES = [
    ("single", "A0N", {"age": 40, "married": False, "children": [], "region": "GE"}),
    ("single_1child", "H1N", {"age": 40, "married": False, "children": [8], "region": "GE"}),
    ("married_0children", "B0N", {"age": 40, "married": True, "children": [], "region": "GE"}),
    ("married_2children", "B2N", {"age": 40, "married": True, "children": [6, 10], "region": "GE"}),
]


def points():
    pts = []
    for fam, code, base_case in FAM_CODES:
        for w in W_POINTS:
            case = dict(base_case, wages=w)
            tax = lookup_annual_tax(code, w)
            pts.append(F.pt(fam, case, w, {"1100": tax}, META["edges"]))
    return F.number(pts)


run = F.runner(ID, points, raw_name=RAW_FILE)
