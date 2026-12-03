"""Spain (Catalonia): Impuesto sobre Transmisiones Patrimoniales Onerosas (TPO) 2026 (fixed-point adapter).

Official source: https://atc.gencat.cat/ca/tributs/itpajd/tpo/tarifes-tipus/
Saved in raw/ES_fsatcgencatc0/tarifa.html (Tarifa general de transmissio d'immobles, vigent des del 27.06.2025, in force in 2026).

General progressive scale (immobles):
  - Up to 600,000 EUR: 10% (quota integra 0)
  - 600,000 .. 900,000 EUR: 11% (quota integra 60,000)
  - 900,000 .. 1,500,000 EUR: 12% (quota integra 93,000)
  - Over 1,500,000 EUR: 13% (quota integra 165,000)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'ES_fsatcgencatc0'

META = {
    'id': ID,
    'country': 'ES',
    'tax': 'Catalonia real property transfer tax (ITP/TPO)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'transfer',
    'points': True,
    'currency': 'EUR',
    'url': 'https://atc.gencat.cat/ca/tributs/itpajd/tpo/tarifes-tipus/',
    'headings': {'4400': 'Impuesto sobre Transmisiones Patrimoniales (Catalonia TPO, EUR)'},
    'families': [
        {
            'name': 'catalonia_tpo_general',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
                'buyer': 'individual',
                'region': 'Catalonia',
            },
        },
    ],
    'note': 'ATC Catalonia TPO real estate progressive tariff (effective 27.06.2025, in force 2026): 10% <=600k, 11% 600k-900k, 12% 900k-1.5M, 13% >1.5M.',
}

INPUTS = {'Valor real del immoble (EUR)': 'price'}


def tpo_tax(price):
    if price <= 600_000:
        return round(price * 0.10, 2)
    elif price <= 900_000:
        return round(60_000.0 + (price - 600_000) * 0.11, 2)
    elif price <= 1_500_000:
        return round(93_000.0 + (price - 900_000) * 0.12, 2)
    else:
        return round(165_000.0 + (price - 1_500_000) * 0.13, 2)


def points():
    edges = [600_000, 900_000, 1_500_000]
    prices = [
        100_000, 250_000, 500_000, 599_999, 600_000, 600_001,
        750_000, 899_999, 900_000, 900_001,
        1_000_000, 1_250_000, 1_499_999, 1_500_000, 1_500_001,
        2_000_000, 3_000_000,
    ]
    pts = []
    for p in prices:
        case = {
            'kind': 'transfer',
            'transfer': 'property',
            'price': p,
            'asset_kind': 'home',
            'buyer': 'individual',
            'region': 'Catalonia',
        }
        pts.append(F.pt('catalonia_tpo_general', case, p, {'4400': tpo_tax(p)}, edges=edges))
    return F.number(pts)


run = F.runner(ID, points, raw_name='tarifa.html')
