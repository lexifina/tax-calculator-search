"""Trinidad and Tobago: Inland Revenue Division (IRD) Health Surcharge schedule (2025).
URL: https://www.ird.gov.tt/health-surcharge
Fixed-point adapter. Source saved once: raw/TT_ird/source.txt.
Published weekly rates (annualised at 52 weeks):
  - Employees with monthly emoluments > $469.99 (>$5,639.88/yr) or weekly > $109.00: $8.25/week.
  - All other employed persons (monthly <= $469.99): $4.80/week ($249.60/yr).
  - Self-employed / sole trader with annual sales/receipts averaging > $469.99/month: $8.25/week; <= $469.99/month: $4.80/week ($249.60/yr).
  - Exempt: under age 16, age 60 and over, or whose only source of income is pension.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'TT_ird'
META = {
    'id': ID,
    'country': 'TT',
    'tax': 'Health Surcharge',
    'tax_year': '2025',
    'model_year': 2025,
    'kind': 'html-form',
    'points': True,
    'currency': 'TTD',
    'url': 'https://www.ird.gov.tt/health-surcharge',
    'headings': {'1100:healthSurcharge': 'Health Surcharge (52 weeks/yr, TTD)'},
    'families': [
        {'name': 'employee', 'income_key': 'wages', 'case': {'age': 30}},
        {'name': 'self_employed', 'income_key': 'selfEmployment', 'case': {'age': 35}},
        {'name': 'age_exempt', 'income_key': 'wages', 'case': {'age': 60}},
        {'name': 'pension_only', 'income_key': 'pensionIncome', 'case': {'age': 55}},
    ],
    'note': 'IRD published Health Surcharge weekly rate schedule ($8.25/wk above $469.99/mo, $4.80/wk at/below; exempt <16, >=60, or pension-only), annualised over 52 weeks.',
}
INPUTS = {
    'wages': 'annual emoluments (TTD)',
    'selfEmployment': 'annual self-employment income (TTD)',
    'pensionIncome': 'annual pension income (TTD)',
    'age': 'age in years (exempt <16 or >=60)',
}

THRESH_ANNUAL = 5640  # 469.99 * 12 = 5639.88


def points():
    pts = []
    for w in (3_000, 5_600, 6_000, 10_000, 20_000, 50_000, 100_000):
        hs = 429.0 if w > 5639.88 else 249.6
        pts.append(F.pt('employee', {'age': 30, 'wages': w}, w, {'1100:healthSurcharge': hs}, edges=[THRESH_ANNUAL]))
    for se in (3_000, 5_600, 6_000, 20_000, 50_000):
        hs = 429.0 if se > 5639.88 else 249.6
        pts.append(F.pt('self_employed', {'age': 35, 'selfEmployment': se}, se, {'1100:healthSurcharge': hs}, edges=[THRESH_ANNUAL]))
    pts.append(F.pt('age_exempt', {'age': 15, 'wages': 50_000}, 50_000, {'1100:healthSurcharge': 0.0}, edges=[16, 60], note='under age 16 exempt'))
    pts.append(F.pt('age_exempt', {'age': 60, 'wages': 50_000}, 50_000, {'1100:healthSurcharge': 0.0}, edges=[16, 60], note='age 60+ exempt'))
    pts.append(F.pt('pension_only', {'age': 55, 'pensionIncome': 20_000}, 20_000, {'1100:healthSurcharge': 0.0}, note='pension-only exempt'))
    return F.number(pts)


def extra_points():
    return []


run = F.runner(ID, points)
