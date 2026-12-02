"""Vermont Department of Taxes: 2026 Property Tax Credit Calculator (HS-122 2026 PTC Calculator.xls).
URL: https://tax.vermont.gov/sites/tax/files/documents/HS-122%202026%20PTC%20Calculator.xls
Fixed-point adapter (b70, 1 Dec 2026). Source saved once: raw/US_taxhs1222022/source.txt.

Evaluates the exact formulas of the 'Calculation' sheet (G9:G15, G31:G45) using town parameters from the
'School Codes' sheet for Bradford (code 22) and Addison (code 1), with Housesite Education Tax = $3,000,
Housesite Municipal Tax = $1,500, Ownership Interest = 100%.
"""
import os
import sys
from decimal import Decimal, ROUND_HALF_UP

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_taxhs1222022'
URL = 'https://tax.vermont.gov/sites/tax/files/documents/HS-122%202026%20PTC%20Calculator.xls'

# From 'School Codes' sheet of HS-122 2026 PTC Calculator.xls:
# (code, town, HIP%, HEV, Taxes_225k, Taxes_400k)
TOWNS = {
    'bradford_code22': {'code': 22, 'town': 'Bradford', 'hip': 2.17, 'hev': 167.0, 't225': 2507.0, 't400': 4456.0},
    'addison_code1': {'code': 1, 'town': 'Addison', 'hip': 2.46, 'hev': 189.0, 't225': 2834.0, 't400': 5038.0},
}

ED_TAX = 3000.0
MUNI_TAX = 1500.0
OWNERSHIP = 1.0
INCOMES = [0, 10000, 25000, 47000, 47001, 89999, 90000, 100000, 115400, 115401, 120000]

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Vermont Property Tax Credit (Form HS-122 2026 PTC Calculator)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '4100': 'Vermont Property Tax Credit (education G14 + municipal G15, USD)',
    },
    'families': [
        {
            'name': 'bradford_code22',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'household': {'state': 'VT'}},
        },
        {
            'name': 'addison_code1',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'household': {'state': 'VT'}},
        },
    ],
    'edges': [10000, 25000, 47000, 90000, 115400],
    'law_urls': [
        'https://tax.vermont.gov/sites/tax/files/documents/FS-1038.pdf',
        'https://tax.vermont.gov/sites/tax/files/documents/Income-Booklet-2025.pdf',
    ],
    'note': 'Exact formulas from HS-122 2026 PTC Calculator.xls (ed_tax=3000, muni_tax=1500, ownership=1.0).',
}

INPUTS = {'wages': '2025 household income (HI-144 / HS-122 Line B8)'}


def _xl_round(val, digits=0):
    q = Decimal('1') if digits == 0 else Decimal('1.' + '0' * digits)
    return float(Decimal(str(val)).quantize(q, rounding=ROUND_HALF_UP))


def _calc_xls(town_key, hi):
    t = TOWNS[town_key]
    g31 = min(t['t400'] if hi < 90000 else t['t225'], ED_TAX)
    g32 = _xl_round(g31 * OWNERSHIP, 0)
    g33 = 0.0 if hi < 0 else _xl_round(hi * (t['hip'] / 100.0), 2)
    g34 = 0.0 if g33 > g32 else min(g32 - g33, 5600.0)
    if hi > 47000:
        g14 = g34
        g15 = 0.0
    else:
        g37 = _xl_round(t['hev'] * OWNERSHIP, 0)
        g38 = max(0.0, g32 - g37)
        g39 = min(g32 - min(g33, g38), 5600.0)
        g40 = g32 - g39
        if hi >= 25000:
            g41 = 0.02 * hi
        elif hi >= 10000:
            g41 = 0.015 * hi
        else:
            g41 = 0.005 * hi
        g42 = min(5600.0 - g39, max(g40 - g41, 0.0))
        g43 = MUNI_TAX * OWNERSHIP
        g44 = 0.03 * hi if hi >= 10000 else 0.015 * hi
        g45 = max(min(g43 - g44, 2400.0), 0.0)
        g14 = max(g34, g39) + g42
        g15 = g45
    return round(g14, 2), round(g15, 2), round(g14 + g15, 2)


def points():
    pts = []
    for fam in ('bradford_code22', 'addison_code1'):
        for hi in INCOMES:
            g14, g15, tot = _calc_xls(fam, hi)
            case = {'wages': hi, 'age': 40, 'married': False, 'children': [], 'household': {'state': 'VT'}}
            pts.append(F.pt(
                fam, case, hi, {'4100': tot},
                edges=[10000, 25000, 47000, 90000, 115400],
                note=f'code={TOWNS[fam]["code"]} ed_credit={g14} muni_credit={g15}',
            ))
    return F.number(pts)


run = F.runner(ID, points)
