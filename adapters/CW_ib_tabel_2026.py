"""Curacao Belastingdienst: Inkomstenbelastingtabel 2026 (Income Tax Table 2026, Landsverordening op de inkomstenbelasting 1943, Art. 24).
URL: https://belastingdienst.cw/wp-content/uploads/2026/01/INKOMSTENBEL-TABEL-2026.pdf
Fixed-point adapter. Source cached: raw/CW_ib_tabel_2026/source.txt.

Published 2026 table matches Art. 24 bracket schedule (in XCG):
  0 - 39,094:      9.75% (tax at 39,094 = 3,812.00)
  39,094 - 52,127: 15.00% (tax at 52,127 = 5,767.00)
  52,127 - 78,190: 23.00% (tax at 78,190 = 11,761.00)
  78,190 - 110,769: 30.00% (tax at 110,769 = 21,535.00)
  110,769 - 162,894: 37.50% (tax at 162,894 = 41,082.00)
  > 162,894:        46.50%
Per Art. 24A, non-residents (adult.resident=False) are not entitled to basiskorting or toeslagen and pay the Art. 24 table directly.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CW_ib_tabel_2026'
META = {
    'id': ID,
    'country': 'CW',
    'tax': 'income tax (Inkomstenbelasting 2026 Art. 24 table)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'currency': 'XCG',
    'points': True,
    'url': 'https://belastingdienst.cw/wp-content/uploads/2026/01/INKOMSTENBEL-TABEL-2026.pdf',
    'headings': {'1100': 'individual income tax (Inkomstenbelasting 2026, XCG)'},
    'families': [
        {
            'name': 'non_resident_income',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'adult': {'resident': False}},
            'edges': [39094, 52127, 78190, 110769, 162894],
        },
    ],
    'note': 'Curacao 2026 Inkomstenbelastingtabel (Art. 24 schedule); non-residents do not receive basiskorting (Art. 24A).',
}
INPUTS = {
    'taxable income (XCG)': 'wages',
    'residency': 'adult.resident=False',
}

_POINTS = [
    (0, 0.00),
    (10000, 975.00),
    (20000, 1950.00),
    (39000, 3802.50),
    (39094, 3812.00),
    (39100, 3812.90),
    (52100, 5762.90),
    (52127, 5767.00),
    (52200, 5783.79),
    (78100, 11740.79),
    (78190, 11761.00),
    (78200, 11764.00),
    (110700, 21514.00),
    (110769, 21535.00),
    (110800, 21546.63),
    (162800, 41046.63),
    (162894, 41082.00),
    (162900, 41084.79),
    (200000, 58336.29),
]
_EDGES = [39094, 52127, 78190, 110769, 162894]


def points():
    pts = []
    for inc, tax in _POINTS:
        case = {
            'age': 40,
            'married': False,
            'children': [],
            'adult': {'resident': False},
            'wages': inc,
        }
        pts.append(F.pt('non_resident_income', case, inc, {'1100': tax}, _EDGES))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return round(x, 2)
