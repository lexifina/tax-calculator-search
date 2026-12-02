"""Germany: BMF Faktorverfahren 2019 calculator (§ 39f EStG).
Form endpoint: https://www.bmf-steuerrechner.de/archiv/fb/fb2019/eingabeformfb2019.xhtml.
Kind html-form (JSF session cookie + ViewState)."""
import os, sys, re, fcntl, socket, urllib.request, urllib.parse, urllib.error, http.cookiejar

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from net import FetchError, Refused

ID = 'DE_bmfsteuereingabefor45'
FORM_URL = 'https://www.bmf-steuerrechner.de/archiv/fb/fb2019/eingabeformfb2019.xhtml'
HOST = net.host_of(FORM_URL)

META = {
    'id': ID,
    'country': 'DE',
    'tax': 'personal income tax',
    'tax_year': '2019',
    'model_year': 2019,
    'url': FORM_URL,
    'kind': 'html-form',
    'currency': 'EUR',
    'headings': {
        '1100': 'Voraussichtliche Einkommensteuer beider Ehegatten (BMF Faktorverfahren 2019, EUR)',
    },
    'families': [
        {'name': 'married_dual_30k', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'spouse': {'age': 40, 'wages': 30000}}},
        {'name': 'married_dual_50k', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'spouse': {'age': 40, 'wages': 50000}}},
    ],
    'range': [10000, 200000],
    'step': 100,
    'edges': [9168, 14254, 55960, 265327],
    'law_urls': ['https://www.gesetze-im-internet.de/estg/__39f.html', 'https://www.gesetze-im-internet.de/estg/__32a.html'],
    'law_keywords': ['Einkommensteuer', 'Faktorverfahren', 'Steuerklasse IV mit Faktor', 'Splittingverfahren'],
}

INPUTS = {
    'fb_form:in_bruttolohn_em': 'wages (earner 1)',
    'fb_form:in_bruttolohn_ef': 'spouse.wages (earner 2)',
    'fb_form:in_bundesland_em': 'constant BAYERN',
    'fb_form:in_bundesland_ef': 'constant BAYERN',
    'fb_form:in_beschaeftverhaeltnis_em': 'constant 1',
    'fb_form:in_beschaeftverhaeltnis_ef': 'constant 1',
    'fb_form:in_rentenvers_em': 'constant 0 (gesetzliche RV)',
    'fb_form:in_rentenvers_ef': 'constant 0 (gesetzliche RV)',
    'fb_form:in_kv_em': 'constant 0 (gesetzliche KV)',
    'fb_form:in_kv_ef': 'constant 0 (gesetzliche KV)',
    'fb_form:in_zusatzBeiKv_em': 'constant 0,90 (durchschnittlicher Zusatzbeitragssatz 2019)',
    'fb_form:in_zusatzBeiKv_ef': 'constant 0,90 (durchschnittlicher Zusatzbeitragssatz 2019)',
    'fb_form:in_moBeiPPV_em': 'constant 0,00',
    'fb_form:in_moBeiPPV_ef': 'constant 0,00',
    'fb_form:in_pv_em': 'constant 0',
    'fb_form:in_pv_ef': 'constant 0',
}

_session = {'op': None}


def snap(x):
    return max(1, int(round(x)))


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
    m = re.search(r'id="fb_form".*?name="javax\.faces\.ViewState"[^>]*value="([^"]+)"', html, re.S)
    if not m:
        m = re.search(r'name="javax\.faces\.ViewState"[^>]*value="([^"]+)"', html)
    return m.group(1) if m else None


def _parse_de_num(s):
    s = re.sub(r'[^0-9,.-]', '', s).replace('.', '').replace(',', '.')
    return float(s)


def _parse_html(b):
    h = b.decode('utf-8', 'replace')
    m_est = re.search(r'id="out_ekst_beide">([^<]+)<', h)
    if not m_est:
        raise FetchError('out_ekst_beide missing in response')
    est = _parse_de_num(m_est.group(1))
    return {'1100': round(est, 2)}


def run(case):
    w1 = snap(case.get('wages', 0))
    spouse = case.get('spouse') or {}
    w2 = snap(spouse.get('wages', 30000))
    if w1 <= 0:
        w1 = 1
    if w2 <= 0:
        w2 = 1
    key = {'year': '2019', 'w1': w1, 'w2': w2}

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
                'fb_form': 'fb_form',
                'fb_form:in_beschaeftverhaeltnis_em': '1',
                'fb_form:in_bundesland_em': 'BAYERN',
                'fb_form:in_bruttolohn_em': str(w1),
                'fb_form:in_rentenvers_em': '0',
                'fb_form:in_kv_em': '0',
                'fb_form:in_zusatzBeiKv_em': '0,90',
                'fb_form:in_moBeiPPV_em': '0,00',
                'fb_form:in_pv_em': '0',
                'fb_form:in_beschaeftverhaeltnis_ef': '1',
                'fb_form:in_bundesland_ef': 'BAYERN',
                'fb_form:in_bruttolohn_ef': str(w2),
                'fb_form:in_rentenvers_ef': '0',
                'fb_form:in_kv_ef': '0',
                'fb_form:in_zusatzBeiKv_ef': '0,90',
                'fb_form:in_moBeiPPV_ef': '0,00',
                'fb_form:in_pv_ef': '0',
                'fb_form:income_fb': 'Vollständige Berechnung',
                'javax.faces.ViewState': vs,
            }
            st, b = _polite(op, FORM_URL, data)
            if st != 200:
                _session['op'] = None
                if attempt == 1:
                    raise FetchError('POST form HTTP %s' % st)
                continue
            h = b.decode('utf-8', 'replace')
            if 'out_ekst_beide' in h:
                return b
            _session['op'] = None
        raise FetchError('Calculator did not return out_ekst_beide')

    return cached(ID, key, get, _parse_html, ext='html')
