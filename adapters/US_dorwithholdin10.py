"""Missouri Department of Revenue: 2026 Missouri Income Tax Withholding Table (Weekly).
URL: https://dor.mo.gov/forms/Withholding Table - Weekly_2026.pdf
Statute: Missouri Revised Statutes (RSMo) § 143.191 (Employer withholding requirements) and § 143.011 (Tax rates).
Fixed-point adapter. Source saved locally in raw/US_dorwithholdin10/source.txt.
Implements the official 2026 Weekly Withholding Table and excess formula (4.70% over $1,510 weekly).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = "US_dorwithholdin10"
URL = "https://dor.mo.gov/forms/Withholding Table - Weekly_2026.pdf"
RAW_FILE = os.path.join(F.raw_dir(ID), "source.txt")

META = {
    "id": ID,
    "country": "US",
    "tax": "Missouri state income tax withholding table 2026 (weekly, RSMo § 143.191)",
    "tax_year": "2026",
    "model_year": 2026,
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
    "edges": [18720, 34840, 78520],
    "note": "Official Missouri DOR 2026 Income Tax Withholding Table Weekly (updated 11/01/2025, RSMo § 143.191).",
}

INPUTS = {
    "wages": "annual wages (converted to weekly wage (w / 52) for table lookup and annualized)",
    "married": "filing status: single vs married filing combined (spouse does not work)",
}

BRACKETS = [
    (0, 360, 0, 0, 0),
    (360, 370, 1, 0, 0),
    (370, 380, 1, 0, 0),
    (380, 390, 1, 0, 0),
    (390, 400, 1, 0, 0),
    (400, 410, 2, 0, 0),
    (410, 420, 2, 0, 0),
    (420, 430, 2, 0, 0),
    (430, 440, 3, 0, 0),
    (440, 450, 3, 0, 0),
    (450, 460, 3, 0, 0),
    (460, 470, 4, 0, 0),
    (470, 480, 4, 0, 0),
    (480, 490, 5, 0, 0),
    (490, 500, 5, 0, 0),
    (500, 510, 6, 0, 0),
    (510, 520, 6, 0, 0),
    (520, 530, 7, 1, 0),
    (530, 540, 7, 1, 0),
    (540, 550, 8, 1, 0),
    (550, 560, 8, 2, 0),
    (560, 570, 9, 2, 0),
    (570, 580, 9, 2, 0),
    (580, 590, 9, 3, 0),
    (590, 600, 10, 3, 0),
    (600, 610, 10, 3, 0),
    (610, 620, 11, 4, 0),
    (620, 630, 11, 4, 0),
    (630, 640, 12, 5, 0),
    (640, 650, 12, 5, 0),
    (650, 660, 13, 5, 0),
    (660, 670, 13, 6, 0),
    (670, 680, 14, 6, 1),
    (680, 690, 14, 7, 1),
    (690, 700, 15, 7, 1),
    (700, 710, 15, 8, 1),
    (710, 720, 16, 8, 2),
    (720, 730, 16, 9, 2),
    (730, 740, 17, 9, 2),
    (740, 750, 17, 10, 3),
    (750, 760, 17, 10, 3),
    (760, 770, 18, 11, 3),
    (770, 780, 18, 11, 4),
    (780, 790, 19, 12, 4),
    (790, 800, 19, 12, 5),
    (800, 810, 20, 13, 5),
    (810, 820, 20, 13, 6),
    (820, 830, 21, 13, 6),
    (830, 840, 21, 14, 7),
    (840, 850, 22, 14, 7),
    (850, 860, 22, 15, 8),
    (860, 870, 23, 15, 8),
    (870, 880, 23, 16, 9),
    (880, 890, 24, 16, 9),
    (890, 900, 24, 17, 9),
    (900, 910, 25, 17, 10),
    (910, 920, 25, 18, 10),
    (920, 930, 25, 18, 11),
    (930, 940, 26, 19, 11),
    (940, 950, 26, 19, 12),
    (950, 960, 27, 20, 12),
    (960, 970, 27, 20, 13),
    (970, 980, 28, 21, 13),
    (980, 990, 28, 21, 14),
    (990, 1000, 29, 21, 14),
    (1000, 1010, 29, 22, 15),
    (1010, 1020, 30, 22, 15),
    (1020, 1030, 30, 23, 16),
    (1030, 1040, 31, 23, 16),
    (1040, 1050, 31, 24, 17),
    (1050, 1060, 32, 24, 17),
    (1060, 1070, 32, 25, 17),
    (1070, 1080, 33, 25, 18),
    (1080, 1090, 33, 26, 18),
    (1090, 1100, 33, 26, 19),
    (1100, 1110, 34, 27, 19),
    (1110, 1120, 34, 27, 20),
    (1120, 1130, 35, 28, 20),
    (1130, 1140, 35, 28, 21),
    (1140, 1150, 36, 29, 21),
    (1150, 1160, 36, 29, 22),
    (1160, 1170, 37, 29, 22),
    (1170, 1180, 37, 30, 23),
    (1180, 1190, 38, 30, 23),
    (1190, 1200, 38, 31, 24),
    (1200, 1210, 39, 31, 24),
    (1210, 1220, 39, 32, 25),
    (1220, 1230, 40, 32, 25),
    (1230, 1240, 40, 33, 25),
    (1240, 1250, 40, 33, 26),
    (1250, 1260, 41, 34, 26),
    (1260, 1270, 41, 34, 27),
    (1270, 1280, 42, 35, 27),
    (1280, 1290, 42, 35, 28),
    (1290, 1300, 43, 36, 28),
    (1300, 1310, 43, 36, 29),
    (1310, 1320, 44, 37, 29),
    (1320, 1330, 44, 37, 30),
    (1330, 1340, 45, 37, 30),
    (1340, 1350, 45, 38, 31),
    (1350, 1360, 46, 38, 31),
    (1360, 1370, 46, 39, 32),
    (1370, 1380, 47, 39, 32),
    (1380, 1390, 47, 40, 33),
    (1390, 1400, 48, 40, 33),
    (1400, 1410, 48, 41, 33),
    (1410, 1420, 48, 41, 34),
    (1420, 1430, 49, 42, 34),
    (1430, 1440, 49, 42, 35),
    (1440, 1450, 50, 43, 35),
    (1450, 1460, 50, 43, 36),
    (1460, 1470, 51, 44, 36),
    (1470, 1480, 51, 44, 37),
    (1480, 1490, 52, 44, 37),
    (1490, 1500, 52, 45, 38),
    (1500, 1510, 53, 45, 38),
]

EDGES = [18720, 34840, 78520]

SAMPLE_WEEKLY = [
    250, 360, 400, 480, 580, 670, 780, 920, 1100, 1300, 1450, 1510, 1750, 2000, 2500, 3000
]

def lookup_weekly(w, married=False):
    if w < 0:
        return 0.0
    for low, high, s, hoh, mfc in BRACKETS:
        if low <= w < high:
            return float(mfc if married else s)
    if w >= 1510:
        base = 38.0 if married else 53.0
        return float(round(base + 0.047 * (w - 1510)))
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
