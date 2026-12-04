"""Scotland (UK): LBTT residential and first-time buyer relief (SSI 2015/126 Schedule Table A + SSI 2018/221 Schedule 4A).
Original URL (404 on revenue.scot): https://www.revenue.scot/land-buildings-transaction-tax/guidance/lbtt-legislation-guidance/worked-examples/first-time-buyer
Official alternative URLs:
  https://www.legislation.gov.uk/ssi/2018/221/made (LBTT (First-Time Buyer Relief) (Scotland) Order 2018: first £175,000 at 0 %)
  https://www.legislation.gov.uk/ssi/2015/126/schedule/made (LBTT (Tax Rates and Tax Bands) (Scotland) Order 2015, Table A Residential)
  https://www.gov.scot/policies/taxes/land-and-buildings-transaction-tax/ (Scottish Budget 2026-27 confirms LBTT rates and bands unchanged)
Fixed-point adapter (b01, 2026-11-30). Source saved in raw/GB_revenuefirsttime/ and raw/GB_revenuefirsttime_alt/.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'GB_revenuefirsttime_2026'
META = {
    'id': ID,
    'country': 'UK',
    'tax': 'Land and Buildings Transaction Tax (Scotland) - Residential and First-Time Buyer Relief',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'transfer',
    'points': True,
    'currency': 'GBP',
    'url': 'https://revenue.scot/taxes/land-buildings-transaction-tax/residential-property',
    'headings': {'4400': 'Land and Buildings Transaction Tax (LBTT), GBP'},
    'families': [
        {
            'name': 'ftb_residential',
            'income_key': 'price',
            'case': {
                'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home',
                'buyer': 'individual', 'region': 'scotland',
                'first_home': True, 'additional_home': False,
            },
        },
        {
            'name': 'standard_residential',
            'income_key': 'price',
            'case': {
                'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home',
                'buyer': 'individual', 'region': 'scotland',
                'first_home': False, 'additional_home': False,
            },
        },
    ],
    'law_urls': [
        'https://www.legislation.gov.uk/ssi/2018/221/made',
        'https://www.legislation.gov.uk/ssi/2015/126/schedule/made',
        'https://www.gov.scot/policies/taxes/land-and-buildings-transaction-tax/',
    ],
}
INPUTS = {'purchase price': 'price'}

# SSI 2015/126 Schedule Table A: Residential
STD_BANDS = [(145_000, 0.00), (250_000, 0.02), (325_000, 0.05), (750_000, 0.10), (None, 0.12)]
# SSI 2018/221 Schedule 4A para 3: tax not chargeable in respect of the first £175,000
FTB_BANDS = [(175_000, 0.00), (250_000, 0.02), (325_000, 0.05), (750_000, 0.10), (None, 0.12)]

PRICES = [100_000, 145_000, 150_000, 175_000, 200_000, 250_000, 300_000, 325_000, 500_000, 750_000, 1_000_000]


def points():
    out = []
    for p in PRICES:
        out.append(F.pt(
            'ftb_residential',
            {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'buyer': 'individual',
             'region': 'scotland', 'first_home': True, 'additional_home': False, 'price': p},
            p, {'4400': F.brackets(p, FTB_BANDS)}, [175_000, 250_000, 325_000, 750_000],
        ))
        out.append(F.pt(
            'standard_residential',
            {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'buyer': 'individual',
             'region': 'scotland', 'first_home': False, 'additional_home': False, 'price': p},
            p, {'4400': F.brackets(p, STD_BANDS)}, [145_000, 250_000, 325_000, 750_000],
        ))
    return F.number(out)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
