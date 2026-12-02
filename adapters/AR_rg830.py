"""Argentina: AFIP/ARCA Simulador de Retenciones RG 830 (Impuesto a las Ganancias).
URL: https://servicioscf.afip.gob.ar/calc-rg830/ (kind html-form / session JSON API).
Computes monthly Ganancias withholding (RG 830, Anexo VIII progressive scale for
Profesiones liberales / oficios, cod_regimen 119, id_alicuota 73, Persona Humana
Inscripta) on monthly self-employment payment (annual selfEmployment / 12) and
annualises by x12 to compare with annual income tax (OECD 1100).
"""
import atexit
import json
import os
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
from net import FetchError, Refused

ID = 'AR_rg830'
URL = 'https://servicioscf.afip.gob.ar/calc-rg830/'

META = {
    'id': ID,
    'country': 'AR',
    'tax': 'AFIP/ARCA withholding simulator RG 830 (Ganancias, profesiones liberales)',
    'tax_year': '2025',
    'model_year': 2025,
    'kind': 'html-form',
    'url': URL,
    'currency': 'ARS',
    'headings': {
        '1100': 'r_vmonto_a_retener * 12 (annualised monthly RG 830 Ganancias withholding)',
    },
    'families': [
        {'name': 'self_employed_inscripto', 'case': {'age': 40, 'wages': 0}, 'income_key': 'selfEmployment'},
    ],
    'range': (1000000, 60000000),
    'step': 100000,
    'notes': 'RG 830 Anexo VIII progressive scale for Persona Humana Inscripta, concept 73 (Profesiones liberales, oficios, cod_regimen 119). Monthly payment = selfEmployment / 12; withholding annualised x12.',
}

INPUTS = {
    'vsituacion': 'fixed True (Inscripto en Ganancias)',
    'vtipo': 'fixed H (Persona Humana)',
    'vimpo_a_pagar': 'selfEmployment / 12 (monthly invoice amount, ARS)',
    'vid_alicuota': 'fixed "73" (Profesiones liberales, oficios)',
    'vexiste_pago_ant': 'fixed False (no prior payments in month)',
    'vcantidadmeses': 'fixed 1',
}

_PW = None
_BROWSER = None
_PAGE = None
_LAST_TS = 0.0


def _close_pw():
    global _PW, _BROWSER, _PAGE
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
    _PW = _BROWSER = _PAGE = None


atexit.register(_close_pw)


def _polite_wait():
    global _LAST_TS
    wait = 2.1 - (time.time() - _LAST_TS)
    if wait > 0:
        time.sleep(wait)
    _LAST_TS = time.time()


def _get_page():
    global _PW, _BROWSER, _PAGE
    if _PAGE is not None:
        return _PAGE
    from playwright.sync_api import sync_playwright
    _polite_wait()
    _PW = sync_playwright().start()
    _BROWSER = _PW.chromium.launch(headless=True)
    ctx = _BROWSER.new_context(locale='es-AR')
    page = ctx.new_page()
    resp = page.goto(URL, wait_until='networkidle', timeout=30000)
    if resp is None or resp.status in (401, 403, 429):
        raise Refused(f'HTTP {resp.status if resp else "none"} on {URL}')
    body_head = page.content()[:4000].lower()
    if any(k in body_head for k in ('cf-challenge',)):
        raise Refused('challenge page on AR_rg830')
    page.wait_for_timeout(1000)
    _PAGE = page
    return _PAGE


def snap(x):
    return round(float(x) / META['step']) * META['step']


def _to_params(case):
    annual = max(0.0, float(case.get('selfEmployment') or case.get('wages') or 0))
    monthly = round(annual / 12.0, 2)
    return {
        'vsituacion': True,
        'vtipo': 'H',
        'vimpo_a_pagar': monthly,
        'vid_alicuota': '73',
        'vexiste_pago_ant': False,
        'vcantidadmeses': 1,
        'vpago_ant': 0,
        'vreten_ant': 0,
    }


def _fetch(params):
    if params['vimpo_a_pagar'] <= 0:
        return json.dumps({'d': {'success': 1, 'r_vmonto_a_retener': 0.0}}).encode('utf-8')
    page = _get_page()
    _polite_wait()
    raw = page.evaluate(
        """async (payload) => {
            const r = await fetch('default.aspx/CalcularRetencion', {
                method: 'POST',
                headers: {'Content-Type': 'application/json; charset=utf-8'},
                body: JSON.stringify(payload)
            });
            return {status: r.status, text: await r.text()};
        }""",
        params,
    )
    st = raw.get('status', 0)
    txt = raw.get('text', '')
    if st in (401, 403, 429):
        raise Refused(f'HTTP {st} on CalcularRetencion')
    if st != 200:
        raise FetchError(f'HTTP {st}: {txt[:120]}')
    return txt.encode('utf-8')


def _parse(body_bytes):
    try:
        data = json.loads(body_bytes.decode('utf-8'))
    except Exception as e:
        raise FetchError(f'non-JSON response: {body_bytes[:120]!r}') from e
    d = data.get('d') if isinstance(data, dict) else None
    if not isinstance(d, dict):
        raise FetchError(f'unexpected payload: {data!r}')
    if d.get('success') == 0:
        # Below non-taxable minimum or below minimum retention threshold
        return {'1100': 0.0}
    ret = float(d.get('r_vmonto_a_retener') or 0.0)
    return {'1100': round(ret * 12.0, 2)}


def run(case):
    params = _to_params(case)
    return cached(ID, params, lambda: _fetch(params), _parse)
