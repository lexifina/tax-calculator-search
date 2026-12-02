"""Ghana: Ghana Revenue Authority (GRA) Pay As You Earn (PAYE) Calculator.

Official source: Ghana Revenue Authority (GRA)
URL: https://gra.gov.gh/online-tools/tax-calculators/pay-as-you-earn-2/
Script: https://gra.gov.gh/wp-content/plugins/gra-paye-calculator/assets/pay-as-you-earn.js
Page saved: raw/GH_grapayasyou/page.html, pay-as-you-earn.js

Client-side JavaScript calculator implementing Year of Assessment 2026 PAYE
brackets (Income Tax (Amendment) Act, 2026, Act 1178, effective Sept 2026)
and personal reliefs (marriage, child education, old age).
The adapter runs official pay-as-you-earn.js via headless Chromium in Playwright on a local mount point.
"""
import atexit
import json
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import RAW
from net import fetch, FetchError
import net

ID = 'GH_grapayasyou'
URL = 'https://gra.gov.gh/online-tools/tax-calculators/pay-as-you-earn-2/'
JS_URL = 'https://gra.gov.gh/wp-content/plugins/gra-paye-calculator/assets/pay-as-you-earn.js'

META = {
    'id': ID,
    'country': 'GH',
    'tax': 'Pay As You Earn (GRA PAYE Calculator, Year of Assessment 2026, Act 1178)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'js-app',
    'currency': 'GHS',
    'headings': {
        '1100': 'Pay As You Earn (PAYE, #resultTax), GHS',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': []}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': []}},
        {'name': 'family_2kids', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [10, 8]}},
        {'name': 'pensioner', 'income_key': 'wages', 'case': {'age': 65, 'married': False, 'children': []}},
    ],
    'range': [5000, 1000000],
    'step': 5000,
    'edges': [7056, 8016, 9216, 44016, 236016, 600000],
    'law_urls': [],
    'law_keywords': ['Income Tax (Amendment) Act, 2026 (Act 1178)', 'PAYE'],
}

INPUTS = {
    '#payeTypeEmployeeAnnual': 'annual basis (fixed)',
    '#monthlyIncome (chargeable income, GHS)': 'wages minus 5.5% SSNIT (capped at 12 * 69,000 GHS)',
    '#reliefMarriage': 'married',
    '#reliefChildrenCount': 'children (count clamped 0-3)',
    '#reliefOldAge': 'age >= 60',
}

_WORKER = r"""
import json, sys
from playwright.sync_api import sync_playwright

def money(t):
    return float(t.replace('GH', '').replace('¢', '').replace(',', '').strip())

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    page = b.new_page()
    page.route("**/*", lambda r: r.abort())
    loaded = False
    for line in sys.stdin:
        req = json.loads(line)
        if not loaded:
            page.set_content('<html><body><div id="gra-paye-calculator"></div><script>' + req['js'].replace('</script', '<\\/script') + '</script></body></html>')
            page.wait_for_selector('#monthlyIncome', timeout=10000)
            page.check('#payeTypeEmployeeAnnual')
            loaded = True
        if req.get('married'):
            page.check('#reliefMarriage')
        else:
            page.uncheck('#reliefMarriage')
        if req.get('old_age'):
            page.check('#reliefOldAge')
        else:
            page.uncheck('#reliefOldAge')
        child_count = min(3, max(0, req.get('children', 0)))
        page.fill('#reliefChildrenCount', str(child_count))

        page.fill('#monthlyIncome', str(req['amount']))
        page.evaluate("() => document.getElementById('paye-form').requestSubmit()")
        page.wait_for_function("() => document.getElementById('resultTax') && document.getElementById('resultTax').textContent.trim() !== ''", timeout=10000)
        out = page.evaluate("() => ({tax: document.getElementById('resultTax').textContent, taxable: document.getElementById('resultTaxable').textContent, net: document.getElementById('resultNet').textContent, relief: document.getElementById('resultRelief') ? document.getElementById('resultRelief').textContent : '0'})")
        print(json.dumps({k: money(v) for k, v in out.items()}), flush=True)
    b.close()
"""

_proc = None
_js = None


def _app_js():
    global _js
    if _js is None:
        d = '%s/%s' % (RAW, ID)
        os.makedirs(d, exist_ok=True)
        p = d + '/pay-as-you-earn.js'
        maxage = float(os.environ.get('CALC_MAX_AGE_DAYS', '30')) * 86400
        if os.path.exists(p) and not (time.time() - os.path.getmtime(p) > maxage and not net.NONET):
            _js = open(p, encoding='utf-8').read()
        else:
            st, b = fetch(JS_URL)
            if st != 200:
                raise FetchError('pay-as-you-earn.js HTTP %s' % st)
            _js = b.decode('utf-8')
            open(p, 'w', encoding='utf-8').write(_js)
    return _js


def _eval(amount, married=False, children=0, old_age=False):
    global _proc
    js = _app_js()
    if _proc is None or _proc.poll() is not None:
        home = os.path.expanduser('~')
        env = dict(os.environ)
        env['LD_LIBRARY_PATH'] = '%s/pw/libs/usr/lib/x86_64-linux-gnu:%s/pw/libs/lib/x86_64-linux-gnu' % (home, home) + (':' + env['LD_LIBRARY_PATH'] if env.get('LD_LIBRARY_PATH') else '')
        env['PLAYWRIGHT_BROWSERS_PATH'] = '%s/.cache/ms-playwright' % home
        _proc = subprocess.Popen([home + '/pw/venv/bin/python', '-c', _WORKER], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env=env)
        atexit.register(lambda p=_proc: (p.stdin.close(), p.wait(timeout=5)) if p.poll() is None else None)
    _proc.stdin.write(json.dumps({
        'js': js,
        'amount': amount,
        'married': married,
        'children': children,
        'old_age': old_age,
    }) + '\n')
    _proc.stdin.flush()
    out = _proc.stdout.readline()
    if not out:
        raise FetchError('Playwright worker returned empty output')
    return json.loads(out)


def snap(x):
    return int(round(x))


def run(case):
    amount = snap(case.get('wages', 0))
    ssnit = (550 * min(amount, 12 * 69000)) // 10000
    chargeable = max(0, amount - ssnit)
    married = bool(case.get('married', False))
    children = len(case.get('children', []))
    old_age = case.get('age', 0) >= 60

    key = {
        'basis': 'annual',
        'wages': amount,
        'chargeable': chargeable,
        'married': married,
        'children': children,
        'old_age': old_age,
    }

    def get():
        if net.NONET:
            raise FetchError('offline (--no-net)')
        r = _eval(chargeable, married=married, children=children, old_age=old_age)
        r['input'] = chargeable
        r['wages'] = amount
        r['ssnit'] = ssnit
        return json.dumps(r).encode()

    def parse(b):
        d = json.loads(b)
        return {'1100': d['tax']}

    return cached(ID, key, get, parse)
