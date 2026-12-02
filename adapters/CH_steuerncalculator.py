"""Switzerland (Kanton Zug): Online Tax Calculator (Portal Zug / steuern.zg.ch).
Official URL: https://steuern.zg.ch/private/calculator
case_kind: household, heading 1100 (Total Steuern: Kanton, Gemeinde Zug, direkte Bundessteuer).

The calculator is a React SPA running on Portal Zug. Upon loading, an initial API call
grants a session JWT in the x-csrf-token response header.
Calculations post JSON to:
  https://steuern.zg.ch/api/group/tax-calculator/action/calculate_incomeassets
It computes cantonal income tax (cantonalTotalTax), direct federal tax (federalTotalTax),
and total tax (totalTax).
Headless Playwright Chromium manages the browser context and executes polite queries.
"""
import atexit
import json
import os
import sys
import time

HOME = os.path.expanduser('~')
os.environ['LD_LIBRARY_PATH'] = (
    f'{HOME}/pw/libs/usr/lib/x86_64-linux-gnu:{HOME}/pw/libs/lib/x86_64-linux-gnu:'
    + os.environ.get('LD_LIBRARY_PATH', '')
)
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', f'{HOME}/.cache/ms-playwright')
PW_SITE = f'{HOME}/pw/venv/lib/python3.12/site-packages'
if PW_SITE not in sys.path:
    sys.path.insert(0, PW_SITE)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'CH_steuerncalculator'
URL = 'https://steuern.zg.ch/private/calculator'

META = {
    'id': ID,
    'country': 'CH',
    'url': URL,
    'tax': 'Canton Zug cantonal, communal, and direct federal income tax',
    'tax_year': '2026',
    'kind': 'js-app',
    'model_year': 2026,
    'currency': 'CHF',
    'headings': {
        '1100': 'Total Steuern (Kanton, Gemeinde Zug, Bund)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'household': {'region': 'ZG'}, 'region': 'ZG', 'married': False, 'children': []}},
        {'name': 'married', 'income_key': 'wages', 'case': {'household': {'region': 'ZG'}, 'region': 'ZG', 'married': True, 'children': []}},
        {'name': 'married_2_children', 'income_key': 'wages', 'case': {'household': {'region': 'ZG'}, 'region': 'ZG', 'married': True, 'children': [6, 11]}},
    ],
    'range': [10000, 300000],
    'step': 5000,
    'edges': [15000, 30000, 60000, 100000],
    'law_urls': ['https://steuern.zg.ch/private/calculator'],
    'law_keywords': ['Kanton Zug', 'Steuergesetz', 'Einkommenssteuer', 'Bundessteuer'],
}

INPUTS = {
    'maritalStatus': 'married if case.married else single',
    'childrenNoNone': 'number of children',
    'cantonalTaxableIncome': 'wages',
    'federalTaxableIncome': 'wages',
    'cantonalTaxableAssets': '0 (wealth tax not swept)',
    'municipalityCode': '1711 (Zug)',
    'taxYear': '2026',
}

_PW = None
_BROWSER = None
_PAGE = None
_CSRF = None
_LAST_REQ = 0.0


def _close():
    global _PW, _BROWSER, _PAGE
    for obj, fn in ((_PAGE, 'close'), (_BROWSER, 'close'), (_PW, 'stop')):
        try:
            if obj is not None:
                getattr(obj, fn)()
        except Exception:
            pass
    _PAGE = None
    _BROWSER = None
    _PW = None


atexit.register(_close)


def _get_page():
    global _PW, _BROWSER, _PAGE, _CSRF
    if _PAGE is not None and not _PAGE.is_closed() and _CSRF:
        return _PAGE, _CSRF
    from playwright.sync_api import sync_playwright
    _PW = sync_playwright().start()
    _BROWSER = _PW.chromium.launch(headless=True)
    _PAGE = _BROWSER.new_page()
    _CSRF = None

    def handle_resp(resp):
        global _CSRF
        if 'x-csrf-token' in resp.headers:
            _CSRF = resp.headers['x-csrf-token']

    _PAGE.on('response', handle_resp)
    _PAGE.goto(URL, wait_until='networkidle')
    if not _CSRF:
        raise FetchError('Failed to capture x-csrf-token from Portal Zug')
    return _PAGE, _CSRF


def _query_calculator(payload):
    global _LAST_REQ
    now = time.time()
    dt = now - _LAST_REQ
    if dt < 2.0:
        time.sleep(2.0 - dt)
    page, csrf = _get_page()
    res = page.evaluate("""([token, body]) => {
        return fetch('https://steuern.zg.ch/api/group/tax-calculator/action/calculate_incomeassets', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json;charset=UTF-8',
                'x-csrf-token': token
            },
            body: JSON.stringify(body)
        }).then(r => r.json());
    }""", [csrf, payload])
    _LAST_REQ = time.time()
    if not res or res.get('status') != 0 or 'result' not in res:
        raise FetchError(f'API error or unexpected payload: {res}')
    return json.dumps(res).encode('utf-8')


def snap(x):
    return int(round(x / 100.0)) * 100


def run(case):
    wages = snap(case.get('wages', 0))
    married = bool(case.get('married', False))
    raw_ch = case.get('children', 0)
    children = len(raw_ch) if isinstance(raw_ch, list) else int(raw_ch or 0)

    has_children = 'YES' if children > 0 else 'NO'
    children_none = children if children > 0 else None
    marital = 'married' if married else 'single'

    payload = {
        'name': None,
        'taxYear': 2026,
        'municipalityCode': '1711',
        'maritalStatus': marital,
        'citizenshipP1': '1711',
        'religionP1': 'NONE',
        'citizenshipP2': '1711' if married else None,
        'religionP2': 'NONE' if married else None,
        'hasChildren': has_children,
        'childrenNoRomanCatholic': None,
        'childrenNoReformed': None,
        'childrenNoOther': None,
        'childrenNoNone': children_none,
        'cantonalTaxableIncome': wages,
        'ascertainedCantonalIncome': wages,
        'federalTaxableIncome': wages,
        'ascertainedFederallIncome': wages,
        'cantonalTaxableAssets': 0,
        'ascertainedCantonalTaxableAssets': 0,
        'liabilityBegin': '01.01.',
        'liabilityEnd': '31.12.'
    }

    key = {
        'wages': wages,
        'married': married,
        'children': children,
        'municipality': '1711',
        'year': 2026,
    }

    def fetch_fn():
        return _query_calculator(payload)

    def parse_fn(b):
        data = json.loads(b.decode('utf-8'))
        res = data.get('result', {})
        total_tax = res.get('totalTax', {}).get('value')
        if total_tax is None:
            raise FetchError(f'totalTax missing from response: {data}')
        return {'1100': float(total_tax)}

    return cached(ID, key, fetch_fn, parse_fn)
