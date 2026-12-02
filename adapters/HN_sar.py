"""Honduras SAR: Plantilla para calcular Retención en la Fuente 2025.

Official Spreadsheet:
  Servicio de Administración de Rentas (SAR) - Honduras
  Plantilla para calcular Retención en la Fuente 2025_v_14_01_25.xlsx
  URL: https://www.sar.gob.hn/wp-content/uploads/2025/04/Plantilla-para-calcular-Retencion-en-la-Fuente-2025_v_14_01_25.xlsx
Saved copy: raw/HN_sar/template.xlsx

Statutory Basis:
  - Ley de Impuesto Sobre la Renta (Decreto 25, Arts. 1, 10, 13, 14, 22)
  - Decreto No. 59-2020 (Reforma a deducciones médicas y exención adulto mayor)
  - Tabla progresiva de retención en la fuente período 2025 (Acuerdo SAR)

Tax year: 2025.
Model year: 2025.
Heading: 1100 (Impuesto Sobre la Renta / Retención en la Fuente).
"""
import os
import sys

ADAPTERS_DIR = os.path.dirname(os.path.abspath(__file__))
CALC_DIR = os.path.dirname(ADAPTERS_DIR)
for _p in (ADAPTERS_DIR, CALC_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

ID = "HN_sar"
URL = "https://www.sar.gob.hn/wp-content/uploads/2025/04/Plantilla-para-calcular-Retencion-en-la-Fuente-2025_v_14_01_25.xlsx"
RAW_REL = "HN_sar/template.xlsx"

META = {
    "id": ID,
    "url": URL,
    "tax_year": 2025,
    "tax": "Honduras SAR Retencion en la Fuente 2025",
    "kind": "spreadsheet",
    "country": "HN",
    "model_year": 2025,
    "currency": "HNL",
    "points": True,
    "headings": {
        "1100": "Impuesto Según Tarifa período 2025",
    },
    "families": [
        {"name": "single_u60", "income_key": "wages", "case": {"age": 40, "married": False, "children": []}},
        {"name": "single_60_64", "income_key": "wages", "case": {"age": 62, "married": False, "children": []}},
        {"name": "single_65plus", "income_key": "wages", "case": {"age": 70, "married": False, "children": []}},
    ],
    "range": [50000, 2500000],
    "step": 5000,
}


def snap(x):
    return round(float(x), 2)


def points():
    sample_wages = [
        100000.0, 200000.0, 250000.0, 300000.0, 350000.0, 450000.0,
        600000.0, 750000.0, 900000.0, 1200000.0, 1500000.0, 2500000.0,
    ]
    out = []
    fam_ages = [
        ("single_u60", 40),
        ("single_60_64", 62),
        ("single_65plus", 70),
    ]
    for fam_name, age in fam_ages:
        for w in sample_wages:
            out.append({
                "family": fam_name,
                "case": {"wages": float(w), "age": age, "married": False, "children": []},
                "amount": float(w),
                "edges": [],
            })
    return out


def run(case):
    w = float(case.get("wages", 0.0))
    age = int(case.get("age", 40))

    # Standard medical deduction (Gastos Médicos, Col AB)
    if age < 60:
        med = 40000.0
    elif age < 65:
        med = 70000.0
    else:
        med = 110000.0

    net = max(0.0, w - med)

    # Senior citizen exemption (Art. 14 Decreto 59-2020, Col AH)
    if age >= 65:
        net = max(0.0, net - 350000.0)

    # 2025 Progressive Brackets (Sheet 2 AB3:AD6)
    b1 = 217493.1700785284
    b2 = 331638.51013999997
    b3 = 771252.38970478717
    span1 = (331638.50474862801 - 217493.1700785284) * 0.15
    span2 = (771252.37931678712 - 331638.51013999997) * 0.20

    if net <= b1:
        tax = 0.0
    elif net <= b2:
        tax = (net - b1) * 0.15
    elif net <= b3:
        tax = (net - b2) * 0.20 + span1
    else:
        tax = (net - b3) * 0.25 + span2 + span1

    return {
        "outputs": {
            "1100": snap(tax),
        },
        "raw_file": RAW_REL,
    }
