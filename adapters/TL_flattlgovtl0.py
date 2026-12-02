"""Timor-Leste: Autoridade Tributaria Timor-Leste (ATTL), Wage Income Tax schedule.
URL: https://attl.gov.tl/wage-income-tax/
Fixed-point adapter (b23, 30 Nov 2026). Source saved once: raw/TL_flattlgovtl0/source.txt.
Published:
- Residents: monthly taxable wage 0-$500: 0%; more than $500: 10% of the amount over $500 (annual: 0-$6,000: 0%; >$6,000: 10% of excess).
- Non-residents: flat 10% of total monthly salary (no tax free threshold) -> extra_points()."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'TL_flattlgovtl0'
KEY = '1100:incomeTax'
META = {
    'id': ID, 'country': 'TL', 'tax': 'wage income tax', 'tax_year': '2025', 'model_year': 2025,
    'kind': 'table', 'access': 'html-table', 'case_kind': 'household', 'points': True, 'currency': 'USD',
    'url': 'https://attl.gov.tl/wage-income-tax/',
    'headings': {KEY: 'wage income tax (resident employees)'},
    'families': [{'name': 'resident_employee', 'income_key': 'wages', 'case': {'age': 35}}],
    'extra_inputs': {'non_resident': 'non-resident flat 10% with no tax-free threshold'},
    'note': 'ATTL Wage Income Tax monthly table annualized (x12: $500/mo = $6,000/yr threshold, 10% above).'
}
INPUTS = {'annual taxable wage': 'wages'}
TABLE = [(6000, 0.0), (None, 0.10)]
WAGES = [3000, 6000, 6001, 9000, 12000, 18000, 24000, 36000, 50000, 100000]


def points():
    return F.number([F.pt('resident_employee', {'wages': w, 'age': 35}, w, {KEY: F.brackets(w, TABLE)}, [6000]) for w in WAGES])


def extra_points():
    return [F.pt('non_resident', {'wages': w, 'extra': {'non_resident': True}}, w, {KEY: round(w * 0.10, 2)}, []) for w in (6000, 12000, 24000)]


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
