"""Australia (Victoria): State Revenue Office (SRO) Motor Vehicle Duty Calculator 2026-27 (live JSON API).

Live official endpoint:
  https://www.e-business.sro.vic.gov.au/calculatorservice/api/v1/motor-vehicle-duty/calculate
Calculates Victorian motor vehicle duty for 2026-27 (registrationDate=01/07/2026) under the Duties Act 2000 (Vic).
"""
import os, sys, json, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'AU_fssrovicgova3'
URL = 'https://www.e-business.sro.vic.gov.au/calculatorservice/api/v1/motor-vehicle-duty/calculate'

META = {
    'id': ID,
    'country': 'AU',
    'tax': 'Victoria motor vehicle duty (2026-27), State Revenue Office',
    'tax_year': '2026-27',
    'model_year': 2026,
    'url': 'https://www.sro.vic.gov.au/motor-vehicle-duty-calculator',
    'kind': 'json-api',
    'case_kind': 'vehicle',
    'currency': 'AUD',
    'headings': {'5200': 'Victoria motor vehicle duty (AUD)'},
    'families': [
        {
            'name': 'passenger_car',
            'income_key': 'value',
            'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'registeredThisYear': True, 'newVehicle': True, 'household': {'region': 'VIC'}},
        },
        {
            'name': 'green_passenger_car',
            'income_key': 'value',
            'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'registeredThisYear': True, 'newVehicle': True, 'fuel': 'electric', 'household': {'region': 'VIC'}},
        },
        {
            'name': 'new_non_passenger',
            'income_key': 'value',
            'case': {'kind': 'vehicle', 'vehicleKind': 'truck', 'registeredThisYear': True, 'newVehicle': True, 'household': {'region': 'VIC'}},
        },
    ],
    'range': [10_000, 160_000],
    'step': 10_000,
    'edges': [80_809, 100_000, 150_000],
    'law_urls': ['https://www.sro.vic.gov.au/motor-vehicle-duty-rates'],
    'law_keywords': ['Duties Act 2000', 'motor vehicle duty', 'passenger car', 'dutiable value'],
}

INPUTS = {
    'dutiableValue': 'value',
    'passengerVehicle': 'True if case.vehicleKind == "car" else False',
    'greenVehicle': 'True if fuel in ("electric", "hybrid")',
    'registrationDate': '01/07/2026',
}


def snap(x):
    return int(round(x))


def run(case):
    val = snap(case.get('value', case.get('listPrice', 0)))
    passenger = (case.get('vehicleKind') == 'car')
    new_veh = bool(case.get('newVehicle', not case.get('used', True)))
    green_veh = bool(case.get('greenVehicle', case.get('fuel') in ('electric', 'hybrid')))
    prod_veh = bool(case.get('primaryProdVehicle', False))
    reg_date = case.get('registrationDate', '01/07/2026')

    params = {
        'dutiableValue': f'{val:.2f}',
        'newVehicle': str(new_veh).lower(),
        'passengerVehicle': str(passenger).lower(),
        'greenVehicle': str(green_veh).lower(),
        'primaryProdVehicle': str(prod_veh).lower(),
        'registrationDate': reg_date,
    }
    full_url = f'{URL}?{urllib.parse.urlencode(params)}'

    def get():
        st, b = fetch(full_url, 'GET')
        if st != 200:
            raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        d = json.loads(b)
        if 'duty' not in d:
            raise FetchError('calculator missing duty: %s' % str(b)[:120])
        return {'5200': float(d['duty'])}

    return cached(ID, params, get, parse)
