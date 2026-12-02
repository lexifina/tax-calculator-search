"""Japan: National Tax Agency (国税庁) Tax Answer No. 7124
消費税等の額が区分記載された契約書等の記載金額
URL: https://www.nta.go.jp/taxes/shiraberu/taxanswer/inshi/7124.htm
Fixed-point adapter (b69, 1 Dec 2026). Source saved once: raw/JP_flntagojp6/page.html.
Law in force: 令和8年4月1日現在 (2026-04-01).
Covers treatment of separately stated consumption tax on Document 1 (real estate/loan), Document 2 (contract for work),
and Document 17 (receipt for money/securities) under the Stamp Tax Act (印紙税法別表第一) and NTA Tax Answer No. 7124.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'JP_flntagojp6'
META = {
    'id': ID,
    'country': 'JP',
    'tax': 'Stamp Duty (印紙税) — Consumption Tax Separation (NTA No. 7124)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'access': 'table',
    'case_kind': 'document',
    'points': True,
    'currency': 'JPY',
    'url': 'https://www.nta.go.jp/taxes/shiraberu/taxanswer/inshi/7124.htm',
    'headings': {'4400': 'Stamp duty (印紙税)'},
    'families': [
        {'name': 'doc2_work', 'income_key': 'amount', 'case': {'kind': 'document', 'document': 'contract', 'class': 2}},
        {'name': 'doc17_receipt', 'income_key': 'amount', 'case': {'kind': 'document', 'document': 'receipt', 'class': 17}},
    ],
    'extra_inputs': {
        'grossAmount': 'total contract or receipt price including consumption tax (JPY)',
        'vatAmount': 'separately stated consumption tax amount (JPY), or 0 if not separated',
        'vatExemptSupplier': 'True if the issuer/supplier is a consumption-tax-exempt business (免税事業者)',
    },
    'note': 'NTA Tax Answer No. 7124 (令和8年4月1日現在). Worked examples for separately stated vs bundled consumption tax on Doc 2 and Doc 17.',
}

INPUTS = {'stated document amount after VAT exclusion rules (記載金額)': 'amount'}


def points():
    pts = [
        # Worked Example 1(a)/(b): Doc 2 contract for 11,000,000 JPY with 1,000,000 JPY VAT separately stated -> stated amount 10,000,000 JPY -> 10,000 JPY
        F.pt(
            'doc2_work',
            {'kind': 'document', 'document': 'contract', 'class': 2, 'amount': 10_000_000},
            10_000_000,
            {'4400': 10_000},
            edges=(10_000, 1_000_000, 2_000_000, 3_000_000, 5_000_000, 10_000_000, 50_000_000),
            note='NTA 7124 Example 1(a)/(b): Doc 2 contract 11M gross with 1M VAT separately stated -> 10M stated amount -> 10,000 JPY',
        ),
        # Worked Example 1(c): Doc 2 contract for 11,000,000 JPY ("税込" / "10%含む" without separate tax amount) -> stated amount 11,000,000 JPY -> 20,000 JPY
        F.pt(
            'doc2_work',
            {'kind': 'document', 'document': 'contract', 'class': 2, 'amount': 11_000_000},
            11_000_000,
            {'4400': 20_000},
            edges=(10_000, 1_000_000, 2_000_000, 3_000_000, 5_000_000, 10_000_000, 50_000_000),
            note='NTA 7124 Example 1(c): Doc 2 contract 11M gross without separate VAT -> 11M stated amount -> 20,000 JPY',
        ),
        # Worked Example 2: Doc 17-1 receipt 48,000 JPY + 4,800 JPY VAT = 52,800 JPY -> stated amount 48,000 JPY (< 50,000 JPY exempt) -> 0 JPY
        F.pt(
            'doc17_receipt',
            {'kind': 'document', 'document': 'receipt', 'class': 17, 'amount': 48_000},
            48_000,
            {'4400': 0},
            edges=(50_000, 1_000_000, 2_000_000),
            note='NTA 7124 Example 2: Doc 17-1 receipt 48,000 + 4,800 VAT = 52,800 gross -> 48,000 stated amount -> exempt (0 JPY)',
        ),
    ]
    return F.number(pts)


def extra_points():
    return [
        F.pt(
            'doc2_work',
            {'kind': 'document', 'document': 'contract', 'class': 2, 'amount': 11_000_000,
             'extra': {'grossAmount': 11_000_000, 'vatAmount': 1_000_000, 'vatExemptSupplier': False}},
            11_000_000,
            {'4400': 10_000},
            note='NTA 7124 Example 1(a)/(b) with grossAmount & separate vatAmount',
        ),
        F.pt(
            'doc17_receipt',
            {'kind': 'document', 'document': 'receipt', 'class': 17, 'amount': 52_800,
             'extra': {'grossAmount': 52_800, 'vatAmount': 4_800, 'vatExemptSupplier': False}},
            52_800,
            {'4400': 0},
            note='NTA 7124 Example 2 with grossAmount & separate vatAmount -> below 50,000 JPY -> 0 JPY',
        ),
        F.pt(
            'doc17_receipt',
            {'kind': 'document', 'document': 'receipt', 'class': 17, 'amount': 52_800,
             'extra': {'grossAmount': 52_800, 'vatAmount': 4_800, 'vatExemptSupplier': True}},
            52_800,
            {'4400': 200},
            note='NTA 7124 Q&A: VAT-exempt supplier (免税事業者) cannot exclude VAT even if stated separately -> 52,800 JPY -> 200 JPY',
        ),
    ]


run = F.runner(ID, points, raw_name='page.html')


def snap(x):
    return int(round(x))
