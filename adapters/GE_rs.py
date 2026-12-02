"""Georgia: Revenue Service (rs.ge) Vehicle Customs Clearance Calculator (Excise Tax & Import Duty).
Calculator URL: https://www.rs.ge/CarClearance?cat=2&tab=1
Live POST endpoints:
- /RsGe.Module/CarClearance/Calculate (passenger cars: Celi, Zravismoculoba in L, hybridCar, elektroCar, sWheel, SportCar, ClassicCar)
- /RsGe.Module/CarClearance/MotoCalculate (motorcycles: Celi, Zravismoculoba in ccm, IsElectro)
Headings:
- 5120: Excise tax (Aqcizi, GEL) - Tax Code of Georgia Art. 188
- 5121: Import duty (Sabgad, GEL) - Tax Code of Georgia Art. 197
"""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'GE_rs'
URL = 'https://www.rs.ge/CarClearance?cat=2&tab=1'
CAR_URL = 'https://www.rs.ge/RsGe.Module/CarClearance/Calculate'
MOTO_URL = 'https://www.rs.ge/RsGe.Module/CarClearance/MotoCalculate'

META = {
    'id': ID,
    'country': 'GE',
    'tax': 'Vehicle customs clearance (excise tax Aqcizi and import duty Sabgad, rs.ge)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'html-form',
    'case_kind': 'vehicle',
    'currency': 'GEL',
    'range': [500, 6500],
    'step': 100,
    'headings': {
        '5120': 'Vehicle excise tax (Aqcizi, GEL)',
        '5121': 'Vehicle import duty (Sabgad, GEL)',
    },
    'families': [
        {
            'name': 'car_new_2026_petrol',
            'income_key': 'engineCcm',
            'spacing': 'linear',
            'range': [500, 6500],
            'step': 100,
            'edges': [1000, 1500, 2000, 2500, 3000, 4000],
            'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol', 'firstRegYear': 2026},
        },
        {
            'name': 'car_used_2020_petrol',
            'income_key': 'engineCcm',
            'spacing': 'linear',
            'range': [500, 6500],
            'step': 100,
            'edges': [1000, 1500, 2000, 2500, 3000, 4000],
            'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol', 'firstRegYear': 2020},
        },
        {
            'name': 'car_used_2018_hybrid',
            'income_key': 'engineCcm',
            'spacing': 'linear',
            'range': [1000, 5000],
            'step': 100,
            'edges': [1500, 2000, 2500, 3000],
            'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'hybrid', 'firstRegYear': 2018},
        },
        {
            'name': 'car_used_2014_petrol',
            'income_key': 'engineCcm',
            'spacing': 'linear',
            'range': [1000, 5000],
            'step': 100,
            'edges': [1500, 2000, 2500, 3000],
            'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol', 'firstRegYear': 2014},
        },
        {
            'name': 'car_electric_2024',
            'income_key': 'engineCcm',
            'spacing': 'linear',
            'range': [1000, 2000],
            'step': 500,
            'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'electric', 'firstRegYear': 2024},
        },
        {
            'name': 'motorcycle_2024_petrol',
            'income_key': 'engineCcm',
            'spacing': 'linear',
            'range': [50, 1500],
            'step': 50,
            'edges': [125, 250, 500, 750, 1000],
            'case': {'kind': 'vehicle', 'vehicleKind': 'motorcycle', 'fuel': 'petrol', 'firstRegYear': 2024},
        },
    ],
}

INPUTS = {
    'Celi': 'firstRegYear (model year of vehicle)',
    'Zravismoculoba': 'engineCcm / 1000.0 (liters, 0.1..6.5) for cars; engineCcm for motorcycles',
    'hybridCar': 'fuel == "hybrid"',
    'elektroCar / IsElectro': 'fuel == "electric"',
}

_TOKEN_CACHE = None


def _get_token(refresh=False):
    global _TOKEN_CACHE
    if _TOKEN_CACHE and not refresh:
        return _TOKEN_CACHE
    st, html = fetch(URL)
    if st != 200:
        raise FetchError('token page HTTP %s' % st)
    if isinstance(html, bytes): html = html.decode('utf-8', 'ignore')
    m = re.search(r'name="__RequestVerificationToken"[^>]*value="([^"]+)"', html)
    if not m:
        raise FetchError('no __RequestVerificationToken in CarClearance page')
    _TOKEN_CACHE = m.group(1)
    return _TOKEN_CACHE


def snap(x):
    return int(round(x))


def run(case):
    vkind = case.get('vehicleKind', 'car')
    year = int(case.get('firstRegYear', 2026))
    ccm = snap(case.get('engineCcm', 1500))
    fuel = str(case.get('fuel', 'petrol')).lower()
    is_ev = (fuel == 'electric')
    is_hybrid = (fuel == 'hybrid')

    if vkind == 'motorcycle':
        ccm = max(1, ccm)
        key_data = {'kind': 'moto', 'Celi': year, 'Zravismoculoba': ccm, 'IsElectro': is_ev}
        def get():
            tok = _get_token()
            form = {
                'Celi': str(year),
                'Zravismoculoba': str(ccm),
                'IsElectro': 'true' if is_ev else 'false',
                '__RequestVerificationToken': tok,
            }
            st, b = fetch(MOTO_URL, 'POST', form, {'X-Requested-With': 'XMLHttpRequest'})
            if st != 200:
                tok = _get_token(refresh=True)
                form['__RequestVerificationToken'] = tok
                st, b = fetch(MOTO_URL, 'POST', form, {'X-Requested-With': 'XMLHttpRequest'})
            if st != 200:
                raise FetchError('HTTP %s' % st)
            return b

        def parse(b):
            d = json.loads(b)
            return {'5120': float(d['MotoAqcizi']), '5121': 0.0}

        return cached(ID, key_data, get, parse)

    liters = round(min(6.5, max(0.1, ccm / 1000.0)), 1)
    if is_ev:
        liters = 0.0
    key_data = {'kind': 'car', 'Celi': year, 'Zravismoculoba': liters, 'hybridCar': is_hybrid, 'elektroCar': is_ev}

    def get():
        tok = _get_token()
        form = {
            'Celi': str(year),
            'Zravismoculoba': '0' if is_ev else f'{liters:.1f}',
            'hybridCar': 'true' if is_hybrid else 'false',
            'elektroCar': 'true' if is_ev else 'false',
            'sWheel': 'false',
            'SportCar': 'false',
            'ClassicCar': 'false',
            '__RequestVerificationToken': tok,
        }
        st, b = fetch(CAR_URL, 'POST', form, {'X-Requested-With': 'XMLHttpRequest'})
        if st != 200:
            tok = _get_token(refresh=True)
            form['__RequestVerificationToken'] = tok
            st, b = fetch(CAR_URL, 'POST', form, {'X-Requested-With': 'XMLHttpRequest'})
        if st != 200:
            raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        d = json.loads(b)
        return {'5120': float(d['Aqcizi']), '5121': float(d['Sabgad'])}

    return cached(ID, key_data, get, parse)
