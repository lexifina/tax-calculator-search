"""Argentina (Tucuman): Direccion General de Rentas - Tasas de Interes table (fixed-point adapter).

Official published rate table:
  https://www.rentastucuman.gob.ar/nomina/rentastuc2/calculodeintereses/controlador/tasaDeInteres.php
Saved snapshot: raw/AR_rentastucutasadeinte/tasaDeInteres.txt (fetched 2026-12-02).
Rates effective from 01/04/2025 through 2026:
  - Intereses Resarcitorios (Art. 51 Ley 5121): 4% monthly / 0.133333% daily
  - Intereses Punitorios (Art. 90 Ley 5121): 5% monthly / 0.166667% daily
Heading 6000 (other taxes / statutory late-payment interest; model gap).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AR_rentastucutasadeinte'
URL = 'https://www.rentastucuman.gob.ar/nomina/rentastuc2/calculodeintereses/controlador/tasaDeInteres.php'
PRINCIPALS = [50_000, 100_000, 250_000, 500_000, 1_000_000]
DAYS = 90

META = {
    'id': ID,
    'country': 'AR',
    'tax': 'Tucuman DGR statutory tax interest rate table (Art. 51 & Art. 90 Ley 5121)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'ARS',
    'url': URL,
    'headings': {
        '6000': '90-day statutory interest from published daily rate table (ARS)',
    },
    'families': [
        {'name': 'tucuman_resarcitorio_art51_90d'},
        {'name': 'tucuman_punitorio_art90_90d'},
    ],
    'edges': [],
    'law_urls': [URL],
    'law_keywords': ['Ley 5121', 'Art.51', 'Art.90', '0.133333', '0.166667'],
}

INPUTS = {
    'principal': 'unpaid tax principal (ARS)',
    'days': '90 days overdue (fixed)',
    'rate_type': 'resarcitorio (Art. 51, 0.133333%/day) or punitorio (Art. 90, 0.166667%/day)',
}


def points():
    pts = []
    for fam, rate, note in (
        ('tucuman_resarcitorio_art51_90d', 0.00133333, 'Art. 51 Ley 5121, 0.133333%/day x 90d'),
        ('tucuman_punitorio_art90_90d', 0.00166667, 'Art. 90 Ley 5121, 0.166667%/day x 90d'),
    ):
        for amt in PRINCIPALS:
            c = {
                'wages': amt,
                'household': {'region': 'Tucuman'},
                'extra': {'principal': amt, 'days': DAYS, 'rate_type': fam},
            }
            pts.append(F.pt(fam, c, amt, {'6000': amt * rate * DAYS}, note=note))
    return F.number(pts)


run = F.runner(ID, points, raw_name='tasaDeInteres.txt')
