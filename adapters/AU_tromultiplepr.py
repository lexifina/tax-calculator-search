"""Australia (Tasmania): Multiple Property Land Tax and FILTS Calculator (fixed-point adapter).
Calculator URL: https://www.tro.tas.gov.au/Home/MultiplePropertyCalculator
Saved in raw/AU_tromultiplepr/page.html (and /Scripts/portal.calculator.js in raw/AU_trocalculator2/source.txt).
Official State Revenue Office Tasmania rates (From 1 July 2024, ongoing 2026-27):
- Combined assessed land value (ALV) general land tax:
  < $125,000: Nil
  $125,000 to $499,999: $50 + 0.45% of value above $125,000
  >= $500,000: $1,737.50 + 1.5% of value above $500,000
  (rounded to nearest 10 cents via roundCents(n) = Math.round(n * 10) / 10)
- Individual property apportionment: total_tax * individual_ALV / combined_ALV
- FILTS (Foreign Investor Land Tax Surcharge): 2% of foreign-owned ALV (rounded to nearest 10 cents).
Heading 4100 (recurrent taxes on immovable property).
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AU_tromultiplepr'

META = {
    'id': ID,
    'country': 'AU',
    'tax': 'Tasmania multiple property land tax and FILTS',
    'tax_year': '2026-27',
    'model_year': 2026,
    'kind': 'form',
    'case_kind': 'household',
    'points': True,
    'currency': 'AUD',
    'url': 'https://www.tro.tas.gov.au/Home/MultiplePropertyCalculator',
    'headings': {'4100:Land tax (TAS)': 'Tasmania multiple property land tax and FILTS (AUD)'},
    'families': [
        {
            'name': 'tas_multi_combined',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'TAS'}},
        },
        {
            'name': 'tas_multi_half_prop',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'TAS'}},
        },
        {
            'name': 'tas_multi_filts_100pct',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'TAS'}},
        },
    ],
    'note': 'Tasmania SRO Multiple Property Land Tax (2024+ scale), 50% property apportionment, and 2% FILTS surcharge.',
}
INPUTS = {'combined assessed land value': 'wages'}

VALUES = [100_000, 125_000, 300_000, 499_999, 500_000, 1_000_000, 2_000_000]


def _round_10c(x):
    return math.floor(x * 10.0 + 0.5) / 10.0


def _calc_tas_general(n):
    if n < 125_000:
        return 0.0
    if n <= 499_999:
        raw = 50.0 + (n - 125_000) * 0.0045
    else:
        raw = 1737.50 + (n - 500_000) * 0.015
    return _round_10c(raw)


def _calc_tas_filts(n, pct=100):
    return _round_10c(n * (pct * 0.01) * 0.02)


def points():
    pts = []
    for v in VALUES:
        tax = _calc_tas_general(v)
        c = {
            'wages': 0, 'age': 40, 'married': False, 'children': [],
            'household': {'region': 'TAS'},
            'ext': {'assets': [{'kind': 'realEstate', 'region': 'TAS', 'assessed': v}]},
            'extra': {'combined_assessed_land_value': v},
        }
        pts.append(F.pt('tas_multi_combined', c, v, {'4100:Land tax (TAS)': tax}, edges=(125_000, 500_000),
                        note=f'TAS combined land tax on ALV AUD {v:,} -> AUD {tax:,.2f}'))
    for v in VALUES:
        tot = _calc_tas_general(v)
        iv = v / 2.0
        prop_tax = round(tot * iv / v, 2)
        c = {
            'wages': 0, 'age': 40, 'married': False, 'children': [],
            'household': {'region': 'TAS'},
            'ext': {'assets': [{'kind': 'realEstate', 'region': 'TAS', 'assessed': v}]},
            'extra': {'combined_assessed_land_value': v, 'individual_assessed_land_value': iv},
        }
        pts.append(F.pt('tas_multi_half_prop', c, v, {'4100:Land tax (TAS)': prop_tax}, edges=(125_000, 500_000),
                        note=f'TAS apportioned 50% property tax on combined ALV AUD {v:,} -> AUD {prop_tax:,.2f}'))
    for v in VALUES:
        ltx = _calc_tas_general(v)
        filts = _calc_tas_filts(v, 100)
        tot = round(ltx + filts, 2)
        c = {
            'wages': 0, 'age': 40, 'married': False, 'children': [],
            'household': {'region': 'TAS'},
            'ext': {'assets': [{'kind': 'realEstate', 'region': 'TAS', 'assessed': v}]},
            'extra': {'combined_assessed_land_value': v, 'foreign_ownership_pct': 100},
        }
        pts.append(F.pt('tas_multi_filts_100pct', c, v, {'4100:Land tax (TAS)': tot}, edges=(125_000, 500_000),
                        note=f'TAS combined land tax + 100% FILTS (2%) on ALV AUD {v:,} -> AUD {tot:,.2f}'))
    return F.number(pts)


run = F.runner(ID, points)
