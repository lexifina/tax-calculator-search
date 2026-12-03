"""Switzerland (Ticino / TI): Tabelle di calcolo dell'imposta alla fonte 2026 (Tabelle A e B).
URL: https://www4.ti.ch/dfe/dc/dichiarazione/imposte-alla-fonte-1/tabelle-di-calcolo-dellimposta-alla-fonte
Downloads: Tabella A (single, A0-A9) and Tabella B (married single earner, B0-B9), Edizione 2026.
Fixed-point adapter. Sources saved once in raw/CH_titabelledi/.
Heading 1100 (cantonal, communal, and direct federal income tax withheld at source).
"""
import os, re, sys, subprocess

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = "CH_titabelledi"
URL = "https://www4.ti.ch/dfe/dc/dichiarazione/imposte-alla-fonte-1/tabelle-di-calcolo-dellimposta-alla-fonte"
RAW_A = "Tabella_A_2026.pdf"
RAW_B = "Tabella_B_2026.pdf"

META = {
    "id": ID,
    "country": "CH",
    "tax": "Ticino Imposta alla fonte (Tabelle A e B, Edizione 2026)",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "table",
    "points": True,
    "currency": "CHF",
    "url": URL,
    "headings": {"1100": "Imposta alla fonte annuale (cantonale, comunale e federale diretta)"},
    "families": [
        {"name": "single", "income_key": "wages", "case": {"age": 40, "married": False, "children": [], "region": "TI"}},
        {"name": "married_0children", "income_key": "wages", "case": {"age": 40, "married": True, "children": [], "region": "TI"}},
        {"name": "married_2children", "income_key": "wages", "case": {"age": 40, "married": True, "children": [6, 10], "region": "TI"}},
    ],
    "range": [0, 360000],
    "step": 12000,
    "edges": [30000, 60000, 120000, 240000],
}

INPUTS = {
    "reddito annuale in CHF": "wages (bracket lookup in official 2026 PDF table)",
    "tabella": "A0 (single), B0 (married_0children), B2 (married_2children)",
    "canton": "region = TI",
}

_TABLES = None


def _parse_pdf(path):
    out = subprocess.check_output(["pdftotext", "-layout", path, "-"], text=True)
    rows = []
    for line in out.splitlines():
        m = re.match(r"^\s*(\d+)\s*-\s*(\d+)\s+(.*)$", line)
        if m:
            lo, hi = int(m.group(1)), int(m.group(2))
            nums = [float(x) for x in re.findall(r"\d+\.\d+", m.group(3))]
            if len(nums) >= 9:
                rows.append((lo, hi, nums))
    rows.sort(key=lambda r: r[0])
    return rows


def _load_tables():
    global _TABLES
    if _TABLES is not None:
        return _TABLES
    d = F.raw_dir(ID)
    _TABLES = {
        "A": _parse_pdf(os.path.join(d, RAW_A)),
        "B": _parse_pdf(os.path.join(d, RAW_B)),
    }
    return _TABLES


def lookup_annual_tax(table_key, col_idx, annual_wage):
    if annual_wage <= 0:
        return 0.0
    rows = _load_tables()[table_key]
    chosen = rows[-1]
    for lo, hi, nums in rows:
        if lo <= annual_wage <= hi:
            chosen = (lo, hi, nums)
            break
    rate_pct = chosen[2][col_idx]
    return round(annual_wage * rate_pct / 100.0, 2)


W_POINTS = [0, 12000, 24000, 30000, 36000, 48000, 60000, 72000, 84000, 96000, 120000, 150000, 180000, 240000, 360000]
FAM_SPECS = [
    ("single", "A", 0, {"age": 40, "married": False, "children": [], "region": "TI"}),
    ("married_0children", "B", 0, {"age": 40, "married": True, "children": [], "region": "TI"}),
    ("married_2children", "B", 2, {"age": 40, "married": True, "children": [6, 10], "region": "TI"}),
]


def points():
    pts = []
    for fam, tkey, col, base_case in FAM_SPECS:
        for w in W_POINTS:
            case = dict(base_case, wages=w)
            tax = lookup_annual_tax(tkey, col, w)
            pts.append(F.pt(fam, case, w, {"1100": tax}, META["edges"]))
    return F.number(pts)


run = F.runner(ID, points, raw_name=RAW_A)
