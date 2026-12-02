"""Taiwan: Stamp Tax (印花稅法, pcode=G0340091) Arts. 5, 7, 9 — Route 3 official statute.
Original calculator URL: https://net.tax.nat.gov.tw/PLRX/Lrx/stamp1.html
Official statutory source (Laws & Regulations Database of The Republic of China, saved in raw/TW_flnettaxnatg6_alt/):
  - 印花稅法 (Stamp Tax Act, pcode=G0340091, amended 2002-05-15 / 民國91年5月15日, in force 2026):
    https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=G0340091
    Art. 7 rates & Art. 9 rounding (truncate fractional TWD < 1元):
      - 銀錢收據 (Monetary receipt, Art. 7(2)): 0.4% (千分之四) of stated amount, floored to whole TWD.
      - 承攬契據 (Contract for work, Art. 7(3)): 0.1% (千分之一) of stated amount, floored to whole TWD.
      - 典賣、讓受及分割不動產契據 (Real estate transfer/partition deed for registration, Art. 7(4)): 0.1% (千分之一) of stated amount, floored to whole TWD.
      - 買賣動產契據 (Movable property sales contract, Art. 7(5)): 4 silver dollars = NT$12 per instrument (1:3 conversion under 現行法規所定貨幣單位折算新臺幣條例).
Fixed-point adapter (b03, 2026-12-02).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'TW_flnettaxnatg6'
ORIG_URL = 'https://net.tax.nat.gov.tw/PLRX/Lrx/stamp1.html'
ALT_URL = 'https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=G0340091'

META = {
    'id': ID,
    'country': 'TW',
    'tax': 'Stamp Tax (印花稅) — Receipts, Work Contracts & Real Estate Deeds (Arts. 5, 7, 9)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'document',
    'points': True,
    'currency': 'TWD',
    'url': ORIG_URL,
    'secondary_source': {
        'route': 3,
        'url': ALT_URL,
        'snapshot': 'pcode=G0340091, amended 2002-05-15 (law.moj.gov.tw, fetched 2026-12-02)',
        'note': 'net.tax.nat.gov.tw is not machine-readable and has no copy; implemented statutory Art. 7 rates and Art. 9 floor-to-TWD rule from 印花稅法 on law.moj.gov.tw.',
    },
    'headings': {'4400': 'Stamp Tax (印花稅), TWD'},
    'families': [
        {'name': 'monetary_receipt', 'income_key': 'amount', 'case': {'kind': 'document', 'document': 'receipt', 'class': 'monetary_receipt'}},
        {'name': 'work_contract', 'income_key': 'amount', 'case': {'kind': 'document', 'document': 'contract', 'class': 'work_contract'}},
        {'name': 'real_estate_deed', 'income_key': 'amount', 'case': {'kind': 'document', 'document': 'contract', 'class': 'real_estate_deed'}},
        {'name': 'movable_sale_contract', 'income_key': 'amount', 'case': {'kind': 'document', 'document': 'contract', 'class': 'movable_sale'}},
    ],
}

INPUTS = {'document amount (憑證金額)': 'amount'}

AMOUNTS = [200, 500, 1_000, 10_000, 50_000, 100_000, 500_000, 1_000_000, 5_000_000, 10_000_000]


def points():
    out = []
    # Art. 7(2): 銀錢收據 0.4% (千分之四), Art. 9 floor to whole TWD (0 if < 1 TWD)
    for a in AMOUNTS:
        tax = (a * 4) // 1000
        out.append(F.pt(
            'monetary_receipt',
            {'kind': 'document', 'document': 'receipt', 'class': 'monetary_receipt', 'amount': a},
            a, {'4400': tax}, [250],
        ))
    # Art. 7(3): 承攬契據 0.1% (千分之一), Art. 9 floor to whole TWD (0 if < 1 TWD)
    for a in AMOUNTS:
        tax = a // 1000
        out.append(F.pt(
            'work_contract',
            {'kind': 'document', 'document': 'contract', 'class': 'work_contract', 'amount': a},
            a, {'4400': tax}, [1000],
        ))
    # Art. 7(4): 典賣、讓受及分割不動產契據 0.1% (千分之一), Art. 9 floor to whole TWD
    for a in [100_000, 500_000, 1_000_000, 5_000_000, 10_000_000, 20_000_000]:
        tax = a // 1000
        out.append(F.pt(
            'real_estate_deed',
            {'kind': 'document', 'document': 'contract', 'class': 'real_estate_deed', 'amount': a},
            a, {'4400': tax}, [1000],
        ))
    # Art. 7(5): 買賣動產契據 fixed NT$12 per instrument (4 silver dollars * 3)
    for a in [10_000, 100_000, 1_000_000]:
        out.append(F.pt(
            'movable_sale_contract',
            {'kind': 'document', 'document': 'contract', 'class': 'movable_sale', 'amount': a},
            a, {'4400': 12}, [],
        ))
    return F.number(out)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
