"""Taiwan: Deed Tax (契稅條例, pcode=G0340105) Art. 2, Art. 3(1) sale deed tax 6% of assessed standard price (Art. 13).
Original URL: https://net.tax.nat.gov.tw/PLRX/Lrx/deed1.html
Official alternative URL:
  https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=G0340105 (Laws & Regulations Database of The Republic of China, Deed Tax Act 契稅條例)
Fixed-point adapter (b01, 2026-11-30). Source saved in raw/TW_flnettaxnatg7/ and raw/TW_flnettaxnatg7_alt/.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'TW_flnettaxnatg7'
META = {
    'id': ID,
    'country': 'TW',
    'tax': 'Deed Tax (契稅) - Sale of building/real estate (Art. 3(1), 6% of assessed standard value)',
    'tax_year': '2025',
    'model_year': 2025,
    'kind': 'table',
    'case_kind': 'transfer',
    'points': True,
    'currency': 'TWD',
    'url': 'https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=G0340105',
    'headings': {'4400': 'Deed Tax (契稅), TWD'},
    'families': [
        {
            'name': 'sale_deed_assessed',
            'income_key': 'price',
            'case': {
                'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home',
                'buyer': 'individual',
            },
        },
    ],
    'law_urls': [
        'https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=G0340105',
    ],
}
INPUTS = {'assessed standard price (契價)': 'assessed', 'purchase price': 'price'}

# Deed Tax Act (契稅條例) Art. 3(1): 買賣契稅為其契價百分之六 (6% of standard price under Art. 13)
ASSESSED_VALUES = [500_000, 1_000_000, 2_000_000, 3_500_000, 5_000_000, 8_000_000, 10_000_000, 15_000_000, 20_000_000, 30_000_000]


def points():
    out = []
    for a in ASSESSED_VALUES:
        p = a * 2
        out.append(F.pt(
            'sale_deed_assessed',
            {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home',
             'buyer': 'individual', 'price': p, 'assessed': a},
            p, {'4400': round(a * 0.06, 2)}, [],
        ))
    return F.number(out)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
