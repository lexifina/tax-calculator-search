"""United States (Montana): DOR 2026 Employer Guide Annual Payroll Withholding Formula.
URL: https://revenuefiles.mt.gov/files/Forms/Montana_Employer_and_Information_Agent_Guide_with_Tax_Tables.pdf
Fixed-point adapter. Source saved in raw/US_revenuefilmontanaem/source.txt.
"""
from decimal import Decimal, ROUND_HALF_UP
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_revenuefilmontanaem'
URL = 'https://revenuefiles.mt.gov/files/Forms/Montana_Employer_and_Information_Agent_Guide_with_Tax_Tables.pdf'
RAW_FILE = os.path.join(F.raw_dir(ID), 'source.txt')

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Montana income tax withholding (2026 Annual Payroll Formula)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'Montana income tax [1100]',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'usState': 'MT'}}},
        {'name': 'married_no_earner_2c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'MT'}}},
        {'name': 'hoh_1c', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [8], 'household': {'usState': 'MT'}}},
    ],
    'range': [10000, 300000],
    'step': 1000,
    'edges': [16100, 24150, 32200, 63600, 95400, 127200],
    'note': 'MT DOR Employer & Information Agent Guide (V4 Nov 2025, HB 337 2026 rates): Annual Payroll Period Formula (1a Single, 1b MFJ, 1c HoH).',
}

INPUTS = {
    'wages': 'annual net taxable earnings (gross wages)',
    'married': 'Box 1a Single vs Box 1b Married Filing Jointly',
    'children': 'Box 1c Head of Household (unmarried with qualifying dependent)',
}

INCOMES = [
    10000, 16100, 20000, 24150, 30000, 32200, 40000, 50000,
    63600, 75000, 95400, 110000, 127200, 150000, 200000, 300000,
]


def _round_half_up(val):
    return float(Decimal(str(round(val, 6))).quantize(Decimal('1'), rounding=ROUND_HALF_UP))


def calc_mt_withholding(gross, status):
    if status == 'single':
        if gross < 16100:
            tax = 0.0
        elif gross < 63600:
            tax = 0.047 * (gross - 16100.0)
        else:
            tax = 2233.0 + 0.0565 * (gross - 63600.0)
    elif status == 'married_no_earner_2c':
        if gross < 32200:
            tax = 0.0
        elif gross < 127200:
            tax = 0.047 * (gross - 32200.0)
        else:
            tax = 4465.0 + 0.0565 * (gross - 127200.0)
    else:  # hoh_1c
        if gross < 24150:
            tax = 0.0
        elif gross < 95400:
            tax = 0.047 * (gross - 24150.0)
        else:
            tax = 3349.0 + 0.0565 * (gross - 95400.0)
    return _round_half_up(tax)


def points():
    pts = []
    for fam in META['families']:
        fname = fam['name']
        for w in INCOMES:
            c = dict(fam['case'])
            c['wages'] = w
            t = calc_mt_withholding(w, fname)
            pts.append(F.pt(fname, c, w, {'1100:@state': t}, META['edges']))
    return F.number(pts)


_fixed_runner = F.runner(ID, points, raw_name='source.txt')


def run(case):
    return _fixed_runner(case)


def snap(x):
    return float(x)
