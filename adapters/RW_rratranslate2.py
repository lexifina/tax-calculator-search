"""Rwanda: Rwanda Revenue Authority (RRA) French CIT Real Regime Calculator.
Official URL: https://www.rra.gov.rw/fr/calculateur-dimpot/translate-to-french-cit-real-regime-calculator
case_kind: company, heading 1200 (corporate income tax).

Under Law No. 051/2023 of 05/09/2023 amending Law No. 027/2022 on tax on income,
the statutory corporate income tax rate in Rwanda is 28%.
The RRA online calculator computes Line 120 (Taxable profit, rounded to nearest 1,000 RWF)
and Line 125 / Line 220 (CIT Balance = Line 120 * 28%, rounded up to whole RWF).
The calculator runs client-side in the page via JavaScript. Headless Chromium evaluates
the official page locally without external network requests.
"""
import atexit
import json
import os
import re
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
from common import RAW
from net import fetch, FetchError
import net

ID = 'RW_rratranslate2'
URL = 'https://www.rra.gov.rw/fr/calculateur-dimpot/translate-to-french-cit-real-regime-calculator'

META = {
    'id': ID,
    'country': 'RW',
    'tax': 'corporate income tax (RRA French CIT Real Regime Calculator, 28% statutory rate)',
    'tax_year': 'undated',
    'model_year': 2025,
    'url': URL,
    'kind': 'js-app',
    'case_kind': 'company',
    'currency': 'RWF',
    'headings': {
        '1200': 'CIT Balance (Line 220, 28% on taxable profit Line 120), RWF',
    },
    'families': [
        {'name': 'company_T50m', 'income_key': 'profit', 'range': [100000, 50000000], 'case': {'kind': 'company', 'turnover': 50000000}},
        {'name': 'company_T500m', 'income_key': 'profit', 'range': [1000000, 500000000], 'case': {'kind': 'company', 'turnover': 500000000}},
        {'name': 'company_margin20pct', 'income_key': 'profit', 'case': {'kind': 'company', 'turnover_mult': 5}},
    ],
    'range': [100000, 100000000],
    'step': 1000,
    'edges': [],
    'law_urls': ['https://www.rra.gov.rw/fr/calculateur-dimpot/translate-to-french-cit-real-regime-calculator'],
    'law_keywords': ['Law No. 051/2023', 'Law No. 027/2022', 'corporate income tax', 'CIT Real Regime', '28%'],
}

INPUTS = {
    '#l5 Chiffre d affaires annuel (ventes)': 'turnover (case.turnover or profit * turnover_mult)',
    '#l7 Achats (cout des ventes)': 'turnover - profit (operating expenses)',
    '#l120 Benefice imposable': 'Line 120 (taxable profit rounded to nearest 1,000)',
    '#l125 Impot sur les societes': 'Line 125 (Line 120 * 28%, rounded up)',
    '#l220 Solde IS': 'Line 220 (balance payable)',
}

_PW = None
_BROWSER = None
_PAGE = None


def _close_pw():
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


atexit.register(_close_pw)


def _ensure_page_html():
    raw_dir = os.path.join(RAW, ID)
    os.makedirs(raw_dir, exist_ok=True)
    html_file = os.path.join(raw_dir, 'page.html')
    maxage = float(os.environ.get('CALC_MAX_AGE_DAYS', '30')) * 86400
    if not os.path.exists(html_file) or (time.time() - os.path.getmtime(html_file) > maxage and not net.NONET):
        st, b = fetch(URL)
        if st != 200:
            raise FetchError(f'Failed to fetch {URL}: HTTP {st}')
        with open(html_file, 'wb') as f:
            f.write(b)
    return html_file


def _get_page():
    global _PW, _BROWSER, _PAGE
    if _PAGE is None:
        html_file = _ensure_page_html()
        from playwright.sync_api import sync_playwright
        _PW = sync_playwright().start()
        _BROWSER = _PW.chromium.launch(headless=True)
        _PAGE = _BROWSER.new_page()
        # Abort remote HTTP requests: calculator logic is fully local in the HTML
        _PAGE.route('**/*', lambda route: route.abort() if route.request.url.startswith('http') else route.continue_())
        _PAGE.goto(f'file://{os.path.abspath(html_file)}')
        _PAGE.wait_for_selector('#citRealForm', timeout=10000)
    return _PAGE


def _parse_num(s):
    cleaned = re.sub(r'[^\d.]', '', s.strip())
    return float(cleaned) if cleaned else 0.0


def _calc_once(turnover, expenses):
    page = _get_page()
    page.fill('#l5', str(turnover))
    page.fill('#l7', str(expenses))
    page.click('#btnCalc')
    page.wait_for_function("() => document.getElementById('l220') && document.getElementById('l220').value.trim() !== ''", timeout=5000)
    v120 = page.input_value('#l120')
    v125 = page.input_value('#l125')
    v220 = page.input_value('#l220')
    return {
        'taxable_profit': _parse_num(v120),
        'cit_line125': _parse_num(v125),
        'cit_balance': _parse_num(v220),
    }


def snap(x):
    return max(0, int(round(float(x) / 1000.0)) * 1000)


def run(case):
    profit = snap(case.get('profit', 0))
    if 'turnover' in case:
        turnover = snap(case['turnover'])
    else:
        turnover = snap(profit * case.get('turnover_mult', 1))
    if turnover < profit:
        turnover = profit
    expenses = turnover - profit

    key = {'turnover': turnover, 'expenses': expenses, 'profit': profit}

    def get():
        if net.NONET:
            raise FetchError('offline (--no-net)')
        res = _calc_once(turnover, expenses)
        res['key'] = key
        return json.dumps(res).encode('utf-8')

    def parse(raw_bytes):
        data = json.loads(raw_bytes.decode('utf-8'))
        return {
            '1200': float(data['cit_balance']),
        }

    return cached(ID, key, get, parse)
