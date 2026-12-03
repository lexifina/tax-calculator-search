"""South Korea: Real Estate Acquisition Tax (취득세) + Local Education Tax (지방교육세) for 2026.
Local Tax Act (지방세법, law.go.kr lsiSeq=282559, efYd=20260701):
- Art. 11(1)8a: paid housing acquisition <= 600M KRW: 1% 취득세 (Art. 151(1)1a: 지방교육세 0.1% -> 1.1% total).
- Art. 11(1)8c: paid housing acquisition > 900M KRW: 3% 취득세 (Art. 151(1)1a: 지방교육세 0.3% -> 3.3% total).
  (600M..900M bracket uses a formula image omitted in plain statutory text and is excluded per RECIPE.)
- Art. 11(1)7b: non-housing real estate (commercial/land): 4% 취득세 (Art. 151(1)1b: 지방교육세 0.4% -> 4.4% total).
- Art. 13-2(1)1: corporate housing acquisition: 12% 취득세 (Art. 151(1)1b: 지방교육세 0.4% -> 12.4% total).
- Art. 13-2(1)2-3: 3-home non-regulated individual: 8% 취득세 (+0.4% = 8.4%); 4+ homes: 12% 취득세 (+0.4% = 12.4%).
Original URL (requires WeTax/Hometax login): https://www.wetax.go.kr/main/?cmd=LPTIHA0R0
Official alternative URL: https://www.law.go.kr/LSW/lsInfoR.do?lsiSeq=282559&efYd=20260701 (국가법령정보센터 지방세법)
Fixed-point adapter (b01, 2026-11-30). Source saved in raw/KR_flwetaxgokr6_alt/source.txt.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'KR_flwetaxgokr6'
META = {
    'id': ID,
    'country': 'KR',
    'tax': 'Real Estate Acquisition Tax (취득세) + Local Education Tax (지방교육세)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'transfer',
    'points': True,
    'currency': 'KRW',
    'url': 'https://www.law.go.kr/LSW/lsInfoR.do?lsiSeq=282559&efYd=20260701',
    'headings': {'4400': 'Acquisition tax (취득세), KRW', '6000': 'Local education tax (지방교육세), KRW'},
    'families': [
        {'name': 'home_1st', 'income_key': 'price', 'case': {'kind': 'transfer', 'asset_kind': 'home'}},
        {'name': 'home_multi', 'income_key': 'price', 'case': {'kind': 'transfer', 'asset_kind': 'home'}},
        {'name': 'home_company', 'income_key': 'price', 'case': {'kind': 'transfer', 'asset_kind': 'home', 'buyer': 'company'}},
        {'name': 'commercial', 'income_key': 'price', 'case': {'kind': 'transfer', 'asset_kind': 'commercial'}},
        {'name': 'land', 'income_key': 'price', 'case': {'kind': 'transfer', 'asset_kind': 'land'}},
    ],
    'law_urls': ['https://www.law.go.kr/LSW/lsInfoR.do?lsiSeq=282559&efYd=20260701'],
}
INPUTS = {'price (KRW)': 'price', 'asset_kind': 'asset_kind', 'buyer': 'buyer', 'dwellings': 'dwellings'}


def kr_acq_tax(asset_kind, price, buyer=None, dwellings=None):
    if asset_kind in ('commercial', 'land'):
        # 제11조 ① 7 나 (4%) + 제151조 ① 1 나 ((4%-2%)*20% = 0.4%)
        return round(price * 0.04), round(price * 0.004)
    if buyer == 'company':
        # 제13조의2 ① 1 (12%) + 제151조 ① 1 나 (0.4%)
        return round(price * 0.12), round(price * 0.004)
    if dwellings is not None and dwellings >= 4:
        return round(price * 0.12), round(price * 0.004)
    if dwellings == 3:
        return round(price * 0.08), round(price * 0.004)
    if price <= 600_000_000:
        # 제11조 ① 8 가 (1%) + 제151조 ① 1 가 (1%*50%*20% = 0.1%)
        return round(price * 0.01), round(price * 0.001)
    if price > 900_000_000:
        # 제11조 ① 8 다 (3%) + 제151조 ① 1 가 (3%*50%*20% = 0.3%)
        return round(price * 0.03), round(price * 0.003)
    raise ValueError('600M..900M omitted')


CASES = [
    ('home_1st', 'home', 300_000_000, None, None, ['home_le_600m']),
    ('home_1st', 'home', 500_000_000, None, None, ['home_le_600m']),
    ('home_1st', 'home', 600_000_000, None, None, ['home_at_600m']),
    ('home_1st', 'home', 1_000_000_000, None, None, ['home_gt_900m']),
    ('home_1st', 'home', 1_500_000_000, None, None, ['home_gt_900m']),
    ('home_multi', 'home', 500_000_000, None, 3, ['3_homes_8pct']),
    ('home_multi', 'home', 500_000_000, None, 4, ['4_homes_12pct']),
    ('home_company', 'home', 500_000_000, 'company', None, ['company_12pct']),
    ('commercial', 'commercial', 500_000_000, None, None, ['commercial_4pct']),
    ('land', 'land', 500_000_000, None, None, ['land_4pct']),
]


def points():
    out = []
    for fam, ak, price, buyer, dw, tags in CASES:
        c = {'kind': 'transfer', 'asset_kind': ak, 'price': price}
        if buyer:
            c['buyer'] = buyer
        if dw is not None:
            c['dwellings'] = dw
        acq, edu = kr_acq_tax(ak, price, buyer, dw)
        out.append(F.pt(fam, c, price, {'4400': acq, '6000': edu}, [], ','.join(tags)))
    return F.number(out)


run = F.runner(ID + '_alt', points)
