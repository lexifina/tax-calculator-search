"""Guyana: Guyana Revenue Authority (GRA), Corporation Tax Rates & Calculations.
URL: https://gra.gov.gy/quick-links-2/rates-calculations/
Fixed-point adapter. Source saved once: raw/GY_graratescalc2/source.txt.

Published Corporation Tax rates (GRA):
  - Telephone company: 45% of chargeable profits
  - Commercial company (other than telephone): 40% of chargeable profits,
    subject to a minimum tax of 2% of turnover if 40% of profits < 2% of turnover
  - Any other company (non-commercial): 25% of chargeable profits
  - Dual-activity companies: 25% non-commercial / 40% commercial (extra_points)
  - Private corporate educational & medical healthcare institutions: exempt from Jan 1, 2020 (extra_points)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'GY_graratescalc2'
META = {
    'id': ID,
    'country': 'GY',
    'tax': 'corporate income tax',
    'tax_year': '2025',
    'model_year': 2025,
    'kind': 'table',
    'case_kind': 'company',
    'points': True,
    'currency': 'GYD',
    'url': 'https://gra.gov.gy/quick-links-2/rates-calculations/',
    'headings': {'1200': 'Corporation tax'},
    'extra_inputs': ['dualActivitySplit', 'privateEducationOrMedicalExempt'],
    'families': [
        {'name': 'cit_non_commercial_25', 'income_key': 'profit', 'case': {'kind': 'company'}},
        {'name': 'cit_commercial_40_min2pct', 'income_key': 'profit', 'case': {'kind': 'company', 'company': {'sector': 'commercialTrading'}}},
        {'name': 'cit_telecom_45', 'income_key': 'profit', 'case': {'kind': 'company', 'company': {'sector': 'telecom'}}},
    ],
    'note': 'GRA Corporation Tax rates: 25% non-commercial, 40% commercial (2% turnover minimum), 45% telephone company.'
}
INPUTS = {'chargeable profits': 'profit', 'turnover': 'turnover', 'company sector': 'company.sector'}


def points():
    pts = []
    for p in [100_000, 1_000_000, 5_000_000, 20_000_000]:
        pts.append(F.pt(
            'cit_non_commercial_25',
            {'kind': 'company', 'profit': p, 'turnover': p * 5},
            p,
            {'1200': round(p * 0.25, 2)},
            note=f'Non-commercial company 25% on profit GYD {p}'
        ))
    # Commercial company: normal 40% cases and 2% turnover minimum cases
    commercial_cases = [
        (1_000_000, 5_000_000),   # 40% = 400k > 2% of 5M = 100k
        (5_000_000, 20_000_000),  # 40% = 2M > 2% of 20M = 400k
        (100_000, 5_000_000),     # 40% = 40k < 2% of 5M = 100k -> min tax 100k
        (200_000, 20_000_000),    # 40% = 80k < 2% of 20M = 400k -> min tax 400k
    ]
    for p, t in commercial_cases:
        due = max(p * 0.40, t * 0.02)
        pts.append(F.pt(
            'cit_commercial_40_min2pct',
            {'kind': 'company', 'profit': p, 'turnover': t, 'company': {'sector': 'commercialTrading'}},
            p,
            {'1200': round(due, 2)},
            note=f'Commercial company max(40% of {p}, 2% of turnover {t}) = GYD {due}'
        ))
    for p in [100_000, 1_000_000, 5_000_000, 20_000_000]:
        pts.append(F.pt(
            'cit_telecom_45',
            {'kind': 'company', 'profit': p, 'turnover': p * 4, 'company': {'sector': 'telecom'}},
            p,
            {'1200': round(p * 0.45, 2)},
            note=f'Telephone company 45% on profit GYD {p}'
        ))
    return F.number(pts)


def extra_points():
    return [
        F.pt(
            'cit_dual_activity',
            {'kind': 'company', 'profit': 1_000_000, 'extra': {'commercialProfit': 600_000, 'nonCommercialProfit': 400_000}},
            1_000_000,
            {'1200': 340_000.0},
            note='Dual activity: 40% on 600k (240k) + 25% on 400k (100k) = GYD 340,000'
        ),
        F.pt(
            'cit_private_edu_medical_exempt',
            {'kind': 'company', 'profit': 1_000_000, 'extra': {'privateEducationOrMedical': True}},
            1_000_000,
            {'1200': 0.0},
            note='Private corporate educational/medical institution exempt since Jan 1, 2020'
        ),
    ]


run = F.runner(ID, points)
