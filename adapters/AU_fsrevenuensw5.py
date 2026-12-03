"""Australia (New South Wales): Payroll tax 2026-27 (fixed-point adapter).

Official source: https://www.revenue.nsw.gov.au/taxes-duties-levies-royalties/payroll-tax/rates-and-thresholds
Saved in raw/AU_fsrevenuensw5/rates.html (Last updated: 01 July 2026).

Published 1 July 2026 - 30 June 2027 rate:
  - Annual threshold: $1,200,000
  - Tax rate: 5.45% on taxable wages above $1,200,000
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AU_fsrevenuensw5'

META = {
    'id': ID,
    'country': 'AU',
    'tax': 'New South Wales payroll tax',
    'tax_year': '2026-27',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'company',
    'points': True,
    'currency': 'AUD',
    'url': 'https://www.revenue.nsw.gov.au/taxes-duties-levies-royalties/payroll-tax/rates-and-thresholds',
    'headings': {'3000': 'New South Wales payroll tax (AUD)'},
    'families': [
        {
            'name': 'nsw_employer',
            'income_key': 'company.payroll',
            'case': {'kind': 'company', 'company': {'region': 'NSW'}},
        },
    ],
    'note': 'Revenue NSW payroll tax 2026-27: 5.45% above $1,200,000 annual threshold (non-grouped full-year NSW employer).',
}

INPUTS = {'NSW annual taxable wages': 'company.payroll'}


def points():
    pts = []
    for w in (500_000, 1_199_999, 1_200_000, 1_200_001, 1_500_000, 2_000_000, 5_000_000, 10_000_000, 50_000_000):
        tax = round(max(0.0, (w - 1_200_000) * 0.0545), 2)
        pts.append(F.pt('nsw_employer', {'kind': 'company', 'company': {'payroll': w, 'region': 'NSW'}}, w, {'3000': tax}, edges=[1_200_000]))
    return F.number(pts)


run = F.runner(ID, points, raw_name='rates.html')
