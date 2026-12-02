"""Guyana: Individual Net Property Tax (fixed-point adapter).
Calculator / official source: https://gra.gov.gy/tax-services/property-tax/rates-and-calculation/
Saved in raw/GY_graratesand/source.txt.
Property Tax Act, First Schedule (Individual Property Tax Rates):
- First $40,000,000 of net property: Nil
- Next $20,000,000 ($40,000,001 - $60,000,000): 0.5%
- Remainder (> $60,000,000): 0.75%
Heading 4200 (recurrent taxes on net wealth).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'GY_graratesand'

META = {
    'id': ID,
    'country': 'GY',
    'tax': 'individual net property tax',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'GYD',
    'url': 'https://gra.gov.gy/tax-services/property-tax/rates-and-calculation/',
    'headings': {'4200': 'Individual net property tax (GYD)'},
    'families': [
        {
            'name': 'individual',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': []},
        },
    ],
    'note': 'GRA Individual Property Tax: <=40M GYD nil, 40M-60M 0.5%, >60M 0.75%.',
}
INPUTS = {'net property': 'wages'}

BRACKETS = [(40_000_000, 0.0), (60_000_000, 0.005), (None, 0.0075)]
VALUES = [20_000_000, 38_000_000, 40_000_000, 50_000_000, 60_000_000, 80_000_000, 105_000_000, 200_000_000]


def points():
    pts = []
    for v in VALUES:
        tax = round(F.brackets(v, BRACKETS), 2)
        c = {'wages': v, 'age': 40, 'married': False, 'children': [], 'extra': {'net_property': v}}
        pts.append(F.pt('individual', c, v, {'4200': tax}, edges=(40_000_000, 60_000_000),
                        note=f'Individual net property GYD {v:,} -> tax GYD {tax:,.2f}'))
    return F.number(pts)


run = F.runner(ID, points)
