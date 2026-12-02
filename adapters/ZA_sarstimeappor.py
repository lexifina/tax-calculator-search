"""South Africa: SARS Time Apportionment Base Cost Calculators & LAPD-CGT-G07 Briefing Note.
Original URL: https://www.sars.gov.za/types-of-tax/capital-gains-tax/time-apportionment-base-cost-calculators/
Secondary source (Route 2): official page, copy of 2023-02-01 / page_20230812.html
  (SHA256 5cac9ae7b7e362088fb08ac5102df48b3bb470d479c8f24d9e134cba06396aef) linking SARS Briefing Note
  LAPD-CGT-G07.pdf (SHA256 9b05236fb4332b74a59f08374bce2d10d91251f327ffc6aebecca41ab47b4062) and TABCALC-01.

Evaluates the statutory Eighth Schedule rules documented on the SARS TAB landing page and LAPD-CGT-G07:
para 30(1)-(2) (including multi-year post-2001 improvement N<=20 cap and selling expenses),
para 26(3) kink test, para 27(3)-(4) historical loss & no-MV rules, and para 45 primary residence exclusion."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = "ZA_sarstimeappor"
URL = "https://www.sars.gov.za/types-of-tax/capital-gains-tax/time-apportionment-base-cost-calculators/"
ARCHIVE_URL = "https://www.sars.gov.za/types-of-tax/capital-gains-tax/time-apportionment-base-cost-calculators/"

ZA_PIT_BRACKETS = [
    (237100, 0.18),
    (370500, 0.26),
    (512800, 0.31),
    (673000, 0.36),
    (857900, 0.39),
    (1817000, 0.41),
    (None, 0.45),
]
PRIMARY_REBATE = 17235
SECONDARY_REBATE = 9444
ANNUAL_CGT_EXCLUSION = 40000
PRIMARY_RES_EXCLUSION = 2000000
INDIVIDUAL_INCLUSION_RATE = 0.40


def _pit_tax(taxable_income, age):
    rebate = PRIMARY_REBATE + (SECONDARY_REBATE if age >= 65 else 0)
    return max(0.0, F.brackets(max(0.0, taxable_income), ZA_PIT_BRACKETS) - rebate)


def _lapd_cgt_g07_tab(R, B, A, S, MV, acq_ym, disp_ym, multi_yr="N", mv_det="Y", use_best=False):
    y_acq, m_acq = acq_ym
    y_disp, m_disp = disp_ym
    N = (2001 - y_acq) + (1 if m_acq < 10 else 0)
    if multi_yr == "Y":
        N = min(20, N)
    T = (y_disp - 2001) + (1 if m_disp > 9 else 0)
    P = (R - S) if A == 0 else (R - S) * B / (A + B)
    TAB = B + (P - B) * N / (N + T)

    if R - B - A - S > 0:
        if use_best:
            mv_alt = (R - A - S) if (mv_det == "Y" and MV > R) else (MV if mv_det == "Y" else 0.0)
            VDV = max(TAB, mv_alt, 0.2 * (R - A - S))
        else:
            VDV = TAB
    else:
        if mv_det == "N":
            VDV = TAB
        elif B >= R and B > MV:
            VDV = max(MV, R - A - S)
        else:
            VDV = min(MV, TAB)
    return R - (VDV + A + S)


def _cgt_tax(wages, age, cap_gain, asset):
    net_gain = cap_gain
    if asset == "primaryResidence" and net_gain > 0:
        net_gain = max(0.0, net_gain - PRIMARY_RES_EXCLUSION)
    taxable_gain = max(0.0, net_gain - ANNUAL_CGT_EXCLUSION) * INDIVIDUAL_INCLUSION_RATE
    return round(_pit_tax(wages + taxable_gain, age) - _pit_tax(wages, age), 2)


META = {
    "id": ID,
    "country": "ZA",
    "tax": "Capital Gains Tax — SARS Time Apportionment Base Cost Calculators & LAPD-CGT-G07",
    "tax_year": "2026 (1 Mar 2025 - 28 Feb 2026)",
    "model_year": 2026,
    "kind": "formula",
    "url": URL,
    "currency": "ZAR",
    "points": True,
    "case_kind": "household",
    "headings": {
        "1100:Capital gains tax (taxable capital gain": "Individual Capital Gains Tax under Eighth Schedule TAB, kink tests, and primary residence exclusion",
    },
    "families": [
        {"name": "lapd_tab_rules", "income_key": "wages", "case": {"age": 40, "wages": 600000}},
        {"name": "lapd_primary_res", "income_key": "wages", "case": {"age": 68, "wages": 600000}},
    ],
    "secondary_source": {
        "route": 2,
        "url": ARCHIVE_URL,
        "snapshot": "2023-02-01",
        "sha256": "9b05236fb4332b74a59f08374bce2d10d91251f327ffc6aebecca41ab47b4062",
        "note": "SARS Time Apportionment Base Cost Calculators landing page and linked Briefing Note LAPD-CGT-G07.pdf + TABCALC-01.xls.",
    },
    "note": "Fixed-point scenarios from SARS LAPD-CGT-G07 Briefing Note (para 26(3), 27(3)-(4), 30(1)-(2), and para 45 primary residence).",
}

INPUTS = {
    "Proceeds (R), Cost (B+A+S), Market Value 1 Oct 2001 (MV)": "ext.disposals[0]",
    "Asset type, Acquisition & Disposal dates": "ext.disposals[0].asset / acquisitionDate / disposalDate",
}

# (family, wages, age, asset, R, B, A, S, MV, acq, disp, multi, mv_det, use_best)
CASES = [
    ("lapd_tab_rules", 600000, 40, "listedShares", 1000000, 200000, 100000, 20000, 450000, "1975-01-01", "2025-10-01", "Y", "Y", False),
    ("lapd_tab_rules", 600000, 40, "listedShares", 600000, 150000, 0, 0, 500000, "1998-06-01", "2025-10-01", "N", "Y", True),
    ("lapd_tab_rules", 600000, 40, "listedShares", 500000, 100000, 50000, 10000, 600000, "1999-03-01", "2025-11-01", "N", "Y", True),
    ("lapd_tab_rules", 500000, 40, "other", 250000, 350000, 0, 0, 200000, "1995-04-01", "2025-07-01", "N", "N", False),
    ("lapd_tab_rules", 700000, 40, "other", 300000, 400000, 0, 0, 220000, "1993-08-01", "2025-09-01", "N", "Y", False),
    ("lapd_primary_res", 600000, 68, "primaryResidence", 3000000, 400000, 0, 0, 800000, "1992-03-01", "2025-08-01", "N", "Y", False),
    ("lapd_primary_res", 600000, 68, "primaryResidence", 4500000, 500000, 200000, 50000, 1200000, "1990-01-01", "2025-10-01", "Y", "Y", False),
    ("lapd_primary_res", 450000, 68, "primaryResidence", 2200000, 300000, 0, 0, 700000, "1996-05-01", "2025-06-01", "N", "Y", False),
]


def points():
    pts = []
    for fam, wages, age, asset, R, B, A, S, MV, acq, disp, multi, mv_det, use_best in CASES:
        acq_ym = (int(acq[:4]), int(acq[5:7]))
        disp_ym = (int(disp[:4]), int(disp[5:7]))
        cap_gain = _lapd_cgt_g07_tab(R, B, A, S, MV, acq_ym, disp_ym, multi, mv_det, use_best)
        tax = _cgt_tax(wages, age, cap_gain, asset)
        case = {
            "age": age,
            "wages": wages,
            "ext": {
                "disposals": [{
                    "asset": asset,
                    "proceeds": R,
                    "cost": B + A + S,
                    "acquisitionDate": acq,
                    "disposalDate": disp,
                    "marketValue2001": MV,
                }]
            },
        }
        pts.append(F.pt(fam, case, R, {"1100:Capital gains tax (taxable capital gain": tax}, edges=()))
    return F.number(pts)


run = F.runner(ID, points, raw_name="LAPD-CGT-G07.txt")
