"""Australia (South Australia): RevenueSA General Land Tax Rates (Route 3 official tables).
Original calculator:
  https://www.revenuesa.sa.gov.au/landtax/calculate-land-tax/2024-25-general-land-tax-rates-calculator
Official RevenueSA rates page (cached in raw/AU_sa/rates.txt):
  - https://www.revenuesa.sa.gov.au/landtax/rates-and-thresholds
  2026-27 General Rates (Total Taxable Site Value):
    <= $936,000: Nil
    $936,001 - $1,504,000: $0.50 per $100 or part of $100 above $936,000
    $1,504,001 - $2,188,000: $2,840 + $1.00 per $100 or part of $100 above $1,504,000
    $2,188,001 - $3,504,000: $9,680 + $2.00 per $100 or part of $100 above $2,188,000
    > $3,504,000: $36,000 + $2.40 per $100 or part of $100 above $3,504,000
Fixed-point adapter: AU KEPT model only models NSW land tax, not South Australia land tax.
points() is empty and extra_points() records the official 2026-27 RevenueSA general land tax schedule.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AU_sa'

META = {
    'id': ID,
    'country': 'AU',
    'tax': 'South Australia General Land Tax',
    'tax_year': '2026-27',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'AUD',
    'url': 'https://www.revenuesa.sa.gov.au/landtax/calculate-land-tax/2024-25-general-land-tax-rates-calculator',
    'headings': {'4100': 'South Australia general land tax (AUD)'},
    'families': [
        {'name': 'sa_general_land_tax', 'income_key': 'wealth.realEstate', 'case': {'kind': 'household', 'wealth': {'realEstate': 0}}},
    ],
    'extra_inputs': {
        'region': 'State/territory (South Australia)',
        'land_value': 'South Australia total taxable site value (AUD)',
    },
    'secondary_source': {
        'route': 3,
        'url': 'https://www.revenuesa.sa.gov.au/landtax/rates-and-thresholds',
        'snapshot': '2026-12-01',
        'note': 'Official RevenueSA 2026-27 General Rates for land tax; SA land tax is not modelled in AU KEPT model (NSW only).',
    },
}

INPUTS = {
    'region': 'extra.region',
    'taxable site value (AUD)': 'extra.land_value',
}


def sa_land_tax_2026_27(site_value):
    def units(excess):
        return math.ceil(excess / 100.0) if excess > 0 else 0

    if site_value <= 936_000:
        return 0.0
    if site_value <= 1_504_000:
        return round(units(site_value - 936_000) * 0.50, 2)
    if site_value <= 2_188_000:
        return round(2_840 + units(site_value - 1_504_000) * 1.00, 2)
    if site_value <= 3_504_000:
        return round(9_680 + units(site_value - 2_188_000) * 2.00, 2)
    return round(36_000 + units(site_value - 3_504_000) * 2.40, 2)


def snap(x):
    return round(x, 2)


def points():
    # AU KEPT model only models NSW land tax, not South Australia land tax.
    return []


def extra_points():
    pts = []
    edges = [936_000, 1_504_000, 2_188_000, 3_504_000]
    for val in (500_000, 936_000, 1_000_000, 1_504_000, 2_000_000, 2_188_000, 3_000_000, 3_504_000, 5_000_000):
        c = {
            'kind': 'household',
            'wealth': {'realEstate': val},
            'extra': {'region': 'SA', 'land_value': val},
        }
        pts.append(F.pt('sa_general_land_tax', c, val, {'4100': sa_land_tax_2026_27(val)}, edges))
    return F.number(pts)


run = F.runner(ID, points, raw_name='rates.txt')
