"""Peru: Impuesto al Patrimonio Vehicular (TUO Ley de Tributación Municipal D.S. 156-2004-EF Arts. 30, 32, 33).
1% of vehicle value for 3 years from first registration; minimum 1.5% of UIT on Jan 1 (2026 UIT = S/ 5,500, D.S. N° 301-2025-EF -> min S/ 82.50).
Original URL: https://www.gob.pe/22227-calculadora-impuesto-vehicular
Official alternative URLs:
  https://diariooficial.elperuano.pe/Normas/obtenerDocumento?idNorma=29 (TUO Ley de Tributación Municipal Arts. 30-33)
  https://www.sunat.gob.pe/indicestasas/uit.html (SUNAT UIT table: 2026 = S/ 5,500, D.S. N° 301-2025-EF)
Fixed-point adapter (b02, 2026-11-30). Source saved in raw/PE_flgobpe2/ and raw/PE_flgobpe2_alt/.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'PE_flgobpe2'
META = {
    'id': ID,
    'country': 'PE',
    'tax': 'Impuesto al Patrimonio Vehicular (1% of value, min 1.5% UIT, 3 years from first reg)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'vehicle',
    'points': True,
    'currency': 'PEN',
    'url': 'https://diariooficial.elperuano.pe/Normas/obtenerDocumento?idNorma=29',
    'headings': {'5200': 'Impuesto al Patrimonio Vehicular, PEN'},
    'families': [
        {
            'name': 'within_3_years',
            'income_key': 'value',
            'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'firstRegYear': 2024},
        },
        {
            'name': 'over_3_years',
            'income_key': 'value',
            'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'firstRegYear': 2022},
        },
    ],
    'law_urls': [
        'https://diariooficial.elperuano.pe/Normas/obtenerDocumento?idNorma=29',
        'https://www.sunat.gob.pe/indicestasas/uit.html',
    ],
}
INPUTS = {'vehicle acquisition/referential value (PEN)': 'value', 'first registration year': 'firstRegYear'}

UIT_2026 = 5500
MIN_TAX_2026 = 0.015 * UIT_2026  # 82.50 PEN

CASES = [
    ('within_3_years', 2025, 5000, MIN_TAX_2026),
    ('within_3_years', 2025, 8250, 82.50),
    ('within_3_years', 2024, 15000, 150.0),
    ('within_3_years', 2024, 30000, 300.0),
    ('within_3_years', 2024, 50000, 500.0),
    ('within_3_years', 2023, 80000, 800.0),
    ('within_3_years', 2023, 120000, 1200.0),
    ('within_3_years', 2025, 200000, 2000.0),
    ('over_3_years', 2022, 50000, 0.0),
    ('over_3_years', 2020, 80000, 0.0),
]


def points():
    out = []
    for fam, yr, val, tax in CASES:
        out.append(F.pt(
            fam,
            {'kind': 'vehicle', 'vehicleKind': 'car', 'firstRegYear': yr, 'value': val},
            val, {'5200': tax}, [],
        ))
    return F.number(out)


run = F.runner(ID, points)


def snap(x):
    return round(x, 2)
