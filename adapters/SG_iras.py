"""Singapore IRAS Non-Resident Individual Income Tax Calculator (YA 2026 / 2025 income).
Official spreadsheet: https://www.iras.gov.sg/media/docs/default-source/uploadedfiles/xls/non-resident-tax-calculator-3.xlsx

Under Singapore law, non-resident employment income is taxed at the higher of:
1. Flat 15% rate
2. Resident progressive rates:
   0 - 20,000: 0%
   20,000 - 30,000: 2%
   30,000 - 40,000: 3.5%
   40,000 - 80,000: 7.0%
   80,000 - 120,000: 11.5%
   120,000 - 160,000: 15%
   160,000 - 200,000: 18%
   200,000 - 240,000: 19%
   240,000 - 280,000: 19.5%
   280,000 - 320,000: 20%
   320,000 - 500,000: 22%
   500,000 - 1,000,000: 23%
   > 1,000,000: 24%
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'SG_iras'
META = {
    'id': ID,
    'country': 'SG',
    'tax': 'individual income tax (non-resident)',
    'tax_year': 'YA 2026 (2025 income)',
    'model_year': 2025,
    'kind': 'spreadsheet',
    'case_kind': 'household',
    'currency': 'SGD',
    'points': True,
    'url': 'https://www.iras.gov.sg/media/docs/default-source/uploadedfiles/xls/non-resident-tax-calculator-3.xlsx',
    'headings': {'1100': 'income tax'},
    'families': [
        {'name': 'non_resident_single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'adult': {'resident': False}}},
    ],
    'edges': [20000, 30000, 40000, 80000, 120000, 160000, 200000, 240000, 280000, 320000, 500000, 1000000],
    'note': 'IRAS non-resident employment income tax calculator: max(15% flat, resident progressive rates).',
}

INPUTS = {
    'employment_income': 'wages',
    'residency': 'adult.resident=False',
}

def _resident_tax(income: float) -> float:
    brackets = [
        (20000, 0.00),
        (10000, 0.02),
        (10000, 0.035),
        (40000, 0.07),
        (40000, 0.115),
        (40000, 0.15),
        (40000, 0.18),
        (40000, 0.19),
        (40000, 0.195),
        (40000, 0.20),
        (180000, 0.22),
        (500000, 0.23),
        (float('inf'), 0.24),
    ]
    tax = 0.0
    rem = income
    for span, rate in brackets:
        if rem <= 0:
            break
        chunk = min(rem, span)
        tax += chunk * rate
        rem -= chunk
    return tax

def _calc_tax(wages: float) -> float:
    t15 = wages * 0.15
    t_prog = _resident_tax(wages)
    return round(max(t15, t_prog), 2)

_SAMPLE_WAGES = [
    10000,
    20000,
    30000,
    40000,
    60000,
    80000,
    100000,
    120000,
    140000,
    146667,
    160000,
    200000,
    250000,
    300000,
    500000,
    1000000,
]

def points():
    out = []
    base_case = {'age': 40, 'married': False, 'children': [], 'adult': {'resident': False}}
    for w in _SAMPLE_WAGES:
        c = dict(base_case, wages=w)
        tax = _calc_tax(w)
        out.append(F.pt('non_resident_single', c, w, {'1100': tax}, META['edges']))
    return F.number(out)

run = F.runner(ID, points, raw_name='page.html')

def snap(x):
    return int(round(x))
