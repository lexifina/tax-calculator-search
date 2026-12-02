"""Rwanda: Rwanda Revenue Authority (RRA) Kinyarwanda PIT Lump-sum Regime Calculator.
Official URL: https://www.rra.gov.rw/uko-umusoro-ubarwa/translate-to-kinyarwanda-pit-lumpsum-regime-calculator
heading 1100 (personal income tax).

Under Law No. 027/2022 of 20/10/2022 establishing taxes on income (as amended by
Law No. 051/2023), small enterprises and individual businesses under the lump-sum
regime pay a 3% flat tax on turnover above 2,000,000 RWF up to 20,000,000 RWF.
The RRA online calculator computes Line 15 (Taxable income rounded to nearest 1,000 RWF)
and Line 20 / Line 55 (PIT payable = 0 if Line 15 <= 2,000,000, else Line 15 * 3%).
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

ID = 'RW_rratranslate9'
URL = 'https://www.rra.gov.rw/uko-umusoro-ubarwa/translate-to-kinyarwanda-pit-lumpsum-regime-calculator'

META = {
    'id': ID,
    'country': 'RW',
    'tax': 'personal income tax (RRA PIT Lump-sum Regime Calculator, Kinyarwanda endpoint)',
    'tax_year': 'undated',
    'model_year': 2025,
    'url': URL,
    'kind': 'js-app',
    'currency': 'RWF',
    'headings': {
        '1100': 'Personal Income Tax payable (Line 20, 3% on Line 15), RWF',
    },
    'families': [
        {'name': 'self_employed', 'income_key': 'selfEmployment', 'case': {'age': 40, 'married': False}},
    ],
    'range': [500000, 20000000],
    'step': 1000,
    'edges': [2000000, 2001000, 12000000, 20000000],
    'law_urls': ['https://www.rra.gov.rw/uko-umusoro-ubarwa/translate-to-kinyarwanda-pit-lumpsum-regime-calculator'],
    'law_keywords': ['Law No. 027/2022', 'Law No. 051/2023', 'lump-sum regime', 'personal income tax', '3%'],
}

INPUTS = {
    '#l5 Business Income/Sales': 'selfEmployment (or wages: annual gross business sales/turnover in RWF)',
    '#l11 Exempted Income': 'exempt agricultural/livestock income (default 0)',
    '#l15 Taxable income': 'Line 15: taxable income (Line 5 - Line 11, rounded to nearest 1,000 RWF)',
    '#l20 Personal Income Tax payable': 'Line 20: 3% of Line 15 if Line 15 > 2,000,000 RWF, else 0',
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
        _PAGE.wait_for_selector('#pitLampsumForm', timeout=10000)
    return _PAGE


def _parse_num(s):
    cleaned = re.sub(r'[^\d.]', '', s.strip())
    return float(cleaned) if cleaned else 0.0


def _calc_once(income):
    page = _get_page()
    page.fill('#l5', str(income))
    page.fill('#l11', '0')
    page.click('#btnCalc')
    page.wait_for_function("() => document.getElementById('l20') && document.getElementById('l20').value.trim() !== ''", timeout=5000)
    v15 = page.input_value('#l15')
    v20 = page.input_value('#l20')
    v55 = page.input_value('#l55')
    return {
        'taxable_income': _parse_num(v15),
        'tax_payable': _parse_num(v20),
        'balance_due': _parse_num(v55),
    }


def snap(x):
    return max(0, int(round(float(x) / 1000.0)) * 1000)


def run(case):
    income = snap(case.get('selfEmployment') if 'selfEmployment' in case else case.get('wages', 0))
    key = {'income': income}

    def get():
        if net.NONET:
            raise FetchError('offline (--no-net)')
        res = _calc_once(income)
        res['key'] = key
        return json.dumps(res).encode('utf-8')

    def parse(raw_bytes):
        data = json.loads(raw_bytes.decode('utf-8'))
        return {
            '1100': float(data['tax_payable']),
        }

    return cached(ID, key, get, parse)
