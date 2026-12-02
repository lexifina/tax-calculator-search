"""Missouri Department of Revenue: 2026 Missouri Income Tax Withholding Table (Bi-Weekly).
URL: https://dor.mo.gov/forms/Withholding Table - Bi-Weekly_2026.pdf
Statute: Missouri Revised Statutes (RSMo) § 143.191 (Employer withholding requirements) and § 143.011 (Tax rates).
Fixed-point adapter. Source saved locally in raw/US_dorwithholdin4/source.pdf and source.txt.
Implements the official 2026 Bi-Weekly Withholding Table and excess formula (4.70% over $2,530 bi-weekly).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = "US_dorwithholdin4"
URL = "https://dor.mo.gov/forms/Withholding Table - Bi-Weekly_2026.pdf"
RAW_FILE = os.path.join(F.raw_dir(ID), "source.txt")

META = {
    "id": ID,
    "country": "US",
    "tax": "Missouri state income tax withholding table 2026 (bi-weekly, RSMo § 143.191)",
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
    "edges": [18200, 34190, 65780],
    "note": "Official Missouri DOR 2026 Income Tax Withholding Table Bi-Weekly (updated 11/01/2025, RSMo § 143.191).",
}

INPUTS = {
    "wages": "annual wages (converted to bi-weekly wage for table lookup and annualized)",
    "married": "filing status: single vs married filing combined (spouse does not work)",
}

BRACKETS = [
    (0, 700, 0, 0, 0), (700, 715, 1, 0, 0), (715, 730, 1, 0, 0), (730, 745, 1, 0, 0),
    (745, 760, 2, 0, 0), (760, 775, 2, 0, 0), (775, 790, 3, 0, 0), (790, 805, 3, 0, 0),
    (805, 820, 3, 0, 0), (820, 835, 4, 0, 0), (835, 850, 4, 0, 0), (850, 865, 5, 0, 0),
    (865, 880, 5, 0, 0), (880, 895, 6, 0, 0), (895, 910, 7, 0, 0), (910, 925, 7, 0, 0),
    (925, 940, 8, 0, 0), (940, 955, 9, 0, 0), (955, 970, 9, 0, 0), (970, 985, 10, 0, 0),
    (985, 1000, 11, 0, 0), (1000, 1015, 11, 1, 0), (1015, 1030, 12, 1, 0), (1030, 1045, 13, 1, 0),
    (1045, 1060, 13, 2, 0), (1060, 1075, 14, 2, 0), (1075, 1090, 15, 2, 0), (1090, 1105, 16, 3, 0),
    (1105, 1120, 16, 3, 0), (1120, 1135, 17, 4, 0), (1135, 1150, 18, 4, 0), (1150, 1165, 18, 5, 0),
    (1165, 1180, 19, 5, 0), (1180, 1195, 20, 6, 0), (1195, 1210, 20, 6, 0), (1210, 1225, 21, 7, 0),
    (1225, 1240, 22, 7, 0), (1240, 1255, 23, 8, 0), (1255, 1270, 23, 9, 0), (1270, 1285, 24, 9, 0),
    (1285, 1300, 25, 10, 0), (1300, 1315, 25, 11, 0), (1315, 1330, 26, 12, 1), (1330, 1345, 27, 12, 1),
    (1345, 1360, 28, 13, 1), (1360, 1375, 28, 14, 2), (1375, 1390, 29, 14, 2), (1390, 1405, 30, 15, 2),
    (1405, 1420, 30, 16, 3), (1420, 1435, 31, 16, 3), (1435, 1450, 32, 17, 4), (1450, 1465, 32, 18, 4),
    (1465, 1480, 33, 19, 5), (1480, 1495, 34, 19, 5), (1495, 1510, 35, 20, 6), (1510, 1525, 35, 21, 6),
    (1525, 1540, 36, 21, 7), (1540, 1555, 37, 22, 8), (1555, 1570, 37, 23, 8), (1570, 1585, 38, 24, 9),
    (1585, 1600, 39, 24, 10), (1600, 1615, 40, 25, 10), (1615, 1630, 40, 26, 11), (1630, 1645, 41, 26, 12),
    (1645, 1660, 42, 27, 13), (1660, 1675, 42, 28, 13), (1675, 1690, 43, 28, 14), (1690, 1705, 44, 29, 15),
    (1705, 1720, 44, 30, 15), (1720, 1735, 45, 31, 16), (1735, 1750, 46, 31, 17), (1750, 1765, 47, 32, 17),
    (1765, 1780, 47, 33, 18), (1780, 1795, 48, 33, 19), (1795, 1810, 49, 34, 20), (1810, 1825, 49, 35, 20),
    (1825, 1840, 50, 36, 21), (1840, 1855, 51, 36, 22), (1855, 1870, 51, 37, 22), (1870, 1885, 52, 38, 23),
    (1885, 1900, 53, 38, 24), (1900, 1915, 54, 39, 25), (1915, 1930, 54, 40, 25), (1930, 1945, 55, 40, 26),
    (1945, 1960, 56, 41, 27), (1960, 1975, 56, 42, 27), (1975, 1990, 57, 43, 28), (1990, 2005, 58, 43, 29),
    (2005, 2020, 59, 44, 29), (2020, 2035, 59, 45, 30), (2035, 2050, 60, 45, 31), (2050, 2065, 61, 46, 32),
    (2065, 2080, 61, 47, 32), (2080, 2095, 62, 48, 33), (2095, 2110, 63, 48, 34), (2110, 2125, 63, 49, 34),
    (2125, 2140, 64, 50, 35), (2140, 2155, 65, 50, 36), (2155, 2170, 66, 51, 36), (2170, 2185, 66, 52, 37),
    (2185, 2200, 67, 52, 38), (2200, 2215, 68, 53, 39), (2215, 2230, 68, 54, 39), (2230, 2245, 69, 55, 40),
    (2245, 2260, 70, 55, 41), (2260, 2275, 71, 56, 41), (2275, 2290, 71, 57, 42), (2290, 2305, 72, 57, 43),
    (2305, 2320, 73, 58, 44), (2320, 2335, 73, 59, 44), (2335, 2350, 74, 59, 45), (2350, 2365, 75, 60, 46),
    (2365, 2380, 75, 61, 46), (2380, 2395, 76, 62, 47), (2395, 2410, 77, 62, 48), (2410, 2425, 78, 63, 48),
    (2425, 2440, 78, 64, 49), (2440, 2455, 79, 64, 50), (2455, 2470, 80, 65, 51), (2470, 2485, 80, 66, 51),
    (2485, 2500, 81, 67, 52), (2500, 2515, 82, 67, 53), (2515, 2530, 83, 68, 53),
]

EDGES = [18200, 34190, 65780]

SAMPLE_BIWEEKLY = [
    500, 700, 800, 950, 1100, 1250, 1400, 1550, 1700, 1850,
    2000, 2200, 2400, 2530, 2750, 3000, 3500, 4000, 5000
]

def lookup_biweekly(bw, married=False):
    if bw < 0:
        return 0.0
    for low, high, s, hoh, mfc in BRACKETS:
        if low <= bw < high:
            return float(mfc if married else s)
    if bw >= 2530:
        base = 54.0 if married else 83.0
        return float(round(base + 0.047 * (bw - 2530)))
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
