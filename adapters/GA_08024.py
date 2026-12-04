"""Fixed-point adapter for Gabon Direction Générale des Impôts (DGI) — Contribution Foncière Unique (CFU), 2026.

Official source: https://dgi.ga/cfu/ (fetched to raw/GA_08024/cfu.html, Copyright 2026 DGI).
Published rules & figures on the official DGI page:
  - Abatement: 5% off valeur locative ("réduite d'un abattement de 5%").
  - Rate: 3% for owner's primary residence ("3% pour la résidence principale du propriétaire") and
    15% for all other properties ("15% pour les autres propriétés": secondary homes, rented properties,
    and corporate balance-sheet properties).
  - Annual rental value: valeur_locative = loyer_mensuel * 12.
    Printed example: Monsieur NDONG rents his house at 100,000 FCFA/month -> valeur locative = 1,200,000 FCFA
    (CFU at 15% after 5% abatement = 1,200,000 * 0.95 * 0.15 = 171,000 FCFA).
  - Corporate balance-sheet properties ("biens inscrits à l'actif du bilan des entreprises"):
    valeur locative = 10% of market/balance-sheet value ("10% de la valeur vénale"), taxed at 15% after 5% abatement.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed

URL = 'https://dgi.ga/cfu/'

META = {
    'id': 'GA_08024',
    'country': 'GA',
    'tax': 'Contribution Foncière Unique (CFU)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'url': URL,
    'currency': 'XAF',
    'headings': {
        '4100': 'Contribution Foncière Unique (CFU), XAF',
    },
    'points': True,
    'families': [
        {'name': 'primary_residence_3pct', 'income_key': 'rentalValue', 'case': {'kind': 'household'}},
        {'name': 'other_property_15pct', 'income_key': 'rentalValue', 'case': {'kind': 'household'}},
    ],
    'extra_inputs': ['corporate_balance_sheet_property'],
    'notes': 'Fixed-point adapter from Gabon DGI CFU page (2026): 5% abatement on valeur locative, 3% primary residence, 15% other properties (incl. printed 1,200,000 FCFA example).',
}

RENTAL_VALUES = [600_000, 1_200_000, 2_400_000, 6_000_000, 12_000_000, 24_000_000]


def points():
    pts = []
    for vl in RENTAL_VALUES:
        cfu_primary = round(vl * 0.95 * 0.03, 2)
        pts.append(_fixed.pt(
            'primary_residence_3pct',
            {'kind': 'household', 'ext': {'assets': [{'kind': 'home', 'value': vl * 10, 'rentalValue': vl}]}},
            vl,
            {'4100': cfu_primary},
            note=f'DGI CFU: primary residence 3% on 95% of valeur locative {vl:,} XAF',
        ))
    for vl in RENTAL_VALUES:
        cfu_other = round(vl * 0.95 * 0.15, 2)
        tag = ' (printed M. NDONG 100,000 FCFA/mo example)' if vl == 1_200_000 else ''
        pts.append(_fixed.pt(
            'other_property_15pct',
            {'kind': 'household', 'ext': {'assets': [{'kind': 'realEstate', 'value': vl * 10, 'rentalValue': vl}]}},
            vl,
            {'4100': cfu_other},
            note=f'DGI CFU: other/rented property 15% on 95% of valeur locative {vl:,} XAF{tag}',
        ))
    return _fixed.number(pts)


def extra_points():
    pts = []
    for vv in (10_000_000, 50_000_000, 100_000_000):
        vl = vv * 0.10
        cfu = round(vl * 0.95 * 0.15, 2)
        pts.append(_fixed.pt(
            'corporate_balance_sheet_15pct',
            {'kind': 'company', 'profit': 0, 'turnover': 0, 'extra': {'corporate_balance_sheet_property': True, 'valeur_venale': vv}},
            vv,
            {'4100': cfu},
            note=f'DGI CFU: corporate balance-sheet asset, valeur locative = 10% of {vv:,} XAF, 5% abatement, 15% rate',
        ))
    return pts


run = _fixed.runner(META['id'], points, raw_name='cfu.html')
