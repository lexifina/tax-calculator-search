"""Canada (British Columbia): Property Transfer Tax general and further 2% residential rates (fixed-point adapter).

Official BC Government page (raw/CA_bcpropertyt/source.txt, last updated December 3, 2025, current 2026 rates):
  https://www2.gov.bc.ca/gov/content/taxes/property-taxes/property-transfer-tax#tax-rates

General property transfer tax (all taxable transactions):
  - 1% of the fair market value up to and including $200,000
  - 2% of the portion of fair market value greater than $200,000 and up to and including $2,000,000
  - 3% of the portion of fair market value greater than $2,000,000

Further 2% on residential property over $3,000,000:
  - Additional 2% on the portion of residential fair market value greater than $3,000,000
    (total 5% on residential portion > $3,000,000).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CA_bcpropertyt'
URL = 'https://www2.gov.bc.ca/gov/content/taxes/property-taxes/property-transfer-tax#tax-rates'

META = {
    'id': ID,
    'country': 'CA',
    'tax': 'British Columbia Property Transfer Tax',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'transfer',
    'points': True,
    'currency': 'CAD',
    'url': URL,
    'headings': {'4400': 'British Columbia property transfer tax, CAD'},
    'families': [
        {
            'name': 'bc_residential',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
                'region': 'BC',
            },
        },
        {
            'name': 'bc_nonresidential',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'commercial',
                'region': 'BC',
            },
        },
    ],
    'law_urls': ['https://www.bclaws.gov.bc.ca/civix/document/id/complete/statreg/96378_01'],
    'law_keywords': ['Property Transfer Tax Act', 'British Columbia', 'fair market value'],
}

INPUTS = {
    'Fair market value (CAD)': 'price',
    'Property class (home vs commercial)': 'asset_kind',
    'Province': 'region (BC)',
}

GENERAL_BRACKETS = [
    (200_000, 0.01),
    (2_000_000, 0.02),
    (None, 0.03),
]

RESIDENTIAL_BRACKETS = [
    (200_000, 0.01),
    (2_000_000, 0.02),
    (3_000_000, 0.03),
    (None, 0.05),
]

PRICES = [
    50_000,
    100_000,
    200_000,
    250_000,
    500_000,
    1_000_000,
    2_000_000,
    2_500_000,
    3_000_000,
    3_500_000,
    5_000_000,
    6_000_000,
]


def points():
    out = []
    for p in PRICES:
        c_res = {
            'kind': 'transfer',
            'transfer': 'property',
            'asset_kind': 'home',
            'region': 'BC',
            'price': p,
        }
        out.append(F.pt('bc_residential', c_res, p,
                        {'4400': F.brackets(p, RESIDENTIAL_BRACKETS)},
                        edges=[200_000, 2_000_000, 3_000_000]))
    for p in PRICES:
        c_com = {
            'kind': 'transfer',
            'transfer': 'property',
            'asset_kind': 'commercial',
            'region': 'BC',
            'price': p,
        }
        out.append(F.pt('bc_nonresidential', c_com, p,
                        {'4400': F.brackets(p, GENERAL_BRACKETS)},
                        edges=[200_000, 2_000_000]))
    return F.number(out)


run = F.runner(ID, points, raw_name='source.txt')
