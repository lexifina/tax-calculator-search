"""Singapore IRAS Income Tax Calculator for Non-Resident Individuals (YA 2026 / 2025 income).
URL: https://www.iras.gov.sg/docs/default-source/uploadedfiles/xls/non-resident-tax-calculator-3.xlsx?sfvrsn=4955b5e8_36
Fixed-point adapter. Source cached: raw/SG_irasnonreside/source.txt.

Sheet1 ('Non-Resident Calculator', correct as at 2 Mar 2026) & Sheet2 ('codes'):
- Employment income (Salary/Bonus/Others): max(15% flat (EmptNRtaxates), resident progressive rates).
  Resident rates (codes!A3:C14, YA 2024 onwards): 0%<=20k, 2%<=30k, 3.5%<=40k, 7%<=80k,
  11.5%<=120k, 15%<=160k, 18%<=200k, 19%<=240k, 19.5%<=280k, 20%<=320k, 22%<=500k, 23%<=1M, 24%>1M.
- Other non-resident income (Director's fee, Rental, Pension, Royalties): flat 24% (OthersNRtaxrates).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'SG_irasnonreside'
META = {
    'id': ID,
    'country': 'SG',
    'tax': 'non-resident individual income tax (employment & other income)',
    'tax_year': 'YA 2026 (income year 2025)',
    'model_year': 2025,
    'kind': 'spreadsheet',
    'case_kind': 'household',
    'currency': 'SGD',
    'points': True,
    'url': 'https://www.iras.gov.sg/docs/default-source/uploadedfiles/xls/non-resident-tax-calculator-3.xlsx?sfvrsn=4955b5e8_36',
    'headings': {'1100': 'non-resident individual income tax (SGD)'},
    'families': [
        {
            'name': 'non_resident_employment',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'adult': {'resident': False}},
            'edges': [20000, 30000, 40000, 80000, 120000, 160000, 200000, 240000, 280000, 320000, 500000, 1000000],
        },
        {
            'name': 'non_resident_other',
            'income_key': 'rentalIncome',
            'case': {'age': 40, 'married': False, 'children': [], 'adult': {'resident': False}},
            'edges': [0, 10000, 50000, 100000],
        },
    ],
    'note': 'IRAS YA 2026 non-resident tax calculator: employment = max(15%, resident rates); other income = 24%.',
}
INPUTS = {
    'employment_income': 'wages',
    'other_income': 'rentalIncome',
    'residency': 'adult.resident=False',
}

_BRACKETS = [
    (20_000, 0.0),
    (30_000, 0.02),
    (40_000, 0.035),
    (80_000, 0.07),
    (120_000, 0.115),
    (160_000, 0.15),
    (200_000, 0.18),
    (240_000, 0.19),
    (280_000, 0.195),
    (320_000, 0.20),
    (500_000, 0.22),
    (1_000_000, 0.23),
    (None, 0.24),
]

def _resident_tax(inc: float) -> float:
    tax = 0.0
    prev = 0.0
    for cap, rate in _BRACKETS:
        if cap is None:
            tax += max(0.0, inc - prev) * rate
            break
        if inc <= cap:
            tax += max(0.0, inc - prev) * rate
            break
        tax += (cap - prev) * rate
        prev = cap
    return round(tax, 2)

def _emp_tax(w: float) -> float:
    return round(max(0.15 * w, _resident_tax(w)), 2)

def _other_tax(r: float) -> float:
    return round(0.24 * r, 2)

_EMP_AMOUNTS = [0, 10000, 20000, 40000, 80000, 120000, 146667, 160000, 200000, 320000, 500000, 1000000]
_OTHER_AMOUNTS = [0, 10000, 25000, 50000, 100000, 200000]

def points():
    out = []
    base = {'age': 40, 'married': False, 'children': [], 'adult': {'resident': False}}
    for w in _EMP_AMOUNTS:
        out.append(F.pt('non_resident_employment', dict(base, wages=w), w, {'1100': _emp_tax(w)}, META['families'][0]['edges']))
    for r in _OTHER_AMOUNTS:
        out.append(F.pt('non_resident_other', dict(base, household={'rentalIncome': r}), r, {'1100': _other_tax(r)}, META['families'][1]['edges']))
    return F.number(out)

run = F.runner(ID, points, raw_name='source.txt')
def snap(x): return int(round(x))
