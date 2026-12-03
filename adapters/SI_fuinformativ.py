"""Slovenia: FURS Informative Excise Duty Calculator for Alcohol and Alcoholic Beverages
(Informativni izračun trošarine za alkohol in alkoholne pijače, ZTro-1, Ur. l. RS št. 35/25,
rates in force from 1. 6. 2025 through 2026).

Official workbook downloaded to raw/SI_fuinformativ/alkohol.xlsx
(sha256: 3d8eeb83ba1c4b747df88abacfca1cf5a113e26973a865088fc92e7371e3ac72).
Exact workbook formulas (Sheet 1, rates on Sheet 2 Šifrant):
  - Pivo (beer): C3*B3/100*12.95  (EUR 12.95 per 1 vol% per 1 hl = 100 L)
  - Vmesne pijače (intermediate products): ROUND(B4/100,4)*141.24  (EUR 141.24 per hl)
  - Drug etilni alkohol (spirits): ROUND(C5*B5/10000,4)*1412.4  (EUR 1,412.40 per hl pure alcohol)
  - Mirna/peneča vina, fermentirane pijače (wine): 0 EUR/hl
  - Mali proizvajalec piva / žganja (small producer): 50% of standard beer/spirits rate
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'SI_fuinformativ'
URL = 'https://www.fu.gov.si/fileadmin/Internet/Davki_in_druge_dajatve/Podrocja/Trosarine/Opis/Informativni_izracun_trosarine_za_alkohol_in_alkoholne_pijace.xlsx'

META = {
    'id': ID,
    'country': 'SI',
    'url': URL,
    'tax': 'Trošarina za alkohol in alkoholne pijače (Alcohol excise duty 2025/2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'xlsx',
    'case_kind': 'household',
    'points': True,
    'currency': 'EUR',
    'headings': {
        '5121': 'Trošarina za alkohol in alkoholne pijače (EUR)',
    },
    'families': [
        {'name': 'beer_4_5pct', 'income_key': 'quantity_ml', 'case': {'age': 40}},
        {'name': 'beer_5_0pct', 'income_key': 'quantity_ml', 'case': {'age': 40}},
        {'name': 'beer_6_5pct', 'income_key': 'quantity_ml', 'case': {'age': 40}},
        {'name': 'spirits_40pct', 'income_key': 'quantity_ml', 'case': {'age': 40}},
        {'name': 'spirits_50pct', 'income_key': 'quantity_ml', 'case': {'age': 40}},
        {'name': 'wine_still_12pct', 'income_key': 'quantity_ml', 'case': {'age': 40}},
    ],
    'extra_inputs': ['small_brewery_under_20000_hl', 'intermediate_products', 'small_distiller'],
    'law_urls': [URL],
    'law_keywords': ['ZTro-1', 'Ur. l. RS 35/25', '12,95', '141,24', '1412,40'],
}

RATE_BEER = 12.95         # EUR per vol% per hl (100 L)
RATE_INTERMEDIATE = 141.24 # EUR per hl (100 L)
RATE_SPIRITS = 1412.40    # EUR per hl pure alcohol (100% vol)


def _beer_duty(vol_ml, abv_bp):
    litres = vol_ml / 1000.0
    abv_pct = abv_bp / 100.0
    return round(abv_pct * litres / 100.0 * RATE_BEER, 2)


def _spirits_duty(vol_ml, abv_bp):
    litres = vol_ml / 1000.0
    abv_pct = abv_bp / 100.0
    hl_pure = round(abv_pct * litres / 10000.0, 4)
    return round(hl_pure * RATE_SPIRITS, 2)


def _intermediate_duty(vol_ml):
    litres = vol_ml / 1000.0
    return round(round(litres / 100.0, 4) * RATE_INTERMEDIATE, 2)


def points(year=2026):
    pts = []
    for fam, abv_bp, vols in [
        ('beer_4_5pct', 450, [10_000, 50_000, 100_000, 500_000, 1_000_000, 5_000_000]),
        ('beer_5_0pct', 500, [10_000, 50_000, 100_000, 500_000, 1_000_000, 5_000_000]),
        ('beer_6_5pct', 650, [10_000, 100_000, 500_000, 1_000_000]),
    ]:
        for q in vols:
            c = {'age': 40, 'ext': {'consumption': [{'good': 'beer', 'amount': 0, 'quantity': q, 'abvBp': abv_bp}]}}
            pts.append(F.pt(fam, c, q, {'5121': _beer_duty(q, abv_bp)}, [0]))
    for fam, abv_bp, vols in [
        ('spirits_40pct', 4000, [1_000, 10_000, 50_000, 100_000, 500_000, 1_000_000]),
        ('spirits_50pct', 5000, [10_000, 100_000, 500_000, 1_000_000]),
    ]:
        for q in vols:
            c = {'age': 40, 'ext': {'consumption': [{'good': 'spirits', 'amount': 0, 'quantity': q, 'abvBp': abv_bp}]}}
            pts.append(F.pt(fam, c, q, {'5121': _spirits_duty(q, abv_bp)}, [0]))
    for q in [10_000, 100_000, 1_000_000]:
        c = {'age': 40, 'ext': {'consumption': [{'good': 'wine', 'amount': 0, 'quantity': q, 'abvBp': 1200}]}}
        pts.append(F.pt('wine_still_12pct', c, q, {'5121': 0.0}, [0]))
    return F.number(pts)


def extra_points(year=2026):
    pts = []
    for q in [100_000, 1_000_000]:
        pts.append(F.pt('small_brewery_beer_5pct', {'extra': {'good': 'beer', 'small_producer': True, 'quantity_ml': q, 'abvBp': 500}},
                        q, {'5121': round(_beer_duty(q, 500) / 2.0, 2)}, [0]))
        pts.append(F.pt('intermediate_products', {'extra': {'good': 'intermediate', 'quantity_ml': q}},
                        q, {'5121': _intermediate_duty(q)}, [0]))
        pts.append(F.pt('small_distiller_spirits_40pct', {'extra': {'good': 'spirits', 'small_producer': True, 'quantity_ml': q, 'abvBp': 4000}},
                        q, {'5121': round(_spirits_duty(q, 4000) / 2.0, 2)}, [0]))
    return pts


run = F.runner(ID, points, raw_name='alkohol.xlsx')
