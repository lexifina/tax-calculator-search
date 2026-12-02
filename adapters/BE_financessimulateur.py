"""Belgium: SPF Finances Simulateur Précompte Professionnel 2024 (Rémunérations).

Official Spreadsheet:
  SPF Finances / FOD Financiën - Simulateur PrP 2024_v2.xlsx
  URL: https://finances.belgium.be/sites/default/files/Bibliotheque/Simulateur%20PrP%202024_v2.xlsx
Saved copy: raw/BE_financessimulateur/sim.xlsx

Statutory & Administrative Basis:
  - CIR 92 (Code des impôts sur les revenus 1992), art. 270-275.
  - Arrêté royal d'exécution du CIR 92 (AR/CIR 92), Annexe III (Formule-clé 2024).
  - SPF Finances - Règles applicables au précompte professionnel pour l'année 2024.

Headings:
  - 1100: Impôt annuel / Précompte professionnel annuel retenu à la source.
"""
import os
import sys

ADAPTERS_DIR = os.path.dirname(os.path.abspath(__file__))
CALC_DIR = os.path.dirname(ADAPTERS_DIR)
for _p in (ADAPTERS_DIR, CALC_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

ID = "BE_financessimulateur"
URL = "https://finances.belgium.be/sites/default/files/Bibliotheque/Simulateur%20PrP%202024_v2.xlsx"
RAW_FILE = os.path.join(CALC_DIR, "raw", ID, "sim.xlsx")
RAW_REL = f"{ID}/sim.xlsx"

META = {
    "id": ID,
    "url": URL,
    "tax_year": "2024",
    "tax": "SPF Finances Simulateur Précompte Professionnel 2024",
    "kind": "spreadsheet",
    "case_kind": "household",
    "country": "BE",
    "model_year": 2025,
    "currency": "EUR",
    "points": True,
    "headings": {
        "1100": "precompte_professionnel_annuel",
    },
    "families": [
        {"name": "single", "income_key": "wages", "case": {"age": 40, "married": False, "children": []}},
        {"name": "married_one_earner", "income_key": "wages", "case": {"age": 40, "married": True, "children": []}},
        {"name": "single_two_children", "income_key": "wages", "case": {"age": 40, "married": False, "children": [8, 10]}},
    ],
    "range": [15000, 120000],
    "step": 5000,
    "edges": [15830, 27940, 48350],
    "note": "Official SPF Finances withholding tax simulator spreadsheet (Simulateur PrP 2024 v2, Formule-clé).",
}

INPUTS = {
    "wages": "wages",
    "married": "married",
    "children": "children",
}


def snap(x):
    return round(float(x), 2)


CHILD_REDUCTIONS = {
    1: 588.0,
    2: 1572.0,
    3: 4164.0,
    4: 7212.0,
    5: 10512.0,
    6: 13812.0,
    7: 17148.0,
    8: 20808.0,
}


def child_deduction(n):
    if n <= 0:
        return 0.0
    if n in CHILD_REDUCTIONS:
        return CHILD_REDUCTIONS[n]
    return 20808.0 + (n - 8) * 3660.0


def base_tax(g):
    """Base tax calculation according to Annexe 1 / Formule-clé 2024."""
    if g <= 15830.0:
        return g * 0.2675
    elif g <= 27940.0:
        return 4234.53 + (g - 15830.0) * 0.4280
    elif g <= 48350.0:
        return 9417.61 + (g - 27940.0) * 0.4815
    else:
        return 19245.03 + (g - 48350.0) * 0.5350


def calc_withholding(wages, married=False, num_children=0):
    if wages <= 0.0:
        return 0.0
    # Net taxable monthly remuneration after ONSS (13.07% employee contribution)
    # B22 / B34 in spreadsheet
    b_month = round(wages * (1.0 - 0.1307) / 12.0, 2)
    # E22 / E34: Gross annualized remuneration
    e_annual = round(b_month * 12.0, 2)
    # F22 / F34: Standard professional deductions (30% capped at 5,750 EUR)
    f_ded = min(round(e_annual * 0.30, 2), 5750.0)
    # G22 / G34: Net taxable annual income
    g_net = e_annual - f_ded

    k_child = child_deduction(num_children)

    if not married:
        # Sheet 3, Row 22: Isolé
        # H22: Base tax minus basic deduction of 2,830.15 EUR
        h_base = round(base_tax(g_net) - 2830.15, 2)
        # M22: Annual tax after family deductions
        m_tax = max(0.0, round(h_base - k_child, 2))
        return m_tax
    else:
        # Sheet 3, Row 34: Conjoint sans revenus professionnels (Quotient conjugal)
        # H35: Quotient conjugal attributed to spouse (30% capped at 13,060 EUR)
        h35 = round(min(g_net * 0.30, 13060.0), 2)
        # H34: Attributed to beneficiary
        h34 = g_net - h35
        i34 = round(base_tax(h34), 2)
        i35 = round(base_tax(h35), 2)
        # J34: Total base tax minus married allowance (5,660.30 EUR = 2 * 2,830.15 EUR)
        j_base = max(0.0, round(i34 + i35 - 5660.30, 2))
        m_tax = max(0.0, round(j_base - k_child, 2))
        return m_tax


SAMPLE_WAGES = [
    18000.0, 24000.0, 30000.0, 36000.0, 42000.0, 50000.0,
    60000.0, 75000.0, 90000.0, 105000.0, 120000.0,
]


def points():
    pts = []
    configs = [
        ("single", False, 0),
        ("married_one_earner", True, 0),
        ("single_two_children", False, 2),
    ]
    edges = META.get("edges", [])
    for fam_name, married, num_ch in configs:
        ch_list = [8, 10] if num_ch == 2 else []
        for w in SAMPLE_WAGES:
            case = {
                "wages": w,
                "age": 40,
                "married": married,
                "children": ch_list,
            }
            pts.append({
                "family": fam_name,
                "case": case,
                "amount": w,
                "edges": edges,
                "outputs": {"1100": snap(calc_withholding(w, married, num_ch))},
            })
    return pts


def run(case):
    w = float(case.get("wages", 0.0))
    married = bool(case.get("married", False))
    children = case.get("children") or []
    num_children = len(children)
    ann_tax = calc_withholding(w, married, num_children)
    return {
        "outputs": {
            "1100": snap(ann_tax),
        },
        "raw_file": RAW_FILE if os.path.exists(RAW_FILE) else RAW_REL,
    }
