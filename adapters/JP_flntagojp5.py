"""Japan: National Tax Agency (国税庁) Tax Answer No. 7141
印紙税額の一覧表（その2）第5号文書から第20号文書まで
URL: https://www.nta.go.jp/taxes/shiraberu/taxanswer/inshi/7141.htm
Fixed-point adapter (29 Nov 2026). Source saved once: raw/JP_flntagojp5/source.txt.
Law in force: 令和8年4月1日現在 (2026-04-01).
Covers Documents 5 to 20 under the Stamp Tax Act (印紙税法別表第一):
- Document 5: Merger agreement, split agreement/plan (合併契約書等)
- Document 7: Basic agreement for continuous transactions (継続的取引の基本となる契約書)
- Document 15: Transfer of claims or assumption of debt (債権譲渡又は債務引受けに関する契約書)
- Document 17: Receipt of sales proceeds (売上代金に係る金銭又は有価証券の受取書)
- Document 17-2: Receipt of non-sales proceeds (売上代金以外の金銭又は有価証券の受取書)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'JP_flntagojp5'
META = {
    'id': ID,
    'country': 'JP',
    'tax': 'Stamp Duty (印紙税) Documents 5 to 20',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'access': 'table',
    'case_kind': 'document',
    'points': True,
    'currency': 'JPY',
    'url': 'https://www.nta.go.jp/taxes/shiraberu/taxanswer/inshi/7141.htm',
    'headings': {'4400': 'Stamp duty (印紙税)'},
    'families': [
        {'name': 'doc5_merger', 'income_key': 'amount', 'case': {'kind': 'document', 'document': 'contract', 'class': 5}},
        {'name': 'doc7_continuous', 'income_key': 'amount', 'case': {'kind': 'document', 'document': 'contract', 'class': 7}},
        {'name': 'doc15_claim', 'income_key': 'amount', 'case': {'kind': 'document', 'document': 'contract', 'class': 15}},
        {'name': 'doc17_sales', 'income_key': 'amount', 'case': {'kind': 'document', 'document': 'receipt', 'class': 17}},
        {'name': 'doc17_nonsales', 'income_key': 'amount', 'case': {'kind': 'document', 'document': 'receipt', 'class': 172}},
    ],
    'note': 'NTA Tax Answer No. 7141 (令和8年4月1日現在). Discrete step stamp duty rates for Documents 5 to 20.',
}

INPUTS = {'stated document amount (記載された金額)': 'amount'}

DOC15_TABLE = [
    (9_999, 0),
    (None, 200),
]

DOC17_TABLE = [
    (49_999, 0),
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

DOC172_TABLE = [
    (49_999, 0),
    (None, 200),
]


def slab(amount, table):
    for up, tax in table:
        if up is None or amount <= up:
            return tax
    return 0


DOC5_AMOUNTS = [1_000_000, 100_000_000]
DOC7_AMOUNTS = [100_000, 1_000_000, 10_000_000]
DOC15_AMOUNTS = [5_000, 10_000, 500_000, 2_000_000]
DOC17_AMOUNTS = [
    20_000, 50_000, 500_000, 1_000_000, 1_500_000, 2_500_000, 4_000_000,
    7_000_000, 15_000_000, 25_000_000, 40_000_000, 70_000_000, 150_000_000,
    250_000_000, 400_000_000, 700_000_000, 1_500_000_000,
]
DOC172_AMOUNTS = [20_000, 50_000, 5_000_000]


def points():
    pts = []
    # Document 5 (Merger agreement: 40,000 JPY flat)
    for a in DOC5_AMOUNTS:
        case = {'kind': 'document', 'document': 'contract', 'class': 5, 'amount': a}
        pts.append(F.pt('doc5_merger', case, a, {'4400': 40_000}))

    # Document 7 (Continuous transaction agreement: 4,000 JPY flat)
    for a in DOC7_AMOUNTS:
        case = {'kind': 'document', 'document': 'contract', 'class': 7, 'amount': a}
        pts.append(F.pt('doc7_continuous', case, a, {'4400': 4_000}))

    # Document 15 (Claim transfer / debt assumption: 10,000 threshold)
    d15_edges = [10_000]
    for a in DOC15_AMOUNTS:
        case = {'kind': 'document', 'document': 'contract', 'class': 15, 'amount': a}
        pts.append(F.pt('doc15_claim', case, a, {'4400': slab(a, DOC15_TABLE)}, d15_edges))

    # Document 17 (Sales receipts)
    d17_edges = [
        50_000, 1_000_000, 2_000_000, 3_000_000, 5_000_000, 10_000_000,
        20_000_000, 30_000_000, 50_000_000, 100_000_000, 200_000_000,
        300_000_000, 500_000_000, 1_000_000_000,
    ]
    for a in DOC17_AMOUNTS:
        case = {'kind': 'document', 'document': 'receipt', 'class': 17, 'amount': a}
        pts.append(F.pt('doc17_sales', case, a, {'4400': slab(a, DOC17_TABLE)}, d17_edges))

    # Document 17-2 (Non-sales receipts)
    d172_edges = [50_000]
    for a in DOC172_AMOUNTS:
        case = {'kind': 'document', 'document': 'receipt', 'class': 172, 'amount': a}
        pts.append(F.pt('doc17_nonsales', case, a, {'4400': slab(a, DOC172_TABLE)}, d172_edges))

    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
