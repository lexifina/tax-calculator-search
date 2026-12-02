"""Denmark: Skattestyrelsen (Danish Tax Agency) official Beregn skatten 2026.
URL: https://www.tastselv.skat.dk/borger/beregn2026/profil.do (kind js-app).
Computes annual AM-bidrag, bundskat, topskat, kommuneskat, kirkeskat, personfradrag,
and single-parent extra beskæftigelsesfradrag (all classified under OECD 1100)."""
import atexit, json, os, re, sys, time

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
import net
from net import FetchError, Refused

ID = 'DK_flskatdk0'
URL = 'https://www.tastselv.skat.dk/borger/beregn2026/profil.do'

META = {
    'id': ID,
    'country': 'DK',
    'tax': 'Skattestyrelsen Beregn skatten 2026 (AM-bidrag, bundskat, topskat, kommuneskat)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'js-app',
    'url': URL,
    'currency': 'DKK',
    'headings': {
        '1100': 'Beregnet skat i alt (AM-bidrag + bundskat + topskat + kommuneskat - personfradrag)',
    },
    'families': [
        {'name': 'single', 'case': {'age': 45}, 'income_key': 'wages'},
        {'name': 'married_1earner', 'case': {'age': 45, 'married': True}, 'income_key': 'wages'},
        {'name': 'single_1ch', 'case': {'age': 45, 'children': [8]}, 'income_key': 'wages'},
    ],
    'range': (50000, 1500000),
    'step': 1000,
}

INPUTS = {
    'GIFT (gift_nej / gift_ja)': 'married',
    'KOMMUNEA / KOMMUNEB': 'fixed 101 (København, 23.5% municipal rate)',
    'KIRKEA / KIRKEB': 'fixed Nej (no church tax)',
    'FOEDAARA / FOEDAARB': '01-01-(2026 - age)',
    'fradragA': '4 (Fire kvartaler) if single with minor children else 0',
    'RUBRIK11 / RUBRIK211': 'wages / spouse.wages (Lønindkomst mv.)',
    'RUBRIK16A / RUBRIK216A': 'pension / spouse.pension (Pensioner og stipendier)',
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


def snap(x):
    return max(0, int(round(float(x) / 1000.0)) * 1000)


def _parse_dk_num(s):
    s = s.strip().replace('.', '').replace('\xa0', '').replace(' ', '').replace(',', '.')
    m = re.match(r'^-?\d+(?:\.\d+)?$', s)
    return float(m.group(0)) if m else None


def _check_challenge(page):
    txt = (page.content() or '').lower()
    for marker in ('cf-turnstile', 'verify you are human'):
        if marker in txt:
            raise Refused(f'{URL}: challenge marker {marker}')


def _eval_once(req):
    global _LAST_HOST_TS
    why = net.blocked(URL)
    if why:
        raise Refused(f'{URL}: {why}')
    wait = 2.05 - (time.monotonic() - _LAST_HOST_TS)
    if wait > 0:
        time.sleep(wait)
    _LAST_HOST_TS = time.monotonic()

    browser = _get_browser()
    ctx = browser.new_context(locale='da-DK', viewport={'width': 1280, 'height': 900})
    try:
        page = ctx.new_page()
        resp = page.goto(URL, wait_until='networkidle', timeout=25000)
        if resp is not None and resp.status in (401, 403, 429):
            raise Refused(f'{URL}: HTTP {resp.status}')
        _check_challenge(page)

        married = req['married']
        if married:
            page.locator('#gift_ja').check(force=True)
        else:
            page.locator('#gift_nej').check(force=True)
        page.locator('#KIRKEA_nej').check(force=True)
        page.locator('#FOEDAARA').fill(f"01-01-{req['birth_year']}")
        page.select_option('select[name=KOMMUNEA]', '101')
        if not married and req['fradragA'] != '0':
            page.select_option('select[name=fradragA]', req['fradragA'])
        if req.get('ligdelkoda', '0') != '0':
            page.select_option('select[name=LIGDELKODA]', req['ligdelkoda'])
        if married:
            page.locator('#KIRKEB_nej').check(force=True)
            page.locator('#FOEDAARB').fill(f"01-01-{req['spouse_birth_year']}")
            page.select_option('select[name=KOMMUNEB]', '101')

        page.get_by_role('button', name='Næste').click()
        page.wait_for_load_state('networkidle', timeout=25000)

        fields = [('RUBRIK11', str(req['wages']))]
        if req.get('pratpa'):
            fields.append(('PRATPA', str(req['pratpa'])))
        if req['pension']:
            fields.append(('RUBRIK16A', str(req['pension'])))
        if married:
            fields.append(('RUBRIK211', str(req['spouse_wages'])))
            if req.get('pratpb'):
                fields.append(('PRATPB', str(req['pratpb'])))
            if req['spouse_pension']:
                fields.append(('RUBRIK216A', str(req['spouse_pension'])))
        page.evaluate(
            """(pairs) => {
              for (const [id, val] of pairs) {
                const el = document.getElementById(id);
                if (el) {
                  el.value = val;
                  el.dispatchEvent(new Event('input', {bubbles: true}));
                  el.dispatchEvent(new Event('change', {bubbles: true}));
                }
              }
            }""",
            fields,
        )
        page.get_by_role('button', name='Beregn skat').click()
        page.wait_for_load_state('networkidle', timeout=25000)
        confirm = page.get_by_role('button', name='Beregn skatten')
        if confirm.count() > 0:
            confirm.first.click()
            page.wait_for_load_state('networkidle', timeout=25000)

        lines = [l.strip() for l in page.locator('body').inner_text().splitlines() if l.strip()]

        def grab_pair(label):
            for i, l in enumerate(lines):
                if l == label:
                    vals = []
                    for tok in lines[i + 1 : i + 6]:
                        if tok == 'kr.':
                            continue
                        v = _parse_dk_num(tok)
                        if v is not None:
                            vals.append(v)
                            if not married or len(vals) == 2:
                                break
                        else:
                            break
                    if vals:
                        return vals
            return None

        tot = grab_pair('Beregnet skat i alt')
        am = grab_pair('AM-bidrag')
        gc = grab_pair('Grøn check til forsørgere') or []
        if tot is None:
            raise FetchError('DK_flskatdk0: Beregnet skat i alt not found in kvit.do')

        out = {
            'inputs': req,
            'beregnet_skat_i_alt': tot,
            'groen_check': gc,
            'am_bidrag': am or [],
            'total_1100': round(sum(tot) + sum(gc), 2),
        }
        return json.dumps(out, ensure_ascii=False).encode('utf-8')
    finally:
        ctx.close()


def run(case):
    age = int(case.get('age', 45))
    married = bool(case.get('married', False))
    ch = case.get('children') or []
    n_minor = int(ch) if isinstance(ch, (int, float)) else sum(1 for a in ch if int(a) < 18)
    wages_gross = int(round(float(case.get('wages', 0))))
    wages = max(0, wages_gross - 1188) if wages_gross > 0 else 0
    pratpa = 3279 if wages_gross > 0 else 0
    pension = int(round(float(case.get('pension', 0))))
    sp = case.get('spouse') or {}
    sp_age = int(sp.get('age', age))
    sp_wages_gross = int(round(float(sp.get('wages', 0)))) if married else 0
    sp_wages = max(0, sp_wages_gross - 1188) if sp_wages_gross > 0 else 0
    pratpb = 3279 if (married and sp_wages_gross > 0) else 0
    sp_pension = int(round(float(sp.get('pension', 0)))) if married else 0
    if n_minor <= 0:
        ligdelkoda = '0'
    elif not married:
        ligdelkoda = '1' if n_minor == 1 else '2'
    else:
        ligdelkoda = '3' if n_minor == 1 else '4'

    req = {
        'tax_year': 2026,
        'municipality': '101',
        'church_tax': False,
        'married': married,
        'birth_year': 2026 - age,
        'spouse_birth_year': (2026 - sp_age) if married else 0,
        'fradragA': '4' if (not married and n_minor > 0) else '0',
        'ligdelkoda': ligdelkoda,
        'wages': wages,
        'pratpa': pratpa,
        'pension': pension,
        'spouse_wages': sp_wages,
        'pratpb': pratpb,
        'spouse_pension': sp_pension,
    }

    def get():
        if getattr(net, 'NONET', False):
            raise FetchError('offline (--no-net)')
        last_err = None
        for _ in range(2):
            try:
                return _eval_once(req)
            except Refused:
                raise
            except Exception as e:
                last_err = e
        raise FetchError(f'{ID}: {last_err}')

    def parse(b):
        d = json.loads(b.decode('utf-8'))
        return {'1100': float(d['total_1100'])}

    return cached(ID, req, get, parse)
