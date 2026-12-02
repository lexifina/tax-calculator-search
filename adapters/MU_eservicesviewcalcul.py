"""Mauritius Revenue Authority (MRA) Tax Calculator.
URL: https://eservices.mra.mu/taxcalculator/viewCalculate
Kind: js-app (client-side calculation with jexcel tables in Chromium).
Computes personal income tax and fair share contribution (OECD 1100) for Mauritius starting 1 July 2025 (tax year 2025-2026).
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

ID = 'MU_eservicesviewcalcul'
URL = 'https://eservices.mra.mu/taxcalculator/viewCalculate'

META = {
    'id': ID,
    'country': 'MU',
    'tax': 'personal income tax',
    'name': 'Mauritius Revenue Authority Tax Calculator',
    'tax_year': '2025-2026',
    'model_year': 2025,
    'url': URL,
    'kind': 'js-app',
    'currency': 'MUR',
    'headings': {
        '1100': 'Total Yearly Tax (Income Tax + Fair Share Contribution, MUR)'
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 35}},
        {'name': 'single_1child', 'income_key': 'wages', 'case': {'age': 35, 'children': [8]}},
        {'name': 'single_2children', 'income_key': 'wages', 'case': {'age': 35, 'children': [8, 10]}},
    ],
    'range': [200000, 15000000],
    'step': 10000,
    'edges': [500000, 1000000, 12000000],
    'law_urls': ['https://www.mra.mu/download/EmploymentGuide.pdf'],
    'law_keywords': ['Income Tax Act', 'MRA', 'PAYE', 'Mauritius', 'Fair Share Contribution'],
}

INPUTS = {
    'Total Salary': 'wages (annual gross salary, MUR)',
    'Resident In Mauritius': "Yes",
    'No of dependents': 'min(len(children), 4)',
}

_PW = None
_BROWSER = None
_PAGE = None

def _close_pw():
    global _PW, _BROWSER, _PAGE
    try:
        if _BROWSER:
            _BROWSER.close()
    except Exception:
        pass
    try:
        if _PW:
            _PW.stop()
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
        _PAGE.goto(URL, wait_until='networkidle')
    return _PAGE

def snap(x):
    return int(round(float(x) / 1000.0)) * 1000

def run(case):
    wages = snap(case.get('wages', 0.0))
    children = case.get('children', [])
    dep = str(min(len(children), 4))
    req = {'wages': wages, 'dependents': dep}

    def get():
        st, raw = fetch(URL)
        if st != 200:
            raise FetchError('HTTP %s from %s' % (st, URL))
        low = raw.decode('utf-8', 'replace').lower()
        if 'verify you are human' in low or 'cf-turnstile' in low:
            raise Refused('bot challenge on %s' % URL)

        page = _get_page()
        res_text = page.evaluate("""(data) => {
            if (data.wages <= 0) return '0';
            clearResults();
            myTableInc.setValue('B1', data.wages, true);
            myTableInc.setValue('B2', 0, true);
            myTableInc.setValue('B3', 0, true);
            myTableInc.setValue('B4', 0, true);
            myTableInc.setValue('B5', 0, true);
            myTableInc.setValue('B6', 0, true);
            myTableInc.setValue('B7', 'Yes', true);
            myTableInc.setValue('B8', data.dependents, true);
            myTableInc.setValue('B9', 0, true);
            myTableInc.setValue('B10', 0, true);
            myTableInc.setValue('B11', 0, true);
            populateResults();
            let tds = Array.from(document.querySelectorAll('#spreadsheetTotalTax tbody tr td'));
            return tds.length > 0 ? tds[tds.length - 1].innerText : '0';
        }""", {'wages': wages, 'dependents': dep})

        val = float(str(res_text).replace(',', '').strip() or '0')
        out = {
            'url': URL,
            'inputs': req,
            'total_tax': val,
        }
        return json.dumps(out).encode('utf-8')

    def parse(b):
        d = json.loads(b.decode('utf-8'))
        return {'1100': float(d['total_tax'])}

    return cached(ID, req, get, parse)
