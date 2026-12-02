"""United Kingdom: GOV.UK Stamp Duty Land Tax: Non-residential and mixed land and property rates.
URL (updated slug): https://www.gov.uk/stamp-duty-land-tax/nonresidential-and-mixed-rates
(Registry URL https://www.gov.uk/stamp-duty-land-tax/non-residential-and-mixed-rates redirects to /stamp-duty-land-tax.)
Fixed-point adapter (b23, 30 Nov 2026). Source saved once: raw/GB_flgovuk7/source.txt.

Freehold sales and transfers (and lease premium):
- Up to £150,000: 0%
- £150,001 to £250,000 (next £100,000): 2%
- Above £250,000: 5%
Worked example on page: £275,000 -> £0 + £2,000 + £1,250 = £3,250.

New leasehold rent Net Present Value (NPV) sits in extra_points() because transfer case lacks lease NPV input:
- £0 to £150,000: 0%
- £150,001 to £5,000,000: 1%
- Above £5,000,000: 2%
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'GB_flgovuk7'
META = {
    'id': ID,
    'country': 'UK',
    'tax': 'Stamp Duty Land Tax (non-residential and mixed property rates)',
    'tax_year': '2025-2026',
    'model_year': 2025,
    'kind': 'table',
    'case_kind': 'transfer',
    'points': True,
    'currency': 'GBP',
    'url': 'https://www.gov.uk/stamp-duty-land-tax/nonresidential-and-mixed-rates',
    'headings': {'4400': 'Stamp duty land tax (non-residential) [4400]'},
    'families': [
        {
            'name': 'non_residential_freehold',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'land',
                'buyer': 'individual',
                'date': '2025-05-01',
            },
        },
    ],
    'extra_inputs': {
        'leaseNpv': 'Net present value of annual rent over a new non-residential or mixed leasehold',
    },
    'note': 'Freehold/lease-premium non-residential SDLT table + £275k worked example; leasehold rent NPV in extra_points().',
}

INPUTS = {'propertyPrice': 'price'}

FREEHOLD_BRACKETS = [(150_000, 0.0), (250_000, 0.02), (None, 0.05)]
NPV_BRACKETS = [(150_000, 0.0), (5_000_000, 0.01), (None, 0.02)]

FREEHOLD_PRICES = [
    50_000, 100_000, 150_000, 155_000, 200_000, 250_000,
    255_000, 275_000, 300_000, 500_000, 1_000_000, 2_000_000, 5_000_000,
]

NPV_VALUES = [100_000, 150_000, 200_000, 1_000_000, 5_000_000, 6_000_000]


def points():
    pts = []
    for p in FREEHOLD_PRICES:
        duty = F.brackets(p, FREEHOLD_BRACKETS)
        case = {
            'kind': 'transfer',
            'transfer': 'property',
            'asset_kind': 'land',
            'price': p,
            'buyer': 'individual',
            'date': '2025-05-01',
        }
        pts.append(F.pt('non_residential_freehold', case, p, {'4400': duty}, edges=[150_000, 250_000]))
    return F.number(pts)


def extra_points():
    pts = []
    for npv in NPV_VALUES:
        duty = F.brackets(npv, NPV_BRACKETS)
        case = {
            'kind': 'transfer',
            'transfer': 'property',
            'asset_kind': 'land',
            'price': 0,
            'extra': {'leaseNpv': npv},
            'buyer': 'individual',
            'date': '2025-05-01',
        }
        pts.append(F.pt('non_residential_lease_npv', case, npv, {'4400': duty}))
    return pts


run = F.runner(ID, points, raw_name='source.txt')
