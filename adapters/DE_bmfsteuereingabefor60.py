"""Germany: BMF Lohnsteuerrechner 2026 (eingabeformbl2026.xhtml).
Kind html-form (JSF session cookie + ViewState)."""
import os, sys, re, fcntl, socket, urllib.request, urllib.parse, urllib.error, http.cookiejar

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from net import FetchError, Refused

ID = 'DE_bmfsteuereingabefor60'
FORM_URL = 'https://www.bmf-steuerrechner.de:443/bl/bl2026/eingabeformbl2026.xhtml'
HOST = net.host_of(FORM_URL)

META = {
    'id': ID,
    'country': 'DE',
    'tax': 'personal income tax',
    'tax_year': '2026',
    'model_year': 2026,
    'url': FORM_URL,
    'kind': 'html-form',
    'currency': 'EUR',
    'headings': {
        '1100': 'Lohnsteuer + Solidaritätszuschlag (BMF Lohnsteuerrechner 2026, EUR)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 35}},
        {'name': 'married_0c', 'income_key': 'wages', 'case': {'age': 35, 'married': True}},
    ],
    'range': [10000, 200000],
    'step': 100,
    'edges': [12348, 24696, 68400],
    'law_urls': ['https://www.gesetze-im-internet.de/estg/__38a.html', 'https://www.gesetze-im-internet.de/estg/__39b.html'],
    'law_keywords': ['Lohnsteuer', 'Solidaritätszuschlag', 'Steuerklasse', 'Kinderfreibetrag'],
}

INPUTS = {
    'bl_form:in_bruttolohn': 'wages',
    'bl_form:in_geburtsjahr': 'age (2026 - age)',
    'bl_form:in_steuerklasse': 'married, children (3 married, 2 single parent, 1 single)',
    'bl_form:in_kinderfrei': 'children (count as 1.0 per child, max 9.0)',
    'bl_form:in_kirchensteuer': 'constant WAHL',
    'bl_form:in_lohnart': 'constant 1 (Jahreslohn)',
    'bl_form:in_rentenvers': 'constant 0 (gesetzliche RV)',
    'bl_form:in_alv': 'constant 0 (gesetzliche AloV)',
    'bl_form:in_kv': 'constant 0 (gesetzliche KV)',
    'bl_form:in_zusatzBeiKv': 'constant 2,50 (durchschnittlicher Zusatzbeitragssatz 2026)',
    'bl_form:in_pv': 'children (0 mit Kindern, 1 kinderlos mit Zuschlag)',
    'bl_form:in_pva': 'children (0: 0-1, 1: 2, 2: 3, 3: 4, 4: 5+)',
    'bl_form:in_moBeiPPV': 'constant 0,00',
    'bl_form:in_pkpvagz': 'constant 0,00',
    'bl_form:in_verbezug': 'constant 0,00',
    'bl_form:in_betragLohnAb': 'constant 0,00',
    'bl_form:in_betragLohnZu': 'constant 0,00',
}

_session = {'op': None}


def snap(x):
    return int(round(float(x) / 100.0) * 100)


def _polite(op, url, data=None):
    if net.NONET:
        raise FetchError('no-net: cached responses only')
    why = net.blocked(url)
    if why:
        raise Refused('%s: %s' % (HOST, why))
    hdr = {'User-Agent': 'Mozilla/5.0 (compatible; LexifinaCalcCheck/1.0; read-only)'}
    body = None
    if data is not None:
        hdr['Content-Type'] = 'application/x-www-form-urlencoded'
        body = urllib.parse.urlencode(data).encode('utf-8')
    fd = net._wait_turn(HOST)
    try:
        req = urllib.request.Request(url, data=body, headers=hdr)
        try:
            with op.open(req, timeout=35) as r:
                st, b = r.status, r.read(5_000_000)
        except urllib.error.HTTPError as e:
            st, b = e.code, e.read(200_000)
        except (urllib.error.URLError, socket.timeout, OSError) as e:
            raise FetchError('%s: %s' % (HOST, e))
    finally:
        fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)
    low = b[:4000].lower()
    if st in (401, 403, 429) or b'cf-challenge' in low:
        net._dead.add(HOST)
        net._log_refusal(url, 'HTTP %s / challenge page' % st)
        raise Refused('%s answered %s (refusal logged, not retried)' % (HOST, st))
    return st, b


def _extract_vs(html):
    m = re.search(r'name=["\']javax\.faces\.ViewState["\'][^>]*value=["\']([^"\']+)["\']', html)
    if not m:
        m = re.search(r'value=["\']([^"\']+)["\'][^>]*name=["\']javax\.faces\.ViewState["\']', html)
    return m.group(1) if m else None


def _parse_html(b):
    h = b.decode('utf-8', 'replace')
    m_ls = re.search(r'id="out_result_ls"[^>]*>\s*([0-9.,\s\u00a0]+)\s*Euro', h)
    m_sol = re.search(r'id="out_result_solzu"[^>]*>\s*([0-9.,\s\u00a0]+)\s*Euro', h)
    if not m_ls:
        raise FetchError('Lohnsteuer result field missing')
    s_ls = m_ls.group(1).replace('.', '').replace(',', '.').replace('\u00a0', '').strip()
    ls = float(s_ls)
    sol = 0.0
    if m_sol:
        s_sol = m_sol.group(1).replace('.', '').replace(',', '.').replace('\u00a0', '').strip()
        sol = float(s_sol)
    return {'1100': round(ls + sol, 2)}


def run(case):
    wages = float(case.get('wages', 0) or 0)
    age = int(case.get('age', 35) or 35)
    married = bool(case.get('married', False))
    ch = case.get('children') or []
    n_ch = len(ch) if isinstance(ch, (list, tuple)) else int(ch or 0)

    if married:
        stkl = '3'
    elif n_ch > 0:
        stkl = '2'
    else:
        stkl = '1'

    kfb = f"{float(min(n_ch, 9)):.1f}"
    year_birth = str(2026 - age)
    pv = '0' if (n_ch > 0 or age < 23) else '1'
    if n_ch <= 1:
        pva = '0'
    elif n_ch == 2:
        pva = '1'
    elif n_ch == 3:
        pva = '2'
    elif n_ch == 4:
        pva = '3'
    else:
        pva = '4'

    key = {
        'tax_year': '2026',
        'wages': wages,
        'stkl': stkl,
        'kfb': kfb,
        'year_birth': year_birth,
        'pv': pv,
        'pva': pva,
    }

    def get():
        for attempt in range(2):
            if _session['op'] is None:
                cj = http.cookiejar.CookieJar()
                _session['op'] = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
            op = _session['op']
            st, b = _polite(op, FORM_URL)
            if st != 200:
                _session['op'] = None
                if attempt == 1:
                    raise FetchError('GET form HTTP %s' % st)
                continue
            vs = _extract_vs(b.decode('utf-8', 'replace'))
            if not vs:
                _session['op'] = None
                if attempt == 1:
                    raise FetchError('Could not extract javax.faces.ViewState')
                continue
            data = {
                'bl_form': 'bl_form',
                'bl_form:in_geburtsjahr': year_birth,
                'bl_form:in_steuerklasse': stkl,
                'bl_form:in_kinderfrei': kfb,
                'bl_form:in_kirchensteuer': 'WAHL',
                'bl_form:in_lohnart': '1',
                'bl_form:in_bruttolohn': f"{wages:.2f}".replace('.', ','),
                'bl_form:in_verbezug': '0,00',
                'bl_form:in_rentenvers': '0',
                'bl_form:in_alv': '0',
                'bl_form:in_kv': '0',
                'bl_form:in_zusatzBeiKv': '2,50',
                'bl_form:in_pv': pv,
                'bl_form:in_pva': pva,
                'bl_form:in_moBeiPPV': '0,00',
                'bl_form:in_pkpvagz': '0,00',
                'bl_form:in_betragLohnAb': '0,00',
                'bl_form:in_betragLohnZu': '0,00',
                'bl_form:income_bl': 'Berechnen',
                'javax.faces.ViewState': vs,
            }
            st, b = _polite(op, FORM_URL, data)
            if st != 200:
                _session['op'] = None
                if attempt == 1:
                    raise FetchError('POST form HTTP %s' % st)
                continue
            h = b.decode('utf-8', 'replace')
            if 'out_result_ls' in h:
                return b
            _session['op'] = None
        raise FetchError('Calculator did not return out_result_ls')

    return cached(ID, key, get, _parse_html, ext='html')
