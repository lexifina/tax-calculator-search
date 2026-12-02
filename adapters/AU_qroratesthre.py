"""Australia (Queensland): Payroll tax rates, thresholds, deduction & Mental Health Levy (fixed-point adapter).
Official Queensland Revenue Office pages (raw/AU_qroratesthre/):
- https://qro.qld.gov.au/payroll-tax/calculate/rates-thresholds/
  * Annual threshold: $1,300,000 Australian taxable wages
  * Payroll tax rate: 4.75% (<= $6,500,000) or 4.95% (> $6,500,000)
- https://qro.qld.gov.au/payroll-tax/calculate/deductions/
  * Annual deduction: $1,300,000 reduced by $1 for every $7 over $1,300,000 (0 at $10,400,000)
- https://qro.qld.gov.au/payroll-tax/mental-health-levy/calculating/
  * Primary levy: 0.25% on QLD taxable wages exceeding $10,000,000
  * Additional levy: 0.50% on QLD taxable wages exceeding $100,000,000
Scope: Non-grouped, non-regional employer paying all taxable wages in Queensland for a full financial year.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AU_qroratesthre'
META = {
    'id': ID,
    'country': 'AU',
    'tax': 'Queensland payroll tax (rates, thresholds, deduction & mental health levy)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'company',
    'points': True,
    'currency': 'AUD',
    'url': 'https://qro.qld.gov.au/payroll-tax/calculate/rates-thresholds/',
    'headings': {'3000': 'Queensland payroll tax and mental health levy'},
    'families': [
        {
            'name': 'qld_employer',
            'income_key': 'company.payroll',
            'case': {'kind': 'company', 'company': {'region': 'QLD'}},
        }
    ],
}

INPUTS = {
    'Queensland taxable wages': 'company.payroll',
    'State / jurisdiction': 'company.region',
}

WAGES = [
    500_000,
    1_300_000,
    1_300_001,
    2_000_000,
    3_500_000,
    5_000_000,
    6_500_000,
    6_500_001,
    8_000_000,
    10_000_000,
    10_400_000,
    15_000_000,
    25_000_000,
    100_000_000,
    120_000_000,
]


def qld_payroll_tax(wages):
    if wages <= 1_300_000:
        pt = 0.0
    else:
        deduction = max(0.0, 1_300_000.0 - (wages - 1_300_000.0) / 7.0)
        rate = 0.0475 if wages <= 6_500_000 else 0.0495
        pt = max(0.0, wages - deduction) * rate
    mhl = max(0.0, wages - 10_000_000.0) * 0.0025 + max(0.0, wages - 100_000_000.0) * 0.005
    return round(pt + mhl, 2)


def points():
    out = []
    breaks = [1_300_000, 6_500_000, 10_000_000, 10_400_000, 100_000_000]
    for w in WAGES:
        case = {'kind': 'company', 'company': {'payroll': w, 'region': 'QLD'}}
        out.append(F.pt('qld_employer', case, w, {'3000': qld_payroll_tax(w)}, breaks))
    return F.number(out)


run = F.runner(ID, points, raw_name='source.html')


def snap(x):
    return round(x, 2)
