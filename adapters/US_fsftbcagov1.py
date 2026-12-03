"""US (California): FTB Corporation Franchise / Income Tax Rate (8.84%) (fixed-point adapter).

Official source: https://www.ftb.ca.gov/file/business/tax-rates.html
Saved in raw/US_fsftbcagov1/page.html (Last updated: 09/24/2025; standing 2026 rates).

Published California FTB corporate rates:
  - C corporation (other than banks/financials): 8.84% of net income (minimum franchise tax $800)
  - Banks and financial corporations: 10.84%
  - Alternative Minimum Tax (AMT): 6.65%
  - S corporation: 1.5% (banks/financials: 3.5%)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_fsftbcagov1'
URL = 'https://www.ftb.ca.gov/file/business/tax-rates.html'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'California corporation franchise / income tax',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'company',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {'1200:California corporation franchise tax': 'California corporation franchise tax (USD)'},
    'families': [
        {'name': 'ca_ccorp', 'income_key': 'profit', 'case': {'kind': 'company', 'company': {'usState': 'CA', 'region': 'CA'}, 'household': {'usState': 'CA'}}},
    ],
    'note': 'CA FTB C-corporation rate 8.84% on net income >= $10,000 (above $800 minimum franchise tax); standing rate in force 2026.',
}

PROFITS = [10_000, 25_000, 50_000, 100_000, 250_000, 500_000, 1_000_000, 2_500_000, 5_000_000, 10_000_000]


def points():
    pts = []
    for p in PROFITS:
        case = {
            'kind': 'company',
            'profit': p,
            'turnover': p * 4,
            'company': {'usState': 'CA', 'region': 'CA'},
            'household': {'usState': 'CA'},
        }
        pts.append(F.pt('ca_ccorp', case, p, {'1200:California corporation franchise tax': round(p * 0.0884, 2)}, note=f'CA FTB C-corp 8.84% on ${p:,} net income'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='page.html')
