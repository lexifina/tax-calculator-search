"""Ghana: GRA 'VAT & Levies Calculator' (WordPress plugin gra-vat-calculator, client-side app.js). case_kind supply (5111 VAT, 5112 NHIL + GETFund levy).
The calculator runs in the visitor's browser: the adapter fetches the page's own app.js once (net.py, cached under raw/GH_gravalueadde/app.js, refetched after
CALC_MAX_AGE_DAYS) and runs it in headless Chromium on a skeleton page with the plugin's mount point; the exclusive mode is driven (taxable amount in).
The page states no tax year (yearless). Model: a company sale (supply case); the model's 5112 (sales taxes and levies) is not modelled for GH."""
import atexit, json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import RAW
from net import fetch, FetchError
import net

ID = 'GH_gravalueadde'
URL = 'https://gra.gov.gh/online-tools/tax-calculators/value-added-tax/'
JS_URL = 'https://gra.gov.gh/wp-content/plugins/gra-vat-calculator/assets/app.js'
META = {'id': ID, 'country': 'GH', 'tax': 'value added tax with NHIL and GETFund levy (GRA VAT & Levies Calculator, exclusive mode)', 'tax_year': 'undated',
        'model_year': 2025, 'url': URL, 'kind': 'js-app', 'case_kind': 'supply', 'currency': 'GHS',
        'headings': {'5111': 'VAT 15 % (#resultVat), GHS', '5112': 'NHIL 2.5 % + GETFund levy 2.5 % (#resultNhil + #resultGetfund), GHS'},
        'families': [{'name': 'sale', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other'}}],
        'range': [10, 5000000], 'step': 1, 'edges': [],
        'law_urls': [], 'law_keywords': ['Value Added Tax Act', 'National Health Insurance Levy', 'GETFund', '15 per cent']}
INPUTS = {'vatMode': 'exclusive (fixed)', '#vatAmount (taxable amount, GHS)': 'net (sales[].net)'}

_WORKER = r"""
import json, sys
from playwright.sync_api import sync_playwright
def money(t): return float(t.replace('GH', '').replace('¢', '').replace(',', '').strip())
with sync_playwright() as p:
    b = p.chromium.launch(headless=True); page = b.new_page(); page.route("**/*", lambda r: r.abort()); loaded = False
    for line in sys.stdin:
        req = json.loads(line)
        if not loaded:
            page.set_content('<html><body><div id="gra-vat-calculator"></div><script>' + req['js'].replace('</script', '<\\/script') + '</script></body></html>')
            page.wait_for_selector('#vatAmount', timeout=10000); loaded = True
        page.fill('#vatAmount', str(req['amount']))
        page.evaluate("() => document.getElementById('vat-form').requestSubmit()")
        page.wait_for_function("() => document.getElementById('resultVat') && document.getElementById('resultVat').textContent.trim() !== ''", timeout=10000)
        out = page.evaluate("() => ({taxable: document.getElementById('resultTaxable').textContent, nhil: document.getElementById('resultNhil').textContent, getfund: document.getElementById('resultGetfund').textContent, vat: document.getElementById('resultVat').textContent, total: document.getElementById('resultTotal').textContent})")
        print(json.dumps({k: money(v) for k, v in out.items()}), flush=True)
    b.close()
"""
_proc = None
_js = None


def _app_js():
    global _js
    if _js is None:
        d = '%s/%s' % (RAW, ID); os.makedirs(d, exist_ok=True); p = d + '/app.js'
        maxage = float(os.environ.get('CALC_MAX_AGE_DAYS', '30')) * 86400
        if os.path.exists(p) and not (time.time() - os.path.getmtime(p) > maxage and not net.NONET):
            _js = open(p, encoding='utf-8').read()
        else:
            st, b = fetch(JS_URL)
            if st != 200: raise FetchError('app.js HTTP %s' % st)
            _js = b.decode('utf-8'); open(p, 'w', encoding='utf-8').write(_js)
    return _js


def _eval(amount):
    global _proc
    js = _app_js()
    if _proc is None or _proc.poll() is not None:
        home = os.path.expanduser('~'); env = dict(os.environ)
        env['LD_LIBRARY_PATH'] = '%s/pw/libs/usr/lib/x86_64-linux-gnu:%s/pw/libs/lib/x86_64-linux-gnu' % (home, home) + (':' + env['LD_LIBRARY_PATH'] if env.get('LD_LIBRARY_PATH') else '')
        env['PLAYWRIGHT_BROWSERS_PATH'] = '%s/.cache/ms-playwright' % home
        _proc = subprocess.Popen([home + '/pw/venv/bin/python', '-c', _WORKER], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env=env)
        atexit.register(lambda p=_proc: (p.stdin.close(), p.wait(timeout=5)) if p.poll() is None else None)
        _proc.stdin.write(json.dumps({'js': js, 'amount': amount}) + '\n')
    else:
        _proc.stdin.write(json.dumps({'js': js, 'amount': amount}) + '\n')
    _proc.stdin.flush()
    out = _proc.stdout.readline()
    if not out: raise FetchError('Playwright worker returned empty output')
    return json.loads(out)


def snap(x): return int(round(x))


def run(case):
    amount = snap(case['net'])
    key = {'mode': 'exclusive', 'amount': amount}

    def get():
        if net.NONET: raise FetchError('offline (--no-net)')
        r = _eval(amount); r['input'] = amount
        return json.dumps(r).encode()

    def parse(b):
        d = json.loads(b)
        return {'5111': d['vat'], '5112': round(d['nhil'] + d['getfund'], 2)}
    return cached(ID, key, get, parse)
