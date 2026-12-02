"""Official fixed-point adapter: JP_flkyoukaiken3 — Kyokai Kenpo Reiwa 7 (FY2025) Tokyo social insurance table."""

import math
import os
import xml.etree.ElementTree as ET
import zipfile

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from net import FetchError

ID = "JP_flkyoukaiken3"
PAGE_URL = "https://www.kyoukaikenpo.or.jp/g7/cat330/sb3150/"
XLSX_URL = "https://www.kyoukaikenpo.or.jp/assets/r7ippan3.xlsx"
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "raw", ID)
XLSX_PATH = os.path.join(RAW_DIR, "r7ippan3.xlsx")

META = {
    "id": ID,
    "country": "JP",
    "tax": "Kyokai Kenpo Tokyo health, nursing care & Kosei Nenkin social insurance table (Reiwa 7 / FY2025)",
    "tax_year": "FY2025 (Reiwa 7)",
    "model_year": 2025,
    "kind": "table",
    "url": PAGE_URL,
    "currency": "JPY",
    "headings": {
        "2100": "Employee social contributions (12x monthly Tokyo Kyokai Kenpo health [4.955% or 5.75% w/ kaigo] + Kosei Nenkin 9.15%)",
        "2200": "Employer social contributions (12x monthly employer half + 0.36% Kodomo-Kosodate Kyoshutsukin on pension SMR)",
    },
    "families": [
        {"name": "tokyo_age35_no_kaigo", "case": {"age": 35, "married": False, "children": []}},
        {"name": "tokyo_age45_kaigo", "case": {"age": 45, "married": False, "children": []}},
    ],
    "range": [696000, 16680000],
    "step": 12000,
    "points": True,
    "note": (
        "Official Reiwa 7 (FY2025, effective Mar 2025) Kyokai Kenpo Tokyo spreadsheet r7ippan3.xlsx "
        "(reached via /g7/cat330/sb3150/ -> /about/business/insurance_rate/premium_prefectures/r07). "
        "Published monthly figures (9.91% Tokyo health, +1.59% kaigo for age 40-64, 18.3% Kosei Nenkin, "
        "plus 0.36% employer Kodomo-Kosodate Kyoshutsukin) annualized x12. "
        "Excludes employment insurance (not on Kyokai Kenpo table)."
    ),
}

INPUTS = {
    "標準報酬月額 (Standard Monthly Remuneration, col B x12)": "wages",
    "介護保険第2号被保険者 (age 40-64 -> col I, else col G)": "age",
}

SAMPLE_GRADES = [1, 4, 6, 9, 12, 15, 18, 20, 22, 24, 26, 28, 30, 32, 34, 35, 38, 42, 46, 50]
_CACHE = None


def _round_50sen(x):
    """Kyokai Kenpo payroll withholding rule (row 71): <=0.50 JPY truncated, >0.50 JPY rounded up."""
    f = math.floor(x)
    return f if (x - f) <= 0.5 + 1e-9 else f + 1


def _ensure_xlsx():
    if os.path.exists(XLSX_PATH) and os.path.getsize(XLSX_PATH) > 10000:
        return XLSX_PATH
    os.makedirs(RAW_DIR, exist_ok=True)
    status, body = net.fetch(XLSX_URL)
    if status != 200 or not body:
        raise FetchError(f"JP_flkyoukaiken3 xlsx fetch failed: HTTP {status}")
    with open(XLSX_PATH, "wb") as f:
        f.write(body)
    return XLSX_PATH


def _load_table():
    global _CACHE
    if _CACHE is not None:
        return _CACHE
    path = _ensure_xlsx()
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(path) as z:
        ss = [
            "".join(t.text or "" for t in si.findall(".//m:t", ns))
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", ns)
        ]
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        rid_map = {r.attrib["Id"]: r.attrib["Target"] for r in rels}
        tokyo_rid = None
        for s in wb.findall(".//m:sheet", ns):
            if s.attrib.get("name") == "東京":
                tokyo_rid = s.attrib.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
                break
        if not tokyo_rid:
            raise FetchError("Tokyo sheet not found in r7ippan3.xlsx")
        sh = ET.fromstring(z.read("xl/" + rid_map[tokyo_rid].lstrip("/")))

    rows_by_grade = {}
    for r in sh.findall(".//m:sheetData/m:row", ns):
        rnum = int(r.attrib.get("r", "0"))
        if not (12 <= rnum <= 61):
            continue
        vals = {}
        for c in r.findall("m:c", ns):
            ref = c.attrib.get("r", "")
            col = "".join(ch for ch in ref if ch.isalpha())
            v = c.find("m:v", ns)
            if v is None or v.text is None:
                continue
            vals[col] = ss[int(v.text)] if c.attrib.get("t") == "s" else v.text
        grade = rnum - 11  # 1..50
        smr = int(round(float(vals["B"])))
        g_emp = float(vals["G"])  # health employee half (non-kaigo)
        i_emp = float(vals["I"])  # health+kaigo employee half (age 40-64)
        k_emp = float(vals["K"]) if "K" in vals else None  # Kosei Nenkin employee half
        rows_by_grade[grade] = {
            "grade": grade,
            "smr": smr,
            "g_emp": g_emp,
            "i_emp": i_emp,
            "k_emp": k_emp,
        }

    # Per table notes (rows 65-66): grades 1-3 use pension grade 4(1) [SMR 88,000]; grades 36-50 use grade 35(32) [SMR 650,000]
    p_min_emp = rows_by_grade[4]["k_emp"]
    p_min_smr = rows_by_grade[4]["smr"]
    p_max_emp = rows_by_grade[35]["k_emp"]
    p_max_smr = rows_by_grade[35]["smr"]

    pts = {}
    for g in SAMPLE_GRADES:
        row = rows_by_grade[g]
        smr = row["smr"]
        wages = smr * 12
        if g < 4:
            pen_emp, pen_smr = p_min_emp, p_min_smr
        elif g > 35:
            pen_emp, pen_smr = p_max_emp, p_max_smr
        else:
            pen_emp, pen_smr = row["k_emp"], smr

        kyoshutsu_mo = pen_smr * 0.0036  # employer-only 0.36% Kodomo-Kosodate Kyoshutsukin
        for fam, age, h_col in (
            ("tokyo_age35_no_kaigo", 35, row["g_emp"]),
            ("tokyo_age45_kaigo", 45, row["i_emp"]),
        ):
            emp_mo = _round_50sen(h_col) + _round_50sen(pen_emp)
            er_mo = h_col + pen_emp + kyoshutsu_mo
            pts[(wages, age)] = {
                "family": fam,
                "case": {"wages": wages, "age": age, "married": False, "children": []},
                "amount": wages,
                "edges": [],
                "outputs": {
                    "2100": round(emp_mo * 12),
                    "2200": round(er_mo * 12),
                },
            }
    _CACHE = pts
    return _CACHE


def points():
    pts = _load_table()
    out = []
    for fam in ("tokyo_age35_no_kaigo", "tokyo_age45_kaigo"):
        age = 35 if fam == "tokyo_age35_no_kaigo" else 45
        for (w, a), rec in sorted(pts.items()):
            if a == age:
                out.append({"family": rec["family"], "case": rec["case"], "amount": rec["amount"], "edges": []})
    return out


def run(case):
    pts = _load_table()
    key = (int(round(case["wages"])), int(case.get("age", 35)))
    if key not in pts:
        raise FetchError(f"No JP_flkyoukaiken3 table point for {key}")
    return {"outputs": dict(pts[key]["outputs"]), "raw_file": os.path.relpath(XLSX_PATH, os.path.dirname(RAW_DIR))}


def snap(x):
    return int(round(x))
