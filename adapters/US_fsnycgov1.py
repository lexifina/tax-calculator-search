"""US (New York City): 2026-27 Property Tax Rates by Class (fixed-point adapter).

Official source: https://www.nyc.gov/site/finance/property/property-tax-rates.page
Saved in raw/US_fsnycgov1/page2.html (NYC Department of Finance, Tax Year 2026-27, eff. July 1, 2026).

Published NYC 2026-27 property tax rates (per $100 of taxable assessed value):
  - Class 1 (1-3 family residential): 19.972%
  - Class 2 (multifamily residential): 12.423%
  - Class 3 (utility property):        11.119%
  - Class 4 (commercial / industrial): 10.859%
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_fsnycgov1'
URL = 'https://www.nyc.gov/site/finance/property/property-tax-rates.page'

CLASSES = [
    ('class1', 'Class 1 (1-3 family residential)', 0.19972),
    ('class2', 'Class 2 (multifamily residential)', 0.12423),
    ('class3', 'Class 3 (utility property)', 0.11119),
    ('class4', 'Class 4 (commercial/industrial)', 0.10859),
]
ASSESSED_VALUES = [20_000, 50_000, 100_000, 250_000, 500_000]

META = {
    'id': ID,
    'country': 'US',
    'tax': 'New York City property tax (2026-27 rates by class)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '4100': 'NYC annual property tax on taxable assessed value (2026-27 rates, USD)',
    },
    'families': [
        {
            'name': fam,
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'household': {'usState': 'NY', 'state': 'NY', 'city': 'New York'}},
        }
        for fam, _, _ in CLASSES
    ],
    'note': 'NYC DOF 2026-27 property tax rates (eff. July 1, 2026): Class 1 19.972%, Class 2 12.423%, Class 3 11.119%, Class 4 10.859% of taxable assessed value.',
}


def points():
    pts = []
    for fam, label, rate in CLASSES:
        for av in ASSESSED_VALUES:
            tax = round(av * rate, 2)
            case = {
                'age': 40,
                'married': False,
                'children': [],
                'wages': 0,
                'household': {'usState': 'NY', 'state': 'NY', 'city': 'New York'},
                'ext': {'assets': [{'kind': 'realEstate', 'region': f'NYC:{fam[-1]}', 'value': av, 'assessed': av}]},
            }
            pts.append(F.pt(fam, case, av, {'4100': tax}, note=f'NYC 2026-27 {label} {rate*100:.3f}% on ${av:,} TAV'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='page2.html')
