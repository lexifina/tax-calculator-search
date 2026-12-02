"""Australia (South Australia): 2026-27 General Land Tax Rates Calculator (fixed-point adapter).
Calculator URL: https://revenuesa.sa.gov.au/landtax/calculate-land-tax/2026-27-general-land-tax-rates-calculator
Saved in raw/AU_revenuesa202627ge/source.txt.
Official RevenueSA 2026-27 General Rates:
- Site value rounded up to next $100 (roundUpTo100)
- <= $936,000: Nil
- $936,001 to $1,504,000: $0.50 per $100 over $936,000
- $1,504,001 to $2,188,000: $2,840 + $1.00 per $100 over $1,504,000
- $2,188,001 to $3,504,000: $9,680 + $2.00 per $100 over $2,188,000
- > $3,504,000: $36,000 + $2.40 per $100 over $3,504,000
Heading 4100 (recurrent taxes on immovable property).
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AU_revenuesa202627ge'

META = {
    'id': ID,
    'country': 'AU',
    'tax': 'South Australia general land tax',
    'tax_year': '2026-27',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'AUD',
    'url': 'https://revenuesa.sa.gov.au/landtax/calculate-land-tax/2026-27-general-land-tax-rates-calculator',
    'headings': {'4100': 'South Australia general land tax (AUD)'},
    'families': [
        {
            'name': 'sa_general',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'SA'}},
        },
    ],
    'note': 'RevenueSA 2026-27 General Land Tax (single & multiple holding general rates).',
}
INPUTS = {'taxable site value': 'wages'}

BRACKETS = [(936_000, 0.0), (1_504_000, 0.005), (2_188_000, 0.01), (3_504_000, 0.02), (None, 0.024)]
VALUES = [500_000, 936_000, 1_000_000, 1_504_000, 2_000_000, 2_188_000, 3_000_000, 3_504_000, 5_000_000]


def _calc_sa(v):
    lv = math.ceil(v / 100.0) * 100.0
    return round(F.brackets(lv, BRACKETS), 2)


def points():
    pts = []
    for v in VALUES:
        tax = _calc_sa(v)
        c = {
            'wages': v, 'age': 40, 'married': False, 'children': [],
            'household': {'region': 'SA'},
            'extra': {'taxable_site_value': v},
        }
        pts.append(F.pt('sa_general', c, v, {'4100': tax},
                        edges=(936_000, 1_504_000, 2_188_000, 3_504_000),
                        note=f'SA 2026-27 general land tax on AUD {v:,} -> AUD {tax:,.2f}'))
    return F.number(pts)


run = F.runner(ID, points)
