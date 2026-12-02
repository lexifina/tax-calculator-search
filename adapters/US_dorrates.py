"""US (Missouri): Missouri Department of Revenue Sales and Use Tax Rate Tables (October–December 2026).

Official rate table source:
  https://dor.mo.gov/pdf/rates/2026/october2026.xlsx
  (linked from https://dor.mo.gov/taxation/business/tax-types/sales-use/rate-tables/2026/)
Saved to: raw/US_dorrates/october2026.xlsx (Q4 Oct-Dec 2026 TA0300, 2,606 rows).

Missouri state statutory rates (verified in st_US_dorrates_*.txt):
  - General sales & use tax: 4.000% (RSMo 144.020) + 0.125% conservation (Mo. Const. Art. IV, sec. 43(a))
    + 0.100% soil/water & state parks (Mo. Const. Art. IV, sec. 47(a)) = 4.225%.
  - Food sales & use tax: 1.000% (RSMo 144.014) + 0.125% + 0.100% = 1.225% (exact 3.000 pp lower).
  - Local option sales/use taxes vary by county, city, and special district (coded in col C of october2026.xlsx).

Fixed-point / extra_points adapter: US KEPT supply model currently only models California / Los Angeles
sales tax [5112], not Missouri [MO] sales and use tax. points() returns [] and extra_points() records
the official Q4 2026 Missouri DOR sales/use and food sales/use tax rates across representative jurisdictions.
"""

import os
import sys
import zipfile
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = "US_dorrates"

META = {
    "id": ID,
    "country": "US",
    "tax": "Missouri Sales and Use Tax",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "table",
    "case_kind": "supply",
    "points": True,
    "currency": "USD",
    "url": "https://dor.mo.gov/taxation/business/tax-types/sales-use/rate-tables/2026/",
    "headings": {"5112": "Missouri state and local sales/use tax (USD)"},
    "families": [
        {
            "name": "mo_sales_use_tax",
            "income_key": "net",
            "case": {"kind": "supply", "net": 0, "good": "other", "export": False, "use": "taxable"},
        },
    ],
    "extra_inputs": {
        "state": "US state (MO)",
        "jurisdiction_code": "Missouri DOR 11-char jurisdiction code (col C of october2026.xlsx)",
        "tax_type": "sales | use | food_sales | food_use",
    },
    "secondary_source": {
        "route": 1,
        "url": "https://dor.mo.gov/pdf/rates/2026/october2026.xlsx",
        "snapshot": "2026-12-01",
        "note": "Official Missouri DOR Q4 2026 (Oct-Dec 2026 TA0300) sales/use tax rate spreadsheet.",
    },
}

INPUTS = {
    "net": "net",
    "state": "extra.state",
    "jurisdiction_code": "extra.jurisdiction_code",
    "tax_type": "extra.tax_type",
}

# Representative jurisdictions from raw/US_dorrates/october2026.xlsx:
#   00000-013-000: BATES COUNTY (state base only: 4.225% + 1.000% county = 5.225%)
#   15670-019-000: COLUMBIA / BOONE COUNTY (7.975% sales & use)
#   37000-051-000: JEFFERSON CITY / COLE COUNTY (7.850% sales, 5.600% use)
#   38000-165-000: KANSAS CITY / PLATTE COUNTY (8.725% sales & use)
#   70000-077-000: SPRINGFIELD / GREENE COUNTY (8.100% sales, 6.350% use)
REPRESENTATIVE_CODES = [
    ("00000-013-000", "Bates County"),
    ("15670-019-000", "Columbia / Boone County"),
    ("37000-051-000", "Jefferson City / Cole County"),
    ("38000-165-000", "Kansas City / Platte County"),
    ("70000-077-000", "Springfield / Greene County"),
]

TEST_AMOUNTS = [1000, 10000]


def _col_idx(ref):
    letters = "".join(ch for ch in ref if ch.isalpha())
    idx = 0
    for ch in letters:
        idx = idx * 26 + (ord(ch) - ord("A") + 1)
    return idx - 1


def _parse_rate(val):
    s = str(val).strip()
    if s.endswith("%"):
        return round(float(s[:-1]) / 100.0, 6)
    return round(float(s), 6)


def _load_mo_rates():
    path = os.path.join(F.raw_dir(ID), "october2026.xlsx")
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    want = {code for code, _ in REPRESENTATIVE_CODES}
    out = {}
    with zipfile.ZipFile(path) as z:
        ss = []
        if "xl/sharedStrings.xml" in z.namelist():
            root = ET.fromstring(z.read("xl/sharedStrings.xml"))
            for si in root.findall(f"{ns}si"):
                ss.append("".join(t.text or "" for t in si.iter(f"{ns}t")))
        sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
        for r in sheet.findall(f".//{ns}row"):
            row = {}
            for c in r.findall(f"{ns}c"):
                ref = c.attrib.get("r", "")
                t = c.attrib.get("t")
                v = c.find(f"{ns}v")
                val = v.text if v is not None else ""
                if t == "s" and val != "":
                    val = ss[int(val)]
                row[_col_idx(ref)] = val
            code = str(row.get(2, "")).strip()
            if code in want:
                out[code] = {
                    "name": " ".join(str(row.get(1, "")).split()),
                    "sales": _parse_rate(row[3]),
                    "use": _parse_rate(row[4]),
                    "food_sales": _parse_rate(row[5]),
                    "food_use": _parse_rate(row[6]),
                }
                if len(out) == len(want):
                    break
    return out


def snap(x):
    return round(x, 2)


def points():
    # US KEPT supply model only models California / Los Angeles sales tax [5112], not Missouri.
    return []


def extra_points():
    rates = _load_mo_rates()
    pts = []
    for code, label in REPRESENTATIVE_CODES:
        r = rates[code]
        for tax_type, good in (("sales", "other"), ("use", "other"), ("food_sales", "food"), ("food_use", "food")):
            rate = r[tax_type]
            for amt in TEST_AMOUNTS:
                tax = round(amt * rate, 2)
                case = {
                    "kind": "supply",
                    "net": amt,
                    "good": good,
                    "export": False,
                    "use": "taxable",
                    "extra": {
                        "state": "MO",
                        "jurisdiction_code": code,
                        "tax_type": tax_type,
                    },
                }
                pts.append(F.pt("mo_sales_use_tax", case, amt, {"5112": tax}, note=f"{label} {tax_type} ({rate*100:.3f}%)"))
    return F.number(pts)


run = F.runner(ID, points, raw_name="october2026.xlsx")
