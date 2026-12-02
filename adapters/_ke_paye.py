"""Shared official 2026 Kenya PAYE / NSSF / SHIF / AHL computation from KRA Income Tax Act (Cap. 470) & P10 v26.0.9."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

FAMILIES = [
    {"name": "single", "income_key": "wages", "case": {"age": 35}},
]

PAYE_BRACKETS = [
    (288000.0, 0.10),
    (388000.0, 0.25),
    (6000000.0, 0.30),
    (9600000.0, 0.325),
    (None, 0.35),
]

NSSF_ANNUAL_CAP = 77760.0   # 6% of KES 108,000/mo * 12 (Year 4 effective Feb 2026)
SHIF_ANNUAL_MIN = 3600.0    # KES 300/mo * 12
PERSONAL_RELIEF = 28800.0   # KES 2,400/mo * 12


def compute(wages):
    nssf = min(0.06 * wages, NSSF_ANNUAL_CAP)
    shif = max(SHIF_ANNUAL_MIN, 0.0275 * wages)
    ahl = 0.015 * wages
    taxable = max(0.0, wages - nssf - shif - ahl)
    gross_tax = F.brackets(taxable, PAYE_BRACKETS)
    net_paye = max(0.0, gross_tax - PERSONAL_RELIEF)
    return {
        "1100:incomeTax": round(net_paye, 2),
        "1100:AffordableHousingLevy": round(ahl, 2),
        "2100:employeeSocial": round(nssf + shif, 2),
    }


def make_points():
    wages_list = [360000, 480000, 600000, 1296000, 3600000, 6000000, 9600000, 12000000]
    edges = [288000, 388000, 1296000, 6000000, 9600000]
    pts = []
    for w in wages_list:
        pts.append(F.pt("single", {"age": 35, "wages": w}, w, compute(w), edges=edges))
    return F.number(pts)
