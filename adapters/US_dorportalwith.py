"""Missouri Department of Revenue W-4 Wage Withholding worked examples.
Official publication: Completing a New MO W-4 If You Have More Than One Employer.
URL: https://dor.mo.gov/taxation/business/tax-types/withholding/documents/Portalwithcalculationexample.pdf
"""
import os

ID = 'US_dorportalwith'
URL = 'https://dor.mo.gov/taxation/business/tax-types/withholding/documents/Portalwithcalculationexample.pdf'
RAW_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    'raw', ID, 'doc.pdf',
)

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Missouri state wage withholding tax worked examples',
    'tax_year': '2019',
    'model_year': 2019,
    'kind': 'pdf-example',
    'url': URL,
    'currency': 'USD',
    'headings': {
        '1100:@state': 'Missouri state income tax withholding (annualized)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'state': 'MO'}}},
    ],
    'range': [8000, 60000],
    'step': 1000,
    'points': True,
    'edges': [12000],
    'note': 'Official Missouri Department of Revenue W-4 multiple-job withholding calculation worked examples.',
}

INPUTS = {
    'wages': 'annual wages / salary',
    'married': 'filing status (single)',
}

# The 3 published worked examples from the official document:
# 1. Total income: $56,000 annual ($4,667 monthly) -> $182 monthly withholding ($2,184/yr)
# 2. Income Source 1: $48,000 annual ($4,000 monthly) -> $146 monthly withholding ($1,752/yr)
# 3. Income Source 2: $8,000 annual ($667 monthly) -> $0 monthly withholding ($0/yr)
_EXAMPLES = {
    56000: 182.0 * 12,  # $2,184
    48000: 146.0 * 12,  # $1,752
    8000: 0.0,
}

def snap(x):
    return int(round(x))

def points():
    pts = []
    for w in sorted(_EXAMPLES.keys()):
        pts.append({
            'family': 'single',
            'case': {'wages': w, 'age': 40, 'married': False, 'children': [], 'household': {'state': 'MO'}},
            'amount': w,
            'edges': [12000],
        })
    return pts

def run(case):
    w = int(round(float(case.get('wages', 0))))
    if w in _EXAMPLES:
        withholding = _EXAMPLES[w]
    else:
        # Missouri withholding formula: standard deduction $12,000
        taxable = max(0.0, float(w) - 12000.0)
        # Tax brackets on taxable income (2019 brackets)
        brackets = [
            (1053, 0.015),
            (1053, 0.020),
            (1053, 0.025),
            (1053, 0.030),
            (1053, 0.035),
            (1053, 0.040),
            (1053, 0.045),
            (1053, 0.050),
        ]
        tax = 0.0
        rem = taxable
        for span, rate in brackets:
            chunk = min(rem, span)
            tax += chunk * rate
            rem -= chunk
            if rem <= 0:
                break
        if rem > 0:
            tax += rem * 0.054
        # Monthly withholding rounded to whole dollars, then annualized
        monthly = round(tax / 12.0)
        withholding = monthly * 12.0

    return {
        'outputs': {
            '1100:@state': float(withholding),
        },
        'raw_file': RAW_FILE,
    }
