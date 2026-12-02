"""Cyprus: Department of Lands and Surveys (Τμήμα Κτηματολογίου και Χωρομετρίας).
Property Transfer Fees Calculator (Υπολογισμός Τελών Μεταβίβασης).
URL: https://portal.dls.moi.gov.cy/el-gr/ypiresies/ergaleia/ypologismos-telon-metavivasis/
Live URL: https://portal.dls.moi.gov.cy/alles-ypiresies/ergaleia/ypologismos-telon-metavivasis/
Kind: js-app (runs in headless Chromium). case_kind transfer (heading 4400: property transfer fees).
Brackets: up to €85,000 at 3%; €85,000 - €170,000 at 5%; above €170,000 at 8%.
"""
import atexit, json, os, sys, time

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

ID = 'CY_flportaldlsm1'
URL = 'https://portal.dls.moi.gov.cy/el-gr/ypiresies/ergaleia/ypologismos-telon-metavivasis/'
LIVE_URL = 'https://portal.dls.moi.gov.cy/alles-ypiresies/ergaleia/ypologismos-telon-metavivasis/'

META = {
    'id': ID,
    'country': 'CY',
    'tax': 'Department of Lands and Surveys Property Transfer Fees',
    'tax_year': 'undated',
    'model_year': 2025,
    'url': URL,
    'kind': 'js-app',
    'case_kind': 'transfer',
    'currency': 'EUR',
    'headings': {'4400': 'Property transfer fees (#TransferFees), EUR'},
    'families': [
        {
            'name': 'property_transfer',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
            },
        },
    ],
    'range': [10000, 1000000],
    'step': 5000,
    'edges': [85000, 170000],
}

INPUTS = {
    '#SaleAmount': 'price (transfer consideration/value, EUR)',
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


def _check_challenge(page):
    txt = (page.content() or '').lower()
    for marker in ('cf-turnstile', 'verify you are human'):
        if marker in txt:
            raise Refused(f'{URL}: challenge marker {marker}')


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
    page.route('**/*.{png,jpg,jpeg,gif,svg,woff,woff2}', lambda r: r.abort())

    why = net.blocked(LIVE_URL)
    if why:
        raise Refused(f'{LIVE_URL}: {why}')

    resp = page.goto(LIVE_URL, wait_until='domcontentloaded', timeout=20000)
    if resp is not None and resp.status in (401, 403, 429):
        raise Refused(f'{LIVE_URL}: HTTP {resp.status}')
    _check_challenge(page)

    page.wait_for_selector('#SaleAmount', timeout=10000)
    _PAGE = page
    return _PAGE


def _eval_amount(price):
    global _LAST_HOST_TS
    if net.NONET:
        raise FetchError('offline (--no-net)')

    wait = 2.05 - (time.monotonic() - _LAST_HOST_TS)
    if wait > 0:
        time.sleep(wait)
    _LAST_HOST_TS = time.monotonic()

    page = _get_page()
    page.fill('#SaleAmount', str(price))
    page.evaluate('() => calc()')
    val_str = page.input_value('#TransferFees')
    if not val_str:
        raise FetchError('empty #TransferFees output')
    fee = float(val_str.replace(',', '').strip())
    return {'price': price, 'transfer_fees': fee}


def snap(x):
    return max(0, int(round(x)))


def run(case):
    price = snap(case.get('price', 0))
    key = {'price': price}

    def get():
        res = _eval_amount(price)
        return json.dumps(res).encode('utf-8')

    def parse(b):
        d = json.loads(b.decode('utf-8'))
        return {'4400': d['transfer_fees']}

    return cached(ID, key, get, parse)
