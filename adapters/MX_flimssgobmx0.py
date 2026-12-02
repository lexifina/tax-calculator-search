"""Mexico: IMSS Calculadora de cuotas para personas trabajadoras del hogar (Route 2 archive-js).
Original URL: http://www.imss.gob.mx/personas-trabajadoras-hogar/calculadora
The IMSS portal page links directly to the domestic-worker calculator app:
  https://adodigital.imss.gob.mx/pth_calculadora/
copy (2026-10-23, saved in raw/MX_imsspth/):
  - https://adodigital.imss.gob.mx/pth_calculadora/
  - https://adodigital.imss.gob.mx/pth_calculadora/resources/js/calculadora.js
Ported from calculadora.js (2026 constants: UMA = MXN 117.31, salarioMinimoCentro = MXN 330.57, cap = 25 UMA = MXN 2,932.75/day).
Computes annual cuotaObrero (enfermedad y maternidad cuota adicional > 3 UMA 0.40%, prestaciones en dinero 0.25%, gastos médicos pensionados 0.375%, invalidez y vida 0.625%, cesantía en edad avanzada y vejez 1.125%) for 365 days (mensual x 12 months).
Only 2100 (employeeSocial) is compared: the MX Lean model excludes retiro and cesantía patronal from 2200 per OECD NTCP convention (same scope rule as MX_imsspth).
"""
import decimal
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ID = 'MX_flimssgobmx0'
URL = 'http://www.imss.gob.mx/personas-trabajadoras-hogar/calculadora'
ARCHIVE_URL = 'https://adodigital.imss.gob.mx/pth_calculadora/resources/js/calculadora.js'

META = {
    'id': ID,
    'country': 'MX',
    'tax': 'Social security (IMSS & INFONAVIT domestic workers, cuota obrera)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'js-app',
    'case_kind': 'household',
    'currency': 'MXN',
    'headings': {'2100': 'Cuota obrera IMSS (incl. cesantía en edad avanzada y vejez), MXN'},
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'wages': 0}},
    ],
    'range': [121000, 1500000],
    'step': 1,
    'edges': [128454, 128455, 1070454, 1070455],
    'secondary_source': {
        'route': 2,
        'url': ARCHIVE_URL,
        'snapshot': '2026-10-23',
        'note': 'IMSS portal calculadora page links to adodigital.imss.gob.mx/pth_calculadora/; ported client-side JS formula and 2026 constants (UMA 117.31, min daily wage 330.57, cap 25 UMA) from official page, copy of 2026-10-23 of calculadora.js.',
    },
}

INPUTS = {'annual wages (MXN)': 'wages'}

UMA_2026 = 117.31
SALARIO_MINIMO_CENTRO_2026 = 330.57


def _to_fixed_2(val):
    return float(decimal.Decimal(str(val)).quantize(decimal.Decimal('0.01'), rounding=decimal.ROUND_HALF_UP))


def _cuota_obrera_anual(wages):
    salario_mensual = _to_fixed_2(float(wages) / 12.0)
    dias_totales = 365
    num_meses = 12
    salario_diario = _to_fixed_2((salario_mensual * num_meses) / dias_totales)
    if salario_diario < SALARIO_MINIMO_CENTRO_2026:
        salario_diario = SALARIO_MINIMO_CENTRO_2026
    if salario_diario > UMA_2026 * 25:
        salario_diario = UMA_2026 * 25
    sdi = _to_fixed_2(salario_diario)
    uma = UMA_2026
    dia_max = dias_totales

    cuota_adic_obr = _to_fixed_2(((sdi - (uma * 3)) * dia_max) * 0.0040)
    cuota_adic_obr = 0.0 if cuota_adic_obr < 0 else _to_fixed_2(cuota_adic_obr)
    prest_dinero_obr = _to_fixed_2(((sdi * dia_max) * 0.25) / 100.0)
    gast_med_pen_obr = _to_fixed_2(((sdi * dia_max) * 0.375) / 100.0)
    inval_vida_obr = _to_fixed_2(((sdi * dia_max) * 0.625) / 100.0)
    cecentia_obr = _to_fixed_2(((sdi * dia_max) * 1.125) / 100.0)

    return _to_fixed_2(
        cuota_adic_obr + prest_dinero_obr + gast_med_pen_obr + inval_vida_obr + cecentia_obr
    )


def snap(x):
    return int(round(x))


def run(case):
    wages = snap(case.get('wages', 0) or 0)
    val = _cuota_obrera_anual(wages)
    return {'outputs': {'2100': val}, 'raw_file': 'raw/MX_imsspth/calculadora.js'}
