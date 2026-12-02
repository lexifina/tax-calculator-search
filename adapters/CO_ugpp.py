"""Colombia: UGPP Calculadora IBC (aportes seguridad social independientes, 2026). Kind js-app."""
import atexit
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _base import cached
import net
from net import FetchError

ID = 'CO_ugpp'
URL = 'https://www.ugpp.gov.co/calculadora-ibc'

META = {
    'id': ID,
    'country': 'CO',
    'tax': 'Independent Social Security Contributions (IBC)',
    'tax_year': '2026',
    'url': URL,
    'kind': 'js-app',
    'model_year': 2026,
    'currency': 'COP',
    'headings': {'2300': 'valor_total_pag'},
    'families': [
        {'name': 'prestacion_servicios', 'income_key': 'selfEmployment', 'case': {'age': 40, 'ext': {'coOrdinaryIndependentServiceTwelveMonths': True}}},
    ],
    'range': [24000000, 1500000000],
    'step': 12,
    'edges': [52527156, 210108600, 1313178756],
}

INPUTS = {
    'IngresoMensualContratoPresInput': 'selfEmployment',
    'Frm-ExcepcionesPago-ibc': 'age',
}


def snap(x):
    return int(round(float(x) / 12.0)) * 12


_WORKER_CODE = r"""
import json, sys
sys.path.insert(0, sys.argv[1])
import net
from playwright.sync_api import sync_playwright

URL = 'https://www.ugpp.gov.co/calculadora-ibc'
ASSET_CACHE = {}
MAIN_HTML = [None]

def check_body(st, body):
    if st in (401, 403, 429):
        raise RuntimeError(f'Refused: HTTP {st}')
    low = body[:8192].decode('utf-8', 'ignore').lower()
    if 'cf-turnstile' in low or 'verify you are human' in low:
        raise RuntimeError('Refused: challenge page')

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    ctx = browser.new_context()
    page = ctx.new_page()

    def handle_route(route):
        u = route.request.url
        if not u.startswith('https://www.ugpp.gov.co/') or '/cdn-cgi/' in u:
            return route.abort()
        p_clean = u.split('?')[0].lower()
        if p_clean.endswith(('.css', '.png', '.jpg', '.jpeg', '.gif', '.svg', '.woff', '.woff2', '.ico', '.ttf')):
            return route.fulfill(status=200, body=b'')
        try:
            if u == URL and MAIN_HTML[0] is not None:
                st, body = MAIN_HTML[0]
            else:
                if u not in ASSET_CACHE:
                    st, body = net.fetch(u)
                    check_body(st, body)
                    ASSET_CACHE[u] = (st, body)
                st, body = ASSET_CACHE[u]
            ct = 'application/javascript' if '.js' in p_clean else 'text/html; charset=utf-8'
            return route.fulfill(status=st, body=body, headers={'Content-Type': ct})
        except Exception as e:
            return route.abort()

    page.route('**/*', handle_route)

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            form = json.loads(line)
            st, body = net.fetch(URL)
            check_body(st, body)
            MAIN_HTML[0] = (st, body)
            page.goto(URL, wait_until='load', timeout=20000)
            if form.get('excepcion') == 'mayor':
                page.check('#frm-ExcepPag-ibc-mayor')
            else:
                page.check('#frm-ExcepPag-ibc-sincondicion')
            page.click('#cpres_menu')
            inp = page.locator('#IngresoMensualContratoPresInput')
            inp.fill(str(int(form['IngresoMensualContratoPresInput'])))
            inp.dispatch_event('change')
            page.click('#calcular-aportes', timeout=5000)
            page.wait_for_timeout(150)
            modal_html = page.locator('#calculadora-ibc-modal').evaluate('el => el.outerHTML')
            sys.stdout.write(json.dumps({'ok': True, 'html': modal_html}) + '\n')
            sys.stdout.flush()
        except Exception as e:
            sys.stdout.write(json.dumps({'ok': False, 'err': str(e)}) + '\n')
            sys.stdout.flush()
    browser.close()
"""

_PROC = None


def _close_worker():
    global _PROC
    if _PROC is not None:
        try:
            _PROC.stdin.close()
            _PROC.wait(timeout=5)
        except Exception:
            try:
                _PROC.terminate()
            except Exception:
                pass
        _PROC = None


atexit.register(_close_worker)


def _eval_in_worker(form):
    global _PROC
    calc_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if _PROC is None or _PROC.poll() is not None:
        env = dict(os.environ)
        home = os.path.expanduser('~')
        env['LD_LIBRARY_PATH'] = f'{home}/pw/libs/usr/lib/x86_64-linux-gnu:{home}/pw/libs/lib/x86_64-linux-gnu'
        env['PLAYWRIGHT_BROWSERS_PATH'] = f'{home}/.cache/ms-playwright'
        _PROC = subprocess.Popen(
            [f'{home}/pw/venv/bin/python', '-c', _WORKER_CODE, calc_dir],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            env=env,
        )
    _PROC.stdin.write(json.dumps(form) + '\n')
    _PROC.stdin.flush()
    resp_line = _PROC.stdout.readline()
    if not resp_line:
        _close_worker()
        raise FetchError('Playwright worker exited unexpectedly')
    resp = json.loads(resp_line)
    if not resp.get('ok'):
        err = resp.get('err', 'Playwright error')
        if 'Refused' in err and hasattr(net, 'Refused'):
            raise net.Refused(err)
        raise FetchError(err)
    return resp['html'].encode('utf-8')


def run(case):
    annual = snap(case.get('selfEmployment', 0))
    monthly = max(0, int(round(annual / 12)))
    age = int(case.get('age', 40))
    form = {
        'modalidad': 'prestacion_servicios',
        'IngresoMensualContratoPresInput': monthly,
        'excepcion': 'mayor' if age >= 62 else 'sincondicion',
    }

    def get():
        return _eval_in_worker(form)

    def parse(raw):
        s = raw.decode('utf-8', 'ignore')
        m = re.search(r'id="valor_total_pag"[^>]*>\s*([^<]+)<', s, re.I)
        if not m:
            raise FetchError('missing valor_total_pag in UGPP modal')
        digits = re.sub(r'[^0-9]', '', m.group(1))
        if not digits:
            raise FetchError(f'non-numeric valor_total_pag: {m.group(1)!r}')
        return {'2300': float(int(digits) * 12)}

    return cached(ID, form, get, parse, ext='html')
