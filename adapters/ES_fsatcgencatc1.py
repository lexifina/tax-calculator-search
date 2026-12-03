"""Spain (Catalonia): Impuesto sobre Sucesiones (ISD Herencies) 2026 (fixed-point adapter).

Official source: https://atc.gencat.cat/ca/tributs/isd/herencies/tarifa-coeficients-multiplicadors/
Saved in raw/ES_fsatcgencatc1/tarifa.html (standing tariff since 01.01.2010, in force in 2026).

General progressive tariff (base liquidable, EUR):
  - 0 .. 50,000: 7% (quota integra 0)
  - 50,000 .. 150,000: 11% (quota integra 3,500)
  - 150,000 .. 400,000: 17% (quota integra 14,500)
  - 400,000 .. 800,000: 24% (quota integra 57,000)
  - > 800,000: 32% (quota integra 153,000)

Multiplier for Grup IV (unrelated, patrimoni preexistent <= 500,000 EUR): 2.0000 (no kinship reduction or bonificacio).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'ES_fsatcgencatc1'

META = {
    'id': ID,
    'country': 'ES',
    'tax': 'Catalonia inheritance tax (ISD Herencies)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'transfer',
    'points': True,
    'currency': 'EUR',
    'url': 'https://atc.gencat.cat/ca/tributs/isd/herencies/tarifa-coeficients-multiplicadors/',
    'headings': {'4300': 'Impuesto sobre Sucesiones (Catalonia ISD, EUR)'},
    'families': [
        {
            'name': 'catalonia_isd_inheritance_unrelated',
            'income_key': 'amount',
            'case': {
                'kind': 'transfer',
                'transfer': 'inheritance',
                'relation': 'unrelated',
                'region': 'Catalonia',
            },
        },
    ],
    'note': 'ATC Catalonia ISD inheritance tariff (in force 2026), Grup IV (unrelated, mult 2.0000, zero reductions/bonificacio).',
}

INPUTS = {'Base liquidable herencia (EUR)': 'amount'}


def isd_base_tax(b):
    if b <= 50_000:
        return b * 0.07
    elif b <= 150_000:
        return 3_500.0 + (b - 50_000) * 0.11
    elif b <= 400_000:
        return 14_500.0 + (b - 150_000) * 0.17
    elif b <= 800_000:
        return 57_000.0 + (b - 400_000) * 0.24
    else:
        return 153_000.0 + (b - 800_000) * 0.32


def points():
    edges = [50_000, 150_000, 400_000, 800_000]
    amounts = [
        10_000, 49_999, 50_000, 50_001,
        100_000, 149_999, 150_000, 150_001,
        250_000, 399_999, 400_000, 400_001,
        500_000, 799_999, 800_000, 800_001,
        1_000_000, 2_000_000,
    ]
    pts = []
    for a in amounts:
        tax = round(isd_base_tax(a) * 2.0, 2)
        case = {
            'kind': 'transfer',
            'transfer': 'inheritance',
            'amount': a,
            'relation': 'unrelated',
            'region': 'Catalonia',
        }
        pts.append(F.pt('catalonia_isd_inheritance_unrelated', case, a, {'4300': tax}, edges=edges))
    return F.number(pts)


run = F.runner(ID, points, raw_name='tarifa.html')
