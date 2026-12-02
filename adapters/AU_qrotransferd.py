"""Queensland: Queensland Revenue Office Transfer Duty Estimator (client-side script in page.html). case_kind transfer (4400).
The calculator computes transfer duty payable for home, first home, and non-home/investment property acquisitions in Queensland.
Evaluated in headless Chromium via Playwright using the official page's JavaScript logic."""
import atexit, json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import RAW
from net import fetch, FetchError
import net

ID = 'AU_qrotransferd'
URL = 'https://qro.qld.gov.au/duties/transfer-duty/calculate/transfer-duty-estimator/'
META = {
    'id': ID,
    'country': 'AU',
    'tax': 'Queensland transfer duty estimator, Queensland Revenue Office',
    'tax_year': '2024-2025',
    'model_year': 2025,
    'url': URL,
    'kind': 'js-app',
    'case_kind': 'transfer',
    'currency': 'AUD',
    'headings': {'4400': 'Estimated transfer duty payable (#wpforms-35784-field_17), AUD'},
    'families': [
        {
            'name': 'home',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
                'region': 'QLD',
                'date': '2025-09-15',
                'first_home': False,
            },
        },
        {
            'name': 'first_home',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
                'region': 'QLD',
                'date': '2025-09-15',
                'first_home': True,
                'used': True,
            },
        },
        {
            'name': 'investment',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'other',
                'region': 'QLD',
                'date': '2025-09-15',
                'first_home': False,
            },
        },
    ],
    'range': [10000, 2000000],
    'step': 1,
    'edges': [5000, 75000, 350000, 500000, 540000, 700000, 800000, 1000000],
    'law_urls': ['https://qro.qld.gov.au/duties/transfer-duty/'],
    'law_keywords': ['Duties Act 2001', 'transfer duty', 'home concession', 'first home concession'],
}

INPUTS = {
    'wpforms[fields][7] (property type)': 'case.first_home, case.asset_kind',
    'wpforms[fields][8] (date of contract)': 'case.date (dd/mm/yyyy)',
    'wpforms[fields][9] (dutiable value)': 'price (purchases[].price)',
}

_WORKER = r"""
import json, sys
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    page = b.new_page()
    page.route("**/*", lambda r: r.abort())
    loaded = False
    for line in sys.stdin:
        req = json.loads(line)
        if not loaded:
            page.set_content('<html><body><input id="wpforms-35784-field_8"><script>' + req['js'].replace('</script', '<\\/script') + '</script></body></html>')
            loaded = True
        page.fill('#wpforms-35784-field_8', req['date'])
        res = page.evaluate('([prop, dt, val]) => calc(prop, dt, val)', [req['prop'], req['date'], req['price']])
        print(json.dumps({'res': float(res)}), flush=True)
    b.close()
"""

_proc = None
_js = None


def _get_js():
    global _js
    if _js is None:
        d = '%s/%s' % (RAW, ID)
        os.makedirs(d, exist_ok=True)
        js_file = d + '/calc.js'
        if os.path.exists(js_file):
            _js = open(js_file, encoding='utf-8').read()
        else:
            page_file = d + '/page.html'
            if os.path.exists(page_file):
                html = open(page_file, encoding='utf-8').read()
            else:
                st, b = fetch(URL)
                if st != 200:
                    raise FetchError('page HTTP %s' % st)
                html = b.decode('utf-8')
                open(page_file, 'w', encoding='utf-8').write(html)
            # Fallback if calc.js was not separated: extract script from page.html
            idx = html.find('function calc(')
            if idx != -1:
                end_idx = html.find('</script>', idx)
                _js = html[idx:end_idx]
            else:
                raise FetchError('could not find calc() function in page')
            open(js_file, 'w', encoding='utf-8').write(_js)
    return _js


def _eval(prop, date_str, price):
    global _proc
    js = _get_js()
    if _proc is None or _proc.poll() is not None:
        home = os.path.expanduser('~')
        env = dict(os.environ)
        env['LD_LIBRARY_PATH'] = '%s/pw/libs/usr/lib/x86_64-linux-gnu:%s/pw/libs/lib/x86_64-linux-gnu' % (home, home) + (':' + env['LD_LIBRARY_PATH'] if env.get('LD_LIBRARY_PATH') else '')
        env['PLAYWRIGHT_BROWSERS_PATH'] = '%s/.cache/ms-playwright' % home
        _proc = subprocess.Popen([home + '/pw/venv/bin/python', '-c', _WORKER], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env=env)
        atexit.register(lambda p=_proc: (p.stdin.close(), p.wait(timeout=5)) if p.poll() is None else None)
    _proc.stdin.write(json.dumps({'js': js, 'prop': prop, 'date': date_str, 'price': price}) + '\n')
    _proc.stdin.flush()
    out = _proc.stdout.readline()
    if not out:
        raise FetchError('Playwright worker returned empty output')
    return json.loads(out)['res']


def snap(x):
    return int(round(x))


def run(case):
    price = snap(case['price'])
    date_iso = case.get('date', '2025-09-15')
    y, m, d = date_iso.split('-')
    date_str = '%s/%s/%s' % (d, m, y)

    if case.get('first_home'):
        prop = 'My first home (a home that has previously been lived in or sold as a place of residence)'
    elif case.get('asset_kind') == 'home':
        prop = 'My home (second or subsequent home)'
    else:
        prop = 'Another type of property (e.g. investment property, vacant land)'

    key = {'prop': prop, 'date': date_str, 'price': price}

    def get():
        if net.NONET:
            raise FetchError('offline (--no-net)')
        val = _eval(prop, date_str, price)
        return json.dumps({'duty': val}).encode()

    def parse(b):
        d_ = json.loads(b)
        return {'4400': round(float(d_['duty']), 2)}

    return cached(ID, key, get, parse)
