"""Uruguay DGI: Simulador IRPF mensual (Categoría II - Rentas del Trabajo) — Período 2026 (vigencia 1/02/2026).

Official Spreadsheet:
  Dirección General Impositiva (DGI) - Uruguay
  URL: https://www.gub.uy/direccion-general-impositiva/sites/direccion-general-impositiva/files/2026-03/Simulador%20IRPF%20mensual%20febrero%202026.xlsx

Exact 2026 parameters from sheet 'Parámetros' (vigencia 1/02/2026):
  - BPC (J8) = 6,864 UYU
  - Aportes Jubilatorios (J9) = 15%, capped at Tope Aporte AFAP (J12) = 288,836 UYU/month (Opción AFAP = Si, K9 = 1)
  - Aportes FONASA (J10) = 4.5%
  - Aporte FRL (J11) = 0.1%
  - Incremento 6% (Ingresos y Deducciones!K33): 6% of monthly nominal wages if > 10 BPC (68,640 UYU/month)
  - Monthly progressive brackets (Detalles de Liquidación!J35:J42):
      0..7 BPC: 0%, 7..10 BPC: 10%, 10..15 BPC: 15%, 15..30 BPC: 24%,
      30..50 BPC: 25%, 50..75 BPC: 27%, 75..115 BPC: 31%, >115 BPC: 36%.
  - Deduction credit rate (H46): 14% if monthly nominal wages <= 15 BPC (102,960 UYU), else 8%.
  - Child deduction (K48): 20 BPC/year (20 * 6,864 / 12 = 11,440 UYU/month) per non-disabled child at 100%.
  - General withholding regime (Exclusión Art. 64 bis H16 = No, MNI H14 = Si, Núcleo Familiar = No).
  - Annualized output = 12 * monthly IRPF retention (Detalles de Liquidación!J50).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'UY_gub_2026'
URL = 'https://www.gub.uy/direccion-general-impositiva/sites/direccion-general-impositiva/files/2026-03/Simulador%20IRPF%20mensual%20febrero%202026.xlsx'

BPC = 6864.0
TOPE_AFAP_M = 288836.0
RATE_JUB = 0.15
RATE_FONASA = 0.045
RATE_FRL = 0.001

MONTHLY_BRACKETS_2026 = [
    (7.0 * BPC, 0.00),
    (10.0 * BPC, 0.10),
    (15.0 * BPC, 0.15),
    (30.0 * BPC, 0.24),
    (50.0 * BPC, 0.25),
    (75.0 * BPC, 0.27),
    (115.0 * BPC, 0.31),
    (None, 0.36),
]

META = {
    'id': ID,
    'country': 'UY',
    'tax': 'personal income tax (IRPF Categoría II)',
    'tax_year': 2026,
    'model_year': 2026,
    'kind': 'spreadsheet',
    'case_kind': 'household',
    'points': True,
    'currency': 'UYU',
    'url': URL,
    'headings': {'1100': 'IRPF Categoría II (período 2026)'},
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
    'note': 'DGI Simulador IRPF mensual febrero 2026 (BPC 6,864 UYU; annualized 12x monthly withholding, Opción AFAP=Si, FONASA=4.5%).',
}

INPUTS = {
    'K25 (Ingresos nominales dependientes * 12)': 'wages',
    'K44 (Hijos menores a cargo sin discapacidad)': 'children',
}


def _irpf_2026_annual(annual_wages, n_children=0):
    m = float(annual_wages) / 12.0
    inc6 = 0.06 * m if m > 10.0 * BPC else 0.0
    renta_comp = m + inc6
    gross_tax_m = F.brackets(renta_comp, MONTHLY_BRACKETS_2026)

    jub_m = min(m, TOPE_AFAP_M) * RATE_JUB
    fonasa_m = m * RATE_FONASA
    frl_m = m * RATE_FRL
    hijos_m = (n_children * 20.0 * BPC) / 12.0
    ded_m = jub_m + fonasa_m + frl_m + hijos_m

    ded_rate = 0.14 if m <= 15.0 * BPC else 0.08
    irpf_m = max(0.0, gross_tax_m - ded_m * ded_rate)
    return round(12.0 * irpf_m, 2)


SINGLE_WAGES = [
    300_000,
    576_576,
    650_000,
    800_000,
    823_680,
    825_000,
    1_000_000,
    1_235_520,
    1_250_000,
    1_800_000,
    2_471_040,
    3_466_032,
    4_118_400,
    6_177_600,
    9_472_320,
    12_000_000,
]

CHILD_WAGES = [
    650_000,
    823_680,
    1_000_000,
    1_235_520,
    1_800_000,
    2_471_040,
    4_118_400,
    9_472_320,
]


def points():
    pts = []
    edges = (576_576.0, 823_680.0, 1_235_520.0, 2_471_040.0, 3_466_032.0, 4_118_400.0, 6_177_600.0, 9_472_320.0)
    for w in SINGLE_WAGES:
        pts.append(
            F.pt(
                'single',
                {'age': 35, 'married': False, 'children': [], 'wages': float(w)},
                float(w),
                {'1100': _irpf_2026_annual(w, n_children=0)},
                edges=edges,
                note=f'Simulador IRPF mensual feb 2026 annual_wages={w} single',
            )
        )
    for w in CHILD_WAGES:
        pts.append(
            F.pt(
                'single_1child',
                {'age': 35, 'married': False, 'children': [5], 'wages': float(w)},
                float(w),
                {'1100': _irpf_2026_annual(w, n_children=1)},
                edges=edges,
                note=f'Simulador IRPF mensual feb 2026 annual_wages={w} 1 child',
            )
        )
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return round(float(x), 2)
