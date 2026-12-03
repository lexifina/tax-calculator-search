"""Australia (Victoria): Land Tax Trust Surcharge Rates 2026 (fixed-point adapter).

Official source: https://www.sro.vic.gov.au/rates-taxes-duties-and-levies/land-tax-current-rates
Saved in raw/AU_fssrovicgova2/rates.html (Updated: 29 September 2026; active for 2024-2033 land tax years).

Published Land Tax Trust Surcharge Rates (2024-2033):
  - < $25,000: Nil
  - $25,000 to < $50,000: $82 + 0.375% of amount > $25,000
  - $50,000 to < $100,000: $676 + 0.375% of amount > $50,000
  - $100,000 to < $250,000: $1,338 + 0.375% of amount > $100,000
  - $250,000 to < $600,000: $1,901 + 0.675% of amount > $250,000
  - $600,000 to < $1,000,000: $4,263 + 0.975% of amount > $600,000
  - $1,000,000 to < $1,800,000: $8,163 + 1.275% of amount > $1,000,000
  - $1,800,000 to < $3,000,000: $18,363 + 1.1072% of amount > $1,800,000
  - >= $3,000,000: $31,650 + 2.65% of amount > $3,000,000
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AU_fssrovicgova2'

META = {
    'id': ID,
    'country': 'AU',
    'tax': 'Victoria land tax trust surcharge',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'AUD',
    'url': 'https://www.sro.vic.gov.au/rates-taxes-duties-and-levies/land-tax-current-rates',
    'headings': {'4100': 'Victoria land tax trust surcharge (AUD)'},
    'families': [
        {
            'name': 'vic_trust',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'VIC'}},
        },
    ],
    'note': 'SRO Victoria 2026 land tax trust surcharge rates (2024-2033 schedule; general rates covered by AU_ebusinesslandtax).',
}

INPUTS = {'taxable site value': 'ext.assets[0].value'}


def _trust_land_tax(v):
    if v < 25_000:
        return 0.0
    if v < 50_000:
        return 82.0 + 0.00375 * (v - 25_000)
    if v < 100_000:
        return 676.0 + 0.00375 * (v - 50_000)
    if v < 250_000:
        return 1338.0 + 0.00375 * (v - 100_000)
    if v < 600_000:
        return 1901.0 + 0.00675 * (v - 250_000)
    if v < 1_000_000:
        return 4263.0 + 0.00975 * (v - 600_000)
    if v < 1_800_000:
        return 8163.0 + 0.01275 * (v - 1_000_000)
    if v < 3_000_000:
        return 18363.0 + 0.011072 * (v - 1_800_000)
    return 31650.0 + 0.0265 * (v - 3_000_000)


EDGES = [25_000, 50_000, 100_000, 250_000, 600_000, 1_000_000, 1_800_000, 3_000_000]
VALUES = [20_000, 25_000, 40_000, 50_000, 75_000, 100_000, 200_000, 250_000, 400_000, 600_000, 800_000, 1_000_000, 1_500_000, 1_800_000, 2_500_000, 3_000_000, 5_000_000]


def points():
    pts = []
    for v in VALUES:
        case = {
            'age': 40, 'married': False, 'children': [],
            'household': {'region': 'VIC'},
            'ext': {'assets': [{'kind': 'land', 'region': 'VIC', 'value': v}]},
            'extra': {'taxable_site_value': v, 'trust': True},
        }
        pts.append(F.pt('vic_trust', case, v, {'4100': round(_trust_land_tax(v), 2)}, edges=EDGES))
    return F.number(pts)


run = F.runner(ID, points, raw_name='rates.html')
