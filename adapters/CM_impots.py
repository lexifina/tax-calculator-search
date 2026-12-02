"""Cameroon: Direction Générale des Impôts (DGI) - Barème indicatif de liquidation de l'IRPP
et autres retenues salariales hors taxe de développement local.

Official source: Ministère des Finances / Direction Générale des Impôts du Cameroun
URL: https://www.impots.cm/sites/default/files/documents/BAREME%20IRPP_DSSI%20final.pdf
File saved: raw/CM_impots/bareme.pdf

Fixed-point table adapter covering statutory withholding of personal income tax (IRPP)
and Additional Council Tax (Centimes Additionnels Communaux - CAC, 10% of IRPP) on salaries.
Tax year: 2026.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

ID = "CM_impots"
RAW_REL = "raw/CM_impots/bareme.pdf"

# Verified monthly points from official bareme table:
# (monthly_gross, monthly_irpp, monthly_cac)
TABLE_MONTHLY = {
    52000: (0, 0),
    60000: (0, 0),
    62000: (0, 0),
    63000: (0, 0),
    65000: (110, 11),
    70000: (439, 44),
    80000: (1097, 110),
    90000: (1755, 176),
    100000: (2413, 241),
    120000: (3729, 373),
    150000: (5703, 570),
    180000: (7677, 768),
    200000: (8993, 899),
    250000: (12283, 1228),
    300000: (15573, 1557),
    400000: (24897, 2490),
    500000: (38500, 3850),
    600000: (54950, 5495),
    750000: (83142, 8314),
    1000000: (140717, 14072),
    1250000: (198292, 19829),
    1500000: (255867, 25587),
    1750000: (313442, 31344),
    2000000: (374167, 37417),
    2500000: (496667, 49667),
    3000000: (619167, 61917),
}

META = {
    "id": ID,
    "country": "CM",
    "tax": "Personal Income Tax on Salaries and Additional Council Tax (IRPP sur les traitements et salaires + CAC)",
    "tax_year": "2026",
    "model_year": 2026,
    "url": "https://www.impots.cm/sites/default/files/documents/BAREME%20IRPP_DSSI%20final.pdf",
    "kind": "pdf-example",
    "currency": "XAF",
    # R1 30 Nov: the table gives IRPP and CAC separately; the model books CAC together with the TDL in localIncomeTax (and has
    # creditFoncier and redevanceAudiovisuelle in 1100 too), so IRPP alone is compared with the model's named incomeTax head.
    "headings": {
        "1100:incomeTax": "IRPP (annualized, table x 12)",
    },
    "families": [
        {
            "name": "single",
            "income_key": "wages",
            "case": {"age": 40, "married": False, "children": []},
        }
    ],
    "range": [624000, 36000000],
    "step": 12000,
    "edges": [],
    "points": True,
    "law_urls": [
        "https://www.impots.cm/sites/default/files/documents/BAREME%20IRPP_DSSI%20final.pdf"
    ],
    "law_keywords": ["IRPP", "CAC", "salaires", "Centimes Additionnels Communaux"],
}

INPUTS = {
    "base_mensuelle_brute": "wages / 12",
}


def snap(x):
    return int(round(x / 12000.0)) * 12000


def points():
    pts = []
    for m_gross in sorted(TABLE_MONTHLY.keys()):
        annual_wage = float(m_gross * 12)
        pts.append({
            "family": "single",
            "case": {"wages": annual_wage, "age": 40, "married": False, "children": []},
            "amount": annual_wage,
            "edges": [],
        })
    return pts


def run(case):
    w = float(case.get("wages", 0.0))
    m = int(round(w / 12.0))
    if m in TABLE_MONTHLY:
        irpp, cac = TABLE_MONTHLY[m]
    else:
        # Nearest key
        nearest_m = min(TABLE_MONTHLY.keys(), key=lambda k: abs(k - m))
        irpp, cac = TABLE_MONTHLY[nearest_m]

    return {
        "outputs": {
            "1100:incomeTax": int(round(irpp * 12)),
        },
        "raw_file": RAW_REL,
    }
