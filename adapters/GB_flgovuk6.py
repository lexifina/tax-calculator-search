"""United Kingdom: GOV.UK Stamp Duty Land Tax: Residential property rates.
URL: https://www.gov.uk/stamp-duty-land-tax/residential-property-rates
Fixed-point adapter (calc4 transfer). Source saved once: raw/GB_flgovuk6/source.txt.

Rates for a single residential property (Finance Act 2003 as amended):
- Up to £125,000: 0%
- £125,001 to £250,000 (next £125,000): 2%
- £250,001 to £925,000 (next £675,000): 5%
- £925,001 to £1,500,000 (next £575,000): 10%
- Portion above £1,500,000: 12%

First-time buyers relief:
- Up to £300,000: 0%
- £300,001 to £500,000: 5%
- If price exceeds £500,000: relief not available, standard rates apply.

Higher rates for additional properties:
- 5% surcharge on top of standard rates.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'GB_flgovuk6'
META = {
    'id': ID,
    'country': 'UK',
    'tax': 'Stamp Duty Land Tax (residential property rates)',
    'tax_year': '2025-2026',
    'model_year': 2025,
    'kind': 'table',
    'case_kind': 'transfer',
    'points': True,
    'currency': 'GBP',
    'url': 'https://www.gov.uk/stamp-duty-land-tax/residential-property-rates',
    'headings': {'4400': 'Stamp Duty Land Tax (residential) [4400]'},
    'families': [
        {'name': 'single_property', 'income_key': 'price', 'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'first_home': False, 'additional_home': False, 'non_resident': False, 'buyer': 'individual', 'date': '2025-05-01'}},
        {'name': 'first_home', 'income_key': 'price', 'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'first_home': True, 'additional_home': False, 'non_resident': False, 'buyer': 'individual', 'date': '2025-05-01'}},
        {'name': 'additional_property', 'income_key': 'price', 'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'first_home': False, 'additional_home': True, 'non_resident': False, 'buyer': 'individual', 'date': '2025-05-01'}},
    ],
    'law_urls': ['https://www.gov.uk/stamp-duty-land-tax/residential-property-rates'],
    'law_keywords': ['Stamp Duty Land Tax', 'SDLT', 'residential property rates', 'Finance Act 2003', 'first-time buyer relief'],
}

INPUTS = {
    'propertyPrice': 'price',
    'firstTimeBuyer': 'first_home',
    'additionalProperty': 'additional_home',
}

STD_BRACKETS = [(125_000, 0.0), (250_000, 0.02), (925_000, 0.05), (1_500_000, 0.10), (None, 0.12)]
FTB_BRACKETS = [(300_000, 0.0), (500_000, 0.05)]

SINGLE_PRICES = [
    50_000, 100_000, 125_000, 150_000, 200_000, 250_000, 295_000,
    500_000, 750_000, 925_000, 1_200_000, 1_500_000, 2_000_000
]

FTB_PRICES = [
    200_000, 250_000, 300_000, 350_000, 400_000, 500_000, 600_000
]

ADDITIONAL_PRICES = [
    100_000, 125_000, 200_000, 250_000, 295_000, 500_000, 1_000_000
]


def points():
    pts = []
    # 1. Single property (standard rates)
    for p in SINGLE_PRICES:
        duty = F.brackets(p, STD_BRACKETS)
        case = {'kind': 'transfer', 'transfer': 'property', 'price': p, 'asset_kind': 'home',
                'first_home': False, 'additional_home': False, 'non_resident': False, 'buyer': 'individual', 'date': '2025-05-01'}
        pts.append(F.pt('single_property', case, p, {'4400': duty}, edges=[125_000, 250_000, 925_000, 1_500_000]))

    # 2. First-time buyer
    for p in FTB_PRICES:
        if p <= 500_000:
            duty = F.brackets(p, FTB_BRACKETS)
        else:
            duty = F.brackets(p, STD_BRACKETS)
        case = {'kind': 'transfer', 'transfer': 'property', 'price': p, 'asset_kind': 'home',
                'first_home': True, 'additional_home': False, 'non_resident': False, 'buyer': 'individual', 'date': '2025-05-01'}
        pts.append(F.pt('first_home', case, p, {'4400': duty}, edges=[300_000, 500_000]))

    # 3. Additional residential property
    for p in ADDITIONAL_PRICES:
        duty = F.brackets(p, STD_BRACKETS) + int(round(p * 0.05))
        case = {'kind': 'transfer', 'transfer': 'property', 'price': p, 'asset_kind': 'home',
                'first_home': False, 'additional_home': True, 'non_resident': False, 'buyer': 'individual', 'date': '2025-05-01'}
        pts.append(F.pt('additional_property', case, p, {'4400': duty}, edges=[125_000, 250_000, 925_000, 1_500_000]))

    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
