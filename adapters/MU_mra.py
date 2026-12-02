"""Mauritius: MRA Guide on Income Tax (December 2025, FY 2025/26).
URL: https://www.mra.mu/download/EmploymentGuide.pdf
Fixed-point adapter (b23, 30 Nov 2026). Source saved once: raw/MU_mra/source.txt.
Published (Guide on Income Tax - Dec 2025, ss. 3, 19, 20):
- Tax rates (chargeable income, FY 2025/26): First Rs 500,000 @ 0%; Next Rs 500,000 @ 10%; Remainder @ 20%.
- Dependent deductions: 1 dep = Rs 110,000; 2 dep = Rs 190,000; 3 dep = Rs 275,000; 4+ dep = Rs 355,000.
- Fair Share Contribution (FSC): 15% of leviable income (chargeable income + resident dividends) in excess of Rs 12,000,000 where threshold > Rs 12,000,000.
- Worked example (p. 7-8): Rs 100,000/mo x 13 months with 2 dependents (deduction Rs 190,000 -> monthly cumulative PAYE Rs 5,538 / Rs 11,077 / Rs 16,615; annual Rs 72,000).
- extra_points(): 3-month cumulative PAYE worked example (July-September)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'MU_mra'
KEY = '1100:incomeTax,FairShareContribution'
META = {
    'id': ID, 'country': 'MU', 'tax': 'personal income tax and Fair Share Contribution (FY 2025/26)',
    'tax_year': '2025/26', 'model_year': 2025,
    'kind': 'pdf-example', 'access': 'pdf', 'case_kind': 'household', 'points': True, 'currency': 'MUR',
    'url': 'https://www.mra.mu/download/EmploymentGuide.pdf',
    'headings': {KEY: 'personal income tax and Fair Share Contribution (PIT + FSC)'},
    'families': [
        {'name': 'single_resident', 'income_key': 'wages', 'case': {'married': False, 'children': []}},
        {'name': 'resident_with_dependents', 'income_key': 'wages', 'case': {}},
        {'name': 'high_income_fsc', 'income_key': 'wages', 'case': {'married': False, 'children': []}},
    ],
    'extra_inputs': {
        'paye_month': 'cumulative PAYE month (July-September worked example, 13-month proration)',
    },
    'note': 'MRA Guide on Income Tax (Dec 2025): FY 2025/26 PIT brackets, dependent deductions (1-4+), and 15% Fair Share Contribution above Rs 12M.'
}
INPUTS = {'annual emoluments': 'wages', 'spouse dependent': 'married', 'dependent children': 'children'}
PIT = [(500000, 0.0), (1000000, 0.10), (None, 0.20)]
EDGES = [500000, 1000000, 12000000]
DEP_DED = {0: 0, 1: 110000, 2: 190000, 3: 275000, 4: 355000}


def _tax(wages, deps=0):
    chg = max(0, wages - DEP_DED[deps])
    pit = F.brackets(chg, PIT)
    fsc = max(0, chg - 12000000) * 0.15 if wages > 12000000 else 0.0
    return round(pit + fsc, 2)


def points():
    out = []
    for w in (300000, 500000, 750000, 1000000, 1300000, 2000000):
        out.append(F.pt('single_resident', {'wages': w, 'married': False, 'children': []}, w, {KEY: _tax(w, 0)}, EDGES))
    dep_cases = [
        (1300000, 1, True, [], '1 dependent: Rs 110,000 deduction'),
        (1300000, 2, True, [5], '2 dependents (annual eq. of Rs 100k x 13mo guide example): Rs 190,000 deduction -> Rs 72,000'),
        (1300000, 3, True, [5, 8], '3 dependents: Rs 275,000 deduction'),
        (1300000, 4, True, [5, 8, 11], '4 dependents: Rs 355,000 deduction'),
        (1500000, 2, True, [5], '2 dependents at Rs 1,500,000'),
    ]
    for w, d, mar, ch, note in dep_cases:
        out.append(F.pt('resident_with_dependents', {'wages': w, 'married': mar, 'children': ch}, w, {KEY: _tax(w, d)}, EDGES, note=note))
    for w in (12000000, 15000000, 20000000):
        out.append(F.pt('high_income_fsc', {'wages': w, 'married': False, 'children': []}, w, {KEY: _tax(w, 0)}, EDGES))
    return F.number(out)


def extra_points():
    out = [
        F.pt('paye_cumulative_example', {'wages': 100000, 'extra': {'paye_month': 'July', 'dependents': 2}}, 100000, {KEY: 5538.0}, note='p. 7-8 July cumulative PAYE'),
        F.pt('paye_cumulative_example', {'wages': 200000, 'extra': {'paye_month': 'August', 'dependents': 2}}, 200000, {KEY: 11077.0}, note='p. 7-8 August cumulative PAYE'),
        F.pt('paye_cumulative_example', {'wages': 300000, 'extra': {'paye_month': 'September', 'dependents': 2}}, 300000, {KEY: 16615.0}, note='p. 7-8 September cumulative PAYE'),
    ]
    return F.number(out)


run = F.runner(ID, points)
def snap(x): return x
