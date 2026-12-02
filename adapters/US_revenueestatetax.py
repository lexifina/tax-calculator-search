"""Minnesota: Estate Tax Calculator for Date of Death in 2026 (Form M706).
Kind fixed-point (from MN Revenue official 2026 Estate Tax Calculator .xlsx).
case_kind transfer (OECD 4300), donor_state='MN'.
2026 Minnesota estate tax exclusion is $3,000,000 (M.S. 291.016, subd. 3(b)(4));
graduated tax rates 13% to 16% on Minnesota taxable estate (M.S. 291.03, subd. 1(b)).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _fixed import pt, number, runner, brackets

ID = 'US_revenueestatetax'
RAW_NAME = 'source.txt'
EXCLUSION = 3_000_000

TABLE = [
    (7_100_000, 0.13),
    (8_100_000, 0.136),
    (9_100_000, 0.144),
    (10_100_000, 0.152),
    (None, 0.16),
]

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Minnesota Estate Tax Calculator (2026 Date of Death)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': 'https://www.revenue.state.mn.us/estate-tax-calculators',
    'kind': 'fixed-point',
    'points': True,
    'case_kind': 'transfer',
    'currency': 'USD',
    'headings': {'4300': 'Minnesota estate tax (Form M706 Line 13, USD)'},
    'range': [2_000_000, 16_000_000],
    'step': 1_000_000,
    'families': [
        {
            'name': 'mn_resident_estate',
            'income_key': 'amount',
            'case': {
                'kind': 'transfer',
                'transfer': 'inheritance',
                'relation': 'child',
                'date': '2026-06-01',
                'record': {'region': 'MN'},
                'usState': 'MN',
            },
            'range': [2_000_000, 16_000_000],
            'step': 1_000_000,
        },
    ],
}


def _mn_estate_tax(gross):
    """Reproduces MN 2026 Calculation Tool for a MN resident decedent with no QTIP/farm/gift adjustments."""
    if gross <= EXCLUSION:
        return 0.0
    taxable = gross - EXCLUSION
    return round(brackets(taxable, TABLE), 2)


def points():
    base = {
        'kind': 'transfer',
        'transfer': 'inheritance',
        'relation': 'child',
        'date': '2026-06-01',
        'record': {'region': 'MN'},
        'usState': 'MN',
    }
    amts = [
        2_000_000,
        3_000_000,
        3_500_000,
        5_000_000,
        7_000_000,
        10_100_000,
        10_500_000,
        11_100_000,
        11_500_000,
        12_100_000,
        12_500_000,
        13_100_000,
        14_000_000,
        16_000_000,
    ]
    pts = []
    for a in amts:
        edges = [3_000_000, 10_100_000, 11_100_000, 12_100_000, 13_100_000]
        c = dict(base, amount=a)
        pts.append(pt('mn_resident_estate', c, a, {'4300': _mn_estate_tax(a)}, edges))
    return number(pts)


run = runner(ID, points, raw_name=RAW_NAME)
