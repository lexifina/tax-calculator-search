"""Seychelles: Seychelles Revenue Commission (SRC) Personal Income Tax Calculator.
URL: https://src.gov.sc/Tax_calculater.html
Client-side JavaScript calculator on official SRC portal (kind js-app).
Inputs: citizency_type ('citizen'), salary (monthly salary in SCR).
Outputs: Personal income tax (OECD 1100, annualized = monthly tax * 12).
"""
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
import net

ID = 'SC_srctaxcalcul2'
URL = 'https://src.gov.sc/Tax_calculater.html'

META = {
    'id': ID,
    'country': 'SC',
    'tax': 'personal income tax (Seychelles Revenue Commission PIT Calculator)',
    'tax_year': '2025',
    'model_year': 2025,
    'url': URL,
    'kind': 'js-app',
    'currency': 'SCR',
    'headings': {'1100': 'Personal income tax (annualized, monthly * 12)'},
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 35}},
    ],
    'range': [50000, 1500000],
    'step': 12,
    'edges': [102666, 120000, 999996],
    'law_urls': [],
    'law_keywords': ['Revenue Administration Act', 'Income and Non-Monetary Benefits Tax Act', 'Seychelles'],
}

INPUTS = {
    'citizency_type': 'citizen (fixed)',
    '#salary': 'wages / 12 (monthly salary in SCR)',
}

_PW = None
_BROWSER = None
_PAGE = None
_CACHED_HTML = None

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
    wages = snap(case.get('wages', 0.0))
    monthly = wages // 12
    key = {'citizency_type': 'citizen', 'salary': monthly}

    def get():
        global _CACHED_HTML
        if net.NONET:
            raise FetchError('offline (--no-net)')
        if _CACHED_HTML is None:
            st, raw = fetch(URL)
            if st != 200:
                raise FetchError('HTTP %s from %s' % (st, URL))
            html = raw.decode('utf-8', 'replace')
            low = html.lower()
            if 'verify you are human' in low or 'cf-turnstile' in low:
                raise Refused('bot challenge on %s' % URL)
            _CACHED_HTML = html

        page = _get_page()
        page.set_content(_CACHED_HTML, wait_until='domcontentloaded')
        page.fill('#salary', str(monthly))
        page.evaluate("() => { document.getElementById('citizency_type').value = 'citizen'; document.querySelector('input[type=button]').click(); }")
        out = page.evaluate("() => ({ text: document.getElementById('t_text').innerText, res: net_pay() })")
        out['input_monthly_salary'] = monthly
        return json.dumps(out).encode('utf-8')

    def parse(b):
        d = json.loads(b.decode('utf-8'))
        tax_m = float(d.get('res', {}).get('tax', 0.0))
        return {'1100': round(tax_m * 12.0, 2)}

    return cached(ID, key, get, parse)
