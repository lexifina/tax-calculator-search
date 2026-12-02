"""Missouri Department of Revenue: 2025 Missouri Income Tax Withholding Table (Daily).
URL: https://dor.mo.gov/forms/Withholding Table - Daily_2025.pdf
Statute: Missouri Revised Statutes (RSMo) § 143.191 (Employer withholding requirements) and § 143.011 (Tax rates).
Fixed-point adapter. Source saved locally in raw/US_dorwithholdin5/source.txt.
Implements the official 2025 Daily Withholding Table and excess formula (4.70% over $426 daily).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = "US_dorwithholdin5"
URL = "https://dor.mo.gov/forms/Withholding Table - Daily_2025.pdf"
RAW_FILE = os.path.join(F.raw_dir(ID), "source.txt")

META = {
    "id": ID,
    "country": "US",
    "tax": "Missouri state income tax withholding table 2025 (daily, RSMo § 143.191)",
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
    "note": "Official Missouri DOR 2025 Income Tax Withholding Table Daily (updated 11/18/2024, RSMo § 143.191).",
}

INPUTS = {
    "wages": "annual wages (converted to daily wage (w / 260) for table lookup and annualized)",
    "married": "filing status: single vs married filing combined (spouse does not work)",
}

BRACKETS = [(0, 81, 0, 0, 0), (81, 84, 1, 0, 0), (84, 87, 1, 0, 0), (87, 90, 1, 0, 0), (90, 93, 1, 0, 0), (93, 96, 1, 0, 0), (96, 99, 1, 0, 0), (99, 102, 1, 0, 0), (102, 105, 1, 0, 0), (105, 108, 2, 0, 0), (108, 111, 2, 0, 0), (111, 114, 2, 1, 0), (114, 117, 2, 1, 0), (117, 120, 2, 1, 0), (120, 123, 2, 1, 0), (123, 126, 2, 1, 0), (126, 129, 3, 1, 0), (129, 132, 3, 1, 0), (132, 135, 3, 2, 0), (135, 138, 3, 2, 0), (138, 141, 3, 2, 1), (141, 144, 3, 2, 1), (144, 147, 3, 2, 1), (147, 150, 4, 2, 1), (150, 153, 4, 2, 1), (153, 156, 4, 3, 1), (156, 159, 4, 3, 1), (159, 162, 4, 3, 1), (162, 165, 4, 3, 2), (165, 168, 4, 3, 2), (168, 171, 5, 3, 2), (171, 174, 5, 3, 2), (174, 177, 5, 4, 2), (177, 180, 5, 4, 2), (180, 183, 5, 4, 2), (183, 186, 5, 4, 3), (186, 189, 5, 4, 3), (189, 192, 6, 4, 3), (192, 195, 6, 4, 3), (195, 198, 6, 4, 3), (198, 201, 6, 5, 3), (201, 204, 6, 5, 3), (204, 207, 6, 5, 4), (207, 210, 6, 5, 4), (210, 213, 7, 5, 4), (213, 216, 7, 5, 4), (216, 219, 7, 5, 4), (219, 222, 7, 6, 4), (222, 225, 7, 6, 4), (225, 228, 7, 6, 5), (228, 231, 7, 6, 5), (231, 234, 8, 6, 5), (234, 237, 8, 6, 5), (237, 240, 8, 6, 5), (240, 243, 8, 7, 5), (243, 246, 8, 7, 5), (246, 249, 8, 7, 6), (249, 252, 8, 7, 6), (252, 255, 9, 7, 6), (255, 258, 9, 7, 6), (258, 261, 9, 7, 6), (261, 264, 9, 8, 6), (264, 267, 9, 8, 6), (267, 270, 9, 8, 7), (270, 273, 9, 8, 7), (273, 276, 10, 8, 7), (276, 279, 10, 8, 7), (279, 282, 10, 8, 7), (282, 285, 10, 9, 7), (285, 288, 10, 9, 7), (288, 291, 10, 9, 8), (291, 294, 10, 9, 8), (294, 297, 11, 9, 8), (297, 300, 11, 9, 8), (300, 303, 11, 9, 8), (303, 306, 11, 10, 8), (306, 309, 11, 10, 8), (309, 312, 11, 10, 8), (312, 315, 11, 10, 9), (315, 318, 11, 10, 9), (318, 321, 12, 10, 9), (321, 324, 12, 10, 9), (324, 327, 12, 11, 9), (327, 330, 12, 11, 9), (330, 333, 12, 11, 9), (333, 336, 12, 11, 10), (336, 339, 12, 11, 10), (339, 342, 13, 11, 10), (342, 345, 13, 11, 10), (345, 348, 13, 12, 10), (348, 351, 13, 12, 10), (351, 354, 13, 12, 10), (354, 357, 13, 12, 11), (357, 360, 13, 12, 11), (360, 363, 14, 12, 11), (363, 366, 14, 12, 11), (366, 369, 14, 13, 11), (369, 372, 14, 13, 11), (372, 375, 14, 13, 11), (375, 378, 14, 13, 12), (378, 381, 14, 13, 12), (381, 384, 15, 13, 12), (384, 387, 15, 13, 12), (387, 390, 15, 14, 12), (390, 393, 15, 14, 12), (393, 396, 15, 14, 12), (396, 399, 15, 14, 13), (399, 402, 15, 14, 13), (402, 405, 16, 14, 13), (405, 408, 16, 14, 13), (408, 411, 16, 15, 13), (411, 414, 16, 15, 13), (414, 417, 16, 15, 13), (417, 420, 16, 15, 14), (420, 423, 16, 15, 14), (423, 426, 17, 15, 14)]

EDGES = [17030, 31850, 64610]

SAMPLE_DAILY = [
    50, 80, 90, 100, 115, 130, 150, 175, 200, 225, 250, 275, 300, 325, 350, 375, 400, 426, 450, 500, 600
]

def lookup_daily(d, married=False):
    if d < 0:
        return 0.0
    for low, high, s, hoh, mfc in BRACKETS:
        if low <= d < high:
            return float(mfc if married else s)
    if d >= 426:
        base = 14.0 if married else 17.0
        return float(round(base + 0.047 * (d - 426)))
    return 0.0

def points():
    pts = []
    # Single
    for d in SAMPLE_DAILY:
        annual_w = d * 260
        annual_tax = lookup_daily(d, married=False) * 260.0
        pts.append(F.pt("single", {"wages": annual_w, "age": 40, "married": False, "children": [], "household": {"state": "MO"}}, annual_w, {"1100:@state": annual_tax}, EDGES))
    # Married
    for d in SAMPLE_DAILY:
        annual_w = d * 260
        annual_tax = lookup_daily(d, married=True) * 260.0
        pts.append(F.pt("married", {"wages": annual_w, "age": 40, "married": True, "children": [], "spouse": {"age": 40, "wages": 0}, "household": {"state": "MO"}}, annual_w, {"1100:@state": annual_tax}, EDGES))
    return F.number(pts)

_fixed_runner = F.runner(ID, points, raw_name="source.txt")

def run(case):
    if "pt" in case:
        return _fixed_runner(case)
    w = float(case.get("wages", 0))
    d = w / 260.0
    married = bool(case.get("married", False))
    annual_tax = lookup_daily(d, married=married) * 260.0
    return {
        "outputs": {"1100:@state": float(round(annual_tax))},
        "raw_file": RAW_FILE,
    }

def snap(x):
    return int(round(x))
