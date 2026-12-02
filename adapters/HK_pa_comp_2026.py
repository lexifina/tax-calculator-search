"""Hong Kong SAR: Inland Revenue Department Personal Assessment Tax Computation (2026/27). Kind js-app."""
import atexit, html as _html, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _base import cached
import net
from net import fetch, FetchError

ID = 'HK_pa_comp_2026'
BASE = 'https://www.ird.gov.hk/eng/ese/pa_comp_2026_27/'
URL = BASE + 'pacfrm.htm'
FRM_URL = BASE + 'pacfrm.htm'
PAC_URL = BASE + 'pac.htm'

META = {
    'id': ID,
    'country': 'CN-HK',
    'tax': 'Personal Assessment (Salaries & Business Profits, 2026/27)',
    'tax_year': '2026-2027',
    'url': URL,
    'kind': 'js-app',
    'model_year': 2026,
    'currency': 'HKD',
    'headings': {'1100': 'PA Tax thereon'},
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40}},
        {'name': 'married_2ch', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [8, 10], 'spouse': {'wages': 0}}},
        {'name': 'single_se', 'income_key': 'selfEmployment', 'case': {'age': 40}},
        {'name': 'single_mixed', 'income_key': 'wages', 'case': {'age': 40, 'selfEmployment': 120000}},
    ],
    'range': [100000, 3000000],
    'step': 1,
    'edges': [],
}

INPUTS = {
    'D2 (Marital Status S/M)': 'married',
    'D31 (PA Election TGT)': 'married -> TGT',
    'TS1 / T1 (Self Salaries)': 'wages',
    'T2 (Spouse Salaries)': 'spouse.wages',
    'TS11 / T11 (Mandatory MPF self)': 'mpf_mandatory(age, wages)',
    'T12 (Mandatory MPF spouse)': 'mpf_mandatory(sp_age, sp_wages)',
    'TS17 / T17 (Self Sole-Prop Business Profits)': 'selfEmployment',
    'D3 (No. of children born in other years)': 'len(children)',
}


def mpf_mandatory(age, wages):
    if age is None:
        age = 40
    if age < 18 or age >= 65:
        return 0
    if wages < 85200:
        return 0
    return min(int(round(wages * 0.05)), 18000)


_WORKER_CODE = r"""
import json, sys
sys.path.insert(0, sys.argv[1])
import net
from playwright.sync_api import sync_playwright

BASE = 'https://www.ird.gov.hk/eng/ese/pa_comp_2026_27/'
FRM_URL = BASE + 'pacfrm.htm'
PAC_URL = BASE + 'pac.htm'
ASSET_CACHE = {}

def get_asset(url):
    u = url.split('#')[0]
    low = u.lower().split('?')[0]
    if low.endswith(('.gif', '.png', '.jpg', '.jpeg', '.ico', '.css', '.svg', '.woff', '.woff2')):
        return 200, 'text/plain', b''
    if u not in ASSET_CACHE:
        st, body = net.fetch(u)
        if st != 200:
            raise RuntimeError(f'HTTP {st} for {u}')
        ct = 'application/javascript' if low.endswith('.js') else 'text/html; charset=utf-8'
        ASSET_CACHE[u] = (st, ct, body)
    return ASSET_CACHE[u]

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    ctx = browser.new_context()
    page = ctx.new_page()
    page.on('dialog', lambda d: d.dismiss())

    def handle_route(route):
        u = route.request.url
        if not u.startswith('https://www.ird.gov.hk/'):
            route.abort()
            return
        st, ct, body = get_asset(u)
        route.fulfill(status=st, content_type=ct, body=body)

    page.route('**/*', handle_route)

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        form = json.loads(line)
        try:
            if PAC_URL in ASSET_CACHE:
                st, body = net.fetch(PAC_URL)
                if st != 200:
                    raise RuntimeError(f'HTTP {st} for {PAC_URL}')
                ASSET_CACHE[PAC_URL] = (st, 'text/html; charset=utf-8', body)
            page.goto(FRM_URL, wait_until='load', timeout=25000)
            fr = None
            for _ in range(50):
                frames = [f for f in page.frames if 'pac.htm' in f.url]
                if frames:
                    fr = frames[0]
                    break
                page.wait_for_timeout(100)
            if not fr:
                raise RuntimeError('pac.htm frame not loaded')
            fr.wait_for_load_state('load')
            if form['D2'] == 'M':
                fr.check('#radio_m')
                fr.evaluate('() => loadElection()')
                fr.check('#joint')
                fr.evaluate('() => D2OnClick()')
                fr.fill('#T1', str(form['T1']))
                fr.dispatch_event('#T1', 'blur')
                if form.get('T11', 0) > 0:
                    fr.fill('#T11', str(form['T11']))
                    fr.dispatch_event('#T11', 'blur')
                if form.get('T2', 0) > 0:
                    fr.fill('#T2', str(form['T2']))
                    fr.dispatch_event('#T2', 'blur')
                if form.get('T12', 0) > 0:
                    fr.fill('#T12', str(form['T12']))
                    fr.dispatch_event('#T12', 'blur')
                if form.get('T17', 0) > 0:
                    loc = fr.locator('input[name="T17"]:visible')
                    if loc.count() > 0:
                        loc.first.fill(str(form['T17']))
                        loc.first.dispatch_event('blur')
                    else:
                        fr.evaluate("(v) => { dF.T17.value = String(v); }", form['T17'])
            else:
                fr.check('#radio_s')
                fr.evaluate('() => { loadElection(); D2OnClick(); }')
                fr.fill('#TS1', str(form['T1']))
                fr.dispatch_event('#TS1', 'blur')
                if form.get('T11', 0) > 0:
                    fr.fill('#TS11', str(form['T11']))
                    fr.dispatch_event('#TS11', 'blur')
                if form.get('T17', 0) > 0:
                    loc = fr.locator('input[name="TS17"]:visible')
                    if loc.count() > 0:
                        loc.first.fill(str(form['T17']))
                        loc.first.dispatch_event('blur')
                    else:
                        fr.evaluate("(v) => { dF.TS17.value = String(v); }", form['T17'])
            if form.get('D3', 0) > 0:
                if form['D2'] == 'M':
                    fr.select_option('#DMA3', index=int(form['D3']))
                    fr.evaluate('() => DMA3OnChange()')
                else:
                    fr.select_option('#D3', index=int(form['D3']))
                    fr.evaluate('() => D3OnChange()')
            fr.click('#ComputeButton')
            efr = None
            for _ in range(50):
                page.wait_for_timeout(100)
                eframes = [f for f in page.frames if 'epadis.htm' in f.url]
                if eframes:
                    efr = eframes[0]
                    break
            if not efr:
                raise RuntimeError('Result frame epadis.htm not loaded')
            efr.wait_for_load_state('load')
            html = efr.content()
            low_h = html.lower()
            if 'verify you are human' in low_h:
                raise RuntimeError('Refused: challenge page')
            sys.stdout.write(json.dumps({'ok': True, 'html': html}) + '\n')
            sys.stdout.flush()
        except Exception as e:
            sys.stdout.write(json.dumps({'ok': False, 'err': f'{type(e).__name__}: {e}'}) + '\n')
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
        py = os.path.join(home, 'pw', 'venv', 'bin', 'python')
        if not os.path.exists(py):
            py = sys.executable
        _PROC = subprocess.Popen(
            [py, '-u', '-c', _WORKER_CODE, calc_dir],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, env=env,
        )
    _PROC.stdin.write(json.dumps(form) + '\n')
    _PROC.stdin.flush()
    line = _PROC.stdout.readline()
    if not line:
        err = _PROC.stderr.read() if _PROC.stderr else ''
        _close_worker()
        raise FetchError(f'playwright worker died: {err[:300]}')
    res = json.loads(line)
    if not res.get('ok'):
        raise FetchError(res.get('err', 'playwright worker error'))
    return res['html'].encode('utf-8')


def run(case):
    married = bool(case.get('married', False))
    wages = snap(case.get('wages', 0)) if case.get('wages', 0) > 0 else 0
    sp_wages = snap((case.get('spouse') or {}).get('wages', 0)) if (case.get('spouse') or {}).get('wages', 0) > 0 else 0
    se = snap(case.get('selfEmployment', 0)) if case.get('selfEmployment', 0) > 0 else 0
    age = case.get('age', 40)
    sp_age = (case.get('spouse') or {}).get('age', 40)
    n_ch = min(9, len(case.get('children') or []))
    self_mpf = mpf_mandatory(age, wages)
    sp_mpf = mpf_mandatory(sp_age, sp_wages) if married else 0
    form = {
        'D1': '2026-2027',
        'D2': 'M' if married else 'S',
        'T1': wages,
        'T2': sp_wages if married else 0,
        'T11': self_mpf,
        'T12': sp_mpf,
        'T17': se,
        'D3': n_ch,
    }

    def get():
        if form['T1'] <= 0 and form['T2'] <= 0 and form['T17'] <= 0:
            st, _ = fetch(URL)
            if st != 200:
                raise FetchError('HTTP %s' % st)
            return b'<!-- zero income --><tr><td>Tax payable under Personal Assessment (PA)</td><td>0</td></tr>'
        return _eval_in_worker(form)

    def clean_num(c):
        raw = re.sub(r'[*,\s$HKD]', '', c)
        if re.fullmatch(r'[0-9]+(?:\.[0-9]+)?', raw):
            return raw
        return None

    def parse(b):
        s = _html.unescape(b.decode('utf-8', 'ignore'))
        s = re.sub(r'<script[^>]*>.*?</script>', '', s, flags=re.I | re.S)
        s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
        for tr in re.findall(r'<tr[^>]*>((?:(?!</tr).)*?)</tr>', s, re.I | re.S):
            cells = [re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', td)).strip()
                     for td in re.findall(r'<td[^>]*>(.*?)</td>', tr, re.I | re.S)]
            if len(cells) < 2:
                continue
            lbl = cells[0].upper()
            if 'PA TAX THEREON' in lbl:
                nums = [clean_num(c) for c in cells[1:] if clean_num(c) is not None]
                if nums:
                    return {'1100': float(nums[-1])}
        raise FetchError('missing PA TAX THEREON in response')

    return cached(ID, form, get, parse, ext='html')


def snap(x):
    return int(round(x))
