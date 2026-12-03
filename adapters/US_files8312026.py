"""United States (Hawaii): DOTAX Appendix 3 Income Tax Withholding Tables for Tax Year 2027 (August 1, 2026).

Official source:
  https://files.hawaii.gov/tax/forms/2027/eff_1_1_27_booklet_a_appendix_3_8_31_2026.pdf
  Saved in raw/US_files8312026/full.pdf and Part 1 annual tables extracted to raw/US_files8312026/source.txt.
  Part 1 Annual Payroll Period (pages H-1 and H-2):
    - Value of each regular withholding allowance: $1,144
    - Extra lump sum withholding allowance amount: $4,350
    - Table A (Single Persons - Including Unmarried Heads of Household)
    - Table B (Married Persons)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_files8312026'
URL = 'https://files.hawaii.gov/tax/forms/2027/eff_1_1_27_booklet_a_appendix_3_8_31_2026.pdf'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Hawaii personal income tax withholding (Tax Year 2027 Annual)',
    'tax_year': '2027',
    'model_year': 2027,
    'kind': 'pdf-table',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'Hawaii personal income tax [1100]',
    },
    'families': [
        {
            'name': 'single',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'household': {'usState': 'HI'}},
        },
        {
            'name': 'married_no_earner',
            'income_key': 'wages',
            'case': {'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'HI'}},
        },
        {
            'name': 'married_no_earner_2c',
            'income_key': 'wages',
            'case': {'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'HI'}},
        },
    ],
    'edges': [19894, 24694, 29494, 41494, 53494, 130494, 180494, 35438, 45038, 54638, 78638, 102638],
    'note': 'HI DOTAX Booklet A Appendix 3 (August 1, 2026) for Tax Year 2027: Annual Tables A & B, $1,144/allowance + $4,350 extra lump sum.',
}

INPUTS = {
    'wages': 'annual gross wages',
    'married': 'Single (Table A) vs Married (Table B)',
    'children': 'regular withholding allowances (1 self + 1 spouse if married + children) at $1,144 each, plus $4,350 extra lump sum',
}

ALLOWANCE_VAL = 1144.0
EXTRA_LUMP_SUM = 4350.0

TABLE_A_SINGLE = [
    (0, 14400, 0.014, 0.0),
    (14400, 19200, 0.025, 202.0),
    (19200, 24000, 0.050, 322.0),
    (24000, 36000, 0.064, 562.0),
    (36000, 48000, 0.068, 1330.0),
    (48000, 125000, 0.072, 2146.0),
    (125000, 175000, 0.076, 7690.0),
    (175000, 225000, 0.0825, 11490.0),
    (225000, 275000, 0.090, 15615.0),
    (275000, 325000, 0.100, 20115.0),
    (325000, 500000, 0.110, 25115.0),
    (500000, None, 0.130, 44365.0),
]

TABLE_B_MARRIED = [
    (0, 28800, 0.014, 0.0),
    (28800, 38400, 0.025, 403.0),
    (38400, 48000, 0.050, 643.0),
    (48000, 72000, 0.064, 1123.0),
    (72000, 96000, 0.068, 2659.0),
    (96000, 250000, 0.072, 4291.0),
    (250000, 350000, 0.076, 15379.0),
    (350000, 450000, 0.0825, 22979.0),
    (450000, 550000, 0.090, 31229.0),
    (550000, 650000, 0.100, 40229.0),
    (650000, 1000000, 0.110, 50229.0),
    (1000000, None, 0.130, 88729.0),
]


def hi_withholding(wages, married, allowances):
    taxable = wages - allowances * ALLOWANCE_VAL - EXTRA_LUMP_SUM
    if taxable <= 0:
        return 0.0
    table = TABLE_B_MARRIED if married else TABLE_A_SINGLE
    for lo, hi, rate, base in table:
        if hi is None or taxable <= hi:
            return round(base + (taxable - lo) * rate, 2)
    return 0.0


WAGES_SINGLE = [5000, 10000, 19894, 24694, 29494, 41494, 53494, 75000, 100000, 130494, 180494, 250000, 350000, 550000]
WAGES_MARRIED = [10000, 25000, 35438, 45038, 54638, 78638, 102638, 150000, 260000, 400000, 700000, 1100000]


def points():
    pts = []
    for w in WAGES_SINGLE:
        case = {'age': 40, 'married': False, 'children': [], 'wages': w, 'household': {'usState': 'HI'}}
        pts.append(F.pt('single', case, w, {'1100:@state': hi_withholding(w, False, 1)},
                        edges=(19894, 24694, 29494, 41494, 53494, 130494, 180494)))
    for w in WAGES_MARRIED:
        case = {'age': 40, 'married': True, 'children': [], 'wages': w,
                'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'HI'}}
        pts.append(F.pt('married_no_earner', case, w, {'1100:@state': hi_withholding(w, True, 2)},
                        edges=(35438, 45038, 54638, 78638, 102638)))
    for w in WAGES_MARRIED:
        case = {'age': 40, 'married': True, 'children': [8, 12], 'wages': w,
                'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'HI'}}
        pts.append(F.pt('married_no_earner_2c', case, w, {'1100:@state': hi_withholding(w, True, 4)},
                        edges=(37726, 47326, 56926, 80926, 104926)))
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
