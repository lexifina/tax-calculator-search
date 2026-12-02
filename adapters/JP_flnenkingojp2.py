"""Japan: Japan Pension Service (日本年金機構) FY2026 (Reiwa 8) Employees' Pension Insurance Table (厚生年金保険料額表).
Source page: https://www.nenkin.go.jp/service/kounen/hokenryo/ryogaku/ryogakuhyo/index.html
Document: R08ryougaku.pdf (令和8年度版 厚生年金保険料額表).
Fixed-point adapter: 32 standard monthly remuneration (SMR) grades (Grade 1 SMR 88,000 JPY to Grade 32 SMR 650,000 JPY).
Headings:
  2100: Employee pension contribution (12x monthly employee half 9.150%)
  2200: Employer pension contribution + child-rearing contribution (12x monthly employer half 9.150% + 0.36% Kodomo-Kosodate Kyoshutsukin)
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from net import FetchError

ID = "JP_flnenkingojp2"
PAGE_URL = "https://www.nenkin.go.jp/service/kounen/hokenryo/ryogaku/ryogakuhyo/index.html"
PDF_URL = "https://www.nenkin.go.jp/service/kounen/hokenryo/ryogaku/ryogakuhyo/index.files/R08ryougaku.pdf"
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "raw", ID)
PDF_PATH = os.path.join(RAW_DIR, "R08ryougaku.pdf")

META = {
    "id": ID,
    "country": "JP",
    "tax": "Japan Pension Service Employees' Pension Insurance Premium Table (Reiwa 8 / FY2026)",
    "tax_year": "FY2026 (Reiwa 8)",
    "model_year": 2026,
    "kind": "table",
    "url": PAGE_URL,
    "currency": "JPY",
    # R2 repair 30 Nov 2026: like-for-like scope. The table gives the pension premium only, while OECD 2100/2200 hold all of the
    # model's social contributions (health, nursing care, child support levy, employment insurance). 2200 now compares the model's
    # NAMED employer heads 厚生年金保険料 (employer, 9.15 %) + 子ども・子育て拠出金 (0.36 %) (names match on their ASCII residue
    # 'employer915' and '036', model.named_value). The employee half (2100) is left out: the model has one employeeSocial head only.
    "headings": {
        "2200:厚生年金保険料 (employer 9.15 %),子ども・子育て拠出金 (0.36 %)": "Employer pension contribution (12x monthly employer half 9.150% + 0.36% Kodomo-Kosodate Kyoshutsukin) = model heads employer pension + child-rearing contribution",
    },
    "families": [
        {"name": "employee", "income_key": "wages", "case": {"age": 40, "married": False, "children": []}},
    ],
    "range": [1056000, 7800000],
    "step": 12000,
    "points": True,
    "note": "Official Reiwa 8 (FY2026) Employees' Pension Insurance Table (32 SMR grades).",
}

INPUTS = {
    "wages": "wages (annual) / 12 -> standard monthly remuneration (SMR) grade 1-32",
}

# 32 Standard Remuneration Grades: (grade, smr, lower_monthly, upper_monthly, full_mo, half_mo)
GRADES = [
    (1, 88000, 0, 93000, 16104.0, 8052.0),
    (2, 98000, 93000, 101000, 17934.0, 8967.0),
    (3, 104000, 101000, 107000, 19032.0, 9516.0),
    (4, 110000, 107000, 114000, 20130.0, 10065.0),
    (5, 118000, 114000, 122000, 21594.0, 10797.0),
    (6, 126000, 122000, 130000, 23058.0, 11529.0),
    (7, 134000, 130000, 138000, 24522.0, 12261.0),
    (8, 142000, 138000, 146000, 25986.0, 12993.0),
    (9, 150000, 146000, 155000, 27450.0, 13725.0),
    (10, 160000, 155000, 165000, 29280.0, 14640.0),
    (11, 170000, 165000, 175000, 31110.0, 15555.0),
    (12, 180000, 175000, 185000, 32940.0, 16470.0),
    (13, 190000, 185000, 195000, 34770.0, 17385.0),
    (14, 200000, 195000, 210000, 36600.0, 18300.0),
    (15, 220000, 210000, 230000, 40260.0, 20130.0),
    (16, 240000, 230000, 250000, 43920.0, 21960.0),
    (17, 260000, 250000, 270000, 47580.0, 23790.0),
    (18, 280000, 270000, 290000, 51240.0, 25620.0),
    (19, 300000, 290000, 310000, 54900.0, 27450.0),
    (20, 320000, 310000, 330000, 58560.0, 29280.0),
    (21, 340000, 330000, 350000, 62220.0, 31110.0),
    (22, 360000, 350000, 370000, 65880.0, 32940.0),
    (23, 380000, 370000, 395000, 69540.0, 34770.0),
    (24, 410000, 395000, 425000, 75030.0, 37515.0),
    (25, 440000, 425000, 455000, 80520.0, 40260.0),
    (26, 470000, 455000, 485000, 86010.0, 43005.0),
    (27, 500000, 485000, 515000, 91500.0, 45750.0),
    (28, 530000, 515000, 545000, 96990.0, 48495.0),
    (29, 560000, 545000, 575000, 102480.0, 51240.0),
    (30, 590000, 575000, 605000, 107970.0, 53985.0),
    (31, 620000, 605000, 635000, 113460.0, 56730.0),
    (32, 650000, 635000, float("inf"), 118950.0, 59475.0),
]


def points():
    pts = []
    for grade, smr, lower, upper, full, half in GRADES:
        wages = smr * 12
        pts.append({
            "family": "employee",
            "case": {"wages": wages, "age": 40, "married": False, "children": []},
            "amount": wages,
            "edges": [],
        })
    return pts


def run(case):
    wages = float(case.get("wages", 0))
    monthly = wages / 12.0
    matched = None
    for grade, smr, lower, upper, full, half in GRADES:
        if lower <= monthly < upper or grade == 32:
            matched = (grade, smr, half)
            if monthly < upper or grade == 32:
                break
    grade, smr, half = matched
    emp_mo = half
    er_mo = half + smr * 0.0036  # 0.36% Kodomo-Kosodate Kyoshutsukin
    raw_rel = os.path.relpath(PDF_PATH, os.path.dirname(RAW_DIR)) if os.path.exists(PDF_PATH) else ""
    return {
        "outputs": {
            "2200:厚生年金保険料 (employer 9.15 %),子ども・子育て拠出金 (0.36 %)": int(round(er_mo * 12)),
        },
        "raw_file": raw_rel,
    }


def snap(x):
    return int(round(x / 12000.0)) * 12000
