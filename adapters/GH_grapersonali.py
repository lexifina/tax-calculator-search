"""Ghana: Ghana Revenue Authority (GRA) Personal Income Tax Calculator (PIT).

Official source: Ghana Revenue Authority (GRA)
URL: https://gra.gov.gh/online-tools/tax-calculators/personal-income-tax/
Script: https://gra.gov.gh/wp-content/plugins/gra-pit-calculator/assets/app.js
Page saved: raw/GH_grapersonali/page.html, app.js

Client-side JavaScript calculator implementing Year of Assessment 2026 PAYE
brackets (Income Tax (Amendment) Act, 2026, Act 1178) and SSNIT employee contributions (5.5%).
The adapter runs official app.js via headless Chromium in Playwright on a local mount point.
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

ID = 'GH_grapersonali'
URL = 'https://gra.gov.gh/online-tools/tax-calculators/personal-income-tax/'
JS_URL = 'https://gra.gov.gh/wp-content/plugins/gra-pit-calculator/assets/app.js'

META = {
    'id': ID,
    'country': 'GH',
    'tax': 'Personal Income Tax (GRA PIT Calculator, Year of Assessment 2026, Act 1178)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'js-app',
    'currency': 'GHS',
    'headings': {
        '1100': 'Personal Income Tax (PAYE) (#resultTax), GHS',
        '2100': 'Employee Social Security Contribution (SSNIT 5.5%, #resultSsnit), GHS',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': []}},
    ],
    'range': [5000, 1000000],
    'step': 5000,
    'edges': [7056, 8016, 9216, 44016, 236016, 600000],
    'law_urls': [],
    'law_keywords': ['Income Tax (Amendment) Act, 2026 (Act 1178)', 'SSNIT'],
}

INPUTS = {
    'incomeTaxBasis': 'annual (fixed)',
    '#basicIncome (gross salary, GHS)': 'wages',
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
            page.set_content('<html><body><div id="gra-pit-calculator" class="gra-pit-mount"></div><script>' + req['js'].replace('</script', '<\\/script') + '</script></body></html>')
            page.wait_for_selector('#basicIncome', timeout=10000)
            page.check('#incomeTaxBasisAnnual')
            loaded = True
        page.fill('#basicIncome', str(req['amount']))
        page.evaluate("() => document.getElementById('income-tax-form').requestSubmit()")
        page.wait_for_function("() => document.getElementById('resultTax') && document.getElementById('resultTax').textContent.trim() !== ''", timeout=10000)
        out = page.evaluate("() => ({gross: document.getElementById('resultGross').textContent, ssnit: document.getElementById('resultSsnit').textContent, taxable: document.getElementById('resultTaxable').textContent, tax: document.getElementById('resultTax').textContent, net: document.getElementById('resultNet').textContent})")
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
        p = d + '/app.js'
        maxage = float(os.environ.get('CALC_MAX_AGE_DAYS', '30')) * 86400
        if os.path.exists(p) and not (time.time() - os.path.getmtime(p) > maxage and not net.NONET):
            _js = open(p, encoding='utf-8').read()
        else:
            st, b = fetch(JS_URL)
            if st != 200:
                raise FetchError('app.js HTTP %s' % st)
            _js = b.decode('utf-8')
            open(p, 'w', encoding='utf-8').write(_js)
    return _js


def _eval(amount):
    global _proc
    js = _app_js()
    if _proc is None or _proc.poll() is not None:
        home = os.path.expanduser('~')
        env = dict(os.environ)
        env['LD_LIBRARY_PATH'] = '%s/pw/libs/usr/lib/x86_64-linux-gnu:%s/pw/libs/lib/x86_64-linux-gnu' % (home, home) + (':' + env['LD_LIBRARY_PATH'] if env.get('LD_LIBRARY_PATH') else '')
        env['PLAYWRIGHT_BROWSERS_PATH'] = '%s/.cache/ms-playwright' % home
        _proc = subprocess.Popen([home + '/pw/venv/bin/python', '-c', _WORKER], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env=env)
        atexit.register(lambda p=_proc: (p.stdin.close(), p.wait(timeout=5)) if p.poll() is None else None)
    _proc.stdin.write(json.dumps({'js': js, 'amount': amount}) + '\n')
    _proc.stdin.flush()
    out = _proc.stdout.readline()
    if not out:
        raise FetchError('Playwright worker returned empty output')
    return json.loads(out)


def snap(x):
    return int(round(x))


def run(case):
    amount = snap(case.get('wages', 0))
    key = {'basis': 'annual', 'wages': amount}

    def get():
        if net.NONET and not os.path.exists('%s/%s/app.js' % (RAW, ID)):
            raise FetchError('offline (--no-net)')
        r = _eval(amount)
        r['input'] = amount
        return json.dumps(r).encode()

    def parse(b):
        d = json.loads(b)
        return {'1100': d['tax'], '2100': d['ssnit']}

    return cached(ID, key, get, parse)
