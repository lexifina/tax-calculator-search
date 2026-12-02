"""Mongolia: General Department of Taxation (Татварын Ерөнхий Газар) Motor Vehicle Tax Calculator.
URL: https://mta.gov.mn/tax-calculate/vehicletax
case_kind: vehicle (OECD 5200).
Computes motor vehicle taxes including local vehicle tax (Орон нутгийн татвар),
air pollution fee (Агаарын бохирдлын татвар), and road usage fee (Зам ашиглалтын татвар)
under the Law of Mongolia on Auto Transportation and Self-Propelled Vehicles Tax."""

import os, sys, json, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'MN_mtavehicletax'
URL = 'https://mta.gov.mn/tax-calculate/vehicletax'
API_URL = 'https://mta.gov.mn/api/quick-menu/tax-amount/estimate'

META = {
    'id': ID,
    'country': 'MN',
    'tax': 'Mongolia motor vehicle tax (General Department of Taxation)',
    'tax_year': '2025',
    'model_year': 2025,
    'url': URL,
    'kind': 'json-api',
    'case_kind': 'vehicle',
    'currency': 'MNT',
    'headings': {'5200': 'Нийт дүн (Total vehicle tax liability, MNT)'},
    'families': [
        {
            'name': 'passenger_car_capital',
            'income_key': 'engineCcm',
            'case': {
                'kind': 'vehicle',
                'vehicleKind': 'car',
                'fuel': 'petrol',
                'region': 'CAPITAL',
                'household': {'region': 'CAPITAL'},
            },
        },
        {
            'name': 'passenger_car_darhan',
            'income_key': 'engineCcm',
            'case': {
                'kind': 'vehicle',
                'vehicleKind': 'car',
                'fuel': 'petrol',
                'region': 'DARHAN_UUL',
                'household': {'region': 'DARHAN_UUL'},
            },
        },
    ],
    'range': [1000, 4500],
    'step': 500,
    'edges': [2000, 2001, 3000, 3001],
    'law_urls': ['https://mta.gov.mn/tax-calculate/vehicletax'],
    'law_keywords': ['Автотээвэр болон өөрөө явагч хэрэгслийн албан татварын тухай хууль', 'Агаарын бохирдлын төлбөрийн тухай хууль', 'Авто замын тухай хууль'],
}

INPUTS = {
    'subordinationType': 'case.region or case.household.region (e.g. CAPITAL, DARHAN_UUL)',
    'vehicleType': 'case.vehicleKind and case.engineCcm (CAR2000, CAR3000, CAR3001, MOTORCYCLE, BUS, TRUCK)',
    'country': 'True (local vehicle tax)',
    'airPol': 'True (air pollution tax)',
    'road': 'True (road tax)',
}

VALID_REGIONS = {
    'CAPITAL', 'ARKHANGAI', 'B_ULGII', 'BULGAN', 'B_HONGOR',
    'G_ALTAI', 'G_SUMBER', 'DARHAN_UUL', 'DORNO_GOVI', 'DUND_GOVI',
    'DORNOD', 'ZAVHAN', 'UVUR_HANGAI', 'UMNU_GOVI', 'SUKH_BAATAR',
    'SELENGE', 'TUV', 'UVS', 'HOVD', 'HUVSGUL', 'HENTII', 'ORHON',
}


def snap(x):
    return int(round(x))


def _resolve_vehicle_type(case):
    kind = case.get('vehicleKind', 'car')
    if kind == 'motorcycle':
        return 'MOTORCYCLE'
    if kind == 'bus':
        return 'BUS'
    if kind == 'truck':
        return 'TRUCK_1T'
    ccm = case.get('engineCcm', 1600)
    if ccm <= 2000:
        return 'CAR2000'
    elif ccm <= 3000:
        return 'CAR3000'
    else:
        return 'CAR3001'


def run(case):
    subordination = case.get('region') or case.get('household', {}).get('region', 'CAPITAL')
    if subordination not in VALID_REGIONS:
        subordination = 'CAPITAL'

    vehicle_type = _resolve_vehicle_type(case)

    params = {
        'subordinationType': subordination,
        'vehicleType': vehicle_type,
        'country': 'true',
        'airPol': 'true',
        'road': 'true',
    }

    url = API_URL + '?' + urllib.parse.urlencode(params)

    def get():
        status, body = fetch(url, 'GET')
        if status != 200:
            raise FetchError('MTA vehicletax API returned status %s: %s' % (status, body[:200]))
        return body

    def parse(body):
        data = json.loads(body.decode('utf-8'))
        if not data.get('result') or 'data' not in data:
            raise FetchError('MTA vehicletax unexpected payload: %s' % body[:200])
        tot = float(data['data']['total'])
        return {'5200': tot}

    return cached(ID, params, get, parse)
