"""Dominica: Inland Revenue Division (IRD) Personal Income Tax Calculator (https://ird.gov.dm/pit-calculator). Kind js-app.
The form carries no explicit tax year header (undated; $30,000 resident allowance, 15%/25%/35% brackets)."""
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

ID = 'DM_ird'
URL = 'https://ird.gov.dm/pit-calculator'
META = {
    'id': ID,
    'country': 'DM',
    'tax': 'Personal Income Tax (annual employment income, resident individual), IRD calculator',
    'tax_year': 'undated',
    'model_year': 2025,
    'url': URL,
    'kind': 'js-app',
    'currency': 'XCD',
    'headings': {'1100': 'L3000 / B2|D2|D3 (Total Tax Payable on Chargeable Income)'},
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 35}},
    ],
    'range': [10000, 200000],
    'step': 1,
    'edges': [30000, 50000, 80000],
    'law_urls': [],
    'law_keywords': ['Income Tax Act', 'resident', 'chargeable income'],
}
INPUTS = {
    'L1000 (1000 Wages and Salary from Employment)': 'wages',
    'L2000 (2000 Allowance for Resident Individuals)': '30000 (form stated $30,000.00 resident allowance)',
}

_PW = None
_BROWSER = None
_PAGE = None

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
        _PAGE.on('dialog', lambda d: d.accept())
    return _PAGE

def snap(x):
    return round(float(x), 2)

def run(case):
    wages = snap(case.get('wages', 0.0))
    req = {'L1000': '%.2f' % wages, 'L2000': '30000.00'}
    def get():
        st, raw = fetch(URL)
        if st != 200:
            raise FetchError('HTTP %s' % st)
        html = raw.decode('utf-8', 'replace')
        low = html.lower()
        if 'verify you are human' in low or 'cf-turnstile' in low:
            raise Refused('bot challenge on %s' % URL)
        page = _get_page()
        page.set_content(html, wait_until='domcontentloaded')
        page.fill('#L1000', req['L1000'])
        page.click('#CPNI')
        page.fill('#L2000', req['L2000'])
        page.click('#CPAD')
        ci_raw = float(page.input_value('#L2008') or '0')
        ci = max(0.0, ci_raw)
        if ci <= 20000.0:
            page.fill('#A2', '%.2f' % ci)
            page.click('#CPTI1')
            tax_str = page.input_value('#B2')
            cond = 'cond1_B2'
        elif ci <= 50000.0:
            page.fill('#A3', '%.2f' % ci)
            page.click('#cpti2')
            tax_str = page.input_value('#D2')
            cond = 'cond2_D2'
        else:
            page.fill('#A4', '%.2f' % ci)
            page.click('#cptci')
            tax_str = page.input_value('#D3')
            cond = 'cond3_D3'
        out = {
            'url': URL,
            'inputs': req,
            'L1003': page.input_value('#L1003'),
            'L1209': page.input_value('#L1209'),
            'L2007': page.input_value('#L2007'),
            'L2008': page.input_value('#L2008'),
            'chargeable_income': round(ci, 2),
            'condition': cond,
            'tax_payable': tax_str,
            'L3000': page.input_value('#L3000'),
        }
        return json.dumps(out).encode('utf-8')
    def parse(b):
        d = json.loads(b.decode('utf-8'))
        return {'1100': float(str(d['tax_payable']).replace(',', ''))}
    return cached(ID, req, get, parse)
