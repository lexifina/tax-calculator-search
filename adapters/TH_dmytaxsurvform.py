"""Thailand: Revenue Department PIT calculator for foreign taxpayers (fixed-point adapter, Route 3).
Original calculator: https://dmytaxsurvey.rd.go.th/taxcalculator/foreign/form.
Official Revenue Department tables and rules (saved in raw/TH_rdpit2026/):
- https://www.rd.go.th/59670.html (net-income scale in force since tax year 2560 / 2017 onward: 0-150k exempt; 5/10/15/20/25/30/35%)
- https://www.rd.go.th/59668.html (section 40(1)-(2) expense deduction 50% capped at 100,000 THB; personal allowance 60,000 THB)
Points use section 40(1) pension income of a single resident aged 62 (no wage social security deduction, below age-65 exemption).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'TH_dmytaxsurvform'
META = {
    'id': ID,
    'country': 'TH',
    'tax': 'Personal income tax, RD net-income scale and section 40(1) deductions (2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'THB',
    'url': 'https://dmytaxsurvey.rd.go.th/taxcalculator/foreign/form',
    'headings': {'1100': 'personal income tax on section 40(1) income, single resident aged 62, personal allowance only'},
    'families': [{'name': 'pensioner_62', 'income_key': 'pension', 'case': {'age': 62, 'wages': 0}}],
    'secondary_source': {
        'route': 3,
        'url': 'https://www.rd.go.th/59670.html',
        'snapshot': '2026-11-30',
        'note': 'Thai Revenue Department published net-income PIT brackets (rd.go.th/59670.html) and section 40(1) 50%/100k expense deduction + 60k personal allowance (rd.go.th/59668.html), saved in raw/TH_rdpit2026/.',
    },
}

INPUTS = {'assessable income s.40(1) (THB)': 'pension'}
SCALE = [(150_000, 0.0), (300_000, 0.05), (500_000, 0.10), (750_000, 0.15), (1_000_000, 0.20), (2_000_000, 0.25), (5_000_000, 0.30), (None, 0.35)]
INCOMES = [100_000, 200_000, 310_000, 400_000, 460_000, 600_000, 660_000, 910_000, 1_160_000, 1_500_000, 2_160_000, 3_000_000, 5_160_000, 8_000_000]
EDGES = [b + 160_000 for b, _ in SCALE if b] + [200_000]


def tax(p):
    net = max(0, p - min(0.5 * p, 100_000) - 60_000)
    return F.brackets(net, SCALE)


def points():
    return F.number([F.pt('pensioner_62', {'pension': p, 'wages': 0, 'age': 62}, p, {'1100': tax(p)}, EDGES) for p in INCOMES])


run = F.runner(ID, points, raw_name='raw/TH_rdpit2026/rates.txt')


def snap(x):
    return int(round(x))
