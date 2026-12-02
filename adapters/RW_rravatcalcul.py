"""Rwanda: Rwanda Revenue Authority (RRA) VAT Summary Calculator.
Official URL: https://www.rra.gov.rw/en/tax-calculator/vat-calculator
case_kind: supply, heading 5111 (Value Added Tax).

Under Law No. 049/2023 of 05/09/2023 on Value Added Tax, the standard rate is 18%.
The RRA online calculator computes:
- Line 30: Taxable sales base (Line 5 - Line 25 - Line 27)
- Line 35: VAT on taxable sales (Line 30 * 18%, rounded up)
- Line 60: Total input VAT (sum of Lines 50, 52, 55, 57)
- Line 70: Net VAT payable / credit (Line 45 - Line 60)
- Line 95: Final VAT due (max(0, Line 85 - withholding/credits), rounded up)

The calculator runs client-side in the page via JavaScript. Headless Chromium evaluates
the official page locally without external network requests.
"""
import atexit
import json
import os
import re
import sys
import time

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
from common import RAW
from net import fetch, FetchError
import net

ID = 'RW_rravatcalcul'
URL = 'https://www.rra.gov.rw/en/tax-calculator/vat-calculator'

META = {
    'id': ID,
    'country': 'RW',
    'tax': 'Value Added Tax (RRA VAT Summary Calculator, 18% standard rate)',
    'tax_year': 'undated',
    'model_year': 2025,
    'url': URL,
    'kind': 'js-app',
    'case_kind': 'supply',
    'currency': 'RWF',
    'headings': {
        '5111': 'VAT Due / Credit Payable (Line 85, 18% on taxable supplies less input VAT; negative = credit), RWF',
    },
    'families': [
        {
            'name': 'sale',
            'income_key': 'net',
            'case': {
                'kind': 'supply',
                'good': 'other',
                'flags': {'consumptionTaxRegistered': True},
            },
        },
        {
            'name': 'sale_with_inputs',
            'income_key': 'net',
            'case': {
                'kind': 'supply',
                'good': 'other',
                'inputs_net': 1000000,
                'flags': {'consumptionTaxRegistered': True},
            },
        },
    ],
    'range': [10000, 100000000],
    'step': 1000,
    'edges': [],
    'law_urls': ['https://www.rra.gov.rw/en/tax-calculator/vat-calculator'],
    'law_keywords': ['Law No. 049/2023', 'Value Added Tax', 'VAT Calculator', '18%'],
}

INPUTS = {
    '#l5 Total Value of Supplies (VAT Exclusive)': 'net (sales[].net)',
    '#l55 VAT Paid on Local Purchases': 'round(inputs_net * 0.18) if inputs_net present else 0',
    '#l35 VAT on taxable sales': 'Line 35 (ceil(taxable_base * 0.18))',
    '#l85 VAT Due / Credit Payable': 'Line 85 (signed net VAT payable or credit refundable)',
}

_PW = None
_BROWSER = None
_PAGE = None


def _close_pw():
    global _PW, _BROWSER, _PAGE
    for obj, fn in ((_PAGE, 'close'), (_BROWSER, 'close'), (_PW, 'stop')):
        try:
            if obj is not None:
                getattr(obj, fn)()
        except Exception:
            pass
    _PAGE = None
    _BROWSER = None
    _PW = None


atexit.register(_close_pw)


def _ensure_page_html():
    raw_dir = os.path.join(RAW, ID)
    os.makedirs(raw_dir, exist_ok=True)
    html_file = os.path.join(raw_dir, 'page.html')
    maxage = float(os.environ.get('CALC_MAX_AGE_DAYS', '30')) * 86400
    if not os.path.exists(html_file) or (time.time() - os.path.getmtime(html_file) > maxage and not net.NONET):
        st, b = fetch(URL)
        if st != 200:
            raise FetchError(f'Failed to fetch {URL}: HTTP {st}')
        with open(html_file, 'wb') as f:
            f.write(b)
    return html_file


def _get_page():
    global _PW, _BROWSER, _PAGE
    if _PAGE is None:
        html_file = _ensure_page_html()
        from playwright.sync_api import sync_playwright
        _PW = sync_playwright().start()
        _BROWSER = _PW.chromium.launch(headless=True)
        _PAGE = _BROWSER.new_page()
        _PAGE.route('**/*', lambda route: route.abort() if route.request.url.startswith('http') else route.continue_())
        _PAGE.goto(f'file://{os.path.abspath(html_file)}')
        _PAGE.wait_for_selector('#vatForm', timeout=10000)
    return _PAGE


def _parse_num(s):
    cleaned = re.sub(r'[^\d.-]', '', s.strip())
    if not cleaned or cleaned in ('-', '.', '-.'):
        return 0.0
    return float(cleaned)


def _calc_once(supplies_net, input_vat):
    page = _get_page()
    page.fill('#l5', str(supplies_net))
    page.fill('#l55', str(input_vat))
    page.click('#btnCalc')
    page.wait_for_function(
        "() => document.getElementById('l85') && document.getElementById('l85').value.trim() !== ''",
        timeout=5000,
    )
    v35 = page.input_value('#l35')
    v85 = page.input_value('#l85')
    return {
        'vat_line35': _parse_num(v35),
        'vat_net': _parse_num(v85),
    }


def snap(x):
    return max(0, int(round(float(x))))


def run(case):
    net_val = snap(case.get('net', 0))
    inputs_net = snap(case.get('inputs_net', 0))
    input_vat = int(round(inputs_net * 0.18)) if inputs_net > 0 else 0

    key = {'net': net_val, 'inputs_net': inputs_net, 'input_vat': input_vat, 'line': 'l85'}

    def get():
        if net.NONET:
            raise FetchError('offline (--no-net)')
        res = _calc_once(net_val, input_vat)
        res['key'] = key
        return json.dumps(res).encode('utf-8')

    def parse(raw_bytes):
        data = json.loads(raw_bytes.decode('utf-8'))
        return {
            '5111': float(data['vat_net']),
        }

    return cached(ID, key, get, parse)
