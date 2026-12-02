"""South Africa: SARS 2027 Annual Tax Deduction Tables (PAYE-GEN-01-G01-A04).
Fixed-point adapter (points=True) parsing annual deduction tables across three age brackets:
- Persons 64 and under
- Persons 65 to 74
- Persons 75 and over
"""
import bisect
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

ID = "ZA_flsarsgovza1xxx"
URL = "https://www.sars.gov.za/wp-content/uploads/Docs/PAYE/Tables/tables2026/PAYE-GEN-01-G01-A04-Annual-Tax-Deduction-Tables-2027-External-Annexure.pdf"

RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "raw", ID)
PDF_PATH = os.path.join(RAW_DIR, "doc.pdf")
TXT_PATH = os.path.join(RAW_DIR, "source.txt")

WAGE_POINTS = [
    95000.0,
    120000.0,
    160000.0,
    200000.0,
    260000.0,
    350000.0,
    500000.0,
    750000.0,
    1000000.0,
    1400000.0,
    1750000.0,
    2000000.0,
]

META = {
    "id": ID,
    "country": "ZA",
    "tax": "SARS 2027 Annual Tax Deduction Tables",
    "url": URL,
    "tax_year": "2027",
    "kind": "pdf-example",
    "model_year": 2026,
    "points": True,
    "headings": {"1100": "paye_annual"},
    "families": [
        {"name": "single_under65", "income_key": "wages", "case": {"age": 40, "married": False, "children": []}},
        {"name": "single_65_74", "income_key": "wages", "case": {"age": 68, "married": False, "children": []}},
        {"name": "single_75_over", "income_key": "wages", "case": {"age": 76, "married": False, "children": []}},
    ],
    "range": [95000, 2000000],
    "step": 500,
}

INPUTS = {
    "remuneration_annual": "wages",
    "age": "age",
}

_TABLE_CACHE = None


def _ensure_txt():
    if os.path.exists(TXT_PATH) and os.path.getsize(TXT_PATH) > 1000:
        return TXT_PATH
    os.makedirs(RAW_DIR, exist_ok=True)
    if not os.path.exists(PDF_PATH):
        import net
        st, data = net.fetch(URL)
        if st != 200:
            raise RuntimeError(f"Fetch failed with status {st}")
        with open(PDF_PATH, "wb") as f:
            f.write(data)
    subprocess.run(["pdftotext", "-layout", PDF_PATH, TXT_PATH], check=True)
    return TXT_PATH


def _load_table():
    global _TABLE_CACHE
    if _TABLE_CACHE is not None:
        return _TABLE_CACHE
    txt_path = _ensure_txt()
    rows = []
    with open(txt_path, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            m = re.match(r"R\s*([\d\s]+)\s*-\s*R\s*([\d\s]+)\s+R\s*([\d\s]+)\s+R\s*([\d\s]+)\s+R\s*([\d\s]+)", line)
            if m:
                low = int(re.sub(r"\s+", "", m.group(1)))
                high = int(re.sub(r"\s+", "", m.group(2)))
                p_u65 = float(re.sub(r"\s+", "", m.group(3)))
                p_65_74 = float(re.sub(r"\s+", "", m.group(4)))
                p_75_ov = float(re.sub(r"\s+", "", m.group(5)))
                rows.append((low, high, p_u65, p_65_74, p_75_ov))
    rows.sort(key=lambda r: r[0])
    _TABLE_CACHE = rows
    return _TABLE_CACHE


def _lookup_paye(wages, age):
    tbl = _load_table()
    idx = bisect.bisect_right(tbl, wages, key=lambda r: r[1])
    if idx < len(tbl) and tbl[idx][0] <= wages <= tbl[idx][1]:
        row = tbl[idx]
    elif idx - 1 >= 0 and tbl[idx - 1][0] <= wages <= tbl[idx - 1][1]:
        row = tbl[idx - 1]
    else:
        # fallback to exact bracket match
        for r in tbl:
            if r[0] <= wages <= r[1]:
                row = r
                break
        else:
            raise KeyError(f"Wages {wages} outside SARS table range")

    if age < 65:
        return row[2]
    elif age <= 74:
        return row[3]
    else:
        return row[4]


def points():
    pts = []
    for fam in META["families"]:
        age = fam["case"]["age"]
        fname = fam["name"]
        for w in WAGE_POINTS:
            c = dict(fam["case"])
            c["wages"] = w
            pts.append({
                "family": fname,
                "case": c,
                "amount": w,
                "edges": [],
            })
    return pts


def run(case):
    src = _ensure_txt()
    wages = float(case.get("wages", 0))
    age = int(case.get("age", 40))
    paye = _lookup_paye(wages, age)
    return {
        "outputs": {
            "1100": round(paye, 2),
            "paye_annual": round(paye, 2),
        },
        "raw_file": src,
    }


def snap(x):
    return round(float(x), 2)
