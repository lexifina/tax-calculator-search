"""United States (Louisiana): LDR 2026 Emergency Rule Income Tax Withholding (LAC 61:I.1501).
URL: https://dam.ldr.la.gov/lawspolicies/Emergency%20Rule%20LAC%2061.I.1501%20Withholding%20Tables%20signed.pdf
Fixed-point adapter. Source saved in raw/US_damemergency/source.txt.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_damemergency'
URL = 'https://dam.ldr.la.gov/lawspolicies/Emergency Rule LAC 61.I.1501 Withholding Tables signed.pdf'
RAW_FILE = os.path.join(F.raw_dir(ID), 'source.txt')

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Louisiana income tax withholding (2026 Emergency Rule LAC 61:I.1501)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'Louisiana income tax [1100]',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'usState': 'LA'}}},
        {'name': 'hoh_1c', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [8], 'household': {'usState': 'LA'}}},
        {'name': 'married_no_earner_2c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'LA'}}},
    ],
    'range': [5000, 300000],
    'step': 1000,
    'edges': [12875, 25750],
    'note': 'LA Emergency Rule LAC 61:I.1501 (effective Jan 1, 2026): annual withholding formula W = max(0, (S - D) * 0.0309) with D = $12,875 (single) or $25,750 (HoH/married-joint).',
}

INPUTS = {
    'wages': 'annual gross salary S (N = 1 annual pay period)',
    'married': 'Single ($12,875 std deduction, formula 1.b) vs Married-Joint ($25,750 std deduction, formula 1.c)',
    'children': 'Head of Household ($25,750 std deduction, formula 1.c, unmarried with child)',
}

INCOMES = [
    5000, 10000, 12875, 15000, 20000, 25750, 30000, 40000, 50000,
    75000, 100000, 150000, 200000, 300000,
]


def calc_la_withholding(gross, std_ded):
    return round(max(0.0, (gross - std_ded) * 0.0309), 2)


def points():
    assert os.path.exists(RAW_FILE), f'missing raw source: {RAW_FILE}'
    pts = []
    for fam in META['families']:
        fname = fam['name']
        std_ded = 12875.0 if fname == 'single' else 25750.0
        for w in INCOMES:
            c = dict(fam['case'])
            c['wages'] = w
            t = calc_la_withholding(w, std_ded)
            pts.append(F.pt(fname, c, w, {'1100:@state': t}, META['edges']))
    return F.number(pts)


_fixed_runner = F.runner(ID, points, raw_name='source.txt')


def run(case):
    return _fixed_runner(case)


def snap(x):
    return float(x)
