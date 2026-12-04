"""Canada (Quebec): Ville de Longueuil Droits de mutation immobilière (property transfer duty).
URL: https://droitsmutation.longueuil.quebec/
Kind: js-app (runs in headless Chromium). case_kind transfer (heading 4400: transfer duty).
Brackets (2026):
  - Up to $62,900: 0.5%
  - $62,900.01 to $315,000: 1.0%
  - $315,000.01 to $630,100: 1.5%
  - Above $630,100: 3.0%
Minimum threshold: $5,000 (duty is $0 below $5,000).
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

ID = 'CA_longueuil_2026'
URL = 'https://droitsmutation.longueuil.quebec/'

META = {
    'id': ID,
    'country': 'CA',
    'tax': 'Ville de Longueuil Droits de mutation immobilière',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'js-app',
    'case_kind': 'transfer',
    'currency': 'CAD',
    'headings': {'4400': 'Droits de mutation (#grille total), CAD'},
    'families': [
        {
            'name': 'property_transfer',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
                'region': 'QC',
            },
        },
    ],
    'range': [5000, 2000000],
    'step': 1,
    'edges': [5000, 62900, 315000, 630100],
    'law_urls': ['https://www.legisquebec.gouv.qc.ca/fr/document/lc/D-15.1'],
    'law_keywords': [
        'Loi concernant les droits sur les mutations immobilières',
        'droits de mutation',
        'Longueuil',
    ],
}

INPUTS = {
    '#yearSelector': '2026 (fixed)',
    '#colD (Prix de vente/contrepartie)': 'price (case.price)',
}

_PW = None
_BROWSER = None
_PAGE = None
_LAST_HOST_TS = 0.0


def _cleanup():
    global _PAGE, _BROWSER, _PW
    try:
        if _BROWSER is not None:
            _BROWSER.close()
    except Exception:
        pass
    try:
        if _PW is not None:
            _PW.stop()
    except Exception:
        pass


atexit.register(_cleanup)


def _check_challenge(page):
    title = (page.title() or '').lower()
    text = (page.inner_text('body') or '').lower()[:500]
    for marker in ('cf-turnstile', 'challenge-form'):
        if marker in text:
            raise Refused(f'{URL}: challenge marker {marker}')
    if 'just a moment...' in title:
        raise Refused(f'{URL}: challenge page')
    if 'access denied' in title:
        raise Refused(f'{URL}: access denied')


def _get_page():
    global _PW, _BROWSER, _PAGE
    if _PAGE is not None:
        try:
            if not _PAGE.is_closed():
                return _PAGE
        except Exception:
            pass

    if _BROWSER is None:
        from playwright.sync_api import sync_playwright
        _PW = sync_playwright().start()
        _BROWSER = _PW.chromium.launch(headless=True, env=dict(os.environ))

    ctx = _BROWSER.new_context(viewport={'width': 1280, 'height': 900})
    page = ctx.new_page()
    page.route('**/*.{png,jpg,jpeg,gif,svg,woff,woff2}', lambda r: r.abort())

    why = net.blocked(URL)
    if why:
        raise Refused(f'{URL}: {why}')

    resp = page.goto(URL, wait_until='domcontentloaded', timeout=20000)
    if resp is not None and resp.status in (401, 403, 429):
        raise Refused(f'{URL}: HTTP {resp.status}')
    _check_challenge(page)

    page.wait_for_selector('#yearSelector', timeout=10000)
    page.select_option('#yearSelector', '2026')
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
    page.fill('#colD', f'{price:.2f}')
    page.dispatch_event('#colD', 'change')
    val_str = page.eval_on_selector('#grille tr:last-child input', 'el => el.value')
    if not val_str:
        raise FetchError('empty total input')
    # Clean up currency string: '2 770,50 $' -> '2770.50'
    cleaned = (
        val_str.replace('\xa0', '')
        .replace(' ', '')
        .replace('$', '')
        .replace(',', '.')
        .strip()
    )
    duty = float(cleaned)
    return {'price': price, 'transfer_duty': duty}


def snap(x):
    return max(0, int(round(x)))


def run(case):
    price = snap(case.get('price', 0))
    key = {'price': price, 'year': '2026'}

    def get():
        res = _eval_amount(price)
        return json.dumps(res).encode('utf-8')

    def parse(b):
        d = json.loads(b.decode('utf-8'))
        return {'4400': d['transfer_duty']}

    return cached(ID, key, get, parse)
