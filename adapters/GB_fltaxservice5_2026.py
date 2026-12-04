"""United Kingdom: HMRC Stamp Duty Land Tax (SDLT) Calculator for residential property transfers.
Calculator: https://www.tax.service.gov.uk/calculate-stamp-duty-land-tax/
Computes residential Stamp Duty Land Tax (heading 4400) for standard replacement, first-time buyers,
additional residential properties, and non-resident purchasers under Finance Act 2003."""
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

ID = 'GB_fltaxservice5_2026'
URL = 'https://www.tax.service.gov.uk/calculate-stamp-duty-land-tax/'
HOST = net.host_of(URL)

META = {
    'id': ID,
    'country': 'UK',
    'tax': 'HMRC Stamp Duty Land Tax (SDLT) calculator',
    'tax_year': '2026 to 2027',
    'model_year': 2026,
    'kind': 'html-form',
    'case_kind': 'transfer',
    'url': URL,
    'currency': 'GBP',
    'headings': {
        '4400': 'Total Stamp Duty Land Tax (SDLT) due',
    },
    'families': [
        {
            'name': 'residential_standard',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
                'first_home': False,
                'additional_home': False,
                'non_resident': False,
                'buyer': 'individual',
                'date': '2026-09-15',
            },
        },
        {
            'name': 'residential_first_time',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
                'first_home': True,
                'additional_home': False,
                'non_resident': False,
                'buyer': 'individual',
                'date': '2026-09-15',
            },
        },
    ],
    'range': [50000, 1500000],
    'step': 5000,
    'edges': [125000, 250000, 300000, 500000, 925000, 1500000],
    'law_urls': ['https://www.gov.uk/stamp-duty-land-tax/residential-property-rates'],
    'law_keywords': ['Finance Act 2003', 'SDLT', 'Stamp Duty Land Tax', 'residential property rates'],
}

INPUTS = {
    'effectiveDate': 'case.date (2026-09-15)',
    'holding': 'freehold (fixed)',
    'propertyType': 'residential (fixed)',
    'nonUKResident': 'case.non_resident',
    'purchaser': 'individual (fixed)',
    'twoOrMore': 'case.additional_home',
    'replaceMainResidence': 'not case.additional_home',
    'ownedOtherProperties': 'not case.first_home',
    'mainResidence': 'case.first_home',
    'purchasePrice': 'case.price',
}


def snap(x):
    return int(round(float(x)))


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


def _eval_once(req, price, date_str, first_home, additional_home, non_resident):
    b = _get_browser()
    _wait_turn()
    ctx = b.new_context(user_agent='Mozilla/5.0 (compatible; LexifinaCalcCheck/1.0; read-only)')
    try:
        page = ctx.new_page()
        resp = page.goto(URL, wait_until='domcontentloaded', timeout=25000)
        _check_refused(page, resp)

        # Start page -> click Start now
        page.locator('#start').click()
        page.wait_for_load_state('domcontentloaded', timeout=25000)
        _check_refused(page, None)

        # Step 1: Freehold or leasehold
        page.locator('#holding-free').check()
        page.locator('button.govuk-button').click()
        page.wait_for_load_state('domcontentloaded', timeout=25000)
        _check_refused(page, None)

        # Step 2: Property type -> Residential
        page.locator('#residential').check()
        page.locator('button.govuk-button').click()
        page.wait_for_load_state('domcontentloaded', timeout=25000)
        _check_refused(page, None)

        # Step 3: Effective date
        parts = date_str.split('-')
        if len(parts) == 3:
            y, m, d = parts[0], parts[1], parts[2]
        else:
            y, m, d = '2026', '09', '15'
        page.fill('#effectiveDate\\.day', str(int(d)))
        page.fill('#effectiveDate\\.month', str(int(m)))
        page.fill('#effectiveDate\\.year', y)
        page.locator('button.govuk-button').click()
        page.wait_for_load_state('domcontentloaded', timeout=25000)
        _check_refused(page, None)

        # Step 4: Non-UK resident surcharge
        if non_resident:
            page.locator('#nonUKResident-yes').check()
        else:
            page.locator('#nonUKResident-no').check()
        page.locator('button.govuk-button').click()
        page.wait_for_load_state('domcontentloaded', timeout=25000)
        _check_refused(page, None)

        # Step 5: Purchaser type -> Individual
        page.locator('#individual-yes').check()
        page.locator('button.govuk-button').click()
        page.wait_for_load_state('domcontentloaded', timeout=25000)
        _check_refused(page, None)

        # Step 6: Additional property / Main residence / First home
        if additional_home:
            page.locator('#twoOrMoreYes').check()
            page.locator('#mainResidenceNo').check()
            page.locator('button.govuk-button').click()
            page.wait_for_load_state('domcontentloaded', timeout=25000)
            _check_refused(page, None)
        else:
            page.locator('#twoOrMoreNo').check()
            page.locator('button.govuk-button').click()
            page.wait_for_load_state('domcontentloaded', timeout=25000)
            _check_refused(page, None)

            if first_home:
                page.locator('#ownedOtherProperties-no').check()
                page.locator('button.govuk-button').click()
                page.wait_for_load_state('domcontentloaded', timeout=25000)
                _check_refused(page, None)

                # Will this property be your main residence?
                page.locator('#mainResidence-yes').check()
                page.locator('button.govuk-button').click()
                page.wait_for_load_state('domcontentloaded', timeout=25000)
                _check_refused(page, None)
            else:
                page.locator('#ownedOtherProperties-yes').check()
                page.locator('button.govuk-button').click()
                page.wait_for_load_state('domcontentloaded', timeout=25000)
                _check_refused(page, None)

        # Step 7: Purchase price
        page.fill('#premium', str(price))
        page.locator('button.govuk-button').click()
        page.wait_for_load_state('domcontentloaded', timeout=25000)
        _check_refused(page, None)

        # Step 8: Summary -> Calculate your SDLT
        page.locator('button.govuk-button').click()
        page.wait_for_load_state('domcontentloaded', timeout=25000)
        _check_refused(page, None)

        # Step 9: Result
        tax_elem = page.locator('#totalTax0')
        if tax_elem.count() == 0:
            raise FetchError(f'{ID}: no #totalTax0 on result page {page.url}')
        tax_4400 = _parse_gbp(tax_elem.inner_text())

        out = {
            'inputs': req,
            'sdlt_4400': round(tax_4400, 2),
        }
        return json.dumps(out, ensure_ascii=False).encode('utf-8')
    finally:
        ctx.close()


def run(case):
    price = snap(case.get('price', 0))
    date_str = case.get('date', '2026-09-15')
    first_home = bool(case.get('first_home', False))
    additional_home = bool(case.get('additional_home', False))
    non_resident = bool(case.get('non_resident', False))

    req = {
        'tax_year': '2026 to 2027',
        'price': price,
        'date': date_str,
        'first_home': first_home,
        'additional_home': additional_home,
        'non_resident': non_resident,
    }

    def get():
        if price <= 0:
            return json.dumps({'inputs': req, 'sdlt_4400': 0.0}).encode('utf-8')
        if getattr(net, 'NONET', False):
            raise FetchError('offline (--no-net)')
        last_err = None
        for _ in range(2):
            try:
                return _eval_once(req, price, date_str, first_home, additional_home, non_resident)
            except Refused:
                raise
            except Exception as e:
                last_err = e
                _close()
        raise FetchError(f'{ID}: {last_err}')

    def parse(b):
        d = json.loads(b.decode('utf-8'))
        return {
            '4400': float(d['sdlt_4400']),
        }

    return cached(ID, req, get, parse)
