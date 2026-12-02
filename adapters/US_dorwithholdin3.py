"""Missouri Department of Revenue: 2025 Missouri Income Tax Withholding Table (Bi-Weekly).
URL: https://dor.mo.gov/forms/Withholding Table - Bi-Weekly_2025.pdf
Statute: Missouri Revised Statutes (RSMo) § 143.191 (Employer withholding requirements) and § 143.011 (Tax rates).
Fixed-point adapter. Source saved locally in raw/US_dorwithholdin3/source.pdf and source.txt.
Implements the official 2025 Bi-Weekly Withholding Table and excess formula (4.70% over $2,485 bi-weekly).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = "US_dorwithholdin3"
URL = "https://dor.mo.gov/forms/Withholding Table - Bi-Weekly_2025.pdf"
RAW_FILE = os.path.join(F.raw_dir(ID), "source.txt")

META = {
    "id": ID,
    "country": "US",
    "tax": "Missouri state income tax withholding table 2025 (bi-weekly, RSMo § 143.191)",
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
    "edges": [17030, 31850, 64610],
    "note": "Official Missouri DOR 2025 Income Tax Withholding Table Bi-Weekly (updated 11/18/2024, RSMo § 143.191).",
}

INPUTS = {
    "wages": "annual wages (converted to bi-weekly wage for table lookup and annualized)",
    "married": "filing status: single vs married filing combined (spouse does not work)",
}

BRACKETS = [
    (0, 655, 0, 0, 0), (655, 670, 1, 0, 0), (670, 685, 1, 0, 0), (685, 700, 1, 0, 0),
    (700, 715, 2, 0, 0), (715, 730, 2, 0, 0), (730, 745, 3, 0, 0), (745, 760, 3, 0, 0),
    (760, 775, 3, 0, 0), (775, 790, 4, 0, 0), (790, 805, 4, 0, 0), (805, 820, 5, 0, 0),
    (820, 835, 5, 0, 0), (835, 850, 6, 0, 0), (850, 865, 7, 0, 0), (865, 880, 7, 0, 0),
    (880, 895, 8, 0, 0), (895, 910, 9, 0, 0), (910, 925, 9, 0, 0), (925, 940, 10, 0, 0),
    (940, 955, 11, 1, 0), (955, 970, 11, 1, 0), (970, 985, 12, 1, 0), (985, 1000, 13, 2, 0),
    (1000, 1015, 13, 2, 0), (1015, 1030, 14, 2, 0), (1030, 1045, 15, 3, 0), (1045, 1060, 16, 3, 0),
    (1060, 1075, 16, 4, 0), (1075, 1090, 17, 4, 0), (1090, 1105, 18, 5, 0), (1105, 1120, 18, 5, 0),
    (1120, 1135, 19, 6, 0), (1135, 1150, 20, 7, 0), (1150, 1165, 21, 7, 0), (1165, 1180, 21, 8, 0),
    (1180, 1195, 22, 8, 0), (1195, 1210, 23, 9, 0), (1210, 1225, 23, 10, 0), (1225, 1240, 24, 10, 1),
    (1240, 1255, 25, 11, 1), (1255, 1270, 25, 12, 1), (1270, 1285, 26, 13, 2), (1285, 1300, 27, 13, 2),
    (1300, 1315, 28, 14, 2), (1315, 1330, 28, 15, 3), (1330, 1345, 29, 15, 3), (1345, 1360, 30, 16, 4),
    (1360, 1375, 30, 17, 4), (1375, 1390, 31, 18, 5), (1390, 1405, 32, 18, 5), (1405, 1420, 33, 19, 6),
    (1420, 1435, 33, 20, 6), (1435, 1450, 34, 20, 7), (1450, 1465, 35, 21, 8), (1465, 1480, 35, 22, 8),
    (1480, 1495, 36, 22, 9), (1495, 1510, 37, 23, 10), (1510, 1525, 37, 24, 10), (1525, 1540, 38, 25, 11),
    (1540, 1555, 39, 25, 12), (1555, 1570, 40, 26, 12), (1570, 1585, 40, 27, 13), (1585, 1600, 41, 27, 14),
    (1600, 1615, 42, 28, 15), (1615, 1630, 42, 29, 15), (1630, 1645, 43, 30, 16), (1645, 1660, 44, 30, 17),
    (1660, 1675, 44, 31, 17), (1675, 1690, 45, 32, 18), (1690, 1705, 46, 32, 19), (1705, 1720, 47, 33, 19),
    (1720, 1735, 47, 34, 20), (1735, 1750, 48, 34, 21), (1750, 1765, 49, 35, 22), (1765, 1780, 49, 36, 22),
    (1780, 1795, 50, 37, 23), (1795, 1810, 51, 37, 24), (1810, 1825, 52, 38, 24), (1825, 1840, 52, 39, 25),
    (1840, 1855, 53, 39, 26), (1855, 1870, 54, 40, 27), (1870, 1885, 54, 41, 27), (1885, 1900, 55, 42, 28),
    (1900, 1915, 56, 42, 29), (1915, 1930, 56, 43, 29), (1930, 1945, 57, 44, 30), (1945, 1960, 58, 44, 31),
    (1960, 1975, 59, 45, 31), (1975, 1990, 59, 46, 32), (1990, 2005, 60, 46, 33), (2005, 2020, 61, 47, 34),
    (2020, 2035, 61, 48, 34), (2035, 2050, 62, 49, 35), (2050, 2065, 63, 49, 36), (2065, 2080, 64, 50, 36),
    (2080, 2095, 64, 51, 37), (2095, 2110, 65, 51, 38), (2110, 2125, 66, 52, 39), (2125, 2140, 66, 53, 39),
    (2140, 2155, 67, 53, 40), (2155, 2170, 68, 54, 41), (2170, 2185, 68, 55, 41), (2185, 2200, 69, 56, 42),
    (2200, 2215, 70, 56, 43), (2215, 2230, 71, 57, 43), (2230, 2245, 71, 58, 44), (2245, 2260, 72, 58, 45),
    (2260, 2275, 73, 59, 46), (2275, 2290, 73, 60, 46), (2290, 2305, 74, 61, 47), (2305, 2320, 75, 61, 48),
    (2320, 2335, 76, 62, 48), (2335, 2350, 76, 63, 49), (2350, 2365, 77, 63, 50), (2365, 2380, 78, 64, 51),
    (2380, 2395, 78, 65, 51), (2395, 2410, 79, 65, 52), (2410, 2425, 80, 66, 53), (2425, 2440, 80, 67, 53),
    (2440, 2455, 81, 68, 54), (2455, 2470, 82, 68, 55), (2470, 2485, 83, 69, 55),
]

EDGES = [17030, 31850, 64610]

SAMPLE_BIWEEKLY = [
    500, 650, 750, 900, 1050, 1200, 1350, 1500, 1650, 1800,
    2000, 2200, 2400, 2485, 2700, 3000, 3500, 4000, 5000
]

def lookup_biweekly(bw, married=False):
    if bw < 0:
        return 0.0
    for low, high, s, hoh, mfc in BRACKETS:
        if low <= bw < high:
            return float(mfc if married else s)
    if bw >= 2485:
        base = 56.0 if married else 83.0
        return float(round(base + 0.047 * (bw - 2485)))
    return 0.0

def points():
    pts = []
    # Single
    for bw in SAMPLE_BIWEEKLY:
        annual_w = bw * 26
        annual_tax = lookup_biweekly(bw, married=False) * 26.0
        pts.append(F.pt("single", {"wages": annual_w, "age": 40, "married": False, "children": [], "household": {"state": "MO"}}, annual_w, {"1100:@state": annual_tax}, EDGES))
    # Married
    for bw in SAMPLE_BIWEEKLY:
        annual_w = bw * 26
        annual_tax = lookup_biweekly(bw, married=True) * 26.0
        pts.append(F.pt("married", {"wages": annual_w, "age": 40, "married": True, "children": [], "spouse": {"age": 40, "wages": 0}, "household": {"state": "MO"}}, annual_w, {"1100:@state": annual_tax}, EDGES))
    return F.number(pts)

_fixed_runner = F.runner(ID, points, raw_name="source.txt")

def run(case):
    if "pt" in case:
        return _fixed_runner(case)
    w = float(case.get("wages", 0))
    bw = w / 26.0
    married = bool(case.get("married", False))
    annual_tax = lookup_biweekly(bw, married=married) * 26.0
    return {
        "outputs": {"1100:@state": float(round(annual_tax))},
        "raw_file": RAW_FILE,
    }

def snap(x):
    return int(round(x))
