"""United States (Virginia): Form 760 Individual Income Tax & Spouse Tax Adjustment (Route 3 official statutes).

Original calculator:
  https://www.tax.virginia.gov/spouse-tax-adjustment
  (redirects to https://www.individual.tax.virginia.gov/spouse-tax-adjustment)

Official statutory source (Code of Virginia, Title 58.1, Chapter 3, Article 2, held in
US/ and cached in raw/US_taxspousetax/va_statutes_excerpt.txt):
  - Va. Code § 58.1-320: Rate of tax: 2% up to $3,000; 3% on $3,000-$5,000; 5% on $5,000-$17,000;
    5.75% in excess of $17,000.
  - Va. Code § 58.1-321(A): Filing threshold / no tax if Virginia AGI plus § 58.1-322.03(5) age
    deduction is less than $11,950 (single) or $23,900 (married).
  - Va. Code § 58.1-322.03(1)(b)(v): Standard deduction for taxable years beginning on and after
    January 1, 2025, and before January 1, 2027: $8,750 (single) / $17,500 (married).
  - Va. Code § 58.1-322.03(2)(a)-(b): Personal exemption $930 each (taxpayer, spouse, dependents);
    additional $800 each if age 65+ or blind.
  - Va. Code § 58.1-322.03(5)(b): Age 65+ deduction $12,000 (born after Jan 1, 1939), reduced $1
    for each $1 by which adjusted federal AGI exceeds $50,000 (single) or $75,000 (married).
  - Va. Code § 58.1-324(B)(2): Spouses filing a joint federal return may elect separate taxes on
    their separate Virginia taxable incomes (Spouse Tax Adjustment): each spouse takes own income
    and own personal/aged/blind/age exemptions, and shared standard deduction and dependent
    exemptions are allocated between spouses to minimize combined tax.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_taxspousetax'
RAW_FILE = os.path.join(F.raw_dir(ID), 'va_statutes_excerpt.txt')

META = {
    'id': ID,
    'country': 'US',
    'model_year': 2026,
    'tax_year': '2026',
    'tax': 'Virginia individual income tax and Spouse Tax Adjustment (§ 58.1-324 B 2)',
    'currency': 'USD',
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'families': [
        {
            'name': 'single',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'household': {'usState': 'VA'}},
        },
        {
            'name': 'married_joint_split',
            'income_key': 'wages',
            'case': {'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 30000}, 'household': {'usState': 'VA'}},
        },
        {
            'name': 'married_2c',
            'income_key': 'wages',
            'case': {'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 45000}, 'household': {'usState': 'VA'}},
        },
        {
            'name': 'senior_68',
            'income_key': 'wages',
            'case': {'age': 68, 'married': False, 'children': [], 'household': {'usState': 'VA'}},
        },
    ],
    'headings': {
        '1100:@state': 'Virginia individual income tax [1100:@state] (Va. Code §§ 58.1-320, 58.1-324 B 2)',
    },
    'source_url': 'https://law.lis.virginia.gov/vacode/title58.1/chapter3/section58.1-324/',
    'secondary_source': {
        'route': 3,
        'url': 'https://law.lis.virginia.gov/vacode/title58.1/chapter3/section58.1-324/',
        'snapshot': '2026-11-27',
        'note': (
            'Code of Virginia §§ 58.1-320, 58.1-321, 58.1-322.03, 58.1-324(B)(2) held locally in '
            'US/ and raw/US_taxspousetax/va_statutes_excerpt.txt. '
            'Original tax.virginia.gov spouse-tax-adjustment JS bundle refused.'
        ),
    },
    'notes': (
        '2026 VA standard deduction $8,750 single / $17,500 married (§ 58.1-322.03(1)(b)(v)); '
        '$930 personal/dependent exemption; $800 aged 65+; $12,000 age 65+ deduction phased out '
        'above $50k/$75k (§ 58.1-322.03(5)(b)); § 58.1-324(B)(2) separate-tax election minimizes '
        'combined tax by allocating shared deductions/dependent exemptions.'
    ),
}


def _va_tax(taxable):
    b = max(0, int(taxable))
    num = (
        200 * min(b, 3000)
        + 300 * min(max(0, b - 3000), 2000)
        + 500 * min(max(0, b - 5000), 12000)
        + 575 * max(0, b - 17000)
    )
    # halfUp division by 10000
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

    exempt_thresh = 23900 if married else 11950
    if vagi + age_ded < exempt_thresh:
        return 0

    pool = std + 930 * n_kids
    if not married:
        ex0 = 930 + 800 * aged_0 + age_ded
        taxable = max(0, vagi - pool - ex0)
        return _va_tax(taxable)

    # Joint vs § 58.1-324(B)(2) separate calculation
    ex_all = 930 * 2 + 800 * n_aged + age_ded
    joint_tax = _va_tax(max(0, vagi - pool - ex_all))

    ex0 = 930 + 800 * aged_0 + (age_ded // n_aged if (n_aged > 0 and aged_0) else 0)
    ex1 = 930 + 800 * aged_1 + (age_ded // n_aged if (n_aged > 0 and aged_1) else 0)
    t0 = wages - ex0
    t1 = sp_wages - ex1
    hi = max(t0, t1)
    lo = min(t0, t1)
    first = min(pool, hi - lo)
    left = pool - first
    a = hi - first - (left - left // 2)
    b = lo - left // 2
    sep_tax = _va_tax(a) + _va_tax(b)

    return min(joint_tax, sep_tax)


def points():
    if not os.path.exists(RAW_FILE):
        raise FileNotFoundError(RAW_FILE)
    cases = [
        # single (wages >= 20000 so federal EITC = 0)
        ('single', {'wages': 20000, 'age': 40, 'married': False, 'children': [], 'household': {'usState': 'VA'}}),
        ('single', {'wages': 30000, 'age': 40, 'married': False, 'children': [], 'household': {'usState': 'VA'}}),
        ('single', {'wages': 50000, 'age': 40, 'married': False, 'children': [], 'household': {'usState': 'VA'}}),
        ('single', {'wages': 100000, 'age': 40, 'married': False, 'children': [], 'household': {'usState': 'VA'}}),
        # married_joint_split (spouse wages = 30000; § 58.1-324 B 2 Spouse Tax Adjustment)
        ('married_joint_split', {'wages': 15000, 'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 30000}, 'household': {'usState': 'VA'}}),
        ('married_joint_split', {'wages': 25000, 'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 30000}, 'household': {'usState': 'VA'}}),
        ('married_joint_split', {'wages': 40000, 'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 30000}, 'household': {'usState': 'VA'}}),
        ('married_joint_split', {'wages': 75000, 'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 30000}, 'household': {'usState': 'VA'}}),
        ('married_joint_split', {'wages': 120000, 'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 30000}, 'household': {'usState': 'VA'}}),
        # married_2c (spouse wages = 45000; combined >= 70000 so EITC = 0)
        ('married_2c', {'wages': 25000, 'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 45000}, 'household': {'usState': 'VA'}}),
        ('married_2c', {'wages': 45000, 'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 45000}, 'household': {'usState': 'VA'}}),
        ('married_2c', {'wages': 75000, 'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 45000}, 'household': {'usState': 'VA'}}),
        ('married_2c', {'wages': 120000, 'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 45000}, 'household': {'usState': 'VA'}}),
        # senior_68 (age 68: $12,000 age deduction phased out above $50,000)
        ('senior_68', {'wages': 18000, 'age': 68, 'married': False, 'children': [], 'household': {'usState': 'VA'}}),
        ('senior_68', {'wages': 30000, 'age': 68, 'married': False, 'children': [], 'household': {'usState': 'VA'}}),
        ('senior_68', {'wages': 55000, 'age': 68, 'married': False, 'children': [], 'household': {'usState': 'VA'}}),
        ('senior_68', {'wages': 80000, 'age': 68, 'married': False, 'children': [], 'household': {'usState': 'VA'}}),
    ]
    pts = []
    for fam, case in cases:
        tax = _compute_va_tax(case)
        pts.append(F.pt(fam, case, case['wages'], {'1100:@state': tax}))
    return F.number(pts)


run = F.runner(ID, points, raw_name='va_statutes_excerpt.txt')
