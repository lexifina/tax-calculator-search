"""Switzerland (Zurich / ZH): Strassenverkehrsamt Kanton Zürich Verkehrsabgabenrechner.
URL: https://portal.stva.zh.ch/client/de/tax_calculator
API: POST https://portal.stva.zh.ch/portal/anonymous/circulation/tax-calculator
Heading 5200 (motor vehicle tax / Verkehrsabgabe Kanton Zürich).
"""
import os, sys, json, fcntl, urllib.request, urllib.error, http.cookiejar

ADAPTERS_DIR = os.path.dirname(os.path.abspath(__file__))
CALC_DIR = os.path.dirname(ADAPTERS_DIR)
for _p in (ADAPTERS_DIR, CALC_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from _base import cached
import net
from net import FetchError, Refused

ID = 'CH_portaltaxcalcul'
HOST = 'portal.stva.zh.ch'
PAGE_URL = 'https://portal.stva.zh.ch/client/de/tax_calculator'
API_URL = 'https://portal.stva.zh.ch/portal/anonymous/circulation/tax-calculator'

META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Verkehrsabgabe (Kanton Zürich)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': PAGE_URL,
    'kind': 'json-api',
    'case_kind': 'vehicle',
    'currency': 'CHF',
    'headings': {'5200': 'Verkehrsabgabe (Kanton Zürich), CHF'},
    'families': [
        {
            'name': 'petrol_1500kg',
            'income_key': 'engineCcm',
            'case': {
                'kind': 'vehicle',
                'vehicleKind': 'car',
                'massKg': 1500,
                'fuel': 'petrol',
                'region': 'ZH',
                'household': {'region': 'ZH'},
            },
            'range': [1000, 3500],
            'step': 100,
        },
        {
            'name': 'petrol_2000kg',
            'income_key': 'engineCcm',
            'case': {
                'kind': 'vehicle',
                'vehicleKind': 'car',
                'massKg': 2000,
                'fuel': 'petrol',
                'region': 'ZH',
                'household': {'region': 'ZH'},
            },
            'range': [1000, 3500],
            'step': 100,
        },
    ],
    'range': [1000, 3500],
    'step': 100,
    'edges': [1200, 1400, 1600, 1800, 2000, 2500],
    'law_urls': ['https://portal.stva.zh.ch/client/de/tax_calculator'],
    'law_keywords': ['Verkehrsabgabe', 'Hubraum', 'Gesamtgewicht', 'Kanton Zürich'],
}

INPUTS = {
    'CAPACITY': 'engineCcm (assets[].engineCcm)',
    'TOTAL_WEIGHT': 'massKg (assets[].massKg)',
    'ELECTRIC_VEHICLE': 'fuel == "electric"',
}

_SESSION_OPENER = None


def snap(x):
    return int(round(x))


def _get_opener():
    global _SESSION_OPENER
    if _SESSION_OPENER is not None:
        return _SESSION_OPENER
    cj = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    opener.addheaders = [
        ('User-Agent', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'),
        ('Accept-Language', 'de-CH,de;q=0.9,en;q=0.8'),
    ]
    # Initialize session cookie
    _polite_request(opener, PAGE_URL)
    _SESSION_OPENER = opener
    return _SESSION_OPENER


def _polite_request(opener, req_or_url):
    if net.NONET:
        raise FetchError('no-net: cached responses only')
    url = req_or_url.full_url if isinstance(req_or_url, urllib.request.Request) else req_or_url
    why = net.blocked(url)
    if why:
        raise Refused('%s: %s' % (HOST, why))
    fd = net._wait_turn(HOST)
    try:
        try:
            with opener.open(req_or_url, timeout=30) as r:
                st, body = r.status, r.read(2_000_000)
        except urllib.error.HTTPError as e:
            st, body = e.code, e.read(200_000)
        except Exception as e:
            raise FetchError('%s: %s' % (HOST, e))
    finally:
        fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)
    if st in (401, 403, 429):
        net._dead.add(HOST)
        net._log_refusal(url, 'HTTP %s' % st)
        raise Refused('%s answered %s' % (HOST, st))
    if st != 200:
        raise FetchError('%s returned HTTP %s' % (HOST, st))
    return body


def run(case):
    ccm = snap(case.get('engineCcm', 1600))
    mass = snap(case.get('massKg', 1500))
    fuel = str(case.get('fuel', 'petrol')).lower()
    is_electric = (fuel == 'electric')

    payload = {
        'id': 1,
        'values': [
            {'filledWithDefaultValue': False, 'fieldType': 'ELECTRIC_VEHICLE', 'value': 'true' if is_electric else 'false'},
            {'filledWithDefaultValue': False, 'fieldType': 'CAPACITY', 'value': str(ccm)},
            {'filledWithDefaultValue': False, 'fieldType': 'TOTAL_WEIGHT', 'value': str(mass)},
            {'filledWithDefaultValue': False, 'fieldType': 'ENERGY_CODE', 'value': 'C'},
            {'filledWithDefaultValue': False, 'fieldType': 'CO2_EMISSIONS', 'value': '131'},
            {'filledWithDefaultValue': False, 'fieldType': 'YEAR_FIRST_IMMATRICULATION', 'value': '2020'}
        ]
    }

    key_inputs = {'ccm': ccm, 'mass': mass, 'electric': is_electric}

    def fetch_fn():
        opener = _get_opener()
        req = urllib.request.Request(
            API_URL,
            data=json.dumps(payload).encode('utf-8'),
            headers={
                'Content-Type': 'application/json',
                'Accept': 'application/json, text/plain, */*',
                'Origin': 'https://portal.stva.zh.ch',
                'Referer': PAGE_URL
            }
        )
        return _polite_request(opener, req)

    def parse_fn(raw_bytes):
        data = json.loads(raw_bytes.decode('utf-8'))
        amt_str = data.get('totalAmount')
        if amt_str is None:
            raise FetchError('Missing totalAmount in API response: %s' % raw_bytes[:200])
        return {'5200': float(amt_str)}

    return cached(ID, key_inputs, fetch_fn, parse_fn, ext='json')
