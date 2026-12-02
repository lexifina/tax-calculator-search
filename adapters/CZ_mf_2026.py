"""Czechia: Finanční správa ČR 2026 Flat-Rate Tax Regime (Paušální daň) Schedule.
URL: https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/pausalni-dan/obecne-informace
Fixed-point adapter. Source saved once: raw/CZ_mf_2026/source.txt (and obecne_informace.html).

Published 2026 monthly flat-rate advances (Výše měsíční zálohy na paušální daň, x12 for annual):
  I. pásmo:   9,162 Kč/mo =   100 Kč PIT +  5,756 Kč pension + 3,306 Kč health -> annual: 1100 =   1,200, 2300 = 108,744
  II. pásmo: 16,745 Kč/mo = 4,963 Kč PIT +  8,191 Kč pension + 3,591 Kč health -> annual: 1100 =  59,556, 2300 = 141,384
  III. pásmo:27,139 Kč/mo = 9,320 Kč PIT + 12,527 Kč pension + 5,292 Kč health -> annual: 1100 = 111,840, 2300 = 213,828

Receipt eligibility limits (upper bounds; voluntary election into a higher band is allowed):
  Band 1: <= 1,000,000 CZK (any expense rate), <= 1,500,000 CZK (>=75% at 60%/80%), <= 2,000,000 CZK (>=75% at 80%)
  Band 2: <= 1,500,000 CZK (any expense rate), <= 2,000,000 CZK (>=75% at 60%/80%)
  Band 3: <= 2,000,000 CZK (any expense rate)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CZ_mf_2026'
URL = 'https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/pausalni-dan/obecne-informace'

META = {
    'id': ID,
    'country': 'CZ',
    'tax': 'income tax + social and health contributions (paušální daň)',
    'name': 'Finanční správa ČR 2026 Flat-Rate Regime (Paušální daň)',
    'tax_year': 2026,
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'CZK',
    'url': URL,
    'headings': {
        '1100': 'Daň z příjmů (měsíční záloha × 12)',
        '2100': 'Pojistné na důchodovém a zdravotním pojištění OSVČ (měsíční zálohy × 12)',
    },
    'families': [
        {'name': 'band1_40pct', 'income_key': 'czSelfReceipts', 'case': {'adult': {'czExpenseRate': 40, 'czRegime': 'pausal', 'czPausalBand': 1}}},
        {'name': 'band1_60pct', 'income_key': 'czSelfReceipts', 'case': {'adult': {'czExpenseRate': 60, 'czRegime': 'pausal', 'czPausalBand': 1}}},
        {'name': 'band1_80pct', 'income_key': 'czSelfReceipts', 'case': {'adult': {'czExpenseRate': 80, 'czRegime': 'pausal', 'czPausalBand': 1}}},
        {'name': 'band2_40pct', 'income_key': 'czSelfReceipts', 'case': {'adult': {'czExpenseRate': 40, 'czRegime': 'pausal', 'czPausalBand': 2}}},
        {'name': 'band2_60pct', 'income_key': 'czSelfReceipts', 'case': {'adult': {'czExpenseRate': 60, 'czRegime': 'pausal', 'czPausalBand': 2}}},
        {'name': 'band2_voluntary', 'income_key': 'czSelfReceipts', 'case': {'adult': {'czExpenseRate': 40, 'czRegime': 'pausal', 'czPausalBand': 2}}},
        {'name': 'band3_40pct', 'income_key': 'czSelfReceipts', 'case': {'adult': {'czExpenseRate': 40, 'czRegime': 'pausal', 'czPausalBand': 3}}},
        {'name': 'band3_voluntary', 'income_key': 'czSelfReceipts', 'case': {'adult': {'czExpenseRate': 60, 'czRegime': 'pausal', 'czPausalBand': 3}}},
    ],
    'note': 'Official 2026 monthly paušální daň schedule (post-amendment Band 1 = 9,162 Kč/mo, Band 2 = 16,745 Kč/mo, Band 3 = 27,139 Kč/mo).',
}

INPUTS = {
    'rozhodné příjmy ze samostatné činnosti': 'adult.czSelfReceipts',
    'výdajový paušál (%)': 'adult.czExpenseRate',
    'paušální režim': "adult.czRegime = 'pausal'",
    'pásmo paušálního režimu (1, 2, 3)': 'adult.czPausalBand',
}

BAND_ANNUAL = {
    1: {'1100': 100 * 12, '2100': (5756 + 3306) * 12},
    2: {'1100': 4963 * 12, '2100': (8191 + 3591) * 12},
    3: {'1100': 9320 * 12, '2100': (12527 + 5292) * 12},
}

SPECS = [
    ('band1_40pct', 1, 40, [200_000, 500_000, 800_000, 1_000_000], [1_000_000]),
    ('band1_60pct', 1, 60, [400_000, 1_000_000, 1_200_000, 1_500_000], [1_000_000, 1_500_000]),
    ('band1_80pct', 1, 80, [400_000, 1_000_000, 1_500_000, 1_800_000, 2_000_000], [1_000_000, 1_500_000, 2_000_000]),
    ('band2_40pct', 2, 40, [1_000_001, 1_200_000, 1_500_000], [1_000_000, 1_500_000]),
    ('band2_60pct', 2, 60, [1_500_001, 1_800_000, 2_000_000], [1_500_000, 2_000_000]),
    ('band2_voluntary', 2, 40, [500_000], [1_000_000]),
    ('band3_40pct', 3, 40, [1_500_001, 1_800_000, 2_000_000], [1_500_000, 2_000_000]),
    ('band3_voluntary', 3, 60, [800_000], [1_500_000]),
]


def points():
    pts = []
    for fam, band, er, receipts, edges in SPECS:
        out = BAND_ANNUAL[band]
        for r in receipts:
            pts.append(F.pt(
                fam,
                {'adult': {'czSelfReceipts': r, 'czExpenseRate': er, 'czRegime': 'pausal', 'czPausalBand': band}},
                r,
                out,
                edges=edges,
            ))
    return F.number(pts)


run = F.runner(ID, points)
