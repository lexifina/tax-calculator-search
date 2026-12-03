"""Argentina (Tucuman): Direccion General de Rentas - Calculadora de Intereses Punitorios.

Live POST form:
  https://www.rentastucuman.gob.ar/nomina/rentastuc2/calculodeintereses/controlador/interesesPunitorios.php
Statute: Ley 5121 (Codigo Tributario de Tucuman) Art. 90; rate table at
  tasaDeInteres.php (effective 01/04/2025 through 2026: 5% monthly / 0.166667% daily).
Heading 6000 (other taxes / statutory late-payment interest; model gap).
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'AR_rentastucuinteresesp'
URL = 'https://www.rentastucuman.gob.ar/nomina/rentastuc2/calculodeintereses/controlador/interesesPunitorios.php'
PRINCIPALS = [50_000, 100_000, 250_000, 500_000, 1_000_000]

META = {
    'id': ID,
    'country': 'AR',
    'tax': 'Tucuman DGR punitive tax interest (Intereses Punitorios, Art. 90 Ley 5121)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'html-form',
    'case_kind': 'household',
    'currency': 'ARS',
    'points': True,
    'headings': {
        '6000': 'Intereses punitorios calculados (ARS)',
    },
    'families': [
        {'name': 'tucuman_punitorio_90d'},
        {'name': 'tucuman_punitorio_180d'},
    ],
    'edges': [],
    'law_urls': [
        'https://www.rentastucuman.gob.ar/nomina/rentastuc2/calculodeintereses/controlador/tasaDeInteres.php',
    ],
    'law_keywords': ['Ley 5121', 'Art.90', 'Intereses Punitorios', '0.166667'],
}

INPUTS = {
    'fechaDeIncioDemanda': 'demand start date (dd/mm/yyyy, 01/01/2026)',
    'fechaPago': 'payment date (dd/mm/yyyy, 01/04/2026 for 90d or 30/06/2026 for 180d)',
    'importeDemanda': 'principal tax debt (ARS)',
}


def points():
    pts = []
    for fam, d0, d1 in (
        ('tucuman_punitorio_90d', '01/01/2026', '01/04/2026'),
        ('tucuman_punitorio_180d', '01/01/2026', '30/06/2026'),
    ):
        for amt in PRINCIPALS:
            case = {
                'wages': amt,
                'household': {'region': 'Tucuman'},
                'extra': {
                    'fechaDeIncioDemanda': d0,
                    'fechaPago': d1,
                    'importeDemanda': amt,
                },
            }
            pts.append({'family': fam, 'case': case, 'amount': amt, 'edges': []})
    return pts


def _parse_ar_num(s):
    return float(s.replace('.', '').replace(',', '.'))


def run(case):
    ex = case.get('extra') or {}
    amt = int(round(ex.get('importeDemanda', case.get('wages', 0))))
    d0 = ex.get('fechaDeIncioDemanda', '01/01/2026')
    d1 = ex.get('fechaPago', '01/04/2026')
    form = {
        'fechaDeIncioDemanda': d0,
        'fechaPago': d1,
        'importeDemanda': str(amt),
        'botonCalcularConDetalle': '',
    }

    def get():
        st, b = fetch(URL, 'POST', form)
        if st != 200:
            raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        txt = re.sub(r'<[^>]+>', ' ', b.decode('utf-8', 'replace'))
        txt = re.sub(r'\s+', ' ', txt)
        m = re.search(r'Total de Intereses Punitorio\s*:\s*([0-9.]+,[0-9]{2})', txt)
        if not m:
            raise FetchError('no Total de Intereses Punitorio in: %s' % txt[:220])
        return {'6000': _parse_ar_num(m.group(1))}

    return cached(ID, form, get, parse)
