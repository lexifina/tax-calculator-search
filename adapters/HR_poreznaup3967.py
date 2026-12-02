"""Croatian Tax Administration (Porezna uprava) Annual Income Tax Calculator.

Original URL: https://porezna-uprava.gov.hr/hr/informativni-kalkulator-godisnjeg-obracuna-poreza-na-dohodak/3967
Redirect URL: https://kalkulator.porezna-uprava.hr/#/app/home
Calculates annual personal income tax and employee pension contributions (MIO I + II = 20%).
"""
import os
import sys
import json
import time

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
_CALC = os.path.dirname(_HERE)
if _CALC not in sys.path:
    sys.path.insert(0, _CALC)

pw_site = os.path.expanduser('~/pw/venv/lib/python3.12/site-packages')
if pw_site not in sys.path:
    sys.path.insert(0, pw_site)

from _base import cached

META = {
    'id': 'HR_poreznaup3967',
    'country': 'HR',
    'tax': 'Personal Income Tax (Porez na dohodak)',
    'currency': 'EUR',
    'url': 'https://kalkulator.porezna-uprava.hr/#/app/home',
    'kind': 'js-app',
    'tax_year': 2025,
    'model_year': 2025,
    'headings': {
        '1100': 'Godišnji porez i prirez na dohodak',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'children': []}},
        {'name': 'youth_24', 'income_key': 'wages', 'case': {'age': 24, 'children': []}},
        {'name': 'single_parent_1ch', 'income_key': 'wages', 'case': {'age': 40, 'children': [10]}},
    ],
    'range': [5000, 150000],
    'step': 100,
}

INPUTS = {
    'wages': 'wages',
    'age': 'age',
    'children': 'children',
}

def snap(x):
    return int(round(x / 100.0)) * 100

_PAGE = None
_LAST_CALL = 0.0

def _get_page():
    global _PAGE
    if _PAGE is not None:
        return _PAGE
    from playwright.sync_api import sync_playwright
    pw = sync_playwright().start()
    ld = os.path.expanduser('~/pw/libs/usr/lib/x86_64-linux-gnu') + ':' + os.path.expanduser('~/pw/libs/lib/x86_64-linux-gnu') + ':' + os.environ.get('LD_LIBRARY_PATH', '')
    env = dict(os.environ, LD_LIBRARY_PATH=ld)
    browser = pw.chromium.launch(headless=True, env=env)
    ctx = browser.new_context(
        user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        viewport={'width': 1280, 'height': 800},
    )
    page = ctx.new_page()
    page.goto('https://kalkulator.porezna-uprava.hr/#/app/home', timeout=45000)
    page.wait_for_function('''() => {
        const el = document.querySelector('[ng-controller="HomeCtrl"]');
        const s = el && window.angular && angular.element(el).scope();
        return !!(s && s.sifarnik && s.sifarnik.godine && s.sifarnik.godine.length >= 2);
    }''')
    _PAGE = page
    return _PAGE

def _eval_page(req):
    global _LAST_CALL
    now = time.time()
    wait = 2.05 - (now - _LAST_CALL)
    if wait > 0:
        time.sleep(wait)
    page = _get_page()

    script = """function(req) {
        const el = document.querySelector('[ng-controller="HomeCtrl"]');
        const scope = angular.element(el).scope();
        
        // Year: 2025 is comboYear = 1
        scope.osnovno.comboYear = 1;
        scope.comboGodinaChanged();

        // City: Zagreb code 136 (23% / 33%)
        scope.osnovno.prirezGodisnjaStopa = 136;
        scope.comboGodisnjaStopaChanged();

        scope.osnovno.kategorija = req.kategorija;

        scope.osnovno.brutoIsplaceno = req.bruto;
        scope.osnovno.doprinosUplaceno = req.doprinos;
        scope.osnovno.osobniOdbitak = req.odbitak;
        scope.osnovno.porezPrirezUplaceno = "0,00";

        scope.onBtnRacunaj();

        return JSON.stringify({
            izracun: scope.izracun,
            porezPrirezIznos: scope.izracun.porezPrirezIznos,
            razlika: scope.izracun.razlika
        });
    }"""
    res = page.evaluate(script, req)
    _LAST_CALL = time.time()
    return res.encode('utf-8')

def run(case):
    wages = float(case.get('wages', 0.0))
    age = int(case.get('age', 40))
    raw_children = case.get('children', 0)
    if isinstance(raw_children, list):
        children = len(raw_children)
    else:
        children = int(raw_children or 0)

    if age <= 25:
        kat = '1'
    elif age <= 30:
        kat = '2'
    else:
        kat = '3'

    # Statutory 2025 MIO I+II pension contributions (annual cap 129,456 EUR; MIO I low-wage reduction <= 15,600 EUR/yr)
    m_base = min(wages, 129456.0) / 12.0
    red = min(m_base, 300.0) if m_base <= 700.0 else (0.5 * (1300.0 - m_base) if m_base < 1300.0 else 0.0)
    doprinos_num = round(12.0 * (0.15 * (m_base - red) + 0.05 * m_base), 2)

    # Basic personal allowance: 7,200 EUR (600 EUR/mo)
    # Child allowance factors: 1st child: 0.5 (3,600 EUR), 2nd child: 0.7 (5,040 EUR), etc.
    child_factors = [0.5, 0.7, 1.0, 1.4, 1.9, 2.5, 3.2, 4.0]
    total_child_allowance = 0.0
    for i in range(min(children, len(child_factors))):
        total_child_allowance += child_factors[i] * 7200.0
    if children > len(child_factors):
        extra = children - len(child_factors)
        total_child_allowance += extra * 4.0 * 7200.0

    odbitak_num = min(wages - doprinos_num, 7200.0 + total_child_allowance)
    if odbitak_num < 0:
        odbitak_num = 0.0

    def fmt_cro(val):
        return f"{val:.2f}".replace('.', ',')

    req = {
        'kategorija': kat,
        'bruto': fmt_cro(wages),
        'doprinos': fmt_cro(doprinos_num),
        'odbitak': fmt_cro(odbitak_num),
    }

    cache_key = {
        'kat': kat,
        'bruto': req['bruto'],
        'doprinos': req['doprinos'],
        'odbitak': req['odbitak'],
    }

    def fetch():
        return _eval_page(req)

    def parse(body_bytes):
        data = json.loads(body_bytes.decode('utf-8'))
        izracun = data.get('izracun', {})
        def parse_num(val):
            if val is None:
                return 0.0
            if isinstance(val, (int, float)):
                return float(val)
            s = str(val).strip()
            if ',' in s and '.' in s:
                s = s.replace('.', '').replace(',', '.')
            elif ',' in s:
                s = s.replace(',', '.')
            try:
                return float(s)
            except ValueError:
                return 0.0

        tax = abs(parse_num(data.get('razlika', izracun.get('razlika', 0.0))))
        return {
            '1100': round(tax, 2),
        }

    return cached(META['id'], cache_key, fetch, parse)

if __name__ == '__main__':
    c = {'wages': 20000, 'age': 40, 'children': []}
    print("Run 1:", run(c))
    print("Run 2 (cached):", run(c))
