"""Singapore IRAS 'Sample Income Tax calculations' (YA 2026 / 2025 income).
URL: https://www.iras.gov.sg/taxes/individual-income-tax/basics-of-individual-income-tax/tax-residency-and-tax-rates/sample-income-tax-calculations
Source saved once: raw/SG_irassampleinc/source.txt.

Four published YA 2026 worked examples:
- Example 1 (resident, age 35, married, 1 newborn child, employment $50,000, donations $250, Parenthood Tax Rebate $5,000): net tax $0 (tax $366.25 offset by PTR) -> extra_points()
- Example 2 (resident, age 64, employment $250,000, donations $250): net tax $27,629 -> extra_points()
- Example 3 (non-resident, age 26, employment $21,000, 15% flat rate): net tax $3,150 -> points()
- Example 4 (non-resident, age 39, director's fees $85,000, 24% flat rate): net tax $20,400 -> extra_points()
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'SG_irassampleinc'
META = {
    'id': ID,
    'country': 'SG',
    'tax': 'individual income tax',
    'tax_year': 'YA 2026 (2025 income)',
    'model_year': 2025,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'SGD',
    'url': 'https://www.iras.gov.sg/taxes/individual-income-tax/basics-of-individual-income-tax/tax-residency-and-tax-rates/sample-income-tax-calculations',
    'headings': {'1100': 'income tax'},
    'families': [
        {
            'name': 'non_resident_employee',
            'income_key': 'wages',
            'case': {'age': 26, 'married': False, 'children': [], 'non_resident': True},
        },
    ],
    'extra_inputs': {
        'donations': 'approved charitable donations ($250 deducted in Examples 1 and 2)',
        'parenthood_tax_rebate': 'Parenthood Tax Rebate ($5,000 eligibility in Example 1)',
        'director_fees': "non-resident director's fees taxed at 24% (Example 4)",
    },
    'note': 'IRAS YA 2026 worked examples: Example 3 (non-resident salary) in points(); Examples 1, 2, 4 in extra_points().',
}

INPUTS = {
    'employment income': 'wages',
    'tax residency': 'non_resident',
}


def points():
    return F.number([
        F.pt(
            'non_resident_employee',
            {'age': 26, 'married': False, 'children': [], 'non_resident': True, 'wages': 21000},
            21000,
            {'1100': 3150.0},
            note='Example 3: 26yo non-resident salary $21,000 at 15% flat rate',
        ),
    ])


def extra_points():
    return [
        F.pt(
            'resident_married_child_ptr',
            {'age': 35, 'married': True, 'children': [{'age': 0}], 'wages': 50000, 'extra': {'donations': 250, 'parenthood_tax_rebate': 5000}},
            50000,
            {'1100': 0.0},
            note='Example 1: 35yo married with newborn, $50,000 wages, $250 donations, $5,000 PTR ($366.25 tax offset to $0)',
        ),
        F.pt(
            'resident_age64_donations',
            {'age': 64, 'married': False, 'children': [], 'wages': 250000, 'extra': {'donations': 250}},
            250000,
            {'1100': 27629.0},
            note='Example 2: 64yo resident, $250,000 wages, $250 donations -> $234,100 chargeable income -> $27,629 tax',
        ),
        F.pt(
            'non_resident_director_fees',
            {'age': 39, 'married': False, 'children': [], 'non_resident': True, 'wages': 0, 'extra': {'director_fees': 85000}},
            85000,
            {'1100': 20400.0},
            note="Example 4: 39yo non-resident, $85,000 director's fees at 24%",
        ),
    ]


run = F.runner(ID, points)


def snap(x):
    return round(x, 2)
