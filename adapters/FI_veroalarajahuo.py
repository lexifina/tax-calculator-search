"""
Finland: Vero Alarajahuojennuslaskuri 2021-2023 (VAT lower-limit relief calculator).
Case kind: supply (OECD 5111: VAT payable after alarajahuojennus relief).
Evaluated in headless Chromium via Playwright against the official Vero calculator.
"""
import os, sys, json, atexit
from typing import Any, Dict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
from net import fetch, FetchError
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net

ID = 'FI_veroalarajahuo'
URL = 'https://www.vero.fi/yritykset-ja-yhteisot/verot-ja-maksut/arvonlisaverotus/alarajahuojennus/alarajahuojennuslaskuri-2021/'

META = {
    'id': ID,
    'country': 'FI',
    'tax': 'Alarajahuojennus (VAT lower-limit relief)',
    'tax_year': '2023',
    'model_year': 2023,
    'kind': 'js-app',
    'case_kind': 'supply',
    'currency': 'EUR',
    'url': URL,
    'headings': {
        '5111': 'Arvonlisävero alarajahuojennuksen jälkeen',
    },
    'families': [
        {
            'name': 'standard_supply',
            'income_key': 'net',
            'case': {
                'kind': 'supply',
                'good': 'other',
                'export': False,
                'inputs_net': 0,
                'use': 'taxable',
                'flags': {'consumptionTaxRegistered': True},
            },
            'range': [15000, 30000],
            'step': 1000,
        }
    ],
    'range': [15000, 30000],
    'step': 1000,
}

INPUTS = {
    'net': 'net',
}

_browser = None
_page = None

def _get_page():
    global _browser, _page
    if _page is not None:
        return _page
    from playwright.sync_api import sync_playwright
    p = sync_playwright().start()
    _browser = p.chromium.launch(headless=True)
    _page = _browser.new_page()
    _page.goto(URL, wait_until='networkidle', timeout=30000)
    return _page

def _close():
    global _browser, _page
    if _browser:
        try:
            _browser.close()
        except Exception:
            pass

atexit.register(_close)

def snap(x: float) -> float:
    return float(int(round(x)))

def _eval(net_val: float) -> float:
    # Standard VAT rate 24% for Finland 2021-2023
    vat_gross = round(net_val * 0.24, 2)

    page = _get_page()
    page.fill('#tilikaudenPituus', '12')
    page.fill('#verollinenLiikevaihto', f"{int(round(net_val))}")
    page.fill('#suoritettavatArvonlisaverotYhteensa', f"{vat_gross:.2f}".replace('.', ','))
    page.fill('#vahennettavatArvonlisaverotYhteensa', '0')
    
    # Click calculate button
    page.click('button.btn:has-text("Laske")')
    page.wait_for_timeout(400)

    res_elem = page.query_selector('[data-cy="huojennuksenMaaraResult"] span.calculator-result__value')
    if not res_elem:
        res_elem = page.query_selector('.calculator-result--highlight .calculator-result__value')
    
    if not res_elem:
        raise FetchError('Result element not found on page')
    
    text = res_elem.inner_text().strip()
    cleaned = text.replace('€', '').replace('\xa0', '').replace(' ', '').replace(',', '.').strip()
    relief = float(cleaned) if cleaned else 0.0

    net_vat = max(0.0, vat_gross - relief)
    return round(net_vat, 2)

def run(case: Dict[str, Any]) -> Dict[str, Any]:
    net_val = snap(case.get('net', 0.0))
    key = {'net': net_val}

    def get():
        if net.NONET:
            raise FetchError('offline (--no-net)')
        val = _eval(net_val)
        return json.dumps({'net_vat': val}).encode('utf-8')

    def parse(b):
        d_ = json.loads(b)
        return {'5111': float(d_['net_vat'])}

    return cached(ID, key, get, parse)
