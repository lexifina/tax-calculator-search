"""US (California): EDD 2026 Payroll Tax Rates (SDI, UI new employer, ETT) (fixed-point adapter).

Official source: https://edd.ca.gov/en/payroll_taxes/rates_and_withholding/
Saved in raw/US_fseddcagov0/page.html (2026 Rates section).

Published 2026 California payroll tax rates:
  - State Disability Insurance (SDI, employee): 1.3%, no taxable wage ceiling (SB 951).
  - Unemployment Insurance (UI, employer): Schedule F+ (1.5%-6.2%); new employer rate 3.4% on first $7,000 wages.
  - Employment Training Tax (ETT, employer): 0.1% on first $7,000 wages.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_fseddcagov0'
URL = 'https://edd.ca.gov/en/payroll_taxes/rates_and_withholding/'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'California EDD payroll taxes (SDI, UI, ETT)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '2100:California state disability insurance (e': 'California State Disability Insurance (SDI, employee, USD)',
        '2200:California unemployment insurance (emplo': 'California Unemployment Insurance (UI, new employer 3.4%, USD)',
        '3000:California employment training tax (empl': 'California Employment Training Tax (ETT, employer 0.1%, USD)',
    },
    'families': [
        {'name': 'ca_edd_2026', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'usState': 'CA'}}},
    ],
    'note': 'CA EDD 2026 payroll rates: SDI 1.3% uncapped; UI new employer 3.4% on $7,000 cap; ETT 0.1% on $7,000 cap.',
}

WAGES = [3_000, 5_000, 7_000, 7_001, 10_000, 25_000, 50_000, 75_000, 100_000, 150_000, 200_000, 500_000]


def points():
    pts = []
    for w in WAGES:
        capped = min(w, 7_000)
        sdi = round(w * 0.013, 2)
        ui_new = round(capped * 0.034, 2)
        ett = round(capped * 0.001, 2)
        case = {
            'wages': w,
            'age': 40,
            'married': False,
            'children': [],
            'household': {'usState': 'CA'},
        }
        pts.append(F.pt(
            'ca_edd_2026',
            case,
            w,
            {'2100:California state disability insurance (e': sdi, '2200:California unemployment insurance (emplo': ui_new, '3000:California employment training tax (empl': ett},
            edges=[7_000],
            note=f'CA EDD 2026 wages=${w:,}: SDI 1.3%, UI 3.4%/$7k, ETT 0.1%/$7k',
        ))
    return F.number(pts)


run = F.runner(ID, points, raw_name='page.html')
