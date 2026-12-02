"""Hong Kong SAR: Inland Revenue Department Salaries Tax Computation (2026/27). Kind js-app."""
import html as _html
import atexit, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _base import cached
import net
from net import fetch, FetchError

ID = 'HK_flirdgovhk0'
BASE = 'https://www.ird.gov.hk/eng/ese/st_comp_2026_27/'
URL = BASE + 'stcfrm.htm'
FRM_URL = BASE + 'stcfrm.htm'
STC_URL = BASE + 'stc.htm'

META = {
    'id': ID,
    'country': 'CN-HK',
    'tax': 'Salaries Tax / Personal Assessment',
    'tax_year': '2026-2027',
    'url': URL,
    'kind': 'js-app',
    'model_year': 2026,
    'currency': 'HKD',
    'headings': {'1100': 'TAX PAYABLE BY YOU'},
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40}},
        {'name': 'married_2ch', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [8, 10], 'spouse': {'wages': 0}}},
    ],
    'range': [100000, 3000000],
    'step': 1,
    'edges': [],
}

INPUTS = {
    'D2 (Marital Status S/M)': 'married',
    'T1 (Self Income)': 'wages',
    'T2 (Spouse Income)': 'spouse.wages',
    'T11 (Mandatory MPF self)': 'mpf_mandatory(age, wages)',
    'T12 (Mandatory MPF spouse)': 'mpf_mandatory(sp_age, sp_wages)',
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

BASE = 'https://www.ird.gov.hk/eng/ese/st_comp_2026_27/'
FRM_URL = BASE + 'stcfrm.htm'
STC_URL = BASE + 'stc.htm'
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
            if STC_URL in ASSET_CACHE:
                st, body = net.fetch(STC_URL)
                if st != 200:
                    raise RuntimeError(f'HTTP {st} for {STC_URL}')
                ASSET_CACHE[STC_URL] = (st, 'text/html; charset=utf-8', body)
            page.goto(FRM_URL, wait_until='load', timeout=25000)
            fr = None
            for _ in range(50):
                frames = [f for f in page.frames if 'stc.htm' in f.url]
                if frames:
                    fr = frames[0]
                    break
                page.wait_for_timeout(100)
            if not fr:
                raise RuntimeError('stc.htm frame not loaded')
            fr.wait_for_load_state('load')
            if form['D2'] == 'M':
                fr.check('#Married')
                fr.evaluate('() => D2OnClick()')
            else:
                fr.check('#SingleSeparatedDivorcedWidowed')
                fr.evaluate('() => D2OnClick()')
            fr.fill('#SelfIncome', str(form['T1']))
            fr.dispatch_event('#SelfIncome', 'blur')
            if form.get('T11', 0) > 0:
                fr.fill('#SelfMPF', str(form['T11']))
                fr.dispatch_event('#SelfMPF', 'blur')
            if form['D2'] == 'M' and form.get('T2', 0) > 0:
                fr.fill('#SpouseIncome', str(form['T2']))
                fr.dispatch_event('#SpouseIncome', 'blur')
            if form['D2'] == 'M' and form.get('T12', 0) > 0:
                fr.fill('#SpouseMPF', str(form['T12']))
                fr.dispatch_event('#SpouseMPF', 'blur')
            if form.get('D3', 0) > 0:
                fr.select_option('#ChildBornOtherYr', index=int(form['D3']))
                fr.evaluate('() => D3OnChange()')
            fr.click('#ComputeButton')
            efr = None
            for _ in range(50):
                page.wait_for_timeout(100)
                eframes = [f for f in page.frames if 'stc.htm' not in f.url and 'stcfrm.htm' not in f.url and f.url.startswith(BASE)]
                if eframes:
                    efr = eframes[0]
                    break
            if not efr:
                raise RuntimeError('Result frame not loaded')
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
        _PROC = subprocess.Popen(
            [f'{home}/pw/venv/bin/python', '-u', '-c', _WORKER_CODE, calc_dir],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env=env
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


def snap(x):
    return max(1, int(round(x)))


def run(case):
    married = bool(case.get('married', False))
    wages = snap(case.get('wages', 0)) if case.get('wages', 0) > 0 else 0
    sp_wages = snap((case.get('spouse') or {}).get('wages', 0)) if (case.get('spouse') or {}).get('wages', 0) > 0 else 0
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
        'D3': n_ch,
    }

    def get():
        if form['T1'] <= 0 and form['T2'] <= 0:
            st, _ = fetch(URL)
            if st != 200:
                raise FetchError('HTTP %s' % st)
            return b'<!-- zero income --><tr><td>TAX PAYABLE BY YOU</td><td>0</td></tr>'
        return _eval_in_worker(form)

    def clean_num(c):
        raw = re.sub(r'[*,\s]', '', c)
        if re.fullmatch(r'[0-9]+(?:\.[0-9]+)?', raw):
            return raw
        return None

    def parse(b):
        s = _html.unescape(b.decode('utf-8', 'ignore'))
        s = re.sub(r'<script[^>]*>.*?</script>', '', s, flags=re.I | re.S)
        s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
        best = None
        for tr in re.findall(r'<tr[^>]*>((?:(?!</tr).)*?)</tr>', s, re.I | re.S):
            cells = [re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', td)).strip()
                     for td in re.findall(r'<td[^>]*>(.*?)</td>', tr, re.I | re.S)]
            if len(cells) < 2:
                continue
            lbl = cells[0].upper()
            if 'TOTAL TAX PAYABLE BY YOU AND' in lbl and 'YOUR SPOUSE' in lbl:
                nums = [clean_num(c) for c in cells[1:] if clean_num(c) is not None]
                if nums:
                    return {'1100': float(nums[0])}
            if ('TAX PAYABLE BY YOU (AFTER' in lbl or
                lbl == 'TAX PAYABLE BY YOU' or
                lbl.startswith('TAX PAYABLE BY YOU') or
                lbl.startswith('TAX PAYABLE (AFTER')):
                nums = [clean_num(c) for c in cells[1:] if clean_num(c) is not None]
                if nums:
                    best = float(nums[-1])
        if best is not None:
            return {'1100': best}
        raise FetchError('missing TAX PAYABLE in response')

    return cached(ID, form, get, parse, ext='html')
