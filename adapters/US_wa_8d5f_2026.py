"""Fixed-point adapter for Washington Local Real Estate Excise Tax (REET) Rates (2026).

Sourced from Washington Department of Revenue official local rate schedule:
https://dor.wa.gov/sites/default/files/2025-11/84-0013-Jan26_REET.xlsx
Saved to: raw/US_wa_8d5f_2026/doc.xlsx ("Rates Effective January 1, 2026").

Statutory authority (Chapter 82.46 RCW):
  - RCW 82.46.010(2): up to 0.25% local REET 1 (capital purposes)
  - RCW 82.46.035(2): up to 0.25% local REET 2 (GMA capital facilities)
  - RCW 82.46.070(1): up to 1.00% conservation areas (San Juan County)
  - RCW 82.46.075(1): 0.50% affordable housing (San Juan County)
Distinct local rates in the Jan 1, 2026 table: 0.00%, 0.25%, 0.50%, 2.00%.
"""

import os
import sys
import zipfile
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = "US_wa_8d5f_2026"

META = {
    "id": ID,
    "country": "US",
    "tax": "Washington local Real Estate Excise Tax (REET)",
    "tax_year": "2026",
    "kind": "spreadsheet",
    "case_kind": "transfer",
    "model_year": 2026,
    "currency": "USD",
    "url": "https://dor.wa.gov/sites/default/files/2025-11/84-0013-Jan26_REET.xlsx",
    "headings": {
        "4400": "Local REET",
    },
    "points": True,
    "families": [
        {
            "name": "home_wa_local",
            "income_key": "price",
            "case": {
                "kind": "transfer",
                "transfer": "property",
                "asset_kind": "home",
                "first_home": False,
                "additional_home": False,
                "non_resident": False,
                "buyer": "individual",
                "region": "WA",
                "used": True,
                "date": "2026-01-01",
            },
        }
    ],
    "extra_inputs": {
        "location_code": "WA DOR REET location code (county/city)",
    },
    "edges": [],
}

INPUTS = {
    "price": "price",
}

TEST_PRICES = [
    100000, 250000, 500000, 525000, 1000000, 1525000, 3025000, 5000000,
]

# Representative jurisdiction per distinct local rate tier in doc.xlsx:
# 702: Columbia/Starbuck (0.00%), 100: Adams County Unincorp. (0.25%),
# 1726: King/Seattle (0.50%), 2800: San Juan County Unincorp. (2.00%).
EXTRA_LOCATIONS = [
    ("702", "Columbia / Starbuck (0.00%)"),
    ("100", "Adams County Unincorp. (0.25%)"),
    ("1726", "King / Seattle (0.50%)"),
    ("2800", "San Juan County Unincorp. (2.00%)"),
]


def _parse_rate(val):
    s = str(val).strip()
    if s.endswith("%"):
        return round(float(s[:-1]) / 100.0, 6)
    return round(float(s), 6)


def _load_rates():
    path = os.path.join(F.raw_dir(ID), "doc.xlsx")
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    rates = {}
    with zipfile.ZipFile(path) as z:
        ss = []
        if "xl/sharedStrings.xml" in z.namelist():
            root = ET.fromstring(z.read("xl/sharedStrings.xml"))
            for si in root.findall(f"{ns}si"):
                ss.append("".join(t.text or "" for t in si.iter(f"{ns}t")))
        sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
        for r in sheet.findall(f".//{ns}row"):
            vals = []
            for c in r.findall(f"{ns}c"):
                t = c.attrib.get("t")
                v = c.find(f"{ns}v")
                val = v.text if v is not None else ""
                if t == "s" and val != "":
                    val = ss[int(val)]
                vals.append(val)
            if len(vals) >= 4 and vals[2].strip().isdigit():
                code = vals[2].strip()
                rates[code] = _parse_rate(vals[3])
    return rates


def points():
    rates = _load_rates()
    seattle_rate = rates["1726"]
    pts = []
    for p in TEST_PRICES:
        tax = round(p * seattle_rate, 2)
        case = {
            "kind": "transfer",
            "transfer": "property",
            "asset_kind": "home",
            "first_home": False,
            "additional_home": False,
            "non_resident": False,
            "buyer": "individual",
            "region": "WA",
            "used": True,
            "date": "2026-01-01",
            "price": p,
        }
        pts.append(F.pt("home_wa_local", case, p, {"4400": tax}, note="Seattle 1726 (0.50% local REET)"))
    return F.number(pts)


def extra_points():
    rates = _load_rates()
    pts = []
    for code, label in EXTRA_LOCATIONS:
        rate = rates[code]
        for p in (250000, 1000000):
            tax = round(p * rate, 2)
            case = {
                "kind": "transfer",
                "transfer": "property",
                "asset_kind": "home",
                "first_home": False,
                "additional_home": False,
                "non_resident": False,
                "buyer": "individual",
                "region": "WA",
                "used": True,
                "date": "2026-01-01",
                "price": p,
                "extra": {"location_code": code},
            }
            pts.append(F.pt("home_wa_local", case, p, {"4400": tax}, note=label))
    return pts


run = F.runner(ID, points, raw_name="doc.xlsx")


def snap(x):
    return int(round(x))
