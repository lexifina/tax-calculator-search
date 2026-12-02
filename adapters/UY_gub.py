"""Uruguay DGI: Estimación del IRPF individual - Período 2025 (IRPF_2025.xlsx).

Official Spreadsheet:
  Dirección General Impositiva (DGI) - Uruguay
  URL: https://www.gub.uy/direccion-general-impositiva/sites/direccion-general-impositiva/files/2025-11/IRPF_2025.xlsx
Saved copy: raw/UY_gub/source.xlsx

Key 2025 parameters from sheet 'Parámetros':
  - BPC (I9) = 6,576 UYU
  - Opción Art. 78 ter Decreto Nº 148/007 (I11) = 784,800 UYU (dependent-only
    gross wages <= 784,800 UYU yield IRPF = 0 in cell I39)
  - Income brackets (annualized, 12 months): 0..84 BPC (552,384) 0%,
    84..120 BPC (789,120) 10%, 120..180 BPC (1,183,680) 15%,
    180..360 BPC (2,367,360) 24%, 360..600 BPC (3,945,600) 25%,
    600..900 BPC (5,918,400) 27%, 900..1380 BPC (9,074,880) 31%, >1380 BPC 36%.
  - Deduction credit rate: 14% if nominal wages <= 180 BPC (1,183,680), else 8%.
  - Child deduction (J51:J55): 20 BPC (131,520) per non-disabled child (<18) at 100%.

Note: Social security contributions (J64:J66: Aportes Jubilatorios, FONASA, FRL)
are manual user inputs in IRPF_2025.xlsx and are not computed by the workbook.
Points <= 784,800 UYU (Art. 78 ter simplified regime / 0% bracket) yield IRPF = 0
regardless of manual SSC entries and are placed in points(). Points > 784,800 UYU
depend on manual SSC input and are placed in extra_points().
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'UY_gub'
URL = 'https://www.gub.uy/direccion-general-impositiva/sites/direccion-general-impositiva/files/2025-11/IRPF_2025.xlsx'

BPC = 6576.0
ART78_TER_LIMIT = 784800.0
BRACKETS_2025 = [
    (84 * BPC, 0.00),
    (120 * BPC, 0.10),
    (180 * BPC, 0.15),
    (360 * BPC, 0.24),
    (600 * BPC, 0.25),
    (900 * BPC, 0.27),
    (1380 * BPC, 0.31),
    (None, 0.36),
]

META = {
    'id': ID,
    'country': 'UY',
    'tax': 'personal income tax (IRPF Categoría II)',
    'tax_year': 2025,
    'model_year': 2025,
    'kind': 'spreadsheet',
    'case_kind': 'household',
    'points': True,
    'currency': 'UYU',
    'url': URL,
    'headings': {'1100': 'IRPF Categoría II (período 2025)'},
    'families': [
        {
            'name': 'single',
            'income_key': 'wages',
            'case': {'age': 35, 'married': False, 'children': []},
        },
        {
            'name': 'single_1child',
            'income_key': 'wages',
            'case': {'age': 35, 'married': False, 'children': [5]},
        },
    ],
    'extra_inputs': {
        'ssc': 'Manual social security contributions (J64:J66: Aportes Jubilatorios, FONASA, FRL) entered by user in IRPF_2025.xlsx',
    },
    'note': 'DGI IRPF_2025.xlsx: points <= 784,800 UYU (Art. 78 ter / 0% band) in points(); higher bands needing manual SSC entry in extra_points().',
}

INPUTS = {
    'J22 (Ingresos nominales dependientes)': 'wages',
    'D51:E51 (Hijos menores a cargo)': 'children',
}


def _irpf_sheet(wages, ssc=0.0, n_children=0):
    if wages <= ART78_TER_LIMIT:
        return 0.0
    gross_tax = F.brackets(wages, BRACKETS_2025)
    ded_base = ssc + n_children * (20.0 * BPC)
    ded_rate = 0.14 if wages <= 180.0 * BPC else 0.08
    return max(0.0, gross_tax - ded_base * ded_rate)


def points():
    pts = []
    for w in (300000, 552384, 650000, 750000, 780000, 784800):
        pts.append(
            F.pt(
                'single',
                {'age': 35, 'married': False, 'children': [], 'wages': float(w)},
                float(w),
                {'1100': _irpf_sheet(float(w))},
                edges=(552384.0, 784800.0),
                note=f'IRPF_2025.xlsx wages={w} (Art. 78 ter <= 784,800 / 0% bracket <= 552,384)',
            )
        )
    return F.number(pts)


def extra_points():
    pts = []
    for w in (900000, 1200000, 1500000, 2500000, 4000000, 6000000, 9500000):
        pts.append(
            F.pt(
                'single',
                {'age': 35, 'married': False, 'children': [], 'wages': float(w), 'extra': {'ssc': 0.0}},
                float(w),
                {'1100': _irpf_sheet(float(w), ssc=0.0, n_children=0)},
                note=f'IRPF_2025.xlsx gross schedule wages={w} with manual ssc=0 (unadjusted for J64:J66)',
            )
        )
    pts.append(
        F.pt(
            'single_1child',
            {'age': 35, 'married': False, 'children': [5], 'wages': 1500000.0, 'extra': {'ssc': 0.0}},
            1500000.0,
            {'1100': _irpf_sheet(1500000.0, ssc=0.0, n_children=1)},
            note='IRPF_2025.xlsx wages=1,500,000, 1 child (20 BPC * 8% credit), manual ssc=0',
        )
    )
    return pts


run = F.runner(ID, points, raw_name='source.xlsx')


def snap(x):
    return round(float(x), 2)
