"""Finland: Verohallinto (Finnish Tax Administration) Tax Rate Calculator 2026.
URL: https://avoinomavero.vero.fi/?Language=ENG&Link=IITTaxRateCalc (kind js-app).
Computes annual state & municipal income tax, Yle tax, työtulovähennys (work income
deduction including sole/joint-custody child increase), and employee social insurance
contributions (pension, unemployment, health insurance daily allowance & health care)."""
import atexit, json, os, re, sys, time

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
import net
from net import FetchError, Refused

ID = 'FI_finlex'
URL = 'https://avoinomavero.vero.fi/?Language=ENG&Link=IITTaxRateCalc'

META = {
    'id': ID,
    'country': 'FI',
    'tax': 'Verohallinto Tax Rate Calculator (personal income tax, työtulovähennys & employee contributions)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'js-app',
    'url': URL,
    'currency': 'EUR',
    'headings': {
        '1100': 'Tax payable during the entire year (#Dn-8e) minus Daily allowance (#Dn-ki) and Health care contribution (sairaanhoitomaksu)',
        '2100': 'Pension insurance (#Dn-ii) + Unemployment insurance (#Dn-ji) + Daily allowance (#Dn-ki) + Health care contribution',
    },
    'families': [
        {'name': 'single', 'case': {'age': 40, 'household': {'municipalRateBp': 530}}, 'income_key': 'wages'},
    ],
    'range': (10000, 150000),
    'step': 100,
}

INPUTS = {
    'Tax year (#Dn-h / 2026)': 'fixed 2026',
    'Municipality of domicile 31.12.2025 (#Dn-n)': 'fixed Helsinki (5.30% municipal rate)',
    'Parish membership 31.12.2025 (#Dn-o)': 'fixed Not liable to pay church tax',
    'Year of birth (#Dn-p)': '2026 - age',
    'Do you have a spouse? (#Dn-w_0 / #Dn-w_1)': 'married',
    'Estimated pay for the entire year (#Dn-72)': 'wages',
    'Number of underage children (#Dn-sb, #Dn-tb/#Dn-ub)': 'children (ages < 18)',
}

_PW = None
_BROWSER = None
_LAST_HOST_TS = 0.0


def _close_pw():
    global _PW, _BROWSER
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
    _BROWSER = None
    _PW = None


atexit.register(_close_pw)


def _get_browser():
    global _PW, _BROWSER
    if _BROWSER is None:
        from playwright.sync_api import sync_playwright
        _PW = sync_playwright().start()
        _BROWSER = _PW.chromium.launch(headless=True)
    return _BROWSER


def snap(x):
    return max(0, int(round(float(x) / 100.0)) * 100)


def _fill_combo(page, sel, val):
    loc = page.locator(sel)
    loc.click()
    loc.fill('')
    loc.type(str(val), delay=12)
    loc.press('Tab')
    page.wait_for_timeout(260)


def _fill_num(page, sel, val):
    loc = page.locator(sel)
    loc.click()
    loc.fill(str(val))
    loc.press('Tab')
    page.wait_for_timeout(320)


def _read_fi_num(page, sel):
    loc = page.locator(sel)
    if loc.count() == 0:
        return 0.0
    raw = (loc.first.input_value(timeout=3000) or '').strip()
    if not raw:
        return 0.0
    s = raw.replace('\xa0', '').replace(' ', '').replace('\u2212', '-').replace(',', '.')
    m = re.search(r'-?\d+(?:\.\d+)?', s)
    return float(m.group(0)) if m else 0.0


def _check_challenge(page):
    txt = (page.content() or '').lower()
    for marker in ('cf-turnstile', 'verify you are human'):
        if marker in txt:
            raise Refused(f'{URL}: challenge marker {marker}')


def _compute_hc_paid(tax_payable, est_pay, prod_ded, pension_ins, unemp_ins,
                     daily_allow, basic_ded, yle_base, muni_rate, church_rate,
                     hc_rate, yle_rate):
    """Split sairaanhoitomaksu (health care contribution) out of Verohallinto's
    total tax payable (#Dn-8e) so it maps to heading 2100 (matching the FI model).
    Under TVL 125 § 1 mom, työtulovähennys reduces state tax first and any excess
    reduces municipal tax, church tax and health care contribution proportionally."""
    yle_tax = min(160.0, max(0.0, (yle_base - 15150.0) * (yle_rate / 100.0)))
    taxable_muni = max(0.0, est_pay - prod_ded - pension_ins - unemp_ins - daily_allow - basic_ded)
    muni_raw = taxable_muni * (muni_rate / 100.0)
    church_raw = taxable_muni * (church_rate / 100.0)
    hc_raw = taxable_muni * (hc_rate / 100.0)
    rem = max(0.0, tax_payable - daily_allow - yle_tax)
    denom = muni_raw + church_raw + hc_raw
    if denom <= 0.0:
        hc_paid = 0.0
    elif rem >= denom:
        hc_paid = hc_raw
    else:
        hc_paid = rem * (hc_raw / denom)
    return round(hc_paid, 2), round(yle_tax, 2)


def _eval_once(req, birth_year, married, n_kids, wages):
    global _LAST_HOST_TS
    wait = 2.05 - (time.monotonic() - _LAST_HOST_TS)
    if wait > 0:
        time.sleep(wait)
    _LAST_HOST_TS = time.monotonic()

    browser = _get_browser()
    ctx = browser.new_context(locale='en-US', viewport={'width': 1280, 'height': 900})
    try:
        page = ctx.new_page()
        resp = page.goto(URL, wait_until='domcontentloaded', timeout=25000)
        if resp is not None and resp.status in (401, 403, 429):
            raise Refused(f'{URL}: HTTP {resp.status}')
        _check_challenge(page)

        # Step 1: Background (explicitly select 2026)
        yr_lbl = page.locator('label', has_text=re.compile(r'^2026$')).first
        if yr_lbl.count() > 0:
            yr_lbl.wait_for(state='visible', timeout=15000)
            yr_lbl.click()
        else:
            page.locator('label[for="Dn-h"]').wait_for(state='visible', timeout=15000)
            page.locator('label[for="Dn-h"]').click()
        page.wait_for_timeout(350)
        _fill_combo(page, '#Dn-n', 'Helsinki')
        _fill_combo(page, '#Dn-o', 'Not liable to pay church tax')
        _fill_combo(page, '#Dn-p', str(birth_year))
        spouse_lbl = 'label[for="Dn-w_0"]' if married else 'label[for="Dn-w_1"]'
        page.locator(spouse_lbl).click()
        page.wait_for_timeout(300)
        page.locator('#action_7').click()
        page.wait_for_timeout(800)

        # Step 2: Income
        page.locator('#Dn-72').wait_for(state='visible', timeout=15000)
        _fill_num(page, '#Dn-72', wages)
        page.wait_for_timeout(200)
        page.locator('#action_7').click()
        page.wait_for_timeout(850)

        # Step 3: Deductions
        page.locator('#Dn-sb').wait_for(state='visible', timeout=15000)
        if n_kids > 0:
            _fill_num(page, '#Dn-sb', n_kids)
            cust_sel = '#Dn-tb' if married else '#Dn-ub'
            _fill_num(page, cust_sel, n_kids)
            page.wait_for_timeout(200)
        else:
            page.wait_for_timeout(200)
        page.locator('#action_7').click()

        # Step 4: Calculation result (detail fields are attached in the DOM immediately)
        page.locator('#Dn-8e').wait_for(state='attached', timeout=15000)
        page.wait_for_timeout(400)

        tax_payable = _read_fi_num(page, '#Dn-8e')
        est_pay = _read_fi_num(page, '#Dn-le')
        prod_ded = _read_fi_num(page, '#Dn-di')
        pension_ins = _read_fi_num(page, '#Dn-ii')
        unemp_ins = _read_fi_num(page, '#Dn-ji')
        daily_allow = _read_fi_num(page, '#Dn-ki')
        basic_ded = _read_fi_num(page, '#Dn-ri')
        work_ded = _read_fi_num(page, '#Dn-8k')
        marginal_rate = _read_fi_num(page, '#Dn-td')
        yle_base = _read_fi_num(page, '#Dn-yk')
        muni_rate = _read_fi_num(page, '#Dn-5l')
        church_rate = _read_fi_num(page, '#Dn-6l')
        hc_rate = _read_fi_num(page, '#Dn-7l')
        yle_rate = _read_fi_num(page, '#Dn-cl')

        hc_paid, yle_tax = _compute_hc_paid(
            tax_payable, est_pay, prod_ded, pension_ins, unemp_ins,
            daily_allow, basic_ded, yle_base, muni_rate, church_rate,
            hc_rate, yle_rate,
        )

        out = {
            'inputs': req,
            'tax_payable_total': tax_payable,
            'estimated_pay': est_pay,
            'production_deduction': prod_ded,
            'pension_insurance': pension_ins,
            'unemployment_insurance': unemp_ins,
            'daily_allowance_contribution': daily_allow,
            'basic_deduction': basic_ded,
            'work_income_deduction': work_ded,
            'marginal_tax_rate': marginal_rate,
            'yle_base': yle_base,
            'yle_tax_est': yle_tax,
            'muni_rate': muni_rate,
            'church_rate': church_rate,
            'hc_rate': hc_rate,
            'yle_rate': yle_rate,
            'hc_paid_est': hc_paid,
            'income_tax_1100': round(tax_payable - daily_allow - hc_paid, 2),
            'employee_ssc_2100': round(pension_ins + unemp_ins + daily_allow + hc_paid, 2),
        }
        return json.dumps(out, ensure_ascii=False).encode('utf-8')
    finally:
        ctx.close()


def run(case):
    age = int(case.get('age', 40))
    birth_year = 2026 - age
    married = bool(case.get('married', False))
    ch = case.get('children') or []
    n_kids = int(ch) if isinstance(ch, (int, float)) else sum(1 for a in ch if int(a) < 18)
    wages = int(round(float(case.get('wages', 0))))

    req = {
        'tax_year': 2026,
        'municipality': 'Helsinki',
        'parish': 'Not liable to pay church tax',
        'birth_year': birth_year,
        'married': married,
        'underage_children': n_kids,
        'wages': wages,
    }

    def get():
        if getattr(net, 'NONET', False):
            raise FetchError('offline (--no-net)')
        last_err = None
        for attempt in range(2):
            try:
                return _eval_once(req, birth_year, married, n_kids, wages)
            except Refused:
                raise
            except Exception as e:
                last_err = e
        raise FetchError(f'{ID}: {last_err}')

    def parse(b):
        d = json.loads(b.decode('utf-8'))
        return {
            '1100': float(d['income_tax_1100']),
            '2100': float(d['employee_ssc_2100']),
        }

    return cached(ID, req, get, parse)
