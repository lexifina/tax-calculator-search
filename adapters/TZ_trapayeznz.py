"""Tanzania (Zanzibar): Tanzania Revenue Authority (TRA) PAYE Zanzibar Calculator (https://www.tra.go.tz/calculators/payeznz). Kind js-app.
The calculator calculates monthly PAYE on salary amount via client-side script paye-znz.min.js. Undated."""
import atexit, json, os, sys

HOME = os.path.expanduser('~')
os.environ['LD_LIBRARY_PATH'] = (f'{HOME}/pw/libs/usr/lib/x86_64-linux-gnu:{HOME}/pw/libs/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', f'{HOME}/.cache/ms-playwright')
PW_SITE = f'{HOME}/pw/venv/lib/python3.12/site-packages'
if PW_SITE not in sys.path:
    sys.path.insert(0, PW_SITE)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError, Refused

ID = 'TZ_trapayeznz'
URL = 'https://www.tra.go.tz/calculators/payeznz'
JS_URL = 'https://www.tra.go.tz/public/dist/paye-znz.min.js'

META = {
    'id': ID,
    'country': 'TZ',
    'tax': 'Pay As You Earn (PAYE - Zanzibar), Tanzania Revenue Authority calculator',
    'tax_year': 'undated',
    'model_year': 2025,
    'url': URL,
    'kind': 'js-app',
    'currency': 'TZS',
    'headings': {'1100': 'paye (annualized, monthly * 12)'},
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 35}},
    ],
    'range': [500000, 30000000],
    'step': 12,
    'edges': [3240000, 6240000, 9120000, 12000000],
    'law_urls': [],
    'law_keywords': ['Income Tax Act', 'PAYE', 'ZSSF', 'Zanzibar'],
}

INPUTS = {
    'salaryAmount': 'wages / 12 (monthly gross salary after ZSSF)',
}

_PW = None
_BROWSER = None
_PAGE = None
_ASSETS = None

def _close_pw():
    global _PW, _BROWSER, _PAGE
    try:
        if _BROWSER: _BROWSER.close()
    except Exception:
        pass
    try:
        if _PW: _PW.stop()
    except Exception:
        pass
    _PW = _BROWSER = _PAGE = None

atexit.register(_close_pw)

def _get_page():
    global _PW, _BROWSER, _PAGE
    if _PAGE is None:
        from playwright.sync_api import sync_playwright
        _PW = sync_playwright().start()
        _BROWSER = _PW.chromium.launch(headless=True)
        _PAGE = _BROWSER.new_page()
        _PAGE.route('**/*', lambda r: r.abort())
        _PAGE.on('dialog', lambda d: d.accept())
    return _PAGE

def snap(x):
    return int(round(float(x) / 12.0)) * 12

def run(case):
    wages = float(case.get('wages', 0.0))
    # Calculator takes taxable monthly salary after 10% NSSF/ZSSF pension deduction
    monthly = int(round((wages * 0.90) / 12.0))
    req = {'salaryAmount': str(monthly)}

    def get():
        global _ASSETS
        if _ASSETS is None:
            st, raw = fetch(URL)
            if st != 200:
                raise FetchError('HTTP %s from %s' % (st, URL))
            html = raw.decode('utf-8', 'replace')
            low = html.lower()
            if 'verify you are human' in low or 'cf-turnstile' in low:
                raise Refused('bot challenge on %s' % URL)

            st_js, raw_js = fetch(JS_URL)
            if st_js != 200:
                raise FetchError('HTTP %s from %s' % (st_js, JS_URL))
            js = raw_js.decode('utf-8', 'replace')
            _ASSETS = (html, js)
        html, js = _ASSETS

        inlined = html.replace('/public/dist/paye-znz.min.js', '').replace('</body>', f'<script>{js}</script></body>')

        page = _get_page()
        page.set_content(inlined, wait_until='domcontentloaded')
        page.fill('#salaryAmount', req['salaryAmount'])
        page.click('#btn-calculate')
        paye_str = page.input_value('#paye')
        paye_m = float(paye_str) if paye_str else 0.0
        out = {
            'url': URL,
            'inputs': req,
            'paye_monthly': paye_m,
            'paye_annual': paye_m * 12.0,
        }
        return json.dumps(out).encode('utf-8')

    def parse(b):
        d = json.loads(b.decode('utf-8'))
        return {'1100': float(d['paye_annual'])}

    return cached(ID, req, get, parse)
