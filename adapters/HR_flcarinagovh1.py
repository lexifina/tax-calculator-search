"""Croatia: Carinska uprava — Informativni kalkulator za izračun PPMV-a (Posebni porez na motorna vozila).

Official calculator at:
https://carina.gov.hr/pristup-informacijama/propisi-i-sporazumi/trosarinsko-postupanje/dodatne-informacije-o-trosarinama-i-posebnim-porezima/posebni-porez-na-motorna-vozila-3650/informativni-kalkulator-za-izracun-ppmv-a/4838
Computes Special Tax on Motor Vehicles (PPMV, OECD 5200) for new passenger cars
(statusvozila=1, tipvozila=1) from selling price (value component, Tablica 4) and
CO2 emissions in g/km (ecological component, Tablica 5 diesel / Tablica 6 petrol).
"""
import os
import re
import sys

ADAPTERS_DIR = os.path.dirname(os.path.abspath(__file__))
CALC_DIR = os.path.dirname(ADAPTERS_DIR)
for _p in (ADAPTERS_DIR, CALC_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from _base import cached
from net import fetch, FetchError

ID = 'HR_flcarinagovh1'
URL = (
    'https://carina.gov.hr/pristup-informacijama/propisi-i-sporazumi/trosarinsko-postupanje/'
    'dodatne-informacije-o-trosarinama-i-posebnim-porezima/posebni-porez-na-motorna-vozila-3650/'
    'informativni-kalkulator-za-izracun-ppmv-a/4838'
)

VALUE_EDGES = [10000, 15000, 26544, 26545, 33181, 39817, 46453, 53089, 59725, 66361, 72998, 79634]
CO2_EDGES = [50, 95, 96, 120, 125, 126, 155, 156, 175, 176, 190, 200, 215, 240, 255]

META = {
    'id': ID,
    'country': 'HR',
    'tax': 'Posebni porez na motorna vozila (PPMV), Carinska uprava',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'html-form',
    'case_kind': 'vehicle',
    'currency': 'EUR',
    'headings': {'5200': 'Posebni porez na motorna vozila (PPMV), EUR'},
    'families': [
        {
            'name': 'car_petrol_value',
            'income_key': 'listPrice',
            'case': {
                'kind': 'vehicle',
                'vehicleKind': 'car',
                'fuel': 'petrol',
                'co2GKm': 120,
                'euroClass': 'Euro 6',
                'firstRegYear': 2026,
                'registeredThisYear': True,
            },
            'range': [10000, 90000],
            'edges': VALUE_EDGES,
        },
        {
            'name': 'car_diesel_value',
            'income_key': 'listPrice',
            'case': {
                'kind': 'vehicle',
                'vehicleKind': 'car',
                'fuel': 'diesel',
                'co2GKm': 120,
                'euroClass': 'Euro 6',
                'firstRegYear': 2026,
                'registeredThisYear': True,
            },
            'range': [10000, 90000],
            'edges': VALUE_EDGES,
        },
        {
            'name': 'car_petrol_co2',
            'income_key': 'co2GKm',
            'spacing': 'linear',
            'case': {
                'kind': 'vehicle',
                'vehicleKind': 'car',
                'fuel': 'petrol',
                'value': 30000,
                'listPrice': 30000,
                'euroClass': 'Euro 6',
                'firstRegYear': 2026,
                'registeredThisYear': True,
            },
            'range': [50, 260],
            'step': 15,
            'edges': CO2_EDGES,
        },
        {
            'name': 'car_diesel_co2',
            'income_key': 'co2GKm',
            'spacing': 'linear',
            'case': {
                'kind': 'vehicle',
                'vehicleKind': 'car',
                'fuel': 'diesel',
                'value': 30000,
                'listPrice': 30000,
                'euroClass': 'Euro 6',
                'firstRegYear': 2026,
                'registeredThisYear': True,
            },
            'range': [50, 260],
            'step': 15,
            'edges': CO2_EDGES,
        },
    ],
    'range': [10000, 90000],
    'law_urls': ['https://narodne-novine.nn.hr/eli/sluzbeni/2022/156/2525'],
    'law_keywords': ['Uredba o načinu izračuna', 'posebni porez na motorna vozila', 'Tablica 4', 'Tablica 5', 'Tablica 6'],
}

INPUTS = {
    'prodajnacijena': 'listPrice / value (EUR)',
    'prosjecnaemisija': 'co2GKm (g/km)',
    'vrstagoriva': 'fuel (1=petrol, 2=diesel)',
}

_FUEL_MAP = {
    'petrol': '1',
    'gasoline': '1',
    'diesel': '2',
    'cng': '3',
    'lpg': '4',
}

_TOTAL_RE = re.compile(
    r'Iznos posebnog poreza\s*\(vrijednosna komponenta \+ ekološka komponenta\)\s*:\s*([0-9.,]+)\s*EUR',
    re.IGNORECASE,
)


def _parse_hr_num(s):
    return float(s.replace('.', '').replace(',', '.'))


def snap(x):
    return int(round(x))


def run(case):
    price = round(float(case.get('listPrice', case.get('value', 0))), 2)
    co2 = int(round(float(case.get('co2GKm', 0))))
    fuel_raw = str(case.get('fuel', 'petrol')).lower()
    if fuel_raw in ('electric', 'ev', 'bev'):
        return {'outputs': {'5200': 0.0}, 'raw_file': ''}
    fuel_code = _FUEL_MAP.get(fuel_raw, '5')

    payload = {
        'autoizracun': 'autoizracun',
        'statusvozila': '1',
        'tipvozila': '1',
        'prodajnacijena': f'{price:.2f}'.replace('.', ','),
        'prosjecnaemisija': str(co2),
        'vrstagoriva': fuel_code,
    }

    def get():
        code, body = fetch(URL, method='POST', data=payload)
        if code != 200:
            raise FetchError(f'{ID}: HTTP {code}')
        return body

    def parse(b):
        txt = b.decode('utf-8', 'replace')
        m = _TOTAL_RE.search(txt)
        if not m:
            raise FetchError(f'{ID}: total PPMV not found (price={price}, co2={co2}, fuel={fuel_code})')
        return {'5200': round(_parse_hr_num(m.group(1)), 2)}

    return cached(ID, {'p': price, 'c': co2, 'f': fuel_code}, get, parse, ext='html')
