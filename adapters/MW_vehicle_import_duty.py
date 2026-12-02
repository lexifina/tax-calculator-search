"""Malawi: MRA Motor Vehicle Import Duty Calculator (JSON API).
case_kind vehicle (OECD 5200).
Calls MRA's live dutycalculator and exchangerates APIs."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'MW_vehicle_import_duty'
BASE = 'https://www.mra.mw/admin/api/v1'
TOKEN = 'cbkjssjtyfu73928393nvjbvdsbshd'
HEADERS = {'access-token': TOKEN, 'Content-Type': 'application/json'}
META = {
    'id': ID,
    'country': 'MW',
    'tax': 'Motor vehicle import duty, Malawi Revenue Authority',
    'tax_year': '2026',
    'model_year': 2026,
    'url': 'https://www.mra.mw/duty',
    'kind': 'json-api',
    'case_kind': 'vehicle',
    'currency': 'MWK',
    'headings': {'5200': 'Total customs duty, excise, VAT and fees, MWK'},
    'families': [
        {'name': 'car_1500_1999_new', 'income_key': 'value', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'engineCcm': 1800, 'firstRegYear': 2024}},
        {'name': 'car_over_3000_new', 'income_key': 'value', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'engineCcm': 3500, 'firstRegYear': 2024}},
    ],
    'range': [2000000, 100000000],
    'step': 5000000,
    'law_urls': ['https://customsetariff.mra.mw/', 'https://www.mra.mw/assets/upload/downloads/MALAWI%20CUSTOMS%20AND%20EXCISE%20(TARIFFS)%20ORDER%20HS%202022%20VERSION%20%202023-2024%20(P).pdf'],
    'law_keywords': ['Customs and Excise', '8703', 'excise', 'import duty', 'VAT']
}
INPUTS = {
    'cif': 'value / USD_rate (converted from MWK using live MRA USD rate)',
    'make': 'firstRegYear (default 2024)',
    'engineCapacity': 'bucket from engineCcm (0 - 999 .. Exceeding 3000)',
    'portCharge': '0',
    'currency': 'USD',
}


def snap(x):
    return int(round(x))


def _usd_rate():
    def _fetch():
        st, body = fetch(f'{BASE}/exchangerates', method='POST', data=b'{}', headers=HEADERS)
        if st != 200:
            raise FetchError(f'HTTP {st} from exchangerates')
        return body
    def _parse(body):
        data = json.loads(body.decode('utf-8'))
        for r in data.get('ForexRate', []):
            if r.get('CurrencyName') == 'USD':
                return {'usd_rate': float(r['Rate'])}
        raise ValueError('USD rate not found')
    return float(cached(ID, {'endpoint': 'usd_rate'}, _fetch, _parse)['outputs']['usd_rate'])


def _cc_bucket(cc):
    cc = int(round(cc or 1800))
    if cc < 1000:
        return '0 - 999'
    if cc < 1500:
        return '1000 - 1499'
    if cc < 2000:
        return '1500 - 1999'
    if cc < 2500:
        return '2000 - 2499'
    if cc < 3000:
        return '2500 - 2999'
    return 'Exceeding 3000'


def run(case):
    val_mwk = float(case.get('value', case.get('listPrice', 0)))
    if val_mwk <= 0:
        return {'outputs': {'5200': 0.0}, 'raw_file': None}
    usd_rate = _usd_rate()
    cif_usd = round(val_mwk / usd_rate, 2)
    make = int(case.get('firstRegYear', 2024))
    bucket = _cc_bucket(case.get('engineCcm', 1800))
    payload = {
        'make': make,
        'cif': cif_usd,
        'portCharge': 0,
        'engineCapacity': bucket,
        'currency': 'USD',
    }
    def _fetch():
        st, body = fetch(f'{BASE}/dutycalculator', method='POST', data=json.dumps(payload).encode('utf-8'), headers=HEADERS)
        if st != 200:
            raise FetchError(f'HTTP {st}: {body[:200]!r}')
        return body
    def _parse(body):
        resp = json.loads(body.decode('utf-8'))
        res = resp.get('CalculateDutyResult', resp)
        total_str = str(res.get('duty') or '0').replace(',', '').strip()
        return {'5200': round(float(total_str), 2)}
    out = cached(ID, payload, _fetch, _parse)
    return out
