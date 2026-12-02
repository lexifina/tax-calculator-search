"""Turkmenistan: Customs Transit Clearance Fee Calculator (TK portal).
Calculator URL: https://customs.gov.tm/tk/tariff-calc/transit (saved in raw/TM_customstransit2/page.html).
Fixed-point adapter derived directly from the live calculator's embedded JS `calculate()` logic:
- Modal legal basis: TPK 4746 (07.07.2010).
- Non-CIS transit (`country1 + country2 === 0` and `productNumber > 0`):
    x = productNumber - 1; leftover = x % 3
    fee_usd = 10 + ((x - leftover) // 3) * 5 + (5 if leftover > 0 else 0)
  i.e. $10 for 1st item/sheet, plus $5 per additional block of up to 3 items.
- CIS exemption (either origin or destination country has `data-free=1`):
    fee_usd = 0.00.
Heading: 5121 (customs clearance fees).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'TM_customstransit2'

META = {
    'id': ID,
    'country': 'TM',
    'tax': 'Turkmenistan customs transit clearance fee (TK, USD)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'form',
    'case_kind': 'supply',
    'points': True,
    'currency': 'USD',
    'url': 'https://customs.gov.tm/tk/tariff-calc/transit',
    'headings': {
        '5121': 'Customs transit clearance fee (USD)',
    },
    'families': [
        {'name': 'transit_non_cis', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other'}},
        {'name': 'transit_cis_exempt', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other'}},
    ],
}

INPUTS = {
    'country1': 'import country data-free flag (1=CIS exempt, 0=non-CIS)',
    'country2': 'export country data-free flag (1=CIS exempt, 0=non-CIS)',
    'productNumber': 'number of goods/items declared in transit',
}


def _calc_transit(product_number, c1_free=0, c2_free=0):
    if c1_free + c2_free == 0 and product_number > 0:
        x = product_number - 1
        leftover = x % 3
        return float(10 + ((x - leftover) // 3) * 5 + (5 if leftover > 0 else 0))
    return 0.0


def points():
    pts = []
    for n in [1, 2, 3, 4, 5, 7, 10, 15]:
        fee = _calc_transit(n, 0, 0)
        pts.append(F.pt(
            'transit_non_cis',
            {'kind': 'supply', 'net': n, 'good': 'other'},
            n,
            {'5121': fee},
            edges=[1, 4, 7, 10],
            note=f'non-CIS transit, productNumber={n}, fee={fee} USD',
        ))
    for n in [1, 4, 10]:
        fee = _calc_transit(n, 1, 0)
        pts.append(F.pt(
            'transit_cis_exempt',
            {'kind': 'supply', 'net': n, 'good': 'other'},
            n,
            {'5121': fee},
            note=f'CIS free=1 transit, productNumber={n}, fee={fee} USD',
        ))
    return F.number(pts)


run = F.runner(ID, points, raw_name='page.html')
