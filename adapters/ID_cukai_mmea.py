"""Indonesia: Direktorat Jenderal Bea dan Cukai — Tarif Cukai EA, MMEA, dan KMEA (PMK 160/2023).
URL: https://www.beacukai.go.id/tarif-cukai-ea-mmea-kmea
Fixed-point adapter (worker b66, 30 Nov 2026). Source saved once: raw/ID_cukai_mmea/source.txt.
Published rates (in force from 1 Jan 2024 under PMK 160/2023, still current on DJBC portal):
  - MMEA Golongan A (ABV <= 5%): Rp 16,500 / L (domestic & imported)
  - MMEA Golongan B (5% < ABV <= 20%): Rp 42,500 / L (domestic), Rp 53,000 / L (imported)
  - MMEA Golongan C (20% < ABV <= 55%): Rp 101,000 / L (domestic), Rp 152,000 / L (imported)
  - EA (etil alkohol): Rp 20,000 / L; KMEA cair: Rp 228,000 / L; KMEA padat: Rp 1,000 / g
Domestic MMEA Gol A/B/C points are in points(); imported Gol B/C and EA/KMEA require origin/good inputs not on the
consumption basket, so they live in extra_points().
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'ID_cukai_mmea'
URL = 'https://www.beacukai.go.id/tarif-cukai-ea-mmea-kmea'

META = {
    'id': ID,
    'country': 'ID',
    'tax': 'Cukai Minuman Mengandung Etil Alkohol (MMEA)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'IDR',
    'url': URL,
    'headings': {'5121:Cukai MMEA golongan A,Cukai MMEA golongan B,Cukai MMEA golongan C': 'Cukai MMEA (PMK 160/2023)'},
    'families': [
        {'name': 'mmea_gol_a_domestic', 'income_key': 'quantity_ml', 'case': {'age': 40}},
        {'name': 'mmea_gol_b_domestic', 'income_key': 'quantity_ml', 'case': {'age': 40}},
        {'name': 'mmea_gol_c_domestic', 'income_key': 'quantity_ml', 'case': {'age': 40}},
    ],
    'extra_inputs': {
        'origin': 'domestic vs imported (PMK 160/2023: Gol B import Rp 53,000/L, Gol C import Rp 152,000/L)',
        'good_ea_kmea': 'etil alkohol (Rp 20,000/L), KMEA cair (Rp 228,000/L), KMEA padat (Rp 1,000/g)',
    },
    'law_urls': [URL],
    'law_keywords': ['PMK', '160', '2023', 'MMEA', 'Golongan A', '16.500', '42.500', '101.000'],
    'note': 'Official DJBC rate table (PMK 160/2023, in force 2024-2026). Consumption quantity in model is in mL (1000 mL = 1 L).',
}

INPUTS = {
    'volume (mL)': 'ext.consumption[0].quantity (1000 mL = 1 L)',
    'ABV (basis points)': 'ext.consumption[0].abvBp (e.g. 450 = 4.5%, 1200 = 12%, 4000 = 40%)',
}

HEAD = '5121:Cukai MMEA golongan A,Cukai MMEA golongan B,Cukai MMEA golongan C'
VOLS_ML = [500, 1_000, 2_000, 5_000, 10_000]
DOMESTIC_GROUPS = [
    ('mmea_gol_a_domestic', 'beer', 450, 16_500),
    ('mmea_gol_b_domestic', 'wine', 1_200, 42_500),
    ('mmea_gol_c_domestic', 'spirits', 4_000, 101_000),
]


def points():
    out = []
    for fam, good, abv_bp, rate_per_l in DOMESTIC_GROUPS:
        for q_ml in VOLS_ML:
            c = {'age': 40, 'ext': {'consumption': [{'good': good, 'amount': 100_000, 'quantity': q_ml, 'abvBp': abv_bp}]}}
            tax = rate_per_l * (q_ml / 1_000.0)
            out.append(F.pt(fam, c, q_ml, {HEAD: tax}))
    return F.number(out)


def extra_points():
    out = []
    for fam, good, abv_bp, rate_per_l in [
        ('mmea_gol_a_imported', 'beer', 450, 16_500),
        ('mmea_gol_b_imported', 'wine', 1_200, 53_000),
        ('mmea_gol_c_imported', 'spirits', 4_000, 152_000),
    ]:
        for q_ml in [1_000, 5_000]:
            c = {'age': 40, 'ext': {'consumption': [{'good': good, 'amount': 100_000, 'quantity': q_ml, 'abvBp': abv_bp}]}, 'extra': {'origin': 'imported'}}
            out.append(F.pt(fam, c, q_ml, {HEAD: rate_per_l * (q_ml / 1_000.0)}))
    for fam, unit_rate in [('ea', 20_000), ('kmea_cair', 228_000)]:
        for q_ml in [1_000, 5_000]:
            c = {'age': 40, 'extra': {'good_ea_kmea': fam, 'quantity_ml': q_ml}}
            out.append(F.pt(fam, c, q_ml, {'5121': unit_rate * (q_ml / 1_000.0)}))
    for q_g in [100, 1_000]:
        c = {'age': 40, 'extra': {'good_ea_kmea': 'kmea_padat', 'quantity_g': q_g}}
        out.append(F.pt('kmea_padat', c, q_g, {'5121': 1_000 * q_g}))
    return out


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
