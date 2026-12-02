"""Taiwan: National Health Insurance Administration (NHIA, www.nhi.gov.tw) — Route 3 official tables.
2026 (ROC 115) Insured Salary Grading Table & Premium Calculation (Category 1, insured + employer).

Official primary sources:
- 2026 (ROC 115-01-01) NHI Insured Salary Grading Table (全民健康保險投保金額分級表, 58 grades NT$29,500..313,000):
  Executive Yuan Gazette (行政院公報) Vol. 031 No. 235 (2025-12-12), MOHW Order 衛部保字第1140153424號:
  https://gazette.nat.gov.tw/egFront/detail.do?metaid=162186
- National Health Insurance Act (全民健康保險法) Art. 18, 19, 27, 29 (rate, 30%/60%/10% shares, employer pays average 0.56 dependents):
  https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=L0060001
- NHI Act Enforcement Rules (全民健康保險法施行細則) Art. 52 (round half-up to nearest NTD):
  https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=L0060002
- MOHW NHIC 2026 (ROC 115) rate 5.17% & 0.56 average dependents confirmation:
  https://dep.mohw.gov.tw/NHIC/cp-1703-88068-116.html
  https://www.mohw.gov.tw/dl-103361-070d073b-ef10-41dd-a5f6-ebdd2c5e61e4.html
"""
import os
import sys
from decimal import Decimal, ROUND_HALF_UP

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = "TW_flnhigovtw4"
URL = "https://www.nhi.gov.tw/ch/cp-1130-ba95e-2693-1.html"

# 2026 (ROC 115-01-01) 58 monthly insured salary grades (NTD) from 衛部保字第1140153424號
NHI_GRADES_2026 = [
    29500, 30300, 31800, 33300, 34800, 36300, 38200, 40100, 42000, 43900,
    45800, 48200, 50600, 53000, 55400, 57800, 60800, 63800, 66800, 69800,
    72800, 76500, 80200, 83900, 87600, 92100, 96600, 101100, 105600, 110100,
    115500, 120900, 126300, 131700, 137100, 142500, 147900, 150000, 156400, 162800,
    169200, 175600, 182000, 189500, 197000, 204500, 212000, 219500, 228200, 236900,
    245600, 254300, 263000, 273000, 283000, 293000, 303000, 313000,
]

RATE = Decimal("0.0517")
EMP_SHARE = Decimal("0.60")
AVG_PERSONS = Decimal("1.56")  # 1 insured + 0.56 average dependents (Art. 29)


def _round_ntd(val):
    return int(val.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def _pick_grade(monthly):
    for g in NHI_GRADES_2026:
        if monthly <= g:
            return g
    return NHI_GRADES_2026[-1]


def _employer_nhi_annual(annual_wages):
    monthly = Decimal(annual_wages) / Decimal(12)
    grade = Decimal(_pick_grade(monthly))
    monthly_emp = _round_ntd(grade * RATE * EMP_SHARE * AVG_PERSONS)
    return 12 * monthly_emp


META = {
    "id": ID,
    "country": "TW",
    "tax": "National Health Insurance (NHI) employer contribution (Category 1)",
    "tax_year": "2026",
    "url": URL,
    "kind": "fixed-point",
    "points": True,
    "model_year": 2026,
    "currency": "TWD",
    "headings": {
        "2200:全民健康保險 (employer 4.839 %)": "Annual NHI employer contribution (12 * round_half_up(grade * 5.17% * 60% * 1.56))",
    },
    "families": [
        {"name": "employee", "income_key": "wages", "case": {"age": 35}},
    ],
    "secondary_source": {
        "route": 3,
        "url": "https://gazette.nat.gov.tw/egFront/detail.do?metaid=162186",
        "snapshot": "衛部保字第1140153424號 (2025-12-12, eff. 2026-01-01)",
        "note": (
            "NHI grading table (58 grades, 29,500..313,000 TWD) from Executive Yuan Gazette; "
            "rate 5.17%, 60% employer share, 0.56 avg dependents (1.56x), Art. 52 rounding from MOJ/MOHW."
        ),
    },
}


def points():
    pts = []
    sample_grades = [
        29500, 30300, 31800, 36300, 40100, 45800, 50600, 60800,
        72800, 87600, 101100, 115500, 131700, 150000, 175600,
        204500, 236900, 273000, 303000, 313000, 350000,
    ]
    # Also include boundary checks just above grade 1 and grade 2
    monthly_samples = sorted(set(sample_grades + [20000, 29501, 30301, 400000]))
    for m in monthly_samples:
        annual = m * 12
        emp_nhi = _employer_nhi_annual(annual)
        pts.append(F.pt(
            "employee",
            {"wages": annual, "age": 35},
            annual,
            {"2200:全民健康保險 (employer 4.839 %)": emp_nhi},
            edges=(annual,),
            note=f"monthly={m}, grade={_pick_grade(m)}",
        ))
    return F.number(pts)


run = F.runner(ID, points, raw_name="TW_flnhigovtw4_2026")
