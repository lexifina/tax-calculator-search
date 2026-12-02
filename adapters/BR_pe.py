"""Brazil: Pernambuco state ICMS on road freight transport (ICMS Frete, SEFAZ-PE).
case_kind supply (OECD 5111).
Client-side JavaScript calculator running in headless Chromium. Computes ICMS due on
interstate road transport services under Pernambuco state Decree 44.650/2017 and CAT 004/2021.
Standard interstate rate is 12 %."""
import atexit, json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import RAW
from net import fetch, FetchError
import net

ID = 'BR_pe'
URL = 'https://www.sefaz.pe.gov.br/Servicos/Documents/ICMS_FRETE.html'
META = {
    'id': ID,
    'country': 'BR',
    'tax': 'Pernambuco ICMS Frete (road freight ICMS)',
    'tax_year': '2025',
    'model_year': 2025,
    'url': URL,
    'kind': 'js-app',
    'case_kind': 'supply',
    'currency': 'BRL',
    'headings': {'5111': 'ICMS a recolher (valor_icms_total), BRL'},
    'families': [
        {'name': 'sale', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other', 'flags': {'consumptionTaxRegistered': True}}},
    ],
    'range': [100, 1000000],
    'step': 100,
    'edges': [],
    'law_urls': ['https://www.sefaz.pe.gov.br/Servicos/Documents/ICMS_FRETE.html'],
    'law_keywords': ['ICMS', 'Frete', 'SEFAZ-PE', 'Decreto n. 44.650/2017', 'CAT n. 004/2021']
}
INPUTS = {
    'VrPrestacao': 'net (sales[].net)',
    'aliquota': '0.12 (standard interstate freight rate)',
    'distancia': '50 (km, short haul)',
    'peso': '0.01 (ton, minimal tariff base)',
    'ehTransp': 'true (nao optante pelo credito presumido, statutory 12 %)',
    'arredFrete': 'false'
}

_WORKER = r"""
import json, sys
from playwright.sync_api import sync_playwright

def parse_br_num(s):
    if not s or s == "ISENTO":
        return 0.0
    return float(s.replace('.', '').replace(',', '.').strip())

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    page = b.new_page()
    page.route("**/*", lambda r: r.abort())
    loaded = False
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        req = json.loads(line)
        if not loaded:
            page.set_content(open(req['html_path'], encoding='utf-8').read())
            loaded = True
        val_str = f"{req['amount']:.2f}".replace('.', ',')
        res = page.evaluate('''(val) => {
            document.map.distancia.value = "50";
            document.map.peso.value = "0.01";
            document.map.VrPrestacao.value = val;
            document.map.aliquota.value = "0.12";
            document.map.ehTransp.checked = true;
            document.map.arredFrete.checked = false;
            jsExecutaCalculo();
            return {
                bc: document.map.valor_bc_prestacao.value,
                icms: document.map.valor_icms_total.value,
                cred: document.map.valor_credito_presumido.value,
                frete: document.map.valor_frete.value
            };
        }''', val_str)
        out = {k: parse_br_num(v) for k, v in res.items()}
        print(json.dumps(out), flush=True)
    b.close()
"""

_proc = None

def _html_path():
    d = '%s/%s' % (RAW, ID); os.makedirs(d, exist_ok=True); p = d + '/page.html'
    maxage = float(os.environ.get('CALC_MAX_AGE_DAYS', '30')) * 86400
    if not os.path.exists(p) or (time.time() - os.path.getmtime(p) > maxage and not net.NONET):
        st, b = fetch(URL)
        if st != 200: raise FetchError('page.html HTTP %s' % st)
        open(p, 'wb').write(b)
    return p

def _eval(amount):
    global _proc
    p_html = _html_path()
    if _proc is None or _proc.poll() is not None:
        home = os.path.expanduser('~'); env = dict(os.environ)
        env['LD_LIBRARY_PATH'] = '%s/pw/libs/usr/lib/x86_64-linux-gnu:%s/pw/libs/lib/x86_64-linux-gnu' % (home, home) + (':' + env['LD_LIBRARY_PATH'] if env.get('LD_LIBRARY_PATH') else '')
        env['PLAYWRIGHT_BROWSERS_PATH'] = '%s/.cache/ms-playwright' % home
        _proc = subprocess.Popen([home + '/pw/venv/bin/python', '-c', _WORKER], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env=env)
        atexit.register(lambda p=_proc: (p.stdin.close(), p.wait(timeout=5)) if p.poll() is None else None)
    _proc.stdin.write(json.dumps({'html_path': p_html, 'amount': amount}) + '\n')
    _proc.stdin.flush()
    out = _proc.stdout.readline()
    if not out: raise FetchError('Playwright worker returned empty output')
    return json.loads(out)

def snap(x):
    return int(round(x))

def run(case):
    amount = snap(case.get('net', 0))
    key = {'amount': amount}

    def get():
        if net.NONET: raise FetchError('offline (--no-net)')
        r = _eval(amount); r['input'] = amount
        return json.dumps(r).encode()

    def parse(b):
        d = json.loads(b)
        return {'5111': round(float(d['icms']), 2)}
    return cached(ID, key, get, parse)
