"""Thailand: Revenue Department pages on personal income tax, current for tax year 2026:
  rates  https://www.rd.go.th/59670.html  (net-income scale 'for tax year 2560 (2017) onward': 0-150,000 exempt; 5 / 10 / 15 / 20 / 25 / 30 / 35 %,
         with the page's cumulative tax column 7,500 / 27,500 / 65,000 / 115,000 / 365,000 / 1,265,000)
  rules  https://www.rd.go.th/59668.html  (section 40(1)-(2) income: expense deduction 50 % capped at 100,000 baht; personal allowance 60,000 baht)
Fixed-point adapter (op_manual, 30 Nov 2026). Sources saved once: raw/TH_rdpit2026/rates.html, rates.txt, calc.html, calc.txt.
Opened while re-triaging the URL-less manual row TH_929cd (RD English PIT guide; its URL twin TH_rd shows the 2013-2014 rules): Thailand had no
working income tax check. Points are section 40(1) pension income of a resident aged 62 (not insured, so no social security deduction, which
the pages do not print; below 65, so no elderly exemption): net income = income - min(50 %, 100,000) - 60,000, taxed on the printed scale.
Employees' social security deduction is not printed on these pages: wage points are not used."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'TH_rdpit2026'
META = {'id': ID, 'country': 'TH', 'tax': 'Personal income tax, RD net-income scale and section 40(1) deductions (in force for tax year 2026)',
        'tax_year': '2026', 'model_year': 2026, 'kind': 'table', 'case_kind': 'household', 'points': True, 'currency': 'THB',
        'url': 'https://www.rd.go.th/59670.html',
        'headings': {'1100': 'personal income tax on section 40(1) income (pension), single resident aged 62, personal allowance only'},
        'families': [{'name': 'pensioner_62', 'income_key': 'pension', 'case': {'age': 62, 'wages': 0}}],
        'extra_inputs': {'social_security': "employee social security contributions (deductible; not printed on the RD pages)"},
        'note': 'Second source for the deductions: https://www.rd.go.th/59668.html. Scale in force since tax year 2017 (RD page heading).'}
INPUTS = {'เงินได้พึงประเมิน มาตรา 40(1) (assessable income)': 'pension'}
SCALE = [(150_000, 0.0), (300_000, 0.05), (500_000, 0.10), (750_000, 0.15), (1_000_000, 0.20), (2_000_000, 0.25), (5_000_000, 0.30), (None, 0.35)]
INCOMES = [100_000, 200_000, 310_000, 400_000, 460_000, 600_000, 660_000, 910_000, 1_160_000, 1_500_000, 2_160_000, 3_000_000, 5_160_000, 8_000_000]
EDGES = [b + 160_000 for b, _ in SCALE if b] + [200_000]


def tax(p):
    net = max(0, p - min(0.5 * p, 100_000) - 60_000)
    return F.brackets(net, SCALE)


def points():
    return F.number([F.pt('pensioner_62', {'pension': p, 'wages': 0, 'age': 62}, p, {'1100': tax(p)}, EDGES) for p in INCOMES])


run = F.runner(ID, points, raw_name='rates.txt')


def snap(x):
    return int(round(x))
