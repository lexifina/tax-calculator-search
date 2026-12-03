"""Rwanda: Rwanda Revenue Authority (RRA) CIT Lumpsum Regime Calculator (French endpoint).
Official URL: https://www.rra.gov.rw/fr/calculateur-dimpot/translate-to-french-cit-lumpsum-regime-calculator
case_kind: company, heading 1200 (corporate income tax).

Under Law No. 027/2022 of 20/10/2022 as amended by Law No. 051/2023 on tax on income,
small enterprises with annual turnover between 2,000,000 RWF and 20,000,000 RWF pay
a lump-sum tax of 3% on turnover (Article 13). Turnover below or equal to 2,000,000 RWF
is subject to a flat micro-enterprise tax or 0% under the lump-sum regime.
The RRA online calculator computes Line 15 (Taxable income = L5 - L11) and
Line 20 / Line 55 (CIT payable = 3% of L15 if L15 > 2,000,000 RWF, rounded up to whole RWF).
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

ID = 'RW_rratranslate'
URL = 'https://www.rra.gov.rw/fr/calculateur-dimpot/translate-to-french-cit-lumpsum-regime-calculator'

META = {
    'id': ID,
    'country': 'RW',
    'tax': 'corporate income tax (RRA CIT Lumpsum Regime Calculator, 3% on turnover above 2M RWF)',
    'tax_year': 'undated',
    'model_year': 2025,
    'url': URL,
    'kind': 'js-app',
    'case_kind': 'company',
    'currency': 'RWF',
    'headings': {
        '1200': 'Corporate Income Tax (Line 20, 3% on turnover above 2,000,000 RWF), RWF',
    },
    'families': [
        {'name': 'company_margin20pct', 'income_key': 'profit', 'range': [200000, 10000000], 'case': {'kind': 'company', 'turnover_mult': 5, 'company': {'sector': 'commercialTrading', 'turnoverRegime': True}}},
        {'name': 'company_margin10pct', 'income_key': 'profit', 'range': [100000, 5000000], 'case': {'kind': 'company', 'turnover_mult': 10, 'company': {'sector': 'commercialTrading', 'turnoverRegime': True}}},
        {'name': 'company_turnover', 'income_key': 'turnover', 'range': [1000000, 50000000], 'case': {'kind': 'company', 'profit': 0, 'company': {'sector': 'commercialTrading', 'turnoverRegime': True}}},
    ],
    'range': [1000000, 50000000],
    'step': 100000,
    'edges': [2000000, 20000000],
    'law_urls': ['https://www.rra.gov.rw/fr/calculateur-dimpot/translate-to-french-cit-lumpsum-regime-calculator'],
    'law_keywords': ['Law No. 051/2023', 'Law No. 027/2022', 'corporate income tax', 'CIT Lumpsum', '3%'],
}

INPUTS = {
    '#cit5 Business Income / Sales': 'turnover (case.turnover or profit * turnover_mult)',
    '#cit11 Exempted Income (Agriculture / Livestock)': 'exempt agricultural income (0)',
    '#cit15 Taxable income': 'Line 15 (L5 - L11)',
    '#cit20 Corporate Income Tax payable': 'Line 20 (3% of L15 if > 2,000,000 RWF, else 0)',
    '#cit55 Balance Due': 'Line 55 (balance payable)',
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
        _PAGE.wait_for_selector('#citLumpsumForm', timeout=10000)
    return _PAGE


def _parse_num(s):
    cleaned = re.sub(r'[^\d.]', '', s.strip())
    return float(cleaned) if cleaned else 0.0


def _calc_once(turnover):
    page = _get_page()
    page.fill('#cit5', str(turnover))
    page.click('#citCalcBtn')
    page.wait_for_function("() => document.getElementById('cit20') && document.getElementById('cit20').value.trim() !== ''", timeout=5000)
    v15 = page.input_value('#cit15')
    v20 = page.input_value('#cit20')
    v55 = page.input_value('#cit55')
    return {
        'taxable_income': _parse_num(v15),
        'cit_payable': _parse_num(v20),
        'balance_due': _parse_num(v55),
    }


def snap(x):
    return max(0, int(round(float(x) / 1000.0)) * 1000)


def run(case):
    if 'turnover' in case and case['turnover'] is not None and case['turnover'] > 0:
        turnover = snap(case['turnover'])
    else:
        profit = snap(case.get('profit', 0))
        turnover = snap(profit * case.get('turnover_mult', 1))

    key = {'turnover': turnover}

    def get():
        if net.NONET:
            raise FetchError('offline (--no-net)')
        res = _calc_once(turnover)
        res['key'] = key
        return json.dumps(res).encode('utf-8')

    def parse(raw_bytes):
        data = json.loads(raw_bytes.decode('utf-8'))
        return {
            '1200': float(data['cit_payable']),
        }

    return cached(ID, key, get, parse)
