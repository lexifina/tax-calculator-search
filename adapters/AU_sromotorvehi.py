"""Victoria: State Revenue Office (SRO) Motor Vehicle Duty Calculator (JSON API).
case_kind vehicle (OECD 5200).
Calculates Victorian motor vehicle duty for passenger and non-passenger vehicles under the Duties Act 2000 (Vic)."""
import os, sys, json, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'AU_sromotorvehi'
URL = 'https://www.e-business.sro.vic.gov.au/calculatorservice/api/v1/motor-vehicle-duty/calculate'
META = {
    'id': ID,
    'country': 'AU',
    'tax': 'Victoria motor vehicle duty, State Revenue Office',
    'tax_year': '2025',
    'model_year': 2025,
    'url': 'https://www.sro.vic.gov.au/vehicles-and-car-parks/motor-vehicle-duty/motor-vehicle-duty-calculator',
    'kind': 'json-api',
    'case_kind': 'vehicle',
    'currency': 'AUD',
    'headings': {'5200': 'Duty payable, AUD'},
    'families': [
        {'name': 'passenger_car', 'income_key': 'value', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'registeredThisYear': True, 'household': {'region': 'VIC'}}},
    ],
    'range': [1000, 150000],
    'step': 1000,
    'edges': [80567, 100000, 150000],
    'law_urls': ['https://www.sro.vic.gov.au/motor-vehicle-duty-rates'],
    'law_keywords': ['Duties Act 2000', 'motor vehicle duty', 'passenger car', 'dutiable value']
}
INPUTS = {
    'dutiableValue': 'value (assets[].value)',
    'passengerVehicle': 'True if case.vehicleKind == "car" else False',
    'registrationDate': '01/01/2025',
}


def snap(x):
    return int(round(x))


def run(case):
    val = snap(case.get('value', case.get('listPrice', 0)))
    passenger = True if case.get('vehicleKind') == 'car' else False
    new_veh = bool(case.get('newVehicle', not case.get('used', True)))
    green_veh = bool(case.get('greenVehicle', case.get('fuel') in ('electric', 'hybrid')))
    prod_veh = bool(case.get('primaryProdVehicle', False))
    reg_date = case.get('registrationDate', '01/01/2025')

    params = {
        'dutiableValue': f'{val:.2f}',
        'newVehicle': str(new_veh).lower(),
        'passengerVehicle': str(passenger).lower(),
        'greenVehicle': str(green_veh).lower(),
        'primaryProdVehicle': str(prod_veh).lower(),
        'registrationDate': reg_date,
    }
    query_str = urllib.parse.urlencode(params)
    full_url = f'{URL}?{query_str}'

    def get():
        st, b = fetch(full_url, 'GET')
        if st != 200:
            raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        d_ = json.loads(b)
        if 'duty' not in d_:
            raise FetchError('calculator missing duty: %s' % str(b)[:120])
        return {'5200': float(d_['duty'])}

    return cached(ID, params, get, parse)
