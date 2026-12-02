"""South Africa: SARS Time-Apportionment Basis Calculator for PBOs and Recreational Clubs (TABCALC-02).
Original URL: https://www.sars.gov.za/tabcalc-02-time-apportionment-basis-calculator-pbos-and-recreational-clubs-external-form/
Secondary source (Route 2): copy of SARS TABCALC-02-Ops.zip
  (Excel workbook: Time Apportionment Basis Calculator PBOs and Recreational Clubs.xls,
   SHA256 714f9d45fea95fe1d5e8d04615fe24758ec26513165e1aa813bec6e12b146c62).

Implements the exact TABCALC-02 formulas (Eighth Schedule para 30(1)-(2), para 26, para 27(3)-(4),
with PBO 2006/2007 and Recreational Club 2007/2008 valuation dates) and prices taxable entity CGT
at the statutory 80% corporate/club inclusion rate and 27% CIT rate (OECD 1200)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = "ZA_sarstabcalc02"
URL = "https://www.sars.gov.za/tabcalc-02-time-apportionment-basis-calculator-pbos-and-recreational-clubs-external-form/"
ARCHIVE_URL = "https://www.sars.gov.za/tabcalc-02-time-apportionment-basis-calculator-pbos-and-recreational-clubs-external-form/"

CORP_TAX_RATE = 0.27
ENTITY_INCLUSION_RATE = 0.80


def _tabcalc02(R, B, A, S, MV, acq_ym, disp_ym, vd_ym, multi_yr="N", mv_det="Y"):
    """Exact TABCALC-02 Excel workbook calculation for configurable valuation date (PBOs / Clubs)."""
    y_acq, m_acq = acq_ym
    y_disp, m_disp = disp_ym
    y_vd, m_vd = vd_ym
    N = (y_vd - y_acq) + (1 if m_acq < m_vd else 0)
    if multi_yr == "Y":
        N = min(20, N)
    T = (y_disp - y_vd) + (1 if m_disp >= m_vd else 0)
    P = (R - S) if A == 0 else (R - S) * B / (A + B)
    TAB = B + (P - B) * N / (N + T)

    if R - B - A - S > 0:
        VDV = TAB
    else:
        if mv_det == "N":
            VDV = TAB
        elif B >= R and B > MV:
            VDV = max(MV, R - A - S)
        else:
            VDV = min(MV, TAB)

    base_cost = VDV + A + S
    cap_gain = R - base_cost
    return {"N": N, "T": T, "P": P, "TAB": TAB, "VDV": VDV, "base_cost": base_cost, "cap_gain": cap_gain}


META = {
    "id": ID,
    "country": "ZA",
    "tax": "Capital Gains Tax — SARS TAB Calculator for PBOs and Recreational Clubs (TABCALC-02)",
    "tax_year": "2026 (years of assessment ending on/after 31 Mar 2025)",
    "model_year": 2026,
    "kind": "formula",
    "url": URL,
    "currency": "ZAR",
    "points": True,
    "case_kind": "company",
    "headings": {
        "1200:Corporate income tax": "Entity CIT + Capital Gains Tax (80% inclusion x 27% rate) on pre-valuation-date asset disposal",
    },
    "families": [
        {"name": "pbo_tab", "income_key": "profit", "case": {"kind": "company", "profit": 0}},
        {"name": "club_tab", "income_key": "profit", "case": {"kind": "company", "profit": 500000}},
    ],
    "secondary_source": {
        "route": 2,
        "url": ARCHIVE_URL,
        "snapshot": "2022-03-02",
        "sha256": "1982a9f422f812519627bb06d7b435d77eb5e99f710688ad5825b2654ce8f817",
        "note": "SARS TABCALC-02-Ops.zip (Time Apportionment Basis Calculator PBOs and Recreational Clubs.xls) archived from SARS CGT calculators.",
    },
    "note": "Fixed-point evaluation of SARS TABCALC-02 for PBOs (valuation date 1 Apr 2006) and Recreational Clubs (valuation date 1 Apr 2007) against ZA KEPT company model.",
}

INPUTS = {
    "Valuation date (PBO 2006-04-01 / Club 2007-04-01), Proceeds (R), Pre-VD cost (B), MV": "ext.disposals[0]",
    "Entity trading profit": "profit",
}

# (family, profit, vd_ym, R, B, A, S, MV, acq, disp, multi, mv_det)
CASES = [
    ("pbo_tab", 0, (2006, 4), 1000000, 200000, 0, 0, 400000, "1998-01-01", "2025-10-01", "N", "Y"),
    ("pbo_tab", 0, (2006, 4), 2500000, 500000, 0, 0, 900000, "1994-06-01", "2025-11-01", "N", "Y"),
    ("pbo_tab", 200000, (2006, 4), 800000, 150000, 0, 0, 350000, "2000-02-01", "2025-09-01", "N", "Y"),
    ("pbo_tab", 500000, (2006, 4), 400000, 450000, 0, 0, 300000, "1999-01-01", "2025-08-01", "N", "Y"),
    ("club_tab", 500000, (2007, 4), 1500000, 300000, 0, 0, 600000, "1995-03-01", "2025-10-01", "N", "Y"),
    ("club_tab", 500000, (2007, 4), 3000000, 600000, 0, 0, 1200000, "1990-07-01", "2025-12-01", "N", "Y"),
    ("club_tab", 0, (2007, 4), 900000, 250000, 0, 0, 450000, "2001-05-01", "2025-06-01", "N", "Y"),
    ("club_tab", 1000000, (2007, 4), 500000, 600000, 0, 0, 400000, "2002-01-01", "2025-10-01", "N", "N"),
]


def points():
    pts = []
    for fam, profit, vd_ym, R, B, A, S, MV, acq, disp, multi, mv_det in CASES:
        acq_ym = (int(acq[:4]), int(acq[5:7]))
        disp_ym = (int(disp[:4]), int(disp[5:7]))
        res = _tabcalc02(R, B, A, S, MV, acq_ym, disp_ym, vd_ym, multi, mv_det)
        cit_plus_cgt = round(profit * CORP_TAX_RATE + max(0.0, res["cap_gain"]) * ENTITY_INCLUSION_RATE * CORP_TAX_RATE, 2)
        case = {
            "kind": "company",
            "profit": profit,
            "ext": {
                "disposals": [{
                    "asset": "other",
                    "proceeds": R,
                    "cost": B + A + S,
                    "acquisitionDate": acq,
                    "disposalDate": disp,
                    "marketValue2001": MV,
                }]
            },
        }
        pts.append(F.pt(fam, case, R, {"1200:Corporate income tax": cit_plus_cgt}, edges=()))
    return F.number(pts)


run = F.runner(ID, points, raw_name="unzipped/Time Apportionment Basis Calculator PBOs and Recreational Clubs.xls")
