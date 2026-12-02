"""Russia: FNS Personal Income Tax (NDFL) calculator (2025). Kind js-app.
URL: https://www.nalog.gov.ru/rn01/service/ndflcalc/
Resident individual, 2025 progressive 5-tier scale on employment wages (income type 1: Заработная плата)."""
import atexit, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'RU_ndfl'
URL = 'https://www.nalog.gov.ru/rn01/service/ndflcalc/'
META = {
    'id': ID, 'country': 'RU', 'tax': 'Personal income tax (NDFL) calculator, FNS', 'tax_year': '2025',
    'model_year': 2025, 'url': URL, 'kind': 'js-app', 'currency': 'RUB',
    'headings': {'1100': 'totalNdfl (annual NDFL on employment wages, RUB)'},
    'families': [{'name': 'employee', 'income_key': 'wages', 'case': {'age': 40}}],
    'range': [100000, 70000000], 'step': 1, 'edges': [2400000, 5000000, 20000000, 50000000],
    'law_urls': [], 'law_keywords': ['НДФЛ', 'ст. 224 НК РФ', 'прогрессивная шкала', '2025'],
}
INPUTS = {
    'ndflYear': '2025 (fixed by calculator)',
    'isResident (flexRadio1)': 'true (Russian tax resident)',
    'incomeTypeSelect': '1 (Заработная плата / employment wages)',
    'incomeSum': 'wages (annual gross wages, RUB)',
    'hasNorth / isSVO': 'false (standard mainland wages, no northern allowance or SVO)',
}

_WORKER_CODE = r"""
import json, sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    ctx = b.new_context()
    page = ctx.new_page()
    html_holder = [None]
    url = sys.argv[1]
    def _route(route):
        if route.request.url == url and html_holder[0] is not None:
            route.fulfill(status=200, content_type='text/html; charset=utf-8', body=html_holder[0])
        else:
            route.abort()
    page.route('**/*', _route)
    loaded = False
    for line in sys.stdin:
        req = json.loads(line)
        if not loaded:
            html_holder[0] = req['html']
            page.goto(url, wait_until='domcontentloaded')
            loaded = True
        res = page.evaluate('''(wages) => {
            incomeSources = [{type: "1", sum: wages, part1: 0, part2: 0, hasNorth: false, isSVO: false}];
            renderResult();
            return {
                totalIncome: (document.getElementById("totalIncome") || {}).textContent || "",
                totalNdfl: (document.getElementById("totalNdfl") || {}).textContent || ""
            };
        }''', req['wages'])
        print(json.dumps(res, ensure_ascii=False), flush=True)
    b.close()
"""
_proc = None
_cached_html = None


def _get_html():
    global _cached_html
    if _cached_html is not None:
        return _cached_html
    st, body = fetch(URL)
    if st != 200:
        raise FetchError(f'{ID}: HTTP {st}')
    html = body.decode('utf-8', 'replace')
    # Strip external script tags so offline evaluation needs no third-party assets
    html = re.sub(r'<script[^>]+src=["\'][^"\']+["\'][^>]*>\s*</script>', '', html, flags=re.I)
    _cached_html = html
    return html


def _eval_dom(wages):
    global _proc
    html = _get_html()
    if _proc is None or _proc.poll() is not None:
        home = os.path.expanduser('~')
        env = dict(os.environ)
        libs = f'{home}/pw/libs/usr/lib/x86_64-linux-gnu:{home}/pw/libs/lib/x86_64-linux-gnu'
        env['LD_LIBRARY_PATH'] = libs + (':' + env['LD_LIBRARY_PATH'] if env.get('LD_LIBRARY_PATH') else '')
        env['PLAYWRIGHT_BROWSERS_PATH'] = f'{home}/.cache/ms-playwright'
        _proc = subprocess.Popen(
            [home + '/pw/venv/bin/python', '-c', _WORKER_CODE, URL],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env=env,
        )
        atexit.register(lambda p=_proc: (p.stdin.close(), p.wait(timeout=5)) if p.poll() is None else None)
    _proc.stdin.write(json.dumps({'html': html, 'wages': wages}) + '\n')
    _proc.stdin.flush()
    out = _proc.stdout.readline()
    if not out:
        raise FetchError(f'{ID}: Playwright worker returned empty output')
    return json.loads(out)


def _parse_rub(s):
    digits = re.sub(r'[^\d]', '', s or '')
    return float(digits) if digits else 0.0


def snap(x):
    return int(round(x))


def run(case):
    wages = snap(case.get('wages', 0))
    inp = {'year': '2025', 'resident': True, 'income_type': '1', 'wages': wages}
    def get():
        res = _eval_dom(wages)
        return json.dumps({'url': URL, 'inputs': inp, 'result': res}, ensure_ascii=False, indent=2).encode('utf-8')
    def parse(b):
        d = json.loads(b.decode('utf-8'))['result']
        return {'1100': _parse_rub(d.get('totalNdfl', ''))}
    return cached(ID, inp, get, parse, ext='json')
