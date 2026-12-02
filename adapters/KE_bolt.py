"""Kenya: KRA PAYE Calculator (https://kra-paye-calculator.bolt.host/). Kind js-app.
States "Kenya Revenue Authority PAYE Calculator - Effective February 2026".
Computes monthly NSSF employee contribution, SHIF contribution, Affordable Housing Levy, and Net PAYE."""
import atexit, json, os, re, sys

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
from net import fetch, FetchError

ID = 'KE_bolt'
URL = 'https://kra-paye-calculator.bolt.host/'
META = {
    'id': ID,
    'country': 'KE',
    'tax': 'Kenya Revenue Authority (KRA) Official PAYE Calculator (PAYE, NSSF, SHIF)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'js-app',
    'currency': 'KES',
    'headings': {
        '1100': '(Net PAYE + Affordable Housing Levy) * 12',
        '2100': '(NSSF Employee Contribution + SHIF Contribution) * 12',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 35}},
    ],
    'range': [120000, 12000000],
    'step': 12,
    'edges': [108000, 288000, 388000, 1296000, 6000000, 9600000],
    'law_urls': [],
    'law_keywords': ['PAYE', 'NSSF', 'SHIF', 'Personal Relief', 'Housing Levy'],
}
INPUTS = {
    'grossPay (Monthly Gross Pay)': 'wages / 12',
    'allowablePensionContribution': 'NSSF employee contribution: min(min(monthly, 108000) * 0.06, 6480)',
    'otherTaxableBenefits, mortgageInterest, postRetirementMedicalFund, insuranceRelief, otherDeductions': '0 (not mapped)',
}

_PW = _BROWSER = _PAGE = None
_ASSETS = {}
_LOADED = False


def _close_pw():
    global _PW, _BROWSER, _PAGE, _LOADED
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
    _LOADED = False


atexit.register(_close_pw)


def _ensure_page(html_bytes, js_url, js_bytes):
    global _PW, _BROWSER, _PAGE, _LOADED
    _ASSETS['html'] = html_bytes
    _ASSETS['js_url'] = js_url
    _ASSETS['js'] = js_bytes
    if _PAGE is None:
        from playwright.sync_api import sync_playwright
        _PW = sync_playwright().start()
        _BROWSER = _PW.chromium.launch(headless=True)
        _PAGE = _BROWSER.new_page()

        def _route(route):
            u = route.request.url
            if u == URL:
                route.fulfill(status=200, content_type='text/html; charset=utf-8', body=_ASSETS['html'])
            elif u == _ASSETS['js_url']:
                route.fulfill(status=200, content_type='application/javascript', body=_ASSETS['js'])
            else:
                route.abort()

        _PAGE.route('**/*', _route)
        _PAGE.on('dialog', lambda d: d.accept())
    if not _LOADED:
        _PAGE.goto(URL, wait_until='domcontentloaded')
        _PAGE.locator('input').first.wait_for(timeout=10000)
        _LOADED = True
    return _PAGE


def _num(s):
    c = re.sub(r'[^0-9.-]', '', str(s))
    return float(c) if c else 0.0


def snap(x):
    return max(12, int(round(float(x) / 12.0)) * 12)


def run(case):
    annual = snap(case.get('wages', 0))
    monthly = annual // 12
    nssf_m = round(min(min(monthly, 108000) * 0.06, 6480.0), 2)
    req = {'grossPay': monthly, 'allowablePensionContribution': nssf_m}

    def get():
        st, html_bytes = fetch(URL)
        if st != 200:
            raise FetchError('HTTP %s' % st)
        html_str = html_bytes.decode('utf-8', 'replace')
        m = re.search(r'src="(/assets/index-[^"]+\.js)"', html_str)
        if not m:
            raise FetchError('JS bundle script tag not found')
        js_url = URL.rstrip('/') + m.group(1)
        if js_url not in _ASSETS:
            jst, js_bytes = fetch(js_url)
            if jst != 200:
                raise FetchError('JS HTTP %s' % jst)
            _ASSETS[js_url] = js_bytes
        page = _ensure_page(html_bytes, js_url, _ASSETS[js_url])
        for btn in page.locator('button').all():
            if 'Reset' in btn.inner_text():
                btn.click()
                break
        page.locator('input').nth(0).fill(str(monthly))
        page.locator('input').nth(2).fill(str(nssf_m))
        for btn in page.locator('button').all():
            if 'Calculate PAYE' in btn.inner_text():
                btn.click()
                break
        rows = page.evaluate(r"""() => {
            const out = {};
            for (const div of document.querySelectorAll("div.flex.justify-between.items-center")) {
                const spans = div.querySelectorAll(":scope > span");
                if (spans.length >= 2) {
                    const label = spans[0].childNodes[0]?.textContent?.trim() || spans[0].innerText.trim();
                    const val = spans[spans.length - 1].innerText.trim();
                    if (label) out[label] = val;
                }
            }
            const footer = document.body.innerText.match(/Effective\s+[A-Za-z]+\s+\d{4}/);
            out["_effective"] = footer ? footer[0] : "";
            return out;
        }""")
        if 'Net PAYE' not in rows:
            raise FetchError('Net PAYE row missing: %s' % list(rows.keys()))
        return json.dumps({'url': URL, 'inputs': req, 'rows': rows}).encode('utf-8')

    def parse(b):
        d = json.loads(b.decode('utf-8'))
        r = d['rows']
        paye_m = _num(r['Net PAYE'])
        ahl_m = _num(r.get('Affordable Housing Levy', 0))
        nssf_m = _num(r['NSSF Employee Contribution'])
        shif_m = _num(r['SHIF Contribution'])
        return {
            '1100': round((paye_m + ahl_m) * 12.0, 2),
            '2100': round((nssf_m + shif_m) * 12.0, 2),
        }

    return cached(ID, req, get, parse)
