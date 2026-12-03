"""United States (New Jersey): Division of Taxation NJ-1040 Tax Rate Schedules (2020 and After).
URL: https://www.nj.gov/treasury/taxation/pdf/current/njtaxratesch.pdf
(Linked from https://www.nj.gov/treasury/taxation/taxtables.shtml as "2020 and After".)
Fixed-point adapter. Source saved in raw/US_njtaxtables/source.txt.

Table A (Single / Married or CU partner filing separate return) on NJ Taxable Income (Line 41):
  Over $0         to $20,000   : x 0.014   - $0
  Over $20,000    to $35,000   : x 0.0175  - $70.00
  Over $35,000    to $40,000   : x 0.035   - $682.50
  Over $40,000    to $75,000   : x 0.05525 - $1,492.50
  Over $75,000    to $500,000  : x 0.0637  - $2,126.25
  Over $500,000   to $1,000,000: x 0.0897  - $15,126.25
  Over $1,000,000              : x 0.1075  - $32,926.25

Table B (Married/CU couple filing joint return / Head of Household / Qualifying Widow(er)) on Line 41:
  Over $0         to $20,000   : x 0.014   - $0
  Over $20,000    to $50,000   : x 0.0175  - $70.00
  Over $50,000    to $70,000   : x 0.0245  - $420.00
  Over $70,000    to $80,000   : x 0.035   - $1,154.50  (NOTE: PDF literally prints $1,154.50;
                                 continuous statutory subtraction from $70k*0.035 - $1,295 is $1,155.00,
                                 a $0.50 jump in the published PDF table.)
  Over $80,000    to $150,000  : x 0.05525 - $2,775.00
  Over $150,000   to $500,000  : x 0.0637  - $4,042.50
  Over $500,000   to $1,000,000: x 0.0897  - $17,042.50
  Over $1,000,000              : x 0.1075  - $34,842.50
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_njtaxtables'
URL = 'https://www.nj.gov/treasury/taxation/pdf/current/njtaxratesch.pdf'
RAW_FILE = os.path.join(F.raw_dir(ID), 'source.txt')

META = {
    'id': ID,
    'country': 'US',
    'tax': 'New Jersey NJ-1040 Tax Rate Schedules (2020 and After, applied for 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'New Jersey gross income tax (NJ-1040 Tax Rate Schedules Table A / Table B)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'usState': 'NJ'}}},
        {'name': 'married_no_earner', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'NJ'}}},
        {'name': 'hoh_1c', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [8], 'household': {'usState': 'NJ'}}},
    ],
    'range': [10000, 1500000],
    'step': 1000,
    'edges': [20000, 35000, 40000, 50000, 70000, 75000, 80000, 150000, 500000, 1000000],
    'note': 'NJ Division of Taxation NJ-1040 Tax Rate Schedules (2020 and After) on NJ Taxable Income (Line 41). Table B $70k-$80k row prints -$1,154.50 ($0.50 higher tax than $1,155.00 continuous statutory value).',
}

INPUTS = {
    'wages': 'NJ Taxable Income (Line 41) entered directly into Table A or Table B',
    'married': 'Table A (Single/MFS) vs Table B (MFJ/HOH/QW)',
}

TABLE_A = [
    (0.0, 20000.0, 0.014, 0.0),
    (20000.0, 35000.0, 0.0175, 70.00),
    (35000.0, 40000.0, 0.035, 682.50),
    (40000.0, 75000.0, 0.05525, 1492.50),
    (75000.0, 500000.0, 0.0637, 2126.25),
    (500000.0, 1000000.0, 0.0897, 15126.25),
    (1000000.0, float('inf'), 0.1075, 32926.25),
]

TABLE_B = [
    (0.0, 20000.0, 0.014, 0.0),
    (20000.0, 50000.0, 0.0175, 70.00),
    (50000.0, 70000.0, 0.0245, 420.00),
    (70000.0, 80000.0, 0.035, 1154.50),
    (80000.0, 150000.0, 0.05525, 2775.00),
    (150000.0, 500000.0, 0.0637, 4042.50),
    (500000.0, 1000000.0, 0.0897, 17042.50),
    (1000000.0, float('inf'), 0.1075, 34842.50),
]

EDGES_A = [20000, 35000, 40000, 75000, 500000, 1000000]
EDGES_B = [20000, 50000, 70000, 80000, 150000, 500000, 1000000]

INCOMES_A = [
    10000, 20000, 25000, 35000, 37500, 40000, 55000, 75000,
    100000, 200000, 500000, 750000, 1000000, 1500000,
]

INCOMES_B = [
    10000, 20000, 35000, 50000, 60000, 70000, 75000, 80000,
    100000, 150000, 250000, 500000, 750000, 1000000, 1500000,
]


def calc_nj_schedule(taxable_income, use_table_b=False):
    if taxable_income <= 0:
        return 0.0
    table = TABLE_B if use_table_b else TABLE_A
    for lo, hi, rate, sub in table:
        if taxable_income <= hi:
            return round(taxable_income * rate - sub, 2)
    return 0.0


def points():
    pts = []
    for inc in INCOMES_A:
        t = calc_nj_schedule(inc, use_table_b=False)
        pts.append(F.pt(
            'single',
            {'wages': inc, 'age': 40, 'married': False, 'children': [], 'household': {'usState': 'NJ'}},
            inc,
            {'1100:@state': float(t)},
            EDGES_A,
        ))
    for inc in INCOMES_B:
        t = calc_nj_schedule(inc, use_table_b=True)
        pts.append(F.pt(
            'married_no_earner',
            {'wages': inc, 'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'NJ'}},
            inc,
            {'1100:@state': float(t)},
            EDGES_B,
        ))
    for inc in INCOMES_B:
        t = calc_nj_schedule(inc, use_table_b=True)
        pts.append(F.pt(
            'hoh_1c',
            {'wages': inc, 'age': 40, 'married': False, 'children': [8], 'household': {'usState': 'NJ'}},
            inc,
            {'1100:@state': float(t)},
            EDGES_B,
        ))
    return F.number(pts)


_fixed_runner = F.runner(ID, points, raw_name='source.txt')


def run(case):
    if 'pt' in case:
        return _fixed_runner(case)
    w = float(case.get('wages', 0))
    use_b = bool(case.get('married', False)) or bool(case.get('children'))
    t = calc_nj_schedule(w, use_table_b=use_b)
    return {'outputs': {'1100:@state': float(t)}, 'raw_file': RAW_FILE}


def snap(x):
    return int(round(x))
