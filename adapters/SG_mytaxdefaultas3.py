"""Singapore: IRAS s.45 Withholding Tax on payments to non-residents (Route 3 official tables).

Original calculator:
  https://mytax.iras.gov.sg/ESVWeb/default.aspx?target=MS45TaxTreatyCalculator
  (Mobile/ESVWeb counterpart of S45TaxTreatyCalculator - S45 Double Taxation Relief Tax Rate Calculator)

Official IRAS WHT rates (cached in raw/SG_mytaxdefaultas3/wht_rates.txt):
  https://www.iras.gov.sg/taxes/withholding-tax/basics-of-withholding-tax/types-of-payment-and-withholding-tax-rates
  (Last updated 18 November 2025):
  - Interest, commissions, fees in connection with any loan or indebtedness: 15%
  - Royalties or other payments for use of movable property / scientific, technical, industrial or commercial knowledge: 10%
  - Technical assistance & service fees / Management fees (operations carried on in Singapore):
    Prevailing Corporate Income Tax rate (17% for non-resident company; 24% for non-resident individual)
  - Dividends: 0% (one-tier corporate tax system)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'SG_mytaxdefaultas3'

META = {
    'id': ID,
    'country': 'SG',
    'tax': 'Withholding tax on payments to non-residents (s.45)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'company',
    'points': True,
    'currency': 'SGD',
    'url': 'https://mytax.iras.gov.sg/ESVWeb/default.aspx?target=MS45TaxTreatyCalculator',
    'headings': {
        '1200': 'Withholding tax on payments to non-resident company (SGD)',
        '1100': 'Withholding tax on payments to non-resident individual (SGD)',
    },
    'families': [
        {'name': 'interest_to_company', 'income_key': 'company.paymentsAbroad[0].amount', 'case': {'kind': 'company', 'profit': 0, 'company': {'paymentsAbroad': [{'kind': 'interest', 'amount': 0, 'toCompany': True}]}}},
        {'name': 'royalty_to_company', 'income_key': 'company.paymentsAbroad[0].amount', 'case': {'kind': 'company', 'profit': 0, 'company': {'paymentsAbroad': [{'kind': 'royalty', 'amount': 0, 'toCompany': True}]}}},
        {'name': 'services_to_company', 'income_key': 'company.paymentsAbroad[0].amount', 'case': {'kind': 'company', 'profit': 0, 'company': {'paymentsAbroad': [{'kind': 'services', 'amount': 0, 'toCompany': True}]}}},
        {'name': 'services_to_indiv', 'income_key': 'company.paymentsAbroad[0].amount', 'case': {'kind': 'company', 'profit': 0, 'company': {'paymentsAbroad': [{'kind': 'services', 'amount': 0, 'toCompany': False}]}}},
        {'name': 'dividend_to_company', 'income_key': 'company.paymentsAbroad[0].amount', 'case': {'kind': 'company', 'profit': 0, 'company': {'paymentsAbroad': [{'kind': 'dividend', 'amount': 0, 'toCompany': True}]}}},
    ],
    'secondary_source': {
        'route': 3,
        'url': 'https://www.iras.gov.sg/taxes/withholding-tax/basics-of-withholding-tax/types-of-payment-and-withholding-tax-rates',
        'snapshot': '2025-11-18',
        'note': 'Official IRAS s.45 withholding tax rate table (interest 15%, royalty 10%, technical/management services 17% company / 24% individual, dividends 0%); MS45TaxTreatyCalculator is the mobile counterpart of S45TaxTreatyCalculator.',
    },
}

INPUTS = {
    'payment amount (SGD)': 'company.paymentsAbroad[0].amount',
    'payment kind': 'company.paymentsAbroad[0].kind',
    'recipient is company': 'company.paymentsAbroad[0].toCompany',
}

RATES = {
    ('interest', True): (0.15, '1200'),
    ('royalty', True): (0.10, '1200'),
    ('services', True): (0.17, '1200'),
    ('services', False): (0.24, '1100'),
    ('dividend', True): (0.00, '1200'),
}


def snap(x):
    return round(x, 2)


def points():
    pts = []
    specs = [
        ('interest_to_company', 'interest', True),
        ('royalty_to_company', 'royalty', True),
        ('services_to_company', 'services', True),
        ('services_to_indiv', 'services', False),
        ('dividend_to_company', 'dividend', True),
    ]
    for fam, pk, tc in specs:
        rate, head = RATES[(pk, tc)]
        for amt in (10_000, 50_000, 200_000, 1_000_000):
            c = {'kind': 'company', 'profit': 0, 'company': {'paymentsAbroad': [{'kind': pk, 'amount': amt, 'toCompany': tc}]}}
            pts.append(F.pt(fam, c, amt, {head: round(amt * rate, 2)}, []))
    return F.number(pts)


run = F.runner(ID, points, raw_name='wht_rates.txt')
