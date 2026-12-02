"""Finland: Verohallinto Alcohol Tax Table 2026 (Alkoholi- ja alkoholijuomaverotaulukko 1.1.2026-31.12.2026).
Original URL (cookie/JS-gated): https://avoinomavero.vero.fi/?Language=FIN&Link=AlcTaxCalculator
Official Route 3 source: https://www.vero.fi/yritykset-ja-yhteisot/verot-ja-maksut/valmisteverotus/alkoholijuomavero/alkoholi-ja-alkoholijuomaverotaulukko/
Saved in raw/FI_avoinomave/vero_alctax_table.html (Act 1471/1994 as amended by 1051/2025 and 1099/2025).
Fixed-point adapter (b03, 2026-12-01).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'FI_avoinomave'
ORIG_URL = 'https://avoinomavero.vero.fi/?Language=FIN&Link=AlcTaxCalculator'
TABLE_URL = 'https://www.vero.fi/yritykset-ja-yhteisot/verot-ja-maksut/valmisteverotus/alkoholijuomavero/alkoholi-ja-alkoholijuomaverotaulukko/'

META = {
    'id': ID,
    'country': 'FI',
    'url': ORIG_URL,
    'tax': 'Alkoholijuomavero (Alcohol and alcoholic beverage excise duty 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'EUR',
    'headings': {
        '5121': 'Alkoholijuomavero (EUR)',
    },
    'families': [
        {'name': 'beer_over_3_5pct', 'income_key': 'quantity_ml', 'case': {'age': 40}},
        {'name': 'beer_0_5_to_3_5pct', 'income_key': 'quantity_ml', 'case': {'age': 40}},
        {'name': 'wine_8_to_15pct', 'income_key': 'quantity_ml', 'case': {'age': 40}},
        {'name': 'wine_2_8_to_5_5pct', 'income_key': 'quantity_ml', 'case': {'age': 40}},
        {'name': 'spirits_over_10pct', 'income_key': 'quantity_ml', 'case': {'age': 40}},
        {'name': 'spirits_2_8_to_10pct', 'income_key': 'quantity_ml', 'case': {'age': 40}},
    ],
    'secondary_source': {
        'route': 3,
        'url': TABLE_URL,
        'snapshot': '2026-12-01 (sha256 a89d3ceb2b7550e6375ab8f96d610fa43be1335077286b5d915c0c79203c732f)',
        'note': 'Official Vero 2026 alcohol excise duty table (1.1.2026-31.12.2026) implementing Act 1471/1994 (1051/2025, 1099/2025).',
    },
    'law_urls': [TABLE_URL, 'https://www.finlex.fi/fi/lainsaadanto/1994/1471'],
    'law_keywords': ['1471/1994', '1051/2025', '36,71', '504,97', '56,28'],
}

# (family, good, abv_bp, rate_eur_per_l_pure_or_bev, on_pure_alcohol)
GROUPS = [
    ('beer_over_3_5pct', 'beer', 500, 36.71, True),       # group 12: >3.5% -> 36.71 snt/cl pure alc
    ('beer_0_5_to_3_5pct', 'beer', 280, 28.75, True),     # group 11: >0.5-3.5% -> 28.75 snt/cl pure alc
    ('wine_8_to_15pct', 'wine', 1200, 5.0497, False),     # group 24: >8-15% -> 504.97 snt/l beverage
    ('wine_2_8_to_5_5pct', 'wine', 500, 2.1902, False),   # group 22: >2.8-5.5% -> 219.02 snt/l beverage
    ('spirits_over_10pct', 'spirits', 4000, 56.28, True), # group 43: >10% -> 56.28 snt/cl pure alc
    ('spirits_2_8_to_10pct', 'spirits', 800, 55.57, True),# group 42: >2.8-10% -> 55.57 snt/cl pure alc
]
VOLS_ML = [100_000, 500_000, 1_000_000, 10_000_000]  # 100 L, 500 L, 1000 L, 10000 L

def _duty_eur(vol_ml, abv_bp, rate, on_pure):
    litres = vol_ml / 1000.0
    units = litres * (abv_bp / 10000.0) if on_pure else litres
    return round(units * rate, 2)

def points(year=2026):
    pts = []
    for fam, good, abv_bp, rate, on_pure in GROUPS:
        for q in VOLS_ML:
            c = {'age': 40, 'ext': {'consumption': [{'good': good, 'amount': 0, 'quantity': q, 'abvBp': abv_bp}]}}
            pts.append(F.pt(fam, c, q, {'5121': _duty_eur(q, abv_bp, rate, on_pure)},
                            [0]))
    return F.number(pts)

run = F.runner(ID, points, raw_name='vero_alctax_table.html')
