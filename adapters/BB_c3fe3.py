"""Barbados NIS Contribution Rates & 2026 Earnings Ceilings (National Insurance and Social Security Service).

Official source: https://www.nis.gov.bb/contribution-rates/
Fixed-point adapter. Source saved once: raw/BB_c3fe3/source.txt.
2026 insurable earnings ceiling: BBD 1,238/week, BBD 5,360/month (BBD 64,320/year).
Private Sector Employees ('R'):
  - NIS + Non-Contributory + Unemployment + Employment Injury + Severance + Training + Health Service:
    11.00% employee (2100) + 12.75% employer (2200) on insurable earnings up to BBD 64,320/yr.
  - Resilience & Regeneration Fund (eff. 1 April 2025): 0.25% employee + 0.25% employer on gross earnings.
Self-employed ('S'):
  - NIS + Non-Contributory + Training + Health Service: 17.00% (2300) up to BBD 64,320/yr.
  - Resilience & Regeneration Fund: 0.25% on gross earnings.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'BB_c3fe3'
URL = 'https://www.nis.gov.bb/contribution-rates/'
ANNUAL_CEILING_2026 = 5360.0 * 12.0  # BBD 64,320/year (2026 monthly ceiling $5,360.00)

META = {
    'id': ID,
    'country': 'BB',
    'tax': 'National Insurance (NIS), Levies, Health Service & Resilience and Regeneration Contributions (2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'BBD',
    'url': URL,
    'headings': {
        '2100': 'Private Sector Employee (R): NIS/Levies/Health 11.00% (capped $64,320) + Resilience & Regeneration 0.25% gross',
        '2200': 'Private Sector Employer (R): NIS/Levies/Health 12.75% (capped $64,320) + Resilience & Regeneration 0.25% gross',
        '2300': 'Self-Employed (S): NIS/Levies/Health 17.00% (capped $64,320) + Resilience & Regeneration 0.25% gross',
    },
    'families': [
        {'name': 'employee_R', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': []}},
        {'name': 'self_employed_S', 'income_key': 'selfEmployment', 'case': {'age': 40, 'married': False, 'children': []}},
    ],
    'edges': [64320],
    'note': 'Official NIS contribution rates table + 2026 monthly ceiling $5,360 ($64,320/yr). Resilience & Regeneration (0.25% ee + 0.25% er, or 0.25% se) applies to gross earnings.',
}
INPUTS = {
    'annual_earnings_bbd': 'wages (employee_R) or selfEmployment (self_employed_S)',
    'ceiling_2026': 'BBD 5,360/month = BBD 64,320/year',
}

AMOUNTS = [
    12000, 18000, 24000, 30000, 36000, 42000, 48000, 54000,
    60000, 64320, 65000, 72000, 84000, 100000, 120000, 150000, 200000,
]


def _verify_raw():
    txt = open(os.path.join(F.raw_dir(ID), 'source.txt')).read()
    assert '11.00' in txt and '12.75' in txt and '17.00' in txt and '5360.00' in txt


def points():
    _verify_raw()
    pts = []
    for amt in AMOUNTS:
        insurable = min(float(amt), ANNUAL_CEILING_2026)
        ee = insurable * 0.11 + float(amt) * 0.0025
        er = insurable * 0.1275 + float(amt) * 0.0025
        pts.append(F.pt(
            'employee_R',
            {'wages': amt, 'age': 40, 'married': False, 'children': []},
            amt,
            {'2100': ee, '2200': er, '2300': 0.0},
            edges=[64320],
        ))
        se = insurable * 0.17 + float(amt) * 0.0025
        pts.append(F.pt(
            'self_employed_S',
            {'selfEmployment': amt, 'age': 40, 'married': False, 'children': []},
            amt,
            {'2100': 0.0, '2200': 0.0, '2300': se},
            edges=[64320],
        ))
    return F.number(pts)


run = F.runner(ID, points)
