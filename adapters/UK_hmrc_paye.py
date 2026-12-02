"""United Kingdom: HMRC PAYE Tax Calculator (Estimate your take-home pay, 2026/27).
URL: https://www.tax.service.gov.uk/estimate-paye-take-home-pay/your-pay (kind html-form).
Computes annual Income Tax (England/NI standard 1257L personal allowance, taper >£100k,
20%/40%/45% bands) and Class 1 employee National Insurance (exempt at State Pension age >=66)."""
import atexit, fcntl, json, os, re, sys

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

ID = 'UK_hmrc_paye'
BASE = 'https://www.tax.service.gov.uk/estimate-paye-take-home-pay'
URL = BASE + '/your-pay'
HOST = net.host_of(URL)

META = {
    'id': ID,
    'country': 'UK',
    'tax': 'HMRC Estimate your Income Tax (PAYE & National Insurance)',
    'tax_year': '2026/27',
    'model_year': 2026,
    'kind': 'html-form',
    'url': URL,
    'currency': 'GBP',
    'headings': {
        '1100': 'Income Tax (sum of Income Tax at 20%/40%/45% rows in #YEARLY)',
        '2100': 'National Insurance (Class 1 employee, #YEARLY)',
    },
    'families': [
        {'name': 'single', 'case': {'age': 40}, 'income_key': 'wages'},
        {'name': 'over_spa', 'case': {'age': 70}, 'income_key': 'wages'},
    ],
    'range': [5000, 200000],
    'step': 2000,
    'note': 'UK (England & NI standard 1257L code, 1 job, Class 1 NI Cat A/H/M; over State Pension age >=66 NI-exempt).',
}

INPUTS = {
    'amount': 'wages',
    'overStatePensionAge': 'age',
}


def snap(x):
    return round(float(x), 2)


_PW = None
_BROWSER = None
_PAGES = {}


def _close():
    global _PW, _BROWSER, _PAGES
    for ctx, _ in list(_PAGES.values()):
        try:
            ctx.close()
        except Exception:
            pass
    _PAGES.clear()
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
    _BROWSER = None
    _PW = None


atexit.register(_close)


def _get_browser():
    global _PW, _BROWSER
    if _BROWSER is None:
        from playwright.sync_api import sync_playwright
        _PW = sync_playwright().start()
        _BROWSER = _PW.chromium.launch(headless=True)
    return _BROWSER


def _wait_turn():
    why = net.blocked(URL)
    if why:
        raise Refused(f'{HOST}: {why}')
    fd = net._wait_turn(HOST)
    fcntl.flock(fd, fcntl.LOCK_UN)
    os.close(fd)


def _check_refused(page, resp):
    st = resp.status if resp is not None else 200
    low = page.content()[:4000].lower()
    if st in (401, 403, 429) or 'cf-challenge' in low:
        net._dead.add(HOST)
        net._log_refusal(page.url, f'HTTP {st} / challenge page')
        raise Refused(f'{HOST} answered {st}')


def _parse_gbp(s):
    m = re.search(r'-?£?\s*([\d,]+(?:\.\d+)?)', s.replace('\u00a0', ' '))
    return float(m.group(1).replace(',', '')) if m else 0.0


def _eval_once(req, wages, over_spa):
    b = _get_browser()
    key = bool(over_spa)
    if key not in _PAGES:
        ctx = b.new_context(user_agent='Mozilla/5.0 (compatible; LexifinaCalcCheck/1.0; read-only)')
        page = ctx.new_page()
        _wait_turn()
        resp = page.goto(URL, wait_until='domcontentloaded', timeout=30000)
        _check_refused(page, resp)
        page.fill('#amount', str(wages))
        page.check('#period')
        _wait_turn()
        page.locator('main button[type=submit]').click()
        page.wait_for_load_state('domcontentloaded', timeout=30000)
        _check_refused(page, None)
        val = 'true' if key else 'false'
        page.check(f'input[type=radio][value={val}]')
        _wait_turn()
        page.locator('main button[type=submit]').click()
        page.wait_for_load_state('domcontentloaded', timeout=30000)
        _PAGES[key] = (ctx, page)
    else:
        ctx, page = _PAGES[key]
        _wait_turn()
        resp = page.goto(URL, wait_until='domcontentloaded', timeout=30000)
        _check_refused(page, resp)
        page.fill('#amount', str(wages))
        page.check('#period')
        _wait_turn()
        page.locator('main button[type=submit]').click()
        page.wait_for_load_state('domcontentloaded', timeout=30000)
        _check_refused(page, None)
        if 'state-pension' in page.url:
            val = 'true' if key else 'false'
            page.check(f'input[type=radio][value={val}]')
            _wait_turn()
            page.locator('main button[type=submit]').click()
            page.wait_for_load_state('domcontentloaded', timeout=30000)

    for _ in range(4):
        if 'your-results' in page.url:
            break
        if 'scottish-resident' in page.url:
            page.check('input[type=radio][value=false]')
        _wait_turn()
        page.locator('main button[type=submit]').click()
        page.wait_for_load_state('domcontentloaded', timeout=30000)
        _check_refused(page, None)

    rows = page.locator('#YEARLY .govuk-summary-list__row')
    n = rows.count()
    if n == 0:
        raise FetchError(f'{ID}: no #YEARLY summary rows at {page.url}')

    items = {}
    income_tax = 0.0
    ni = 0.0
    for i in range(n):
        row = rows.nth(i)
        k = re.sub(r'\s+', ' ', row.locator('dt').inner_text()).strip()
        v = _parse_gbp(row.locator('dd').inner_text())
        items[k] = v
        kl = k.lower()
        if kl.startswith('income tax'):
            income_tax += v
        elif 'national insurance' in kl:
            ni += v

    out = {
        'inputs': req,
        'items': items,
        'income_tax_1100': round(income_tax, 2),
        'employee_ni_2100': round(ni, 2),
    }
    return json.dumps(out, ensure_ascii=False).encode('utf-8')


def run(case):
    age = int(case.get('age', 40))
    over_spa = age >= 66
    wages = int(round(float(case.get('wages', 0))))
    req = {
        'tax_year': '2026/27',
        'wages': wages,
        'over_spa': over_spa,
    }

    def get():
        if wages <= 0:
            return json.dumps({'inputs': req, 'items': {}, 'income_tax_1100': 0.0, 'employee_ni_2100': 0.0}).encode('utf-8')
        if getattr(net, 'NONET', False):
            raise FetchError('offline (--no-net)')
        last_err = None
        for _ in range(2):
            try:
                return _eval_once(req, wages, over_spa)
            except Refused:
                raise
            except Exception as e:
                last_err = e
                key = bool(over_spa)
                if key in _PAGES:
                    try:
                        _PAGES[key][0].close()
                    except Exception:
                        pass
                    _PAGES.pop(key, None)
        raise FetchError(f'{ID}: {last_err}')

    def parse(b):
        d = json.loads(b.decode('utf-8'))
        return {
            '1100': float(d['income_tax_1100']),
            '2100': float(d['employee_ni_2100']),
        }

    return cached(ID, req, get, parse)
