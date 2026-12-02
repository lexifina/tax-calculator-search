"""Germany: BMF Einkommensteuer-Tarifbelastung calculator (§ 32a EStG + Solidaritätszuschlag), year 2026.
Form endpoint: https://www.bmf-steuerrechner.de/ekst/eingabeformekst.xhtml (linked from index.xhtml?st=st-ekst-tb).
Kind html-form (JSF session cookie + ViewState)."""
import os, sys, re, fcntl, socket, urllib.request, urllib.parse, urllib.error, http.cookiejar

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from net import FetchError, Refused

ID = 'DE_bmfest'
FORM_URL = 'https://www.bmf-steuerrechner.de/ekst/eingabeformekst.xhtml'
HOST = net.host_of(FORM_URL)

META = {
    'id': ID,
    'country': 'DE',
    'tax': 'BMF Einkommensteuer Tarifbelastung (para 32a EStG)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': 'https://www.bmf-steuerrechner.de/index.xhtml?st=st-ekst-tb',
    'kind': 'html-form',
    'currency': 'EUR',
    'headings': {
        '1100': 'Einkommensteuer + Solidaritätszuschlag (Summe, BMF Tarifbelastung 2026, EUR)',
    },
    'families': [
        {'name': 'single', 'income_key': 'selfEmployment', 'case': {'age': 40, 'married': False}},
        {'name': 'married', 'income_key': 'selfEmployment', 'case': {'age': 40, 'married': True, 'spouse': {'age': 40, 'wages': 0}}},
    ],
    'range': [10000, 350000],
    'step': 1,
    'edges': [12348, 17799, 69878, 277825],
    'law_urls': ['https://www.gesetze-im-internet.de/estg/__32a.html'],
    'law_keywords': ['Einkommensteuer', 'Tarifbelastung', 'Grundfreibetrag', 'Splittingtarif', 'Solidaritätszuschlag'],
}

INPUTS = {
    'bmf_form_ekst:ekst_zve (zu versteuerndes Einkommen, EUR)': 'max(0, selfEmployment - (72 if married else 36)) (§ 10c EStG Sonderausgaben-Pauschbetrag subtracted)',
    'bmf_form_ekst:ekst_pv (Persönliche Verhältnisse)': 'married (false=alleinstehend, true=verheiratet/verpartnert)',
    'bmf_form_ekst:ekst_bj (Berechnungsjahr)': '2026 (fixed)',
}

_session = {'op': None, 'vs': None}


def snap(x):
    return max(0, int(round(x)))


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
        body = urllib.parse.urlencode(data).encode()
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
    m = re.search(r'<form id="bmf_form_ekst".*?name="javax\.faces\.ViewState"[^>]*value="([^"]+)"', html, re.S)
    return m.group(1) if m else None


def _init_session():
    cj = http.cookiejar.CookieJar()
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    st, b = _polite(op, FORM_URL)
    if st != 200:
        raise FetchError('GET form HTTP %s' % st)
    vs = _extract_vs(b.decode('utf-8', 'replace'))
    if not vs:
        raise FetchError('Could not extract javax.faces.ViewState')
    _session['op'] = op
    _session['vs'] = vs


def _parse_de_num(s):
    s = re.sub(r'[^0-9,.-]', '', s).replace('.', '').replace(',', '.')
    return float(s)


def _parse_html(b):
    h = b.decode('utf-8', 'replace')
    m_est = re.search(r'headers="ekst_best_table_r_ekst\s+ekst_best_table_betrag"[^>]*>([^<]+)<', h)
    m_soli = re.search(r'headers="ekst_best_table_soli\s+ekst_best_table_betrag"[^>]*>([^<]+)<', h)
    if not m_est:
        raise FetchError('Result table missing in response')
    est = _parse_de_num(m_est.group(1))
    soli = _parse_de_num(m_soli.group(1)) if m_soli else 0.0
    return {'1100': round(est + soli, 2)}


def run(case):
    amt = snap(case.get('selfEmployment', case.get('wages', 0)))
    married = bool(case.get('married', False))
    zve = max(0, amt - (72 if married else 36))
    yr = META['tax_year']
    key = {'year': yr, 'zve': zve, 'married': married}

    def get():
        for attempt in range(2):
            if _session['op'] is None or not _session['vs']:
                _init_session()
            data = {
                'bmf_form_ekst': 'bmf_form_ekst',
                'bmf_form_ekst:ekst_zve': '%d,00' % zve,
                'bmf_form_ekst:ekst_pv': 'true' if married else 'false',
                'bmf_form_ekst:ekst_bj': yr,
                'bmf_form_ekst:income_ekst': 'Berechnen',
                'javax.faces.ViewState': _session['vs'],
            }
            st, b = _polite(_session['op'], FORM_URL, data)
            if st != 200:
                _session['op'] = None
                _session['vs'] = None
                if attempt == 1:
                    raise FetchError('POST HTTP %s' % st)
                continue
            h = b.decode('utf-8', 'replace')
            if 'ekst_best_table_r_ekst' in h:
                vs2 = _extract_vs(h)
                if vs2:
                    _session['vs'] = vs2
                else:
                    _session['vs'] = None
                return b
            _session['op'] = None
            _session['vs'] = None
        raise FetchError('Calculator did not return result table after retry')

    return cached(ID, key, get, _parse_html, ext='html')
