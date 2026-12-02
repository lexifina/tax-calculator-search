"""Rwanda: Rwanda Revenue Authority (RRA) Kinyarwanda PIT Real Regime Calculator.
Official URL: https://www.rra.gov.rw/uko-umusoro-ubarwa/translate-to-kinyarwanda-pit-real-regime-calculator
heading 1100 (personal income tax).

Under Law No. 027/2022 of 20/10/2022 establishing taxes on income (as amended by
Law No. 051/2023), progressive PIT brackets are:
  0 to 720,000 RWF: 0%
  720,001 to 1,200,000 RWF: 10%
  1,200,001 to 2,400,000 RWF: 20%
  Above 2,400,000 RWF: 30%

The RRA online calculator computes Line 115 (Taxable Income rounded to nearest 1,000 RWF)
and Line 120 / Line 145 (Personal Income Tax payable).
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

ID = 'RW_rratranslate10'
URL = 'https://www.rra.gov.rw/uko-umusoro-ubarwa/translate-to-kinyarwanda-pit-real-regime-calculator'

META = {
    'id': ID,
    'country': 'RW',
    'tax': 'personal income tax (RRA Kinyarwanda PIT Real Regime Calculator)',
    'tax_year': 'unknown',
    'model_year': 2025,
    'url': URL,
    'kind': 'js-app',
    'currency': 'RWF',
    'headings': {
        '1100': 'Personal Income Tax (progressive on Line 115, Line 120 / Line 145), RWF',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False}},
        {'name': 'self_employed', 'income_key': 'selfEmployment', 'case': {'age': 40, 'married': False}},
    ],
    'range': [500000, 20000000],
    'step': 1000,
    'edges': [720000, 1200000, 2400000],
    'law_urls': ['https://www.rra.gov.rw/uko-umusoro-ubarwa/translate-to-kinyarwanda-pit-real-regime-calculator'],
    'law_keywords': ['Law No. 027/2022', 'Law No. 051/2023', 'real regime', 'personal income tax'],
}

INPUTS = {
    '#l30 Employment Income': 'wages (annual gross employment income in RWF)',
    '#l5 Sales / Annual Sales': 'selfEmployment (annual gross business turnover in RWF)',
    '#l115 Taxable Income': 'Line 115: taxable income (rounded to nearest 1,000 RWF)',
    '#l120 Personal Income Tax': 'Line 120: progressive PIT on Line 115 (0% <= 720k, 10% <= 1.2M, 20% <= 2.4M, 30% > 2.4M)',
    '#l145 Personal Income Tax Payable': 'Line 145: PIT payable after foreign tax credits',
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
        _PAGE.wait_for_selector('#pitRealForm', timeout=10000)
    return _PAGE


def _parse_num(s):
    cleaned = re.sub(r'[^\d.]', '', s.strip())
    return float(cleaned) if cleaned else 0.0


def _calc_once(wages, self_emp):
    page = _get_page()
    page.fill('#l5', str(self_emp) if self_emp else '0')
    page.fill('#l30', str(wages) if wages else '0')
    page.click('#btnCalc')
    page.wait_for_function("() => document.getElementById('l120') && document.getElementById('l120').value.trim() !== ''", timeout=5000)
    v115 = page.input_value('#l115')
    v120 = page.input_value('#l120')
    v145 = page.input_value('#l145')
    return {
        'taxable_income': _parse_num(v115),
        'tax_payable': _parse_num(v120),
        'tax_payable_after_ftc': _parse_num(v145),
    }


def snap(x):
    return max(0, int(round(float(x) / 1000.0)) * 1000)


def run(case):
    if 'selfEmployment' in case:
        wages = 0
        self_emp = snap(case.get('selfEmployment', 0))
    else:
        wages = snap(case.get('wages', 0))
        self_emp = 0
    key = {'wages': wages, 'self_emp': self_emp}

    def get():
        if net.NONET:
            raise FetchError('offline (--no-net)')
        res = _calc_once(wages=wages, self_emp=self_emp)
        res['key'] = key
        return json.dumps(res).encode('utf-8')

    def parse(raw_bytes):
        data = json.loads(raw_bytes.decode('utf-8'))
        return {
            '1100': float(data['tax_payable']),
        }

    return cached(ID, key, get, parse)
