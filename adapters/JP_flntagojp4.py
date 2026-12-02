"""Japan: National Tax Agency (国税庁) Tax Answer No. 7140
印紙税額の一覧表（その1）第1号文書から第4号文書まで
URL: https://www.nta.go.jp/taxes/shiraberu/taxanswer/inshi/7140.htm
Fixed-point adapter (29 Nov 2026). Source saved once: raw/JP_flntagojp4/source.txt.
Law in force: 令和8年4月1日現在 (2026-04-01).
Covers Documents 1 to 4 under the Stamp Tax Act (印紙税法別表第一):
- Document 1: Real estate / IP / business transfer contracts, consumption loans
- Document 2: Contracts for work (請負に関する契約書)
- Document 3: Promissory notes and bills of exchange (約束手形又は為替手形)
- Document 4: Share certificates, debentures, beneficiary certificates (株券等)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'JP_flntagojp4'
META = {
    'id': ID,
    'country': 'JP',
    'tax': 'Stamp Duty (印紙税) Documents 1 to 4',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'access': 'table',
    'case_kind': 'document',
    'points': True,
    'currency': 'JPY',
    'url': 'https://www.nta.go.jp/taxes/shiraberu/taxanswer/inshi/7140.htm',
    'headings': {'4400': 'Stamp duty (印紙税)'},
    'families': [
        {'name': 'doc1_transfer', 'income_key': 'amount', 'case': {'kind': 'document', 'document': 'contract', 'class': 1}},
        {'name': 'doc2_work', 'income_key': 'amount', 'case': {'kind': 'document', 'document': 'contract', 'class': 2}},
        {'name': 'doc3_bill', 'income_key': 'amount', 'case': {'kind': 'document', 'document': 'bill', 'class': 3}},
        {'name': 'doc4_share', 'income_key': 'amount', 'case': {'kind': 'document', 'document': 'shareTransfer', 'class': 4}},
    ],
    'note': 'NTA Tax Answer No. 7140 (令和8年4月1日現在). Discrete step stamp duty rates for Documents 1 to 4.',
}

INPUTS = {'stated document amount (記載された金額)': 'amount'}

DOC1_TABLE = [
    (9_999, 0),
    (100_000, 200),
    (500_000, 400),
    (1_000_000, 1_000),
    (5_000_000, 2_000),
    (10_000_000, 10_000),
    (50_000_000, 20_000),
    (100_000_000, 60_000),
    (500_000_000, 100_000),
    (1_000_000_000, 200_000),
    (5_000_000_000, 400_000),
    (None, 600_000),
]

DOC2_TABLE = [
    (9_999, 0),
    (1_000_000, 200),
    (2_000_000, 400),
    (3_000_000, 1_000),
    (5_000_000, 2_000),
    (10_000_000, 10_000),
    (50_000_000, 20_000),
    (100_000_000, 60_000),
    (500_000_000, 100_000),
    (1_000_000_000, 200_000),
    (5_000_000_000, 400_000),
    (None, 600_000),
]

DOC3_TABLE = [
    (99_999, 0),
    (1_000_000, 200),
    (2_000_000, 400),
    (3_000_000, 600),
    (5_000_000, 1_000),
    (10_000_000, 2_000),
    (20_000_000, 4_000),
    (30_000_000, 6_000),
    (50_000_000, 10_000),
    (100_000_000, 20_000),
    (200_000_000, 40_000),
    (300_000_000, 60_000),
    (500_000_000, 100_000),
    (1_000_000_000, 150_000),
    (None, 200_000),
]

DOC4_TABLE = [
    (5_000_000, 200),
    (10_000_000, 1_000),
    (50_000_000, 2_000),
    (100_000_000, 10_000),
    (None, 20_000),
]


def slab(amount, table):
    for up, tax in table:
        if up is None or amount <= up:
            return tax
    return 0


DOC1_AMOUNTS = [5_000, 10_000, 100_000, 1_000_000, 5_000_000, 10_000_000, 50_000_000, 100_000_000, 1_000_000_000, 6_000_000_000]
DOC2_AMOUNTS = [5_000, 10_000, 1_000_000, 2_000_000, 5_000_000, 10_000_000, 50_000_000, 100_000_000, 6_000_000_000]
DOC3_AMOUNTS = [50_000, 100_000, 1_000_000, 3_000_000, 10_000_000, 30_000_000, 50_000_000, 100_000_000, 500_000_000, 1_500_000_000]
DOC4_AMOUNTS = [1_000_000, 5_000_000, 10_000_000, 50_000_000, 200_000_000]


def points():
    pts = []
    # Document 1
    d1_edges = [10_000, 100_000, 500_000, 1_000_000, 5_000_000, 10_000_000, 50_000_000, 100_000_000, 500_000_000, 1_000_000_000, 5_000_000_000]
    for a in DOC1_AMOUNTS:
        case = {'kind': 'document', 'document': 'contract', 'class': 1, 'amount': a}
        pts.append(F.pt('doc1_transfer', case, a, {'4400': slab(a, DOC1_TABLE)}, d1_edges))

    # Document 2
    d2_edges = [10_000, 1_000_000, 2_000_000, 3_000_000, 5_000_000, 10_000_000, 50_000_000, 100_000_000, 500_000_000, 1_000_000_000, 5_000_000_000]
    for a in DOC2_AMOUNTS:
        case = {'kind': 'document', 'document': 'contract', 'class': 2, 'amount': a}
        pts.append(F.pt('doc2_work', case, a, {'4400': slab(a, DOC2_TABLE)}, d2_edges))

    # Document 3
    d3_edges = [100_000, 1_000_000, 2_000_000, 3_000_000, 5_000_000, 10_000_000, 20_000_000, 30_000_000, 50_000_000, 100_000_000, 200_000_000, 300_000_000, 500_000_000, 1_000_000_000]
    for a in DOC3_AMOUNTS:
        case = {'kind': 'document', 'document': 'bill', 'class': 3, 'amount': a}
        pts.append(F.pt('doc3_bill', case, a, {'4400': slab(a, DOC3_TABLE)}, d3_edges))

    # Document 4
    d4_edges = [5_000_000, 10_000_000, 50_000_000, 100_000_000]
    for a in DOC4_AMOUNTS:
        case = {'kind': 'document', 'document': 'shareTransfer', 'class': 4, 'amount': a}
        pts.append(F.pt('doc4_share', case, a, {'4400': slab(a, DOC4_TABLE)}, d4_edges))

    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
