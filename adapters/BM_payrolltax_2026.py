"""Bermuda: Payroll Tax 2026-27 (April 1, 2026 - March 31, 2027) fixed-point adapter.
Official Government of Bermuda Office of the Tax Commissioner pages:
- https://www.gov.bm/articles/calculating-payroll-tax-2026 (published 25 Mar 2026, updated 29 Jun 2026; raw/BM_payrolltax_2026/source.txt)
- https://www.gov.bm/payroll-tax (updated 3 Nov 2026; Payroll Tax Act 1995 & Payroll Tax Rates Act 1995)

Rates (2026-27):
- Tax cap: BMD 1,000,000 per person per annum (remuneration above 1,000,000 not subject to tax).
- Employer portion (standard taxpayer, on gross taxable remuneration):
  * < 200,000: 0.50%
  * 200,000 to 350,000: 2.00%
  * > 350,000 to 500,000: 4.75%
  * > 500,000 to 1,000,000: 7.00%
  * > 1,000,000: 9.50%
- Employee portion (per employee, progressive marginal bands up to 1,000,000):
  * 0 - 48,000: 0.25%
  * 48,001 - 96,000: 7.75%
  * 96,001 - 200,000: 10.75%
  * 200,001 - 500,000: 11.50%
  * 500,001 - 1,000,000: 12.50%
- Total tax payable by employer = employer portion + employee portion.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'BM_payrolltax_2026'
META = {
    'id': ID,
    'country': 'BM',
    'tax': 'Bermuda payroll tax (employer + employee portions, 2026-27)',
    'tax_year': '2026-27',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'company',
    'points': True,
    'currency': 'BMD',
    'url': 'https://www.gov.bm/articles/calculating-payroll-tax-2026',
    'headings': {'3000': 'Bermuda Payroll Tax (Employer + Employee Portions)'},
    'extra_inputs': ['employee_salaries', 'taxpayer_class'],
    'families': [
        {
            'name': 'bm_single_taxpayer',
            'income_key': 'company.payroll',
            'case': {'kind': 'company', 'company': {}},
        }
    ],
}

INPUTS = {
    'Annual taxable remuneration (single employee / self-employed)': 'company.payroll',
}

CAP = 1_000_000

EMPLOYEE_BANDS = [
    (48_000, 0.0025),
    (96_000, 0.0775),
    (200_000, 0.1075),
    (500_000, 0.1150),
    (1_000_000, 0.1250),
]

AMOUNTS = [
    0,
    48_000,
    49_000,
    96_000,
    199_999,
    200_000,
    350_000,
    350_001,
    500_000,
    500_001,
    1_000_000,
]


def employer_rate_standard(total_remun):
    if total_remun < 200_000:
        return 0.005
    if total_remun <= 350_000:
        return 0.02
    if total_remun <= 500_000:
        return 0.0475
    if total_remun <= 1_000_000:
        return 0.07
    return 0.095


def employee_portion(remun):
    return F.brackets(min(remun, CAP), EMPLOYEE_BANDS)


def total_payroll_tax(salaries, emp_rate=None):
    capped = [min(s, CAP) for s in salaries]
    total_remun = sum(capped)
    rate = employer_rate_standard(total_remun) if emp_rate is None else emp_rate
    er = total_remun * rate
    ee = sum(employee_portion(s) for s in capped)
    return round(er + ee, 2)


def points():
    out = []
    breaks = [48_000, 96_000, 200_000, 350_000, 500_000, 1_000_000]
    for a in AMOUNTS:
        case = {'kind': 'company', 'company': {'payroll': a}}
        out.append(F.pt('bm_single_taxpayer', case, a, {'3000': total_payroll_tax([a])}, breaks))
    return F.number(out)


def extra_points():
    specs = [
        ([750_000, 750_000], None, 'standard', '2 employees @ 750k (9.50% employer > 1M)'),
        ([800_000, 800_000, 800_000], None, 'standard', '3 employees @ 800k (9.50% employer > 1M)'),
        ([300_000], 0.01, 'edu_sport_scientific', 'Educational/sporting/scientific 1.00% employer'),
        ([400_000], 0.04, 'restaurant_hotel', 'Restaurant/hotel >= 350k 4.00% employer'),
        ([600_000], 0.05, 'fashion_retail', 'Fashion/shoes/jewelry/perfume retail > 500k 5.00% employer'),
        ([1_000_000], 0.0975, 'exempt_undertaking', 'All Exempt Undertakings 9.75% employer'),
    ]
    out = []
    for salaries, rate, cls, note in specs:
        tot = sum(salaries)
        case = {
            'kind': 'company',
            'company': {'payroll': tot},
            'extra': {'employee_salaries': salaries, 'taxpayer_class': cls},
        }
        out.append(F.pt('bm_single_taxpayer', case, tot, {'3000': total_payroll_tax(salaries, rate)}, note=note))
    return out


run = F.runner(ID, points, raw_name='source.txt')


def snap(x):
    return round(x, 2)
