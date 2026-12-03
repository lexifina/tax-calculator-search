"""Spain -- AEAT Calculo de intereses de aplazamientos y fraccionamientos (calcAfA.faces).

Live stateful JSF/PrimeFaces calculator:
  https://www2.agenciatributaria.gob.es/wlpl/TGIN-CONS/calc/af/calcAfA.faces?option=AfA
Statute:
  Ley 58/2003, de 17 de diciembre, General Tributaria (LGT), Art. 26 (BOE-A-2003-23186);
  Ley 31/2022, de 23 de diciembre, de Presupuestos Generales del Estado para 2023,
  Disposicion adicional cuadragesima segunda (BOE-A-2022-22128), extended into 2026:
  - Interes legal del dinero: 3.25% p.a. (used when deferral is secured by bank aval / surety)
  - Interes de demora: 4.0625% p.a. (standard late-payment / deferral interest)
  Actual/actual calendar-year day count (365 days in 2026), days = (date_to - date_from).days.
Heading 6000 (other taxes / statutory late-payment & deferral interest; model gap).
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
if os.path.isdir(PW_SITE) and PW_SITE not in sys.path:
    sys.path.insert(0, PW_SITE)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from net import FetchError

ID = 'ES_agenciatricalcafafa'
URL = 'https://www2.agenciatributaria.gob.es/wlpl/TGIN-CONS/calc/af/calcAfA.faces?option=AfA'

META = {
    'id': ID,
    'country': 'ES',
    'tax': 'Late-payment and deferral interest (Interes de demora / legal, LGT Art. 26 & LPGE DA 42a)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'web-form',
    'case_kind': 'household',
    'currency': 'EUR',
    'points': True,
    'headings': {
        '6000': 'Late-payment / deferral interest (EUR)',
    },
    'families': [
        {'name': 'demora_73d'},
        {'name': 'legal_73d'},
        {'name': 'demora_181d'},
        {'name': 'demora_364d'},
        {'name': 'legal_364d'},
    ],
    'edges': [],
    'law_urls': [
        'https://www.boe.es/buscar/act.php?id=BOE-A-2003-23186',
        'https://www.boe.es/buscar/act.php?id=BOE-A-2022-22128',
    ],
    'law_keywords': ['interes de demora', 'interes legal', 'LGT', 'Art. 26', '4,0625', '3,25'],
}

INPUTS = {
    'fechaDesde': 'start date (DD/MM/YYYY, voluntary-period deadline in 2026)',
    'fechaHasta': 'end date (DD/MM/YYYY, maturity/payment date in 2026)',
    'importe': 'principal tax amount (EUR)',
    'tipo': 'Demora (4.0625% p.a.) or Legal (3.25% p.a.)',
}

_PW = None
_BROWSER = None
_LAST_HOST_TS = 0.0


def _close_pw():
    global _PW, _BROWSER
    for obj, fn in ((_BROWSER, 'close'), (_PW, 'stop')):
        try:
            if obj is not None:
                getattr(obj, fn)()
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


def _parse_es_num(s):
    s = s.strip().replace('.', '').replace('\xa0', '').replace(' ', '').replace(',', '.')
    return float(s)


def _check_challenge(page):
    txt = (page.content() or '').lower()
    for marker in ('cf-turnstile', 'verify you are human'):
        if marker in txt:
            raise FetchError(f'{URL}: challenge marker {marker}')


def points():
    pts = []
    configs = [
        ('demora_73d',  '01/01/2026', '15/03/2026', 'Demora', [1_000, 10_000, 50_000, 100_000]),
        ('legal_73d',   '01/01/2026', '15/03/2026', 'Legal',  [1_000, 10_000, 50_000]),
        ('demora_181d', '01/01/2026', '01/07/2026', 'Demora', [5_000, 25_000, 100_000]),
        ('demora_364d', '01/01/2026', '31/12/2026', 'Demora', [10_000, 50_000, 250_000]),
        ('legal_364d',  '01/01/2026', '31/12/2026', 'Legal',  [10_000, 100_000]),
    ]
    for fam, d0, d1, tipo, amts in configs:
        for amt in amts:
            pts.append({
                'family': fam,
                'label': f'amt_{amt}',
                'amount': amt,
                'edges': [],
                'case': {
                    'wages': amt,
                    'household': {},
                    'extra': {
                        'fechaDesde': d0,
                        'fechaHasta': d1,
                        'importe': amt,
                        'tipo': tipo,
                    },
                },
            })
    return pts


def _eval_once(req):
    global _LAST_HOST_TS
    why = net.blocked(URL)
    if why:
        raise FetchError(f'{URL}: {why}')
    wait = 1.5 - (time.monotonic() - _LAST_HOST_TS)
    if wait > 0:
        time.sleep(wait)
    _LAST_HOST_TS = time.monotonic()

    browser = _get_browser()
    ctx = browser.new_context(locale='es-ES', viewport={'width': 1280, 'height': 900})
    try:
        page = ctx.new_page()
        resp = page.goto(URL, wait_until='networkidle', timeout=25000)
        if resp is not None and resp.status in (401, 403, 429):
            raise FetchError(f'{URL}: HTTP {resp.status}')
        _check_challenge(page)

        page.locator('input[name="oformConsulta:utilConsulta:fechaDesde00_input"]').fill(req['fechaDesde'])
        page.locator('input[name="oformConsulta:utilConsulta:fechaHasta00_input"]').fill(req['fechaHasta'])
        page.locator('input[name="oformConsulta:utilConsulta:importe"]').fill(str(req['importe']))
        label_text = 'Legal' if req['tipo'] == 'Legal' else 'Demora'
        page.locator(f'label:has-text("{label_text}")').click()
        page.locator('button[name="oformConsulta:utilConsulta:botonCalcular"]').click()
        page.wait_for_function("() => document.body.innerText.includes('Total:')", timeout=15000)
        body_text = page.inner_text('body')
        return body_text.encode('utf-8')
    finally:
        ctx.close()


def _parse_body(body):
    txt = body.decode('utf-8', errors='replace')
    m = re.search(r'^Total:.*\s([\d.,]+)\s*€\s*$', txt, re.M)
    if not m:
        raise FetchError(f'Could not parse Total interest from AEAT response: {txt[:300]!r}')
    interest = round(_parse_es_num(m.group(1)), 2)
    return {'6000': interest}


def run(case):
    ex = case.get('extra') or {}
    d0 = ex.get('fechaDesde', '01/01/2026')
    d1 = ex.get('fechaHasta', '15/03/2026')
    amt = ex.get('importe', case.get('wages', 0))
    tipo = ex.get('tipo', 'Demora')
    req = {'fechaDesde': d0, 'fechaHasta': d1, 'importe': amt, 'tipo': tipo}
    return cached(ID, req, lambda: _eval_once(req), _parse_body)
