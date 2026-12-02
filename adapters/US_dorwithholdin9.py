"""Missouri Department of Revenue: 2025 Missouri Income Tax Withholding Table (Weekly).
URL: https://dor.mo.gov/forms/Withholding Table - Weekly_2025.pdf
Statute: Missouri Revised Statutes (RSMo) § 143.191 (Employer withholding requirements) and § 143.011 (Tax rates).
Fixed-point adapter. Source saved locally in raw/US_dorwithholdin9/source.txt.
Implements the official 2025 Weekly Withholding Table and excess formula (4.70% over $1,490 weekly).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = "US_dorwithholdin9"
URL = "https://dor.mo.gov/forms/Withholding Table - Weekly_2025.pdf"
RAW_FILE = os.path.join(F.raw_dir(ID), "source.txt")

META = {
    "id": ID,
    "country": "US",
    "tax": "Missouri state income tax withholding table 2025 (weekly, RSMo § 143.191)",
    "tax_year": "2025",
    "model_year": 2025,
    "kind": "pdf-example",
    "case_kind": "household",
    "points": True,
    "currency": "USD",
    "url": URL,
    "headings": {
        "1100:@state": "Missouri state income tax withholding (annualized)",
    },
    "families": [
        {"name": "single", "income_key": "wages", "case": {"age": 40, "married": False, "children": [], "household": {"state": "MO"}}},
        {"name": "married", "income_key": "wages", "case": {"age": 40, "married": True, "children": [], "spouse": {"age": 40, "wages": 0}, "household": {"state": "MO"}}},
    ],
    "range": [10000, 150000],
    "step": 1000,
    "edges": [17680, 32760, 77480],
    "note": "Official Missouri DOR 2025 Income Tax Withholding Table Weekly (updated 11/18/2024, RSMo § 143.191).",
}

INPUTS = {
    "wages": "annual wages (converted to weekly wage (w / 52) for table lookup and annualized)",
    "married": "filing status: single vs married filing combined (spouse does not work)",
}

BRACKETS = [
    (0, 340, 0, 0, 0),
    (340, 350, 1, 0, 0),
    (350, 360, 1, 0, 0),
    (360, 370, 1, 0, 0),
    (370, 380, 1, 0, 0),
    (380, 390, 2, 0, 0),
    (390, 400, 2, 0, 0),
    (400, 410, 2, 0, 0),
    (410, 420, 3, 0, 0),
    (420, 430, 3, 0, 0),
    (430, 440, 4, 0, 0),
    (440, 450, 4, 0, 0),
    (450, 460, 4, 0, 0),
    (460, 470, 5, 0, 0),
    (470, 480, 5, 0, 0),
    (480, 490, 6, 1, 0),
    (490, 500, 6, 1, 0),
    (500, 510, 7, 1, 0),
    (510, 520, 7, 1, 0),
    (520, 530, 8, 2, 0),
    (530, 540, 8, 2, 0),
    (540, 550, 9, 2, 0),
    (550, 560, 9, 3, 0),
    (560, 570, 10, 3, 0),
    (570, 580, 10, 3, 0),
    (580, 590, 11, 4, 0),
    (590, 600, 11, 4, 0),
    (600, 610, 11, 5, 0),
    (610, 620, 12, 5, 0),
    (620, 630, 12, 6, 0),
    (630, 640, 13, 6, 1),
    (640, 650, 13, 7, 1),
    (650, 660, 14, 7, 1),
    (660, 670, 14, 8, 2),
    (670, 680, 15, 8, 2),
    (680, 690, 15, 8, 2),
    (690, 700, 16, 9, 2),
    (700, 710, 16, 9, 3),
    (710, 720, 17, 10, 3),
    (720, 730, 17, 10, 4),
    (730, 740, 18, 11, 4),
    (740, 750, 18, 11, 5),
    (750, 760, 19, 12, 5),
    (760, 770, 19, 12, 5),
    (770, 780, 19, 13, 6),
    (780, 790, 20, 13, 6),
    (790, 800, 20, 14, 7),
    (800, 810, 21, 14, 7),
    (810, 820, 21, 15, 8),
    (820, 830, 22, 15, 8),
    (830, 840, 22, 16, 9),
    (840, 850, 23, 16, 9),
    (850, 860, 23, 16, 10),
    (860, 870, 24, 17, 10),
    (870, 880, 24, 17, 11),
    (880, 890, 25, 18, 11),
    (890, 900, 25, 18, 12),
    (900, 910, 26, 19, 12),
    (910, 920, 26, 19, 13),
    (920, 930, 27, 20, 13),
    (930, 940, 27, 20, 13),
    (940, 950, 27, 21, 14),
    (950, 960, 28, 21, 14),
    (960, 970, 28, 22, 15),
    (970, 980, 29, 22, 15),
    (980, 990, 29, 23, 16),
    (990, 1000, 30, 23, 16),
    (1000, 1010, 30, 24, 17),
    (1010, 1020, 31, 24, 17),
    (1020, 1030, 31, 24, 18),
    (1030, 1040, 32, 25, 18),
    (1040, 1050, 32, 25, 19),
    (1050, 1060, 33, 26, 19),
    (1060, 1070, 33, 26, 20),
    (1070, 1080, 34, 27, 20),
    (1080, 1090, 34, 27, 20),
    (1090, 1100, 35, 28, 21),
    (1100, 1110, 35, 28, 21),
    (1110, 1120, 35, 29, 22),
    (1120, 1130, 36, 29, 22),
    (1130, 1140, 36, 30, 23),
    (1140, 1150, 37, 30, 23),
    (1150, 1160, 37, 31, 24),
    (1160, 1170, 38, 31, 24),
    (1170, 1180, 38, 32, 25),
    (1180, 1190, 39, 32, 25),
    (1190, 1200, 39, 32, 26),
    (1200, 1210, 40, 33, 26),
    (1210, 1220, 40, 33, 27),
    (1220, 1230, 41, 34, 27),
    (1230, 1240, 41, 34, 28),
    (1240, 1250, 42, 35, 28),
    (1250, 1260, 42, 35, 28),
    (1260, 1270, 43, 36, 29),
    (1270, 1280, 43, 36, 29),
    (1280, 1290, 43, 37, 30),
    (1290, 1300, 44, 37, 30),
    (1300, 1310, 44, 38, 31),
    (1310, 1320, 45, 38, 31),
    (1320, 1330, 45, 39, 32),
    (1330, 1340, 46, 39, 32),
    (1340, 1350, 46, 39, 33),
    (1350, 1360, 47, 40, 33),
    (1360, 1370, 47, 40, 34),
    (1370, 1380, 48, 41, 34),
    (1380, 1390, 48, 41, 35),
    (1390, 1400, 49, 42, 35),
    (1400, 1410, 49, 42, 36),
    (1410, 1420, 50, 43, 36),
    (1420, 1430, 50, 43, 36),
    (1430, 1440, 51, 44, 37),
    (1440, 1450, 51, 44, 37),
    (1450, 1460, 51, 45, 38),
    (1460, 1470, 52, 45, 38),
    (1470, 1480, 52, 46, 39),
    (1480, 1490, 53, 46, 39),
]

EDGES = [17680, 32760, 77480]

SAMPLE_WEEKLY = [
    250, 340, 380, 450, 550, 630, 750, 900, 1100, 1300, 1450, 1490, 1700, 2000, 2500, 3000
]

def lookup_weekly(w, married=False):
    if w < 0:
        return 0.0
    for low, high, s, hoh, mfc in BRACKETS:
        if low <= w < high:
            return float(mfc if married else s)
    if w >= 1490:
        base = 40.0 if married else 53.0
        return float(round(base + 0.047 * (w - 1490)))
    return 0.0

def points():
    pts = []
    # Single
    for w in SAMPLE_WEEKLY:
        annual_w = w * 52
        annual_tax = lookup_weekly(w, married=False) * 52.0
        pts.append(F.pt("single", {"wages": annual_w, "age": 40, "married": False, "children": [], "household": {"state": "MO"}}, annual_w, {"1100:@state": annual_tax}, EDGES))
    # Married
    for w in SAMPLE_WEEKLY:
        annual_w = w * 52
        annual_tax = lookup_weekly(w, married=True) * 52.0
        pts.append(F.pt("married", {"wages": annual_w, "age": 40, "married": True, "children": [], "spouse": {"age": 40, "wages": 0}, "household": {"state": "MO"}}, annual_w, {"1100:@state": annual_tax}, EDGES))
    return F.number(pts)

_fixed_runner = F.runner(ID, points, raw_name="source.txt")

def run(case):
    if "pt" in case:
        return _fixed_runner(case)
    w = float(case.get("wages", 0))
    ww = w / 52.0
    married = bool(case.get("married", False))
    annual_tax = lookup_weekly(ww, married=married) * 52.0
    return {
        "outputs": {"1100:@state": float(round(annual_tax))},
        "raw_file": RAW_FILE,
    }

def snap(x):
    return int(round(x))
