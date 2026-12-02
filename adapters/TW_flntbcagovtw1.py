"""Adapter for Taiwan (ROC) Salary Income Tax Withholding Table (薪資所得扣繳稅額表).

Official source: National Taxation Bureau of the Central Area (NTBCA), Ministry of Finance
Page URL: https://www.ntbca.gov.tw/singlehtml/765a04ec4bd541f5926ec0364d96a604?cntId=fafe6d1faaa742ea87a71676df0fa718
Table download (ROC Year 115 = Calendar Year 2026, 115年度薪資所得扣繳稅額表.ods):
https://www.ntbca.gov.tw/download/8a42e9511ba449fe84b5264292a636f7

Fixed-point table adapter sampling 10 monthly salary brackets x 4 household configurations
(0, 1, 2, 3 spouse + dependents -> single, married 0c, married 1c, married 2c) = 40 points.
"""
import os
import zipfile
import xml.etree.ElementTree as ET
import net
from net import FetchError

ID = "TW_flntbcagovtw1"
PAGE_URL = "https://www.ntbca.gov.tw/singlehtml/765a04ec4bd541f5926ec0364d96a604?cntId=fafe6d1faaa742ea87a71676df0fa718"
ODS_URL = "https://www.ntbca.gov.tw/download/8a42e9511ba449fe84b5264292a636f7"

RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "raw", ID)
ODS_PATH = os.path.join(RAW_DIR, "table.ods")

SAMPLE_LO = [
    85000, 90500, 100000, 120000, 150000,
    190000, 240000, 300000, 380000, 460000,
]

META = {
    "id": ID,
    "country": "TW",
    "tax": "Wage Withholding Tax — MOF/NTBCA ROC 115 (2026) Monthly Salary Withholding Table (115年度薪資所得扣繳稅額表)",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "table",
    "url": PAGE_URL,
    "currency": "TWD",
    "points": True,
    "headings": {
        "1100": "Annualized salary withholding income tax (12 x monthly table TWD)",
    },
    "families": [
        {"name": "dep0_single", "income_key": "wages", "case": {"age": 40, "married": False, "children": []}},
        {"name": "dep1_married", "income_key": "wages", "case": {"age": 40, "married": True, "spouse": {"wages": 0}, "children": []}},
        {"name": "dep2_married_1c", "income_key": "wages", "case": {"age": 40, "married": True, "spouse": {"wages": 0}, "children": [10]}},
        {"name": "dep3_married_2c", "income_key": "wages", "case": {"age": 40, "married": True, "spouse": {"wages": 0}, "children": [8, 12]}},
    ],
    "range": [1023000, 5523000],
    "step": 60000,
    "note": (
        "Official ROC 115 (2026) Salary Income Tax Withholding Table (115年度薪資所得扣繳稅額表.ods, NTBCA/MOF). "
        "Per official preparation notes, table amounts assume personal exemption 101,000 TWD/person, "
        "married standard deduction 272,000 TWD, and salary special deduction 227,000 TWD; monthly withholding tax "
        "is annualized (x 12) for comparison against 1100."
    ),
}

INPUTS = {
    "monthly_salary_twd": "wages / 12",
    "spouse_and_dependents_count": "int(married) + len(children)",
}

_CACHE = None
_NS = {"t": "urn:oasis:names:tc:opendocument:xmlns:table:1.0"}


def _ensure_ods():
    os.makedirs(RAW_DIR, exist_ok=True)
    if not os.path.exists(ODS_PATH) or os.path.getsize(ODS_PATH) < 5000:
        st, body, _ = net.fetch(ODS_URL)
        if st != 200 or not body.startswith(b"PK"):
            raise FetchError(f"HTTP {st} fetching {ODS_URL}")
        with open(ODS_PATH, "wb") as f:
            f.write(body)


def _case_key(case):
    return (
        int(round(case["wages"])),
        bool(case.get("married", False)),
        len(case.get("children") or []),
    )


def _load_points():
    global _CACHE
    if _CACHE is not None:
        return _CACHE
    _ensure_ods()
    with zipfile.ZipFile(ODS_PATH) as z:
        root = ET.fromstring(z.read("content.xml"))

    brackets = {}
    for tr in root.findall(".//t:table-row", _NS):
        cells = []
        for tc in tr.findall("t:table-cell", _NS):
            rep = int(tc.attrib.get(f"{{{_NS["t"]}}}number-columns-repeated", "1"))
            val = "".join(tc.itertext()).strip()
            if rep <= 20:
                cells.extend([val] * rep)
        if len(cells) >= 6 and cells[0] and "~" in cells[1]:
            try:
                lo = int(cells[0].replace(",", ""))
                c0 = int(cells[2].replace(",", ""))
                c1 = int(cells[3].replace(",", ""))
                c2 = int(cells[4].replace(",", ""))
                c3 = int(cells[5].replace(",", ""))
                brackets[lo] = (c0, c1, c2, c3)
            except ValueError:
                continue

    if 100000 not in brackets or brackets[100000][:2] != (2500, 2070):
        raise FetchError("Failed sanity check on ROC 115 (2026) withholding table row 100,001~100,500")

    fams = [
        ("dep0_single", {"age": 40, "married": False, "children": []}, 0),
        ("dep1_married", {"age": 40, "married": True, "spouse": {"wages": 0}, "children": []}, 1),
        ("dep2_married_1c", {"age": 40, "married": True, "spouse": {"wages": 0}, "children": [10]}, 2),
        ("dep3_married_2c", {"age": 40, "married": True, "spouse": {"wages": 0}, "children": [8, 12]}, 3),
    ]

    pts_list = []
    lookup = {}
    for fam_name, base_case, col_idx in fams:
        for lo in SAMPLE_LO:
            if lo not in brackets:
                raise FetchError(f"Missing bracket {lo} in {ODS_PATH}")
            w = (lo + 250) * 12
            c = dict(base_case, wages=w)
            pts_list.append({"family": fam_name, "case": c, "amount": w, "edges": []})
            lookup[_case_key(c)] = {"1100": brackets[lo][col_idx] * 12}

    _CACHE = (pts_list, lookup)
    return _CACHE


def points():
    pts_list, _ = _load_points()
    return list(pts_list)


def run(case):
    _, lookup = _load_points()
    k = _case_key(case)
    if k not in lookup:
        raise FetchError(f"Case {k} not in {ID} fixed points")
    return {
        "outputs": dict(lookup[k]),
        "raw_file": os.path.relpath(ODS_PATH, os.path.dirname(RAW_DIR)),
    }


def snap(x):
    return int(round(x))
