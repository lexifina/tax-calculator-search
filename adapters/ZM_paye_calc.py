"""Zambia: Zambia Revenue Authority (ZRA) PAYE & Statutory Contributions Calculator.

Route 2 archive-js adapter replacing the zra.org.zm calculator (SSL CERTIFICATE_VERIFY_FAILED).
Ports the exact client-side JavaScript logic from ZRA's archived app.js
(official page, copy of 2026-10-17/https://www.zra.org.zm/paye-calculator/app.js),
stored in raw/ZM_paye_calc/source.txt.

Monthly inputs from annual wages: basic_salary = wages / 12, allowance = 0,
statutoryContribution = 0, gross_pay = basic_salary.
Outputs annualized (* 12):
- 1100:incomeTax: monthly PAYE (0 up to 5,100; 20% to 7,100; 30% to 9,200; 37% above 9,200) * 12
- 2100:employeeSocial: (NAPSA 5% capped at ZMW 1,342/mo above 26,840 + NHIMA 1% of basic_salary) * 12
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'ZM_paye_calc'
URL = 'https://www.zra.org.zm/paye-calculator/'
SNAPSHOT_URL = 'https://www.zra.org.zm/paye-calculator/app.js'


def _calc(annual_wages):
    basic_salary = annual_wages / 12.0
    gross_pay = basic_salary

    if gross_pay < 26840.01:
        napsa = gross_pay * 0.05
    else:
        napsa = 1342.0

    insurance = basic_salary * 0.01

    if gross_pay <= 5100.0:
        paye = 0.0
    elif gross_pay <= 7100.0:
        paye = (gross_pay - 5100.0) * 0.20
    elif gross_pay <= 9200.0:
        paye = (gross_pay - 7100.0) * 0.30 + (7100.0 - 5100.0) * 0.20
    else:
        paye = (gross_pay - 9200.0) * 0.37 + (7100.0 - 5100.0) * 0.20 + (9200.0 - 7100.0) * 0.30

    return {
        '1100:incomeTax': round(paye * 12.0, 2),
        '2100:employeeSocial': round((napsa + insurance) * 12.0, 2),
    }


META = {
    'id': ID,
    'country': 'ZM',
    'tax': 'withholding (ZRA PAYE, NAPSA and NHIMA calculator)',
    'tax_year': '2025',
    'model_year': 2025,
    'kind': 'archive-js',
    'case_kind': 'household',
    'points': True,
    'currency': 'ZMW',
    'url': URL,
    'headings': {
        '1100:incomeTax': 'ZRA PAYE income tax (annualized, monthly * 12)',
        '2100:employeeSocial': 'ZRA NAPSA (5% capped at 1,342/mo) + NHIMA (1%), annualized * 12',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 35}},
    ],
    'secondary_source': {
        'route': 2,
        'url': SNAPSHOT_URL,
        'snapshot': '2026-10-17',
        'note': 'Archived ZRA paye-calculator/app.js (official page, copy of 2026-10-17); monthly bands 5100/7100/9200 (0/20/30/37%), NAPSA 5% cap 1342/mo, NHIMA 1%.',
    },
}


def points():
    # Monthly thresholds * 12: 61200 (5100/mo), 85200 (7100/mo), 110400 (9200/mo), 322080 (26840/mo)
    amounts = [36000, 61200, 72000, 85200, 96000, 110400, 120000, 240000, 322080, 400000, 600000]
    edges = [61200, 85200, 110400, 322080]
    return F.number([
        F.pt('single', {'age': 35, 'wages': w}, w, _calc(w), edges=edges)
        for w in amounts
    ])


run = F.runner(ID, points, raw_name='source.txt')
