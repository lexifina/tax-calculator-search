"""Taiwan: Land Value Increment Tax (土地增值稅) — Land Tax Act (土地稅法, pcode=G0340096) Arts. 33 & 34, in force 2026.
Original URL: https://net.tax.nat.gov.tw/PLRX/Lrx/land1.html
Official alternative URL (Laws & Regulations Database of the ROC, MOJ):
  https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=G0340096
  - Art. 33(1): Progressive rates on land value increment (土地漲價總數額) relative to previous transfer / original value (B):
      * Increment < 100% of B (<= B): 20%
      * 100% <= Increment < 200% of B (B to 2B): 30% on portion over B
      * Increment >= 200% of B (> 2B): 40% on portion over 2B
  - Art. 33(6)-(8): Long-term holding reductions on the tax portion exceeding the lowest 20% rate:
      * Holding > 20 years: 20% reduction on excess over 20% base tax
      * Holding > 30 years: 30% reduction on excess over 20% base tax
      * Holding > 40 years: 40% reduction on excess over 20% base tax
  - Art. 34(1): Self-use residential land (自用住宅用地, <=3 ares urban / <=7 ares non-urban): flat 10% of increment.
Fixed-point adapter (b109, 2026-12-03). Source saved in raw/TW_flnettaxnatg8/land_tax_act.html.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'TW_flnettaxnatg8'
META = {
    'id': ID,
    'country': 'TW',
    'tax': 'Land Value Increment Tax (土地增值稅) — Land Tax Act Arts. 33 & 34',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'transfer',
    'points': True,
    'currency': 'TWD',
    'url': 'https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=G0340096',
    'headings': {'4400': 'Land Value Increment Tax (土地增值稅), TWD'},
    'families': [
        {
            'name': 'general_short',
            'income_key': 'increment',
            'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'land', 'buyer': 'individual'},
        },
        {
            'name': 'general_long_term',
            'income_key': 'increment',
            'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'land', 'buyer': 'individual'},
        },
        {
            'name': 'self_use_residential',
            'income_key': 'increment',
            'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'buyer': 'individual'},
        },
    ],
    'law_urls': [
        'https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=G0340096',
    ],
}
INPUTS = {
    '前次移轉現值 / 原規定地價 (base_value, TWD)': 'base_value',
    '土地漲價總數額 (increment, TWD)': 'increment',
    '持有年限 (holding_years)': 'holding_years',
}


def lvit_general(base: int, inc: int, years: int = 10) -> float:
    if inc <= 0:
        return 0.0
    if inc <= base:
        raw = inc * 0.20
    elif inc <= 2 * base:
        raw = base * 0.20 + (inc - base) * 0.30
    else:
        raw = base * 0.20 + base * 0.30 + (inc - 2 * base) * 0.40
    min_tax = inc * 0.20
    excess = raw - min_tax
    if years > 40:
        disc = 0.40
    elif years > 30:
        disc = 0.30
    elif years > 20:
        disc = 0.20
    else:
        disc = 0.0
    return round(min_tax + excess * (1.0 - disc), 2)


def points():
    out = []
    # General rates (Art. 33(1)): base = 1,000,000 TWD, holding <= 20 years
    base = 1_000_000
    for inc in [500_000, 1_000_000, 1_500_000, 2_000_000, 3_000_000, 5_000_000]:
        out.append(F.pt(
            'general_short',
            {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'land',
             'buyer': 'individual', 'price': base + inc, 'assessed': base + inc,
             'base_value': base, 'increment': inc, 'holding_years': 10},
            inc, {'4400': lvit_general(base, inc, 10)}, [],
        ))
    # Long-term holding reductions (Art. 33(6)-(8)): base = 1,000,000, inc = 3,000,000
    for yrs, inc in [(25, 1_500_000), (25, 3_000_000), (35, 3_000_000), (45, 3_000_000)]:
        out.append(F.pt(
            'general_long_term',
            {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'land',
             'buyer': 'individual', 'price': base + inc, 'assessed': base + inc,
             'base_value': base, 'increment': inc, 'holding_years': yrs},
            inc, {'4400': lvit_general(base, inc, yrs)}, [],
        ))
    # Self-use residential land (Art. 34(1)): flat 10%
    for inc in [500_000, 1_500_000, 3_000_000, 5_000_000]:
        out.append(F.pt(
            'self_use_residential',
            {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home',
             'buyer': 'individual', 'price': base + inc, 'assessed': base + inc,
             'base_value': base, 'increment': inc, 'holding_years': 10},
            inc, {'4400': round(inc * 0.10, 2)}, [],
        ))
    return F.number(out)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
