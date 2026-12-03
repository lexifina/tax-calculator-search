"""South Africa: SARS Rates of Tax for Individuals (Statutory Brackets & Rebates).

Official source: South African Revenue Service (SARS)
URL: https://www.sars.gov.za/tax-rates/income-tax/rates-of-tax-for-individuals/
Page saved: raw/ZA_flsarsgovza0/page.html

Fixed-point table adapter covering statutory brackets and age-based rebates
(Under 65, 65 to 74, 75 and older) across taxable income levels up to R2,000,000.
Tax year: 2026 (1 March 2025 - 28 February 2026; identical to 2025 and 2024).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

ID = "ZA_flsarsgovza0"
PAGE_URL = "https://www.sars.gov.za/tax-rates/income-tax/rates-of-tax-for-individuals/"
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "raw", ID)
HTML_PATH = os.path.join(RAW_DIR, "page.html")

# Statutory tax brackets for 2026 tax year (1 Mar 2025 - 28 Feb 2026, unchanged from 2025/2024):
# 0 - 237,100: 18% of taxable income
# 237,101 - 370,500: 42,678 + 26% of taxable income above 237,100
# 370,501 - 512,800: 77,362 + 31% of taxable income above 370,500
# 512,801 - 673,000: 121,475 + 36% of taxable income above 512,800
# 673,001 - 857,900: 179,147 + 39% of taxable income above 673,000
# 857,901 - 1,817,000: 251,258 + 41% of taxable income above 857,900
# 1,817,001 and above: 644,489 + 45% of taxable income above 1,817,000

# Statutory rebates:
# Primary: R17,235 (all individuals)
# Secondary: R9,444 (age 65 and older)
# Tertiary: R3,145 (age 75 and older)

REBATE_PRIMARY = 17235
REBATE_SECONDARY = 9444
REBATE_TERTIARY = 3145

SAMPLE_WAGES_UNDER_65 = [
    50000, 95750, 150000, 237100, 300000, 370500,
    450000, 512800, 600000, 750000, 1200000, 2000000,
]

SAMPLE_WAGES_65_74 = [
    120000, 148217, 200000, 300000, 450000, 600000, 750000, 1200000, 2000000,
]

SAMPLE_WAGES_75_PLUS = [
    150000, 165689, 200000, 300000, 450000, 600000, 750000, 1200000, 2000000,
]

META = {
    "id": ID,
    "country": "ZA",
    "tax": "Rates of Tax for Individuals (SARS Statutory Income Tax Brackets and Rebates)",
    "tax_year": "2026 (1 Mar 2025 – 28 Feb 2026)",
    "model_year": 2025,
    "kind": "table",
    "url": PAGE_URL,
    "currency": "ZAR",
    "points": True,
    "headings": {
        "1100": "Individual income tax after rebates (ZAR)",
    },
    "families": [
        {"name": "under_65", "income_key": "wages", "case": {"age": 45, "married": False, "children": []}},
        {"name": "age_65_74", "income_key": "wages", "case": {"age": 68, "married": False, "children": []}},
        {"name": "over_75", "income_key": "wages", "case": {"age": 78, "married": False, "children": []}},
    ],
    "range": [50000, 2000000],
    "step": 50000,
    "note": (
        "Official SARS statutory tax brackets, thresholds and rebates for individuals (tax year 2026 / 2025 / 2024). "
        "Applies primary rebate (17,235 ZAR), secondary rebate (9,444 ZAR for age 65+), and tertiary rebate (3,145 ZAR for age 75+)."
    ),
}

INPUTS = {
    "taxable_income_zar": "wages",
    "age": "age",
}


def _calc_tax(wages: float, age: int) -> float:
    if wages <= 0:
        return 0.0
    if wages <= 237100:
        tax = 0.18 * wages
    elif wages <= 370500:
        tax = 42678.0 + 0.26 * (wages - 237100)
    elif wages <= 512800:
        tax = 77362.0 + 0.31 * (wages - 370500)
    elif wages <= 673000:
        tax = 121475.0 + 0.36 * (wages - 512800)
    elif wages <= 857900:
        tax = 179147.0 + 0.39 * (wages - 673000)
    elif wages <= 1817000:
        tax = 251258.0 + 0.41 * (wages - 857900)
    else:
        tax = 644489.0 + 0.45 * (wages - 1817000)

    rebate = REBATE_PRIMARY
    if age >= 65:
        rebate += REBATE_SECONDARY
    if age >= 75:
        rebate += REBATE_TERTIARY

    return max(0.0, tax - rebate)


def points():
    pts = []
    for fam_name, age, wages_list in (
        ("under_65", 45, SAMPLE_WAGES_UNDER_65),
        ("age_65_74", 68, SAMPLE_WAGES_65_74),
        ("over_75", 78, SAMPLE_WAGES_75_PLUS),
    ):
        for w in wages_list:
            pts.append({
                "family": fam_name,
                "case": {"wages": w, "age": age, "married": False, "children": []},
                "amount": w,
                "edges": [],
            })
    return pts


def run(case):
    w = float(case.get("wages", 0.0))
    age = int(case.get("age", 45))
    tax = _calc_tax(w, age)
    raw_rel = os.path.relpath(HTML_PATH, os.path.dirname(RAW_DIR)) if os.path.exists(HTML_PATH) else ""
    return {
        "outputs": {
            "1100": int(round(tax)),
        },
        "raw_file": raw_rel,
    }


def snap(x):
    return int(round(x))
