"""South Africa: SARS Standard Time-Apportionment Basis Calculator (TABCALC-01).
Original URL: https://www.sars.gov.za/tabcalc-01-time-apportionment-basis-calculator-external-form/
Secondary source (Route 2): official page, copy of 2026-04-19 of SARS TABCALC-01-Time-Apportionment-Basis-Calculator.zip
  (Excel workbook: Time Apportionment Basis Calculator.xls, SHA256 90d49e4e9d4cc830b3977e7624ada9959dfe69f1c681a91a2e649210ddcbb13f).

Implements the exact TABCALC-01 formulas (Eighth Schedule para 30(1)-(2), para 26, para 27(3)-(4))
and converts the resulting capital gain/loss to individual CGT payable using 2026/2027 ZA statutory
PIT brackets, R40,000 annual exclusion, and 40% inclusion rate (OECD 1100: Capital gains tax)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = "ZA_sarstabcalc01"
URL = "https://www.sars.gov.za/tabcalc-01-time-apportionment-basis-calculator-external-form/"
ARCHIVE_URL = "https://www.sars.gov.za/wp-content/uploads/Docs/CGT/TABCALC-01-Time-Apportionment-Basis-Calculator.zip"

# 2026/2027 ZA statutory PIT brackets (unchanged from 2024/2025/2026)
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
INDIVIDUAL_INCLUSION_RATE = 0.40


def _pit_tax(taxable_income, age):
    rebate = PRIMARY_REBATE + (SECONDARY_REBATE if age >= 65 else 0)
    return max(0.0, F.brackets(max(0.0, taxable_income), ZA_PIT_BRACKETS) - rebate)


def _tabcalc01(R, B, A, S, MV, acq_ym, disp_ym, multi_yr="N", mv_det="Y"):
    """Exact TABCALC-01 Excel workbook calculation (valuation date 1 Oct 2001)."""
    y_acq, m_acq = acq_ym
    y_disp, m_disp = disp_ym
    N = (2001 - y_acq) + (1 if m_acq < 10 else 0)
    if multi_yr == "Y":
        N = min(20, N)
    T = (y_disp - 2001) + (1 if m_disp > 9 else 0)
    P = (R - S) if A == 0 else (R - S) * B / (A + B)
    TAB = B + (P - B) * N / (N + T)

    if R - B - A - S > 0:
        # Historical gain (para 26)
        VDV = TAB
        # Alternative kink-tested MV / 20% rule available under para 26(3)
        mv_alt = (R - A - S) if MV > R else MV
        twenty_pct = 0.2 * (R - A - S)
        best_vdv = max(VDV, mv_alt if mv_det == "Y" else 0.0, twenty_pct)
    else:
        # Historical loss or break-even (para 27)
        if mv_det == "N":
            VDV = TAB
        elif B >= R and B > MV:
            VDV = max(MV, R - A - S)
        else:
            VDV = min(MV, TAB)
        best_vdv = VDV

    base_cost = VDV + A + S
    cap_gain = R - base_cost
    return {
        "N": N, "T": T, "P": P, "TAB": TAB,
        "VDV": VDV, "best_vdv": best_vdv,
        "base_cost": base_cost, "cap_gain": cap_gain,
    }


def _cgt_tax(wages, age, cap_gain):
    taxable_gain = max(0.0, cap_gain - ANNUAL_CGT_EXCLUSION) * INDIVIDUAL_INCLUSION_RATE
    return round(_pit_tax(wages + taxable_gain, age) - _pit_tax(wages, age), 2)


META = {
    "id": ID,
    "country": "ZA",
    "tax": "Capital Gains Tax — SARS Standard Time-Apportionment Basis Calculator (TABCALC-01)",
    "tax_year": "2026 (1 Mar 2025 - 28 Feb 2026)",
    "model_year": 2026,
    "kind": "formula",
    "url": URL,
    "currency": "ZAR",
    "points": True,
    "case_kind": "household",
    "headings": {
        "1100:Capital gains tax (taxable capital gain": "Individual Capital Gains Tax on pre-2001 asset disposal using TAB valuation date value",
    },
    "families": [
        {"name": "tab_gain", "income_key": "wages", "case": {"age": 40, "wages": 600000}},
        {"name": "tab_kink", "income_key": "wages", "case": {"age": 68, "wages": 600000}},
    ],
    "secondary_source": {
        "route": 2,
        "url": ARCHIVE_URL,
        "snapshot": "2026-04-19",
        "sha256": "1748162d5fbf069137ec6ba9d46a888fb4355e4064a8973755838d39f931dadd",
        "note": "SARS TABCALC-01 Excel calculator (Time Apportionment Basis Calculator.xls) archived; implements Eighth Schedule para 26, 27, 30.",
    },
    "note": "Fixed-point evaluation of SARS TABCALC-01 pre-1 Oct 2001 time-apportionment CGT calculator against ZA KEPT model disposals.",
}

INPUTS = {
    "Proceeds (R), Pre-2001 cost (B), Market Value 1 Oct 2001 (MV)": "ext.disposals[0]",
    "Acquisition & Disposal dates": "ext.disposals[0].acquisitionDate / disposalDate",
}

CASES = [
    ("tab_gain", 600000, 40, "listedShares", 500000, 260000, 300000, "1995-01-01", "2025-10-01", "N", "Y"),
    ("tab_gain", 600000, 40, "listedShares", 500000, 100000, 200000, "1990-06-01", "2025-11-01", "N", "Y"),
    ("tab_gain", 600000, 40, "listedShares", 800000, 150000, 400000, "1985-03-01", "2025-09-01", "N", "Y"),
    ("tab_gain", 800000, 40, "listedShares", 1200000, 200000, 500000, "1998-01-01", "2025-12-01", "N", "Y"),
    ("tab_gain", 400000, 40, "listedShares", 400000, 120000, 180000, "1992-11-01", "2025-05-01", "N", "Y"),
    ("tab_gain", 1000000, 40, "listedShares", 2000000, 300000, 900000, "1988-07-01", "2025-10-01", "N", "Y"),
    ("tab_kink", 600000, 68, "listedShares", 500000, 260000, 300000, "1995-01-01", "2025-10-01", "N", "Y"),
    ("tab_kink", 600000, 68, "listedShares", 300000, 350000, 250000, "1996-04-01", "2025-10-01", "N", "Y"),
    ("tab_kink", 500000, 68, "listedShares", 250000, 300000, 180000, "1994-02-01", "2025-07-01", "N", "Y"),
    ("tab_kink", 750000, 68, "listedShares", 600000, 100000, 450000, "1999-05-01", "2025-08-01", "N", "Y"),
]


def points():
    pts = []
    for fam, wages, age, asset, R, B, MV, acq, disp, multi, mv_det in CASES:
        acq_ym = (int(acq[:4]), int(acq[5:7]))
        disp_ym = (int(disp[:4]), int(disp[5:7]))
        res = _tabcalc01(R, B, 0.0, 0.0, MV, acq_ym, disp_ym, multi, mv_det)
        tax = _cgt_tax(wages, age, res["cap_gain"])
        case = {
            "age": age,
            "wages": wages,
            "ext": {
                "disposals": [{
                    "asset": asset,
                    "proceeds": R,
                    "cost": B,
                    "acquisitionDate": acq,
                    "disposalDate": disp,
                    "marketValue2001": MV,
                }]
            },
        }
        pts.append(F.pt(fam, case, R, {"1100:Capital gains tax (taxable capital gain": tax}, edges=()))
    return F.number(pts)


run = F.runner(ID, points, raw_name="Time Apportionment Basis Calculator.xls")
