"""Kenya: KRA PAYE Calculating Tax, NSSF (Year 4 Feb 2026), SHIF & Affordable Housing Levy (2026).
Secondary source (Route 3 — official tables): Income Tax Act (Cap. 470, rev. 2026) and
official KRA P10 Return Workbook (v26.0.9 updated 2026).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F
import _ke_paye as KE

ID = "KE_krapaye"
ORIG_URL = "https://www.kra.go.ke/individual/calculate-tax/calculating-tax/paye"
SOURCE_URL = "https://www.kra.go.ke/publications"

FAMILIES = KE.FAMILIES
META = {
    "id": ID,
    "country": "KE",
    "tax": "Kenya Revenue Authority (KRA) PAYE, AHL, NSSF & SHIF (2026)",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "official-tables",
    "case_kind": "household",
    "url": ORIG_URL,
    "currency": "KES",
    "points": True,
    "headings": {
        "1100:incomeTax": "Annual Net PAYE (gross tax less KES 28,800 Personal Relief)",
        "1100:AffordableHousingLevy": "Annual employee Affordable Housing Levy (1.5% of gross wages)",
        "2100:employeeSocial": "Annual employee NSSF (6%, cap KES 77,760/yr) + SHIF (2.75%, min KES 3,600/yr)",
    },
    "families": FAMILIES,
    "secondary_source": {
        "route": 3,
        "url": SOURCE_URL,
        "snapshot": "a863cba3f0c470e0a32b9c0eba52aaf49dfcee10d9495b5575a65e7d219bc6c5",
        "note": (
            "Held official KRA Income Tax Act (Cap. 470, rev. 2026) and KRA P10 Return Workbook v26.0.9 "
            "in raw/KE_krapaye/source.txt (effective Feb 2026 Year 4 NSSF limits)."
        ),
    },
}

INPUTS = {"Gross annual wages (KES)": "wages"}


def points():
    return KE.make_points()


run = F.runner(ID, points)
