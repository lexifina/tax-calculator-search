"""Switzerland (Ticino / TI): Calcolo imposta di circolazione per automobili.
URL: https://www4.ti.ch/di/sc/veicoli/imposta-di-circolazione/calcolo-imposta
Action: https://www4.ti.ch/di/sc/veicoli/imposta-di-circolazione/calcolo-imposta/imposta-automobile
Heading 5200 (motor vehicle tax / imposta di circolazione).
Formula (in vigore dal 2024):
((massa a vuoto x 0.1) + (kW x coefficiente CO2 Kv)) x coefficiente cantonale K
"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'CH_ticalcoloim'
URL = 'https://www4.ti.ch/di/sc/veicoli/imposta-di-circolazione/calcolo-imposta/imposta-automobile'

META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Ticino motor vehicle tax (imposta di circolazione)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': 'https://www4.ti.ch/di/sc/veicoli/imposta-di-circolazione/calcolo-imposta',
    'kind': 'html-form',
    'case_kind': 'vehicle',
    'currency': 'CHF',
    'headings': {'5200': 'Imposta di circolazione annuale, CHF'},
    'families': [
        {
            'name': 'petrol_car_100kw',
            'income_key': 'massKg',
            'case': {
                'kind': 'vehicle',
                'vehicleKind': 'car',
                'engineKw': 100,
                'fuel': 'petrol',
                'region': 'TI',
                'household': {'region': 'TI'},
            },
            'range': [800, 3000],
            'step': 100,
        },
        {
            'name': 'diesel_car_100kw',
            'income_key': 'massKg',
            'case': {
                'kind': 'vehicle',
                'vehicleKind': 'car',
                'engineKw': 100,
                'fuel': 'diesel',
                'region': 'TI',
                'household': {'region': 'TI'},
            },
            'range': [800, 3000],
            'step': 100,
        },
        {
            'name': 'electric_car_150kw',
            'income_key': 'massKg',
            'case': {
                'kind': 'vehicle',
                'vehicleKind': 'car',
                'engineKw': 150,
                'fuel': 'electric',
                'region': 'TI',
                'household': {'region': 'TI'},
            },
            'range': [1000, 3000],
            'step': 100,
        },
    ],
    'range': [800, 3000],
    'step': 100,
    'edges': [1000, 1500, 2000, 2500],
    'law_urls': ['https://www4.ti.ch/di/sc/veicoli/imposta-di-circolazione/calcolo-imposta'],
    'law_keywords': ['imposta di circolazione', 'massa a vuoto', 'potenza kW', 'coefficiente cantonale'],
}

INPUTS = {
    'massa': 'massKg (assets[].massKg)',
    'potenza': 'engineKw (assets[].engineKw)',
    'fattore': 'fuel (assets[].fuel: petrol->B, diesel->D, electric->F, hybrid->C, lpg->L, cng->G)',
}

FUEL_MAP = {
    'petrol': 'B',
    'gasoline': 'B',
    'diesel': 'D',
    'electric': 'F',
    'hybrid': 'C',
    'petrol_hybrid': 'C',
    'diesel_hybrid': 'E',
    'lpg': 'L',
    'cng': 'G',
    'ethanol': 'J',
    'methanol': 'M',
}


def snap(x):
    return int(round(x))


def run(case):
    mass = snap(case.get('massKg', 1500))
    kw = snap(case.get('engineKw', 100))
    fuel = case.get('fuel', 'petrol')
    fattore = FUEL_MAP.get(str(fuel).lower(), 'B')

    form = {
        'massa': str(mass),
        'potenza': str(kw),
        'fattore': fattore,
    }

    def get():
        st, b = fetch(URL, 'POST', data=form)
        if st != 200:
            raise FetchError(f'HTTP {st}')
        return b

    def parse(b):
        text = b.decode('utf-8', errors='ignore')
        m = re.search(r'Imposta automobile<br\s*/?>\s*<b>fr\.\s*([^<]+)</b>', text)
        if not m:
            raise FetchError(f'Failed to parse tax amount from response: {text[:200]}')
        raw = m.group(1).replace('.-', '').replace("'", '').replace(' ', '').replace(',', '.')
        try:
            val = float(raw)
        except ValueError:
            raise FetchError(f'Failed to parse number "{raw}"')
        return {'5200': val}

    return cached(ID, form, get, parse, ext='html')
