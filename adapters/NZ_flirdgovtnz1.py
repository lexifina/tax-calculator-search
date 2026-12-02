"""New Zealand: Inland Revenue (IRD) individual income tax and Independent Earner Tax Credit (IETC), 2026-27 tax year (rates from 1 April 2025).
Kind: official-tables (Route 3 via ird.govt.nz official tax rates and IETC pages).
Headings: OECD 1100 (income tax net of IETC)."""

import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ID = 'NZ_flirdgovtnz1'
META = {
    'id': ID,
    'country': 'NZ',
    'tax': 'Personal income tax',
    'tax_year': '2026',
    'model_year': 2026,
    'url': 'https://www.ird.govt.nz/income-tax/income-tax-for-individuals/how-income-is-taxed/work-out-tax-on-your-yearly-income',
    'kind': 'official-tables',
    'currency': 'NZD',
    'headings': {'1100': 'Individual income tax net of IETC (NZ Income Tax Act 2007 Sch 1 Pt A & ss LC 13-15)'},
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': []}},
        {'name': 'single_parent_1kid', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [10]}},
        {'name': 'pensioner_66', 'income_key': 'pension', 'case': {'age': 66, 'married': False, 'children': []}},
    ],
    'range': [10000, 220000],
    'step': 100,
    'edges': [15600, 24000, 53500, 66000, 70000, 78100, 180000],
    'law_urls': [
        'https://www.ird.govt.nz/income-tax/income-tax-for-individuals/tax-codes-and-tax-rates-for-individuals/tax-rates-for-individuals',
        'https://www.ird.govt.nz/income-tax/income-tax-for-individuals/individual-tax-credits/independent-earner-tax-credit-ietc',
    ],
    'law_keywords': ['15,600', '53,500', '78,100', '180,000', 'IETC', '520'],
    'secondary_source': {
        'route': 3,
        'url': 'https://www.ird.govt.nz/income-tax/income-tax-for-individuals/tax-codes-and-tax-rates-for-individuals/tax-rates-for-individuals',
        'snapshot': '2026-12-01',
        'note': 'Official IRD pages for individual income tax brackets (from 1 April 2025, current 2026-27: 10.5% <=15600, 17.5% <=53500, 30% <=78100, 33% <=180000, 39% >180000) and IETC ($520 for $24000..$66000, abating 13c/$ to $70000; excluded if receiving WFF or NZ Super).',
    },
}

INPUTS = {
    'wages': 'annual taxable wage/salary income (NZD)',
    'pension': 'annual NZ Super / pension income (NZD)',
    'age': 'taxpayer age (65+ with pension excluded from IETC)',
    'children': 'dependent children (Working for Families recipients excluded from IETC)',
}


def _bracket_tax(inc):
    inc = max(0.0, float(inc))
    brackets = [
        (15600.0, 0.105),
        (53500.0, 0.175),
        (78100.0, 0.30),
        (180000.0, 0.33),
        (float('inf'), 0.39),
    ]
    tax = 0.0
    prev = 0.0
    for limit, rate in brackets:
        if inc <= prev:
            break
        slice_amt = min(inc, limit) - prev
        tax += slice_amt * rate
        prev = limit
    return tax


def _ietc(inc, has_children, is_super):
    if has_children or is_super:
        return 0.0
    if inc < 24000.0 or inc > 70000.0:
        return 0.0
    if inc <= 66000.0:
        return 520.0
    return max(0.0, 520.0 - (inc - 66000.0) * 0.13)


def run(case):
    wages = float(case.get('wages') or 0)
    pension = float(case.get('pension') or 0)
    inc = wages + pension
    age = int(case.get('age') or 40)
    children = case.get('children') or []
    is_super = (pension > 0 and age >= 65)
    gross_tax = _bracket_tax(inc)
    credit = _ietc(inc, bool(children), is_super)
    net_tax = max(0.0, gross_tax - credit)
    return {'outputs': {'1100': round(net_tax, 2)}, 'raw_file': 'raw/NZ_flirdgovtnz1/source.txt'}


def snap(x):
    return max(0, int(round(float(x) / 100.0) * 100))
