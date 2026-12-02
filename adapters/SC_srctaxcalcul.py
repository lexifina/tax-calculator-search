"""Seychelles: Seychelles Revenue Commission (SRC) Personal Income Tax Calculator.

Ports the exact client-side JavaScript logic (net_pay / calc_net_pay for citizen) from
SRC's archived Tax_calculater.html (embedded in src.gov.sc/tax-calculator/),
official page, copy of 2026-06-25/https://src.gov.sc/Tax_calculater.html,
stored in raw/SC_srctaxcalcul/source.txt.

Monthly input: salary = wages / 12, citizency_type = 'citizen'.
UI displays net_pay().tax.round(2) per month; annualized = round(monthly_tax, 2) * 12.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'SC_srctaxcalcul'
URL = 'https://src.gov.sc/tax-calculator/'
SNAPSHOT_URL = 'https://src.gov.sc/Tax_calculater.html'


def _js_round2(x):
    return round(x + 1e-12, 2)


def _calc(annual_wages):
    salary = annual_wages / 12.0
    if salary <= 8555.50:
        tax = 0.0
    elif salary <= 10000.0:
        tax = (salary - 8555.50) * 0.15
    elif salary <= 83333.0:
        tax = 216.68 + (salary - 10000.0) * 0.20
    else:
        tax = 14883.28 + (salary - 83333.0) * 0.30
    monthly_displayed = _js_round2(tax)
    return {'1100:incomeTax': round(monthly_displayed * 12.0, 2)}


META = {
    'id': ID,
    'country': 'SC',
    'tax': 'personal income tax (Seychelles Revenue Commission PIT Calculator)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'archive-js',
    'case_kind': 'household',
    'points': True,
    'currency': 'SCR',
    'url': URL,
    'headings': {
        '1100:incomeTax': 'SRC citizen personal income tax (annualized, monthly net_pay().tax.round(2) * 12)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 35}},
    ],
    'secondary_source': {
        'route': 2,
        'url': SNAPSHOT_URL,
        'snapshot': '2026-06-25',
        'note': 'Archived SRC Tax_calculater.html (official page, copy of 2026-06-25, iframe of src.gov.sc/tax-calculator/); monthly citizen brackets 8555.50/10000/83333 (0/15/20/30%).',
    },
}


def points():
    # Monthly thresholds * 12: 102666 (8555.50/mo), 120000 (10000/mo), 999996 (83333/mo)
    amounts = [60000, 102666, 114000, 120000, 240000, 600000, 999996, 1200000, 1500000]
    edges = [102666, 120000, 999996]
    return F.number([
        F.pt('single', {'age': 35, 'wages': w}, w, _calc(w), edges=edges)
        for w in amounts
    ])


run = F.runner(ID, points, raw_name='source.txt')
