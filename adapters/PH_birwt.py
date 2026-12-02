"""Philippines: BIR Withholding Tax Calculator (compensation) (Route 2 archive-js).
Original URL: https://web-services.bir.gov.ph/tax_calculator/wt_calculator.html
copy (same digest revisited 2026-02-02):
  - https://web-services.bir.gov.ph/tax_calculator/wt_calculator.html
  - https://web-services.bir.gov.ph/tax_calculator/wt_calculator.js

Ported from wt_calculator.js getAnnual() (2023+ TRAIN Act graduated schedule, current in 2026):
  - [0, 250,000): 0
  - [250,000, 400,000): (taxable - 250,000) * 0.15
  - [400,000, 800,000): (taxable - 400,000) * 0.20 + 22,500
  - [800,000, 2,000,000): (taxable - 800,000) * 0.25 + 102,500
  - [2,000,000, 8,000,000): (taxable - 2,000,000) * 0.30 + 402,500
  - [8,000,000, inf): (taxable - 8,000,000) * 0.35 + 2,202,500

Mapping note: wt_calculator.js does not compute SSS/PhilHealth/Pag-IBIG contributions internally;
sssGsisPagibigNt is a manual form input (and ignored in annual mode where getPayrollPeriod() < 4).
Thus passing wages directly with sssGsisPagibigNt=0 leaves any model employeeSocial [2100] deduction
unmapped (same mapping-gap convention as CH_estv / FR_fltravailgou3).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ID = 'PH_birwt'
URL = 'https://web-services.bir.gov.ph/tax_calculator/wt_calculator.html'
ARCHIVE_URL = 'https://web-services.bir.gov.ph/tax_calculator/wt_calculator.js'

META = {
    'id': ID,
    'country': 'PH',
    'tax': 'BIR Withholding Tax Calculator (compensation)',
    'tax_year': '2026 (2023+ TRAIN schedule)',
    'model_year': 2026,
    'url': URL,
    'kind': 'js-app',
    'case_kind': 'household',
    'currency': 'PHP',
    'headings': {
        '1100:incomeTax': 'Annual withholding tax on compensation (getAnnual, PHP)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 35, 'married': False, 'children': []}},
    ],
    'range': [100000, 10000000],
    'step': 1,
    'edges': [250000, 400000, 800000, 2000000, 8000000],
    'secondary_source': {
        'route': 2,
        'url': ARCHIVE_URL,
        'snapshot': '2024-09-08 (revisited 2026-02-02)',
        'note': 'Ported client-side JS getAnnual() TRAIN graduated schedule from a copy of wt_calculator.js (same SHA-1 digest revisited 2026-02-02).',
    },
    'note': 'wt_calculator.js requires manual sssGsisPagibigNt input (0 mapped here); model deducts mandatory employeeSocial [2100] from wages before applying the same TRAIN table.',
}

INPUTS = {'annual taxable compensation (basicSalary, PHP)': 'wages'}


def get_annual(taxable_comp: float) -> float:
    x = float(taxable_comp)
    if x >= 8000000:
        return (x - 8000000) * 0.35 + 2202500
    if x >= 2000000:
        return (x - 2000000) * 0.30 + 402500
    if x >= 800000:
        return (x - 800000) * 0.25 + 102500
    if x >= 400000:
        return (x - 400000) * 0.20 + 22500
    if x >= 250000:
        return (x - 250000) * 0.15
    return 0.0


def run(case: dict) -> dict:
    wages = float(case.get('wages', 0) or 0)
    tax = get_annual(wages)
    return {
        'outputs': {'1100:incomeTax': round(tax, 2)},
        'raw_file': 'raw/PH_birwt/wt_calculator.js',
    }


def snap(x):
    return round(float(x), 2)
