"""Tanzania (TRA): Stamp Duty — Schedule Item 44, Instrument of Partnership (2026).

Official source: Tanzania Revenue Authority (TRA), Stamp Duty schedule page:
  https://www.tra.go.tz/page/stamp-duty
  (fetched on 2026-12-03; Stamp Duty Act, Cap. 189).

Published TRA schedule for "Instrument of PARTNERSHIP:":
  (i)  Where the capital does not exceed TSHS. 10,000/=.                           -> TSHS. 1,000/=
  (ii) Where the capital exceeds TSHS. 100,000/= but does not exceed TSHS. 1,000,000/=. -> TSHS. 5,000/=
  (iv) In any other case.                                                          -> TSHS. 10,000/=
  Dissolution of partnership.                                                      -> TSHS. 10,000/=

Note: TRA's published table omits clause (iii) (capital between 10,001 and 100,000 TZS),
so no points are emitted in that interval; only explicitly published brackets are included.
Fixed-point adapter.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'TZ_c3f3d'
HEAD = '4400'
URL = 'https://www.tra.go.tz/page/stamp-duty'

META = {
    'id': ID,
    'country': 'TZ',
    'tax': 'Stamp Duty (Schedule Item 44 — Instrument of Partnership)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'document',
    'points': True,
    'currency': 'TZS',
    'url': URL,
    'headings': {HEAD: 'TRA Stamp Duty (Schedule Item 44 — Instrument of Partnership, TZS)'},
    'families': [
        {
            'name': 'partnership_formation',
            'income_key': 'amount',
            'case': {'kind': 'document', 'document': 'contract', 'class': 'partnership_formation'},
        },
        {
            'name': 'partnership_dissolution',
            'income_key': 'amount',
            'case': {'kind': 'document', 'document': 'contract', 'class': 'partnership_dissolution'},
        },
    ],
    'law_urls': [URL],
    'law_keywords': ['Stamp Duty Act', 'Cap. 189', 'Instrument of PARTNERSHIP', 'Dissolution of partnership'],
}

INPUTS = {
    'capital_tzs': 'amount (documents[].amount)',
    'instrument_type': 'class (partnership_formation | partnership_dissolution)',
}

FORMATION_POINTS = [
    (1_000, 1_000.0, [10_000], 'capital <= 10,000 TZS -> 1,000 TZS'),
    (10_000, 1_000.0, [10_000], 'capital <= 10,000 TZS (upper edge) -> 1,000 TZS'),
    (100_001, 5_000.0, [100_000, 1_000_000], '100,000 < capital <= 1,000,000 TZS (lower edge) -> 5,000 TZS'),
    (500_000, 5_000.0, [100_000, 1_000_000], '100,000 < capital <= 1,000,000 TZS -> 5,000 TZS'),
    (1_000_000, 5_000.0, [100_000, 1_000_000], '100,000 < capital <= 1,000,000 TZS (upper edge) -> 5,000 TZS'),
    (1_000_001, 10_000.0, [1_000_000], 'in any other case (> 1,000,000 TZS, lower edge) -> 10,000 TZS'),
    (5_000_000, 10_000.0, [1_000_000], 'in any other case (> 1,000,000 TZS) -> 10,000 TZS'),
    (50_000_000, 10_000.0, [1_000_000], 'in any other case (> 1,000,000 TZS) -> 10,000 TZS'),
]

DISSOLUTION_POINTS = [
    (0, 10_000.0, [], 'Dissolution of partnership -> 10,000 TZS'),
    (1_000_000, 10_000.0, [], 'Dissolution of partnership -> 10,000 TZS'),
]


def snap(x):
    return int(round(x))


def points():
    pts = []
    for amt, duty, edges, note in FORMATION_POINTS:
        case = {
            'kind': 'document',
            'document': 'contract',
            'class': 'partnership_formation',
            'amount': amt,
        }
        pts.append(F.pt('partnership_formation', case, amt, {HEAD: duty}, edges=edges, note=note))
    for amt, duty, edges, note in DISSOLUTION_POINTS:
        case = {
            'kind': 'document',
            'document': 'contract',
            'class': 'partnership_dissolution',
            'amount': amt,
        }
        pts.append(F.pt('partnership_dissolution', case, amt, {HEAD: duty}, edges=edges, note=note))
    return F.number(pts)


run = F.runner(ID, points, raw_name='stamp_duty.html')
