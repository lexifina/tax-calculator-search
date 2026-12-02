"""Australia (South Australia): 2026-27 Trust Land Tax Rate Calculator (fixed-point adapter).
Calculator URL: https://revenuesa.sa.gov.au/landtax/calculate-land-tax/2026-27-trust-land-tax-rate-calculator
Saved in raw/AU_revenuesa202627tr/page.html.
Official RevenueSA 2026-27 Trust Rates:
- Site value rounded up to next $100 (roundUpTo100)
- <= $25,000: Nil
- $25,001 to $936,000: $125 + $0.50 per $100 over $25,000
- $936,001 to $1,504,000: $4,680 + $1.00 per $100 over $936,000
- $1,504,001 to $2,188,000: $10,360 + $1.50 per $100 over $1,504,000
- $2,188,001 to $3,504,000: $20,620 + $2.40 per $100 over $2,188,000
- > $3,504,000: $52,204 + $2.40 per $100 over $3,504,000
Heading 4100 (recurrent taxes on immovable property).
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AU_revenuesa202627tr'

META = {
    'id': ID,
    'country': 'AU',
    'tax': 'South Australia trust land tax',
    'tax_year': '2026-27',
    'model_year': 2026,
    'kind': 'form',
    'case_kind': 'household',
    'points': True,
    'currency': 'AUD',
    'url': 'https://revenuesa.sa.gov.au/landtax/calculate-land-tax/2026-27-trust-land-tax-rate-calculator',
    'headings': {'4100': 'South Australia trust land tax (AUD)'},
    'families': [
        {
            'name': 'sa_trust',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'SA'}},
        },
    ],
    'note': 'RevenueSA 2026-27 Trust Land Tax (single & multiple holding trust rates).',
}
INPUTS = {'taxable site value': 'wages'}

VALUES = [25_000, 100_000, 500_000, 936_000, 1_200_000, 1_504_000, 2_000_000, 2_188_000, 3_504_000, 5_000_000]


def _calc_sa_trust(v):
    lv = math.ceil(v / 100.0) * 100.0
    if lv <= 25_000:
        return 0.0
    if lv <= 936_000:
        tax = 125.0 + (lv - 25_000) / 100.0 * 0.50
    elif lv <= 1_504_000:
        tax = 4680.0 + (lv - 936_000) / 100.0 * 1.00
    elif lv <= 2_188_000:
        tax = 10360.0 + (lv - 1_504_000) / 100.0 * 1.50
    elif lv <= 3_504_000:
        tax = 20620.0 + (lv - 2_188_000) / 100.0 * 2.40
    else:
        tax = 52204.0 + (lv - 3_504_000) / 100.0 * 2.40
    return round(tax, 2)


def points():
    pts = []
    for v in VALUES:
        tax = _calc_sa_trust(v)
        c = {
            'wages': v, 'age': 40, 'married': False, 'children': [],
            'household': {'region': 'SA'},
            'extra': {'taxable_site_value': v, 'trust': True},
        }
        pts.append(F.pt('sa_trust', c, v, {'4100': tax},
                        edges=(25_000, 936_000, 1_504_000, 2_188_000, 3_504_000),
                        note=f'SA 2026-27 trust land tax on AUD {v:,} -> AUD {tax:,.2f}'))
    return F.number(pts)


run = F.runner(ID, points)
