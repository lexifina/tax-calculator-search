"""US (South Dakota): Contractor's Excise Tax 2% on construction gross receipts (fixed-point adapter).

Official source: https://dor.sd.gov/businesses/taxes/excise-tax/
Saved in raw/US_fsdorsdgov0/page.html (SDCL 10-46A / 10-46B standing 2% rate, in force 2026).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_fsdorsdgov0'
URL = 'https://dor.sd.gov/businesses/taxes/excise-tax/'

META = {
    'id': ID,
    'country': 'US',
    'tax': "South Dakota contractor's excise tax",
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'supply',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {'5121:@state': "South Dakota contractor's excise tax (USD)"},
    'families': [
        {'name': 'sd_cet', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'construction', 'export': False, 'use': 'taxable'}},
    ],
    'note': "South Dakota DOR Contractor's Excise Tax: 2% on gross receipts of construction projects (SDCL 10-46A/10-46B, standing 2026).",
}

GROSS_RECEIPTS = [1000, 5000, 10000, 25000, 50000, 100000, 250000, 500000, 1000000, 5000000]


def points():
    pts = []
    for amt in GROSS_RECEIPTS:
        case = {
            'kind': 'supply',
            'net': amt,
            'good': 'construction',
            'export': False,
            'use': 'taxable',
            'extra': {'state': 'SD', 'region': 'SD', 'sector': 'construction'},
        }
        pts.append(F.pt('sd_cet', case, amt, {'5121:@state': round(amt * 0.02, 2)}, note=f"SD Contractor's Excise Tax 2% on ${amt:,}"))
    return F.number(pts)


run = F.runner(ID, points, raw_name='page.html')
