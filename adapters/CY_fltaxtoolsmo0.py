"""Cyprus: Department of Taxation (Τμήμα Φορολογίας) official Tax Tools 2026.
URL: https://taxtools.mof.gov.cy/ (kind js-app).
Personal Income Tax Calculator 2026 (Υπολογισμός Φόρου Εισοδήματος Φυσικών Προσώπων 2026).
Computes personal income tax (1100) and employee social insurance + GHS/GeSY (2100).
"""
import atexit, json, os, re, sys, time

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
import net
from net import FetchError, Refused

ID = 'CY_fltaxtoolsmo0'
URL = 'https://taxtools.mof.gov.cy/'

META = {
    'id': ID,
    'country': 'CY',
    'tax': 'Department of Taxation Personal Income Tax Calculator 2026',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'js-app',
    'url': URL,
    'currency': 'EUR',
    'headings': {
        '1100': 'Tax Payable (2026)',
        '2100': 'Social Insurance + GHS (GeSY)',
    },
    'families': [
        {'name': 'single', 'case': {'age': 45}, 'income_key': 'wages'},
        {'name': 'married_1earner', 'case': {'age': 45, 'married': True}, 'income_key': 'wages'},
        {'name': 'single_1ch', 'case': {'age': 45, 'children': [8]}, 'income_key': 'wages'},
    ],
    'range': (10000, 150000),
    'step': 1000,
}

INPUTS = {
    'grossSalary': 'wages',
    'pensionGeneral': 'pension',
    'familyStatus': 'married, children (Single Person, Family, Single Parent)',
    'numTotalChildren': 'children (count of minor children)',
    'numDependentChildren': 'children (count of minor children)',
}

_PW = None
_BROWSER = None
_PAGE = None
_LAST_HOST_TS = 0.0


def _close_pw():
    global _PW, _BROWSER, _PAGE
    _PAGE = None
    for obj, fn in ((_BROWSER, 'close'), (_PW, 'stop')):
        try:
            if obj is not None:
                getattr(obj, fn)()
        except Exception:
            pass
    _BROWSER = None
    _PW = None


atexit.register(_close_pw)


def _get_page():
    global _PW, _BROWSER, _PAGE
    if _PAGE is not None:
        try:
            if not _PAGE.is_closed():
                return _PAGE
        except Exception:
            pass
        _PAGE = None

    if _BROWSER is None:
        from playwright.sync_api import sync_playwright
        _PW = sync_playwright().start()
        _BROWSER = _PW.chromium.launch(headless=True, env=dict(os.environ))

    ctx = _BROWSER.new_context(viewport={'width': 1280, 'height': 900})
    page = ctx.new_page()
    resp = page.goto(URL, wait_until='domcontentloaded', timeout=20000)
    if resp is not None and resp.status in (401, 403, 429):
        raise Refused(f'{URL}: HTTP {resp.status}')
    _check_challenge(page)

    page.wait_for_selector('button:has-text("EN")', timeout=10000)
    page.click('button:has-text("EN")')
    page.wait_for_selector('button:has-text("Personal Income Tax Calculator 2026")', timeout=10000)
    page.click('button:has-text("Personal Income Tax Calculator 2026")')
    page.wait_for_selector('#grossSalary', timeout=10000)
    _PAGE = page
    return _PAGE


def snap(x):
    return max(0, int(round(float(x) / 1000.0)) * 1000)


def _check_challenge(page):
    txt = (page.content() or '').lower()
    for marker in ('cf-turnstile', 'verify you are human'):
        if marker in txt:
            raise Refused(f'{URL}: challenge marker {marker}')


def _eval_once(req):
    global _LAST_HOST_TS
    why = net.blocked(URL)
    if why:
        raise Refused(f'{URL}: {why}')
    wait = 2.05 - (time.monotonic() - _LAST_HOST_TS)
    if wait > 0:
        time.sleep(wait)
    _LAST_HOST_TS = time.monotonic()

    page = _get_page()
    _check_challenge(page)

    fs = req.get('family_status', 'single')
    if fs == 'single':
        page.click('button:has-text("Single Person")')
    elif fs == 'single_parent':
        page.click('button:has-text("Single Parent")')
    else:
        page.click('button:has-text("Family")')

    n_ch = req.get('children', 0)
    page.fill('#numTotalChildren', str(n_ch))
    page.fill('#numDependentChildren', str(n_ch))

    wages = req.get('wages', 0)
    page.fill('#grossSalary', str(wages))

    pension = req.get('pension', 0)
    page.fill('#pensionGeneral', str(pension))

    page.click('button:has-text("Calculate GHS & Social Insurance")')
    page.wait_for_timeout(250)

    body = page.text_content('body')
    m = re.search(r'Tax Payable \(2026\)\s*€\s*([\d,.]+)', body)
    if not m:
        raise FetchError(f'{ID}: Tax Payable (2026) not found on page')
    tax = float(m.group(1).replace(',', ''))
    si = float(page.input_value('#socialInsurance') or 0.0)
    gesy = float(page.input_value('#gesy') or 0.0)
    ssc = round(si + gesy, 2)

    out = {
        'inputs': req,
        '1100': tax,
        '2100': ssc,
    }
    return json.dumps(out, ensure_ascii=False).encode('utf-8')


def run(case):
    married = bool(case.get('married', False))
    ch = case.get('children') or []
    n_minor = int(ch) if isinstance(ch, (int, float)) else sum(1 for a in ch if int(a) < 18)
    wages = int(round(float(case.get('wages', 0))))
    pension = int(round(float(case.get('pension', 0))))

    if not married and n_minor > 0:
        fs = 'single_parent'
    elif married:
        fs = 'family'
    else:
        fs = 'single'

    req = {
        'tax_year': 2026,
        'family_status': fs,
        'children': n_minor,
        'wages': wages,
        'pension': pension,
    }

    def get():
        if getattr(net, 'NONET', False):
            raise FetchError('offline (--no-net)')
        last_err = None
        for _ in range(2):
            try:
                return _eval_once(req)
            except Refused:
                raise
            except Exception as e:
                last_err = e
        raise FetchError(f'{ID}: {last_err}')

    def parse(b):
        d = json.loads(b.decode('utf-8'))
        return {
            '1100': float(d['1100']),
            '2100': float(d['2100']),
        }

    return cached(ID, req, get, parse)
