"""Mongolia: Mongolian Tax Administration (MTA / Татварын Ерөнхий Газар) Land transfer tax simulator.
Kind js-app. Case kind transfer (OECD heading 4400: Газар эзэмших, ашиглах эрхийн татвар).

Under Annex 1 to Order No. 303 (Dec 31, 2019) of the Minister of Finance of Mongolia,
tax on the transfer of land possession and usage rights is levied at 10% on the higher of the
initial auction reserve price (дуудлага худалдааны анхны үнэ) and the contract purchase price
(худалдан авах гэрээний үнэ).
Evaluated in headless Chromium via Playwright using MTA official calculator page.
"""
import atexit, json, os, subprocess, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError
import net

ID = 'MN_mtalandtax'
URL = 'https://mta.gov.mn/tax-calculate/landtax'

META = {
    'id': ID,
    'country': 'MN',
    'tax': 'Mongolia Land Possession and Use Rights Transfer Tax (Газар эзэмших, ашиглах эрхийн татвар), MTA',
    'tax_year': '2025',
    'model_year': 2025,
    'url': URL,
    'kind': 'js-app',
    'case_kind': 'transfer',
    'currency': 'MNT',
    'headings': {
        '4400': 'Төлөх татвар (Tax payable on land possession and use rights transfer)',
    },
    'families': [
        {
            'name': 'contract_price',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'land',
                'date': '2025-09-15',
                'first_price': 0,
            },
        },
        {
            'name': 'auction_baseline_10m',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'land',
                'date': '2025-09-15',
                'first_price': 10000000,
            },
        },
    ],
    'range': [1000000, 100000000],
    'step': 100000,
    'edges': [1000000, 5000000, 10000000, 20000000, 50000000],
    'law_urls': ['https://mta.gov.mn/tax-calculate/landtax'],
    'law_keywords': [
        'Газар эзэмших, ашиглах эрх',
        'худалдан авах гэрээний үнэ',
        'дуудлага худалдааны анхны үнэ',
        'Төлөх татвар',
    ],
}

INPUTS = {
    'firstPrice (Дуудлага худалдааны анхны үнэ)': 'case.first_price or 0 (Initial auction reserve price, MNT)',
    'boughtPrice (Худалдан авах гэрээний үнэ)': 'price (Purchase contract price, MNT)',
}

_WORKER_CODE = r"""
import json, sys, time
from playwright.sync_api import sync_playwright

URL = "https://mta.gov.mn/tax-calculate/landtax"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto(URL, timeout=45000, wait_until="networkidle")
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        req = json.loads(line)
        first_p = str(int(round(req.get('first', 0))))
        bought_p = str(int(round(req.get('bought', 0))))

        time.sleep(2.0)
        page.fill("#firstPrice", first_p)
        page.dispatch_event("#firstPrice", "keyup")
        page.fill("#boughtPrice", bought_p)
        page.dispatch_event("#boughtPrice", "keyup")
        page.wait_for_timeout(100)

        val_str = page.input_value("#taxSum")
        val = float(val_str) if val_str and val_str != "NaN" else 0.0
        print(json.dumps({"tax": val}), flush=True)
    browser.close()
"""

_proc = None


def _get_proc():
    global _proc
    if _proc is None or _proc.poll() is not None:
        home = os.path.expanduser('~')
        env = dict(os.environ)
        env['LD_LIBRARY_PATH'] = f"{home}/pw/libs/usr/lib/x86_64-linux-gnu:{home}/pw/libs/lib/x86_64-linux-gnu"
        env['PLAYWRIGHT_BROWSERS_PATH'] = f"{home}/.cache/ms-playwright"
        _proc = subprocess.Popen(
            [f"{home}/pw/venv/bin/python", "-u", "-c", _WORKER_CODE],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            env=env,
        )
        atexit.register(lambda: _proc and _proc.poll() is None and _proc.terminate())
    return _proc


def _eval(first_price, bought_price):
    proc = _get_proc()
    proc.stdin.write(json.dumps({'first': first_price, 'bought': bought_price}) + '\n')
    proc.stdin.flush()
    out = proc.stdout.readline()
    if not out:
        raise FetchError('Playwright worker returned empty output')
    res = json.loads(out)
    return res['tax']


def snap(x):
    return int(round(x))


def run(case):
    price = snap(case.get('price', 0))
    first_price = snap(case.get('first_price', 0))
    key = {'first': first_price, 'bought': price}

    def get():
        if net.NONET:
            raise FetchError('offline (--no-net)')
        val = _eval(first_price, price)
        return json.dumps({'tax': val}).encode('utf-8')

    def parse(b):
        d = json.loads(b)
        return {'4400': round(float(d['tax']), 2)}

    return cached(ID, key, get, parse)
