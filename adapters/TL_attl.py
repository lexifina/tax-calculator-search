"""Timor-Leste: Autoridade Tributaria Timor-Leste (ATTL) Consolidated Monthly Taxes Form.
Section 3 - Services Tax (Form_Pay_eng.xlsx, sheet 'Formulario_Eng FINAL ').
URL: https://attl.gov.tl/wp-content/uploads/2021/03/Form_Pay_eng.xlsx
Evaluates the workbook's exact Services Tax formulas parsed from xl/worksheets/sheet1.xml:
  AC36 (Hotel), AC37 (Restaurant & bar), AC38 (Telecom),
  AC39 = SUM(AC36:AL38), AO40 = ROUND(AC39*0.05, 0), AF55 = ROUND(AO40, 0).
Heading: 5126 (Taxes on specific services; model gap).
"""
from decimal import Decimal, ROUND_HALF_UP
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import _fixed as F
import net

ID = "TL_attl"
URL = "https://attl.gov.tl/wp-content/uploads/2021/03/Form_Pay_eng.xlsx"
RAW = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "raw", ID, "Form_Pay_eng.xlsx")
HEAD = "5126"

META = {
    "id": ID,
    "country": "TL",
    "tax": "Services Tax (Consolidated Monthly Taxes Form)",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "xlsx",
    "access": "xlsx-formula",
    "case_kind": "supply",
    "points": True,
    "currency": "USD",
    "url": URL,
    "headings": {HEAD: "Services Tax payable (Line 40 / AO40, USD)"},
    "families": [
        {"name": "hotel", "income_key": "net", "case": {"good": "hotel"}},
        {"name": "restaurant", "income_key": "net", "case": {"good": "restaurant"}},
        {"name": "telecom", "income_key": "net", "case": {"good": "telecom"}},
    ],
    "note": (
        "Live workbook linked from ATTL Monthly Domestic Tax Forms / Services Tax page "
        "(https://attl.gov.tl/services-tax/). Evaluates AO40 = ROUND(AC39*0.05,0) directly "
        "from the downloaded xlsx."
    ),
}

INPUTS = {
    "Line 15 Hotel services (AC36)": "net (when good='hotel')",
    "Line 20 Restaurant and bar services (AC37)": "net (when good='restaurant')",
    "Line 30 Telecommunications services (AC38)": "net (when good='telecom')",
}


def _ensure_xlsx():
    if not os.path.exists(RAW):
        os.makedirs(os.path.dirname(RAW), exist_ok=True)
        st, body = net.fetch(URL)
        if st != 200 or not body:
            raise RuntimeError(f"failed to fetch {URL}: status={st}")
        with open(RAW, "wb") as f:
            f.write(body)
    return RAW


def _parse_workbook_rule():
    """Read AO40 and AF55 formulas from sheet1.xml so the rate & formula come from the xlsx."""
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(_ensure_xlsx()) as zf:
        root = ET.fromstring(zf.read("xl/worksheets/sheet1.xml"))
    formulas = {}
    for c in root.findall(".//m:c", ns):
        ref = c.attrib.get("r", "")
        if ref in ("AC39", "AO40", "AF55"):
            f = c.find("m:f", ns)
            formulas[ref] = (f.text or "").strip() if f is not None else ""
    ao40 = formulas.get("AO40", "")
    m = re.fullmatch(r"ROUND\(\s*AC39\s*\*\s*([0-9.]+)\s*,\s*0\s*\)", ao40)
    if not m:
        raise ValueError(f"unexpected AO40 formula in workbook: {ao40!r}")
    return Decimal(m.group(1)), formulas


def _excel_round0(val: Decimal) -> float:
    return float(val.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def points():
    rate, _ = _parse_workbook_rule()
    grid = [
        ("hotel", [100, 250, 400, 499, 500, 1000, 5000]),
        ("restaurant", [300, 499, 500, 2000]),
        ("telecom", [450, 500, 10000]),
    ]
    pts = []
    for svc, amounts in grid:
        for amt in amounts:
            tax = _excel_round0(Decimal(str(amt)) * rate)
            pts.append(F.pt(svc, {"net": amt, "good": svc}, amt, {HEAD: tax}, [500]))
    return F.number(pts)


run = F.runner(ID, points)
