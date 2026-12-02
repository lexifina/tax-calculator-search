"""United Kingdom: HMRC Self Assessment Tax Calculator (Estimate your tax bill, 2025/26).
URL: https://www.gov.uk/self-assessment-tax-calculator
Interactive app at: https://www.tax.service.gov.uk/guidance/estimate-your-self-assessment-tax-bill
Computes estimated annual personal Income Tax for England/Wales/NI on employment income (heading 1100)."""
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

ID = 'GB_ukselfasses'
START_URL = 'https://www.tax.service.gov.uk/guidance/estimate-your-self-assessment-tax-bill/start/what-country-do-you-live-in'
URL = 'https://www.gov.uk/self-assessment-tax-calculator'
HOST = net.host_of(START_URL)

META = {
    'id': ID,
    'country': 'UK',
    'tax': 'HMRC Estimate your Self Assessment tax bill (Income Tax)',
    'tax_year': '2025/26',
    'model_year': 2025,
    'kind': 'html-form',
    'url': URL,
    'currency': 'GBP',
    'headings': {
        '1100': 'Income Tax (Yearly amount from calculation result)',
    },
    'families': [
        {'name': 'single', 'case': {'age': 40}, 'income_key': 'wages'},
    ],
    'range': [5000, 200000],
    'step': 5000,
    'note': 'HMRC Self Assessment estimate for 2025/26 (England/Wales/NI personal allowance 12570, taper >100k).',
}

INPUTS = {
    'employment-amount-yearly': 'wages',
}


def snap(x):
    return round(float(x), 2)


_PW = None
_BROWSER = None


def _close():
    global _PW, _BROWSER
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
    why = net.blocked(START_URL)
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


def _eval_once(req, wages):
    b = _get_browser()
    _wait_turn()
    ctx = b.new_context(user_agent='Mozilla/5.0 (compatible; LexifinaCalcCheck/1.0; read-only)')
    try:
        page = ctx.new_page()
        resp = page.goto(START_URL, wait_until='domcontentloaded', timeout=30000)
        _check_refused(page, resp)

        # Step 1: Select England, Wales or Northern Ireland (value 0)
        page.check("input[name='what-country-do-you-live-in'][value='0']")
        page.click("main button.govuk-button")
        page.wait_for_load_state('domcontentloaded', timeout=30000)
        _check_refused(page, None)

        # Step 2: Income types - Select Employment (value 1)
        page.check("input[type=checkbox][value='1']")
        page.click("main button.govuk-button")
        page.wait_for_load_state('domcontentloaded', timeout=30000)
        _check_refused(page, None)

        # Step 3: Pay frequency - Select Yearly (value 2)
        page.check("input[name='employment-income-pay-frequency'][value='2']")
        page.click("main button.govuk-button")
        page.wait_for_load_state('domcontentloaded', timeout=30000)
        _check_refused(page, None)

        # Step 4: Yearly employment amount
        page.fill("input[name='employment-amount-yearly']", str(wages))
        page.click("main button.govuk-button")
        page.wait_for_load_state('domcontentloaded', timeout=30000)
        _check_refused(page, None)

        # Step 5: Check answers -> click Continue to calculation result
        page.click("main a.govuk-button, main button.govuk-button")
        page.wait_for_load_state('domcontentloaded', timeout=30000)
        _check_refused(page, None)

        # Step 6: Parse Yearly amount
        tax_1100 = 0.0
        items = {}
        for tr in page.locator("main table.govuk-table tbody tr").all():
            th = tr.locator("th").inner_text().strip()
            td = tr.locator("td").inner_text().strip()
            val = _parse_gbp(td)
            items[th] = val
            if 'yearly' in th.lower():
                tax_1100 = val

        out = {
            'inputs': req,
            'items': items,
            'income_tax_1100': round(tax_1100, 2),
        }
        return json.dumps(out, ensure_ascii=False).encode('utf-8')
    finally:
        ctx.close()


def run(case):
    wages = int(round(float(case.get('wages', 0))))
    req = {
        'tax_year': '2025/26',
        'wages': wages,
    }

    def get():
        if wages <= 0:
            return json.dumps({'inputs': req, 'items': {}, 'income_tax_1100': 0.0}).encode('utf-8')
        if getattr(net, 'NONET', False):
            raise FetchError('offline (--no-net)')
        last_err = None
        for _ in range(2):
            try:
                return _eval_once(req, wages)
            except Refused:
                raise
            except Exception as e:
                last_err = e
        raise FetchError(f'{ID}: {last_err}')

    def parse(b):
        d = json.loads(b.decode('utf-8'))
        return {
            '1100': float(d['income_tax_1100']),
        }

    return cached(ID, req, get, parse)
