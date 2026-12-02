"""Australia (New South Wales): Health Insurance Levy rates and calculation (2026-2027).
URL: https://www.revenue.nsw.gov.au/taxes-duties-levies-royalties/health-insurance-levy/rates-and-calculation
Fixed-point adapter (b70, 1 Dec 2026). Source saved once: raw/AU_revenueratesand/source.txt.

Published formula (Revenue NSW, last updated 20 March 2026):
  L = (S + 2F) * C * D * 1/7
where:
  L = monthly levy in dollars (the number of cents is disregarded)
  S = number of single contributors at the beginning of the month
  F = number of contributing families at the beginning of the month
  C = prescribed rate in force during the month ($1.95 for 1 April 2026 to 31 March 2027)
  D = number of days in the month
"""
import math
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AU_revenueratesand'
RATE_2026_27 = 1.95  # 1 April 2026 to 31 March 2027

META = {
    'id': ID,
    'country': 'AU',
    'tax': 'NSW Health Insurance Levy',
    'tax_year': '2026-27',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'company',
    'points': True,
    'currency': 'AUD',
    'url': 'https://www.revenue.nsw.gov.au/taxes-duties-levies-royalties/health-insurance-levy/rates-and-calculation',
    'headings': {'5120': 'NSW Health Insurance Levy (monthly, cents disregarded)'},
    'families': [
        {
            'name': 'nsw_health_fund',
            'income_key': 'company.profit',
            'case': {'kind': 'company', 'company': {'region': 'NSW'}},
        },
    ],
    'extra_inputs': {
        'single_contributors': 'S: number of single contributors at start of month',
        'family_contributors': 'F: number of contributing families at start of month',
        'days': 'D: number of days in the month (28, 29, 30, 31)',
    },
    'note': 'L = floor((S + 2F) * 1.95 * D / 7) for 1 Apr 2026 - 31 Mar 2027 (cents disregarded).',
}

INPUTS = {'single contributors (S)': 'single_contributors', 'family contributors (F)': 'family_contributors', 'days in month (D)': 'days'}

# Representative (S, F, D) combinations covering single-only, family-only, mixed, and month lengths 28/30/31
CASES = [
    (0, 0, 30),
    (1, 0, 28),
    (0, 1, 30),
    (10, 0, 30),
    (0, 10, 30),
    (10, 5, 31),
    (100, 0, 30),
    (0, 100, 31),
    (250, 150, 30),
    (1000, 500, 31),
    (5000, 2500, 28),
    (10000, 10000, 31),
]


def levy(s, f, d):
    return math.floor((s + 2 * f) * RATE_2026_27 * d / 7)


def points():
    pts = []
    for s, f, d in CASES:
        units = s + 2 * f
        case = {
            'kind': 'company',
            'company': {'region': 'NSW'},
            'extra': {'single_contributors': s, 'family_contributors': f, 'days': d},
        }
        pts.append(F.pt('nsw_health_fund', case, units, {'5120': levy(s, f, d)}, [], note=f'S={s}, F={f}, D={d}'))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return int(math.floor(x))
