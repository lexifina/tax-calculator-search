"""United States (Virginia): Individual Income Tax & Age 65+ Deduction (Route 3 official statutes & VA Tax guidance).

Original calculator:
  https://www.individual.tax.virginia.gov/tools/api/BusinessApp/api/v1/calculator/ageDeduction

Official secondary sources (fetched, saved in raw/US_virginia/):
  - raw/US_virginia/vacode_322_03.txt: https://law.lis.virginia.gov/vacode/title58.1/chapter3/section58.1-322.03/
    * Va. Code § 58.1-322.03(1)(b)(v): Standard deduction for taxable years beginning on and after
      January 1, 2025 and before January 1, 2027: $8,750 (single) / $17,500 (married).
    * Va. Code § 58.1-322.03(2)(a)-(b): Personal exemption $930 per person + $800 additional exemption
      for each aged (65+) or blind taxpayer.
    * Va. Code § 58.1-322.03(5)(b): Age deduction of $12,000 per individual born after Jan 1, 1939 who
      has attained age 65, reduced by $1 for every $1 that adjusted federal AGI exceeds $50,000
      (single) or $75,000 (married).
  - raw/US_virginia/vacode_320.txt: https://law.lis.virginia.gov/vacode/title58.1/chapter3/section58.1-320/
    * Rate of tax: 2% on first $3,000; 3% on $3,000-$5,000; 5% on $5,000-$17,000; 5.75% over $17,000.
  - raw/US_virginia/deductions.txt: https://www.tax.virginia.gov/deductions ($8,750 / $17,500 standard deduction).
  - raw/US_virginia/exemptions.txt: https://www.tax.virginia.gov/exemptions ($930 personal / $800 age 65+).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_virginia_2026'
RAW_FILE = os.path.join(F.raw_dir('US_virginia'), 'vacode_322_03.txt')

META = {
    'id': ID,
    'country': 'US',
    'model_year': 2026,
    'tax_year': '2026',
    'tax': 'Virginia Individual Income Tax — Age 65+ Deduction (Va. Code § 58.1-322.03(5))',
    'currency': 'USD',
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'url': 'https://www.individual.tax.virginia.gov/tools/api/BusinessApp/api/v1/calculator/ageDeduction',
    'headings': {
        '1100:@state': 'Virginia income tax [1100]',
    },
    'families': [
        {
            'name': 'single_under65',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'household': {'usState': 'VA'}},
        },
        {
            'name': 'single_65plus',
            'income_key': 'wages',
            'case': {'age': 65, 'married': False, 'children': [], 'household': {'usState': 'VA'}},
        },
        {
            'name': 'married_65_65',
            'income_key': 'wages',
            'case': {'age': 65, 'married': True, 'children': [], 'spouse': {'age': 65, 'wages': 0}, 'household': {'usState': 'VA'}},
        },
        {
            'name': 'married_65_40',
            'income_key': 'wages',
            'case': {'age': 65, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'VA'}},
        },
    ],
    'secondary_source': {
        'route': 3,
        'url': 'https://law.lis.virginia.gov/vacode/title58.1/chapter3/section58.1-322.03/',
        'snapshot': '2025-2026',
        'note': (
            'Code of Virginia §§ 58.1-322.03 & 58.1-320 plus Virginia Tax deductions/exemptions '
            'pages (raw/US_virginia/); 2025-26 rules ($8,750/$17,500 standard deduction, $930/$800 '
            'exemptions, $12,000 age 65+ deduction phased out 1:1 above $50,000 single / $75,000 married).'
        ),
    },
}


def _va_tax(taxable):
    b = max(0, int(taxable))
    num = (
        200 * min(b, 3000)
        + 300 * min(max(0, b - 3000), 2000)
        + 500 * min(max(0, b - 5000), 12000)
        + 575 * max(0, b - 17000)
    )
    return (num + 5000) // 10000


def _compute_va_tax(case):
    wages = int(case.get('wages', 0))
    age = int(case.get('age', 40))
    married = bool(case.get('married', False))
    children = case.get('children') or []
    spouse = case.get('spouse') or {}
    sp_wages = int(spouse.get('wages', 0)) if married else 0
    sp_age = int(spouse.get('age', 40)) if married else 0

    vagi = wages + sp_wages
    std = 17500 if married else 8750
    n_kids = len(children)

    aged_0 = 1 if age >= 65 else 0
    aged_1 = 1 if (married and sp_age >= 65) else 0
    n_aged = aged_0 + aged_1

    phase_limit = 75000 if married else 50000
    age_ded = max(0, 12000 * n_aged - max(0, vagi - phase_limit))

    pool = std + 930 * n_kids
    ex_all = 930 * (2 if married else 1) + 800 * n_aged + age_ded
    return _va_tax(max(0, vagi - pool - ex_all))


def points():
    if not os.path.exists(RAW_FILE):
        raise FileNotFoundError(RAW_FILE)
    cases = [
        # single_under65 (baseline: no age deduction, $8,750 std + $930 exemption)
        ('single_under65', {'age': 40, 'married': False, 'children': [], 'wages': 30000, 'household': {'usState': 'VA'}}),
        ('single_under65', {'age': 40, 'married': False, 'children': [], 'wages': 50000, 'household': {'usState': 'VA'}}),
        ('single_under65', {'age': 40, 'married': False, 'children': [], 'wages': 75000, 'household': {'usState': 'VA'}}),
        ('single_under65', {'age': 40, 'married': False, 'children': [], 'wages': 100000, 'household': {'usState': 'VA'}}),
        # single_65plus ($12,000 age deduction phased out $1:$1 from $50,000 to $62,000)
        ('single_65plus', {'age': 65, 'married': False, 'children': [], 'wages': 30000, 'household': {'usState': 'VA'}}),
        ('single_65plus', {'age': 65, 'married': False, 'children': [], 'wages': 50000, 'household': {'usState': 'VA'}}),
        ('single_65plus', {'age': 65, 'married': False, 'children': [], 'wages': 56000, 'household': {'usState': 'VA'}}),
        ('single_65plus', {'age': 65, 'married': False, 'children': [], 'wages': 62000, 'household': {'usState': 'VA'}}),
        ('single_65plus', {'age': 65, 'married': False, 'children': [], 'wages': 75000, 'household': {'usState': 'VA'}}),
        ('single_65plus', {'age': 65, 'married': False, 'children': [], 'wages': 100000, 'household': {'usState': 'VA'}}),
        # married_65_65 ($24,000 combined age deduction phased out $1:$1 from $75,000 to $99,000)
        ('married_65_65', {'age': 65, 'married': True, 'children': [], 'spouse': {'age': 65, 'wages': 0}, 'wages': 60000, 'household': {'usState': 'VA'}}),
        ('married_65_65', {'age': 65, 'married': True, 'children': [], 'spouse': {'age': 65, 'wages': 0}, 'wages': 80000, 'household': {'usState': 'VA'}}),
        ('married_65_65', {'age': 65, 'married': True, 'children': [], 'spouse': {'age': 65, 'wages': 0}, 'wages': 90000, 'household': {'usState': 'VA'}}),
        ('married_65_65', {'age': 65, 'married': True, 'children': [], 'spouse': {'age': 65, 'wages': 0}, 'wages': 99000, 'household': {'usState': 'VA'}}),
        ('married_65_65', {'age': 65, 'married': True, 'children': [], 'spouse': {'age': 65, 'wages': 0}, 'wages': 110000, 'household': {'usState': 'VA'}}),
        # married_65_40 ($12,000 age deduction phased out $1:$1 from $75,000 to $87,000)
        ('married_65_40', {'age': 65, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'wages': 60000, 'household': {'usState': 'VA'}}),
        ('married_65_40', {'age': 65, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'wages': 80000, 'household': {'usState': 'VA'}}),
        ('married_65_40', {'age': 65, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'wages': 87000, 'household': {'usState': 'VA'}}),
        ('married_65_40', {'age': 65, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'wages': 110000, 'household': {'usState': 'VA'}}),
    ]
    pts = []
    for fam, case in cases:
        tax = _compute_va_tax(case)
        pts.append(F.pt(fam, case, case['wages'], {'1100:@state': tax}))
    return F.number(pts)


run = F.runner('US_virginia', points, raw_name='vacode_322_03.txt')
