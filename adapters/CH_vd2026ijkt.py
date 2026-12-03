"""Switzerland (Vaud / VD): Barèmes 2026 I, J, K de l'impôt à la source sur prestations en capital (ESTV 0600).
URL: https://www.vd.ch/fileadmin/user_upload/organisation/dfin/aci/fichiers_pdf/2026_IJK.txt
Fixed-point adapter. Source saved once in raw/CH_vd2026ijkt/2026_IJK.txt.
Heading 1100 (cantonal, communal, and direct federal tax withheld at source on lump-sum pension capital benefits).
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = "CH_vd2026ijkt"
URL = "https://www.vd.ch/fileadmin/user_upload/organisation/dfin/aci/fichiers_pdf/2026_IJK.txt"
RAW_FILE = "2026_IJK.txt"

META = {
    "id": ID,
    "country": "CH",
    "tax": "Vaud Impôt à la source sur prestations en capital (barèmes I/J/K 2026)",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "table",
    "points": True,
    "currency": "CHF",
    "url": URL,
    "headings": {"1100": "Impôt à la source sur prestations en capital (cantonal, communal et fédéral direct)"},
    "families": [
        {"name": "single", "income_key": "capitalWithdrawal", "case": {"age": 65, "married": False, "children": [], "region": "VD"}},
        {"name": "married_0children", "income_key": "capitalWithdrawal", "case": {"age": 65, "married": True, "children": [], "region": "VD"}},
        {"name": "married_2children", "income_key": "capitalWithdrawal", "case": {"age": 65, "married": True, "children": [10, 14], "region": "VD"}},
    ],
    "range": [10000, 1000000],
    "step": 50000,
    "edges": [50000, 100000, 200000, 500000],
}

INPUTS = {
    "prestation en capital": "capitalWithdrawal (lump-sum pension payout in CHF)",
    "barème": "I (single), J (married_0children), K (married_2children)",
    "canton": "region = VD",
}

_TARIFFS = None


def _load_tariffs():
    global _TARIFFS
    if _TARIFFS is not None:
        return _TARIFFS
    path = os.path.join(F.raw_dir(ID), RAW_FILE)
    data = {}
    with open(path, "r", encoding="latin-1") as f:
        for line in f:
            if not line.startswith("0600VD"):
                continue
            code = line[6:16].strip()
            if code not in ("I", "J", "K"):
                continue
            start = int(line[24:33]) / 100.0
            mintax = int(line[45:54]) / 100.0
            rate_pct = int(line[54:59]) / 100.0
            data.setdefault(code, []).append((start, mintax, rate_pct))
    for code in data:
        data[code].sort(key=lambda x: x[0])
    _TARIFFS = data
    return _TARIFFS


def lookup_tax(code, amount):
    if amount <= 0:
        return 0.0
    rows = _load_tariffs()[code]
    chosen = rows[0]
    for row in rows:
        if row[0] <= amount + 1e-9:
            chosen = row
        else:
            break
    _, mintax, rate_pct = chosen
    return round(max(mintax, amount * rate_pct / 100.0), 2)


CAP_POINTS = [10000, 25000, 50000, 75000, 100000, 150000, 200000, 300000, 500000, 750000, 1000000]
FAM_CODES = [
    ("single", "I", {"age": 65, "married": False, "children": [], "region": "VD"}),
    ("married_0children", "J", {"age": 65, "married": True, "children": [], "region": "VD"}),
    ("married_2children", "K", {"age": 65, "married": True, "children": [10, 14], "region": "VD"}),
]


def points():
    pts = []
    for fam, code, base_case in FAM_CODES:
        for amt in CAP_POINTS:
            case = dict(base_case, capitalWithdrawal=amt)
            tax = lookup_tax(code, amt)
            pts.append(F.pt(fam, case, amt, {"1100": tax}, META["edges"]))
    return F.number(pts)


run = F.runner(ID, points, raw_name=RAW_FILE)
