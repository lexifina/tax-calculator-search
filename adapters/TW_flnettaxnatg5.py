"""Taiwan: Vehicle License Tax (使用牌照稅法, pcode=G0340095) Art. 6 Annex 1 (附表一).
Private passenger cars (自用小客車, <= 9 seats), annual tax by engine displacement (ccm).
Original URL: https://net.tax.nat.gov.tw/PLRX/Lrx/traffic1.html
Official alternative URLs:
  https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=G0340095 (使用牌照稅法, amended 2026-01-28)
  https://law.moj.gov.tw/LawClass/LawGetFile.ashx?FileId=0000234183&lan=C (附表一 小客車使用牌照稅稅額表)
Fixed-point adapter (b02, 2026-11-30). Source saved in raw/TW_flnettaxnatg5/ and raw/TW_flnettaxnatg5_alt/.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'TW_flnettaxnatg5'
META = {
    'id': ID,
    'country': 'TW',
    'tax': 'Vehicle License Tax (使用牌照稅) - Private passenger cars <= 9 seats (Art. 6 Annex 1)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'vehicle',
    'points': True,
    'currency': 'TWD',
    'url': 'https://law.moj.gov.tw/LawClass/LawGetFile.ashx?FileId=0000234183&lan=C',
    'headings': {'5200': 'Vehicle License Tax (使用牌照稅), TWD'},
    'families': [
        {
            'name': 'private_car_petrol',
            'income_key': 'engineCcm',
            'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol', 'seats': 5},
        },
    ],
    'law_urls': [
        'https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=G0340095',
        'https://law.moj.gov.tw/LawClass/LawGetFile.ashx?FileId=0000234183&lan=C',
    ],
}
INPUTS = {'engine displacement (ccm)': 'engineCcm'}

# 使用牌照稅法第六條附表一 (自用小客車 <= 9人座)
BRACKETS = [
    (500, 1620),
    (600, 2160),
    (1200, 4320),
    (1800, 7120),
    (2400, 11230),
    (3000, 15210),
    (4200, 28220),
    (5400, 46170),
    (6600, 69690),
    (7800, 117000),
    (8000, 151200),
]


def points():
    out = []
    for ccm, tax in BRACKETS:
        out.append(F.pt(
            'private_car_petrol',
            {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol', 'seats': 5, 'engineCcm': ccm},
            ccm, {'5200': tax}, [],
        ))
    return F.number(out)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
