"""Switzerland: Kanton Luzern Erbschaftssteuer-Kalkulator.
case_kind transfer (4300).
Official calculator of the Dienststelle Steuern des Kantons Luzern.
Computes cantonal and municipal inheritance tax based on relationship and taxable inheritance."""
import os, sys, re, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'CH_steuernerbschafts_2026'
URL = 'https://steuern.lu.ch/steuererklaerung/kalkulatoren/kalkulatoren_natuerliche_personen/erbschaftssteuer'

META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Kanton Luzern Erbschaftssteuer',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'html-form',
    'case_kind': 'transfer',
    'currency': 'CHF',
    'headings': {'4300': 'Total Erbschaftssteuern (CHF)'},
    'range': [10000, 500000], 'step': 10000, 'edges': [],
    'families': [
        {
            'name': 'sibling',
            'income_key': 'amount',
            'case': {
                'kind': 'transfer',
                'transfer': 'inheritance',
                'relation': 'sibling',
                'asset_kind': 'other',
                'date': '2026-06-01',
                'region': 'LU',
                'record': {'taxCanton': 'LU'},
            },
            'range': [10000, 500000],
            'step': 10000,
        },
        {
            'name': 'unrelated',
            'income_key': 'amount',
            'case': {
                'kind': 'transfer',
                'transfer': 'inheritance',
                'relation': 'unrelated',
                'asset_kind': 'other',
                'date': '2026-06-01',
                'region': 'LU',
                'record': {'taxCanton': 'LU'},
            },
            'range': [10000, 500000],
            'step': 10000,
        },
    ],
}

INPUTS = {
    'maincontent_2$ddlGemeinde': 'Luzern (default)',
    'maincontent_2$ddlJahr': '25 (2026)',
    'maincontent_2$txtGeerbterBetrag': 'amount (transfers[].amount)',
    'maincontent_2$ddlVerhaeltnis': 'relation: child->1, sibling->3, parent->4, nieceNephew->5, unrelated->14',
}

REL_MAP = {
    'child': '1',
    'grandchild': '1',
    'sibling': '3',
    'parent': '4',
    'nieceNephew': '5',
    'grandparent': '7',
    'otherRelative': '10',
    'unrelated': '14',
}

_STATE = None

def _get_state():
    global _STATE
    if _STATE is not None:
        return _STATE
    page_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', ID, 'page.html')
    if os.path.exists(page_path):
        with open(page_path, 'r', encoding='utf-8', errors='ignore') as f:
            txt = f.read()
    else:
        st, b = fetch(URL)
        txt = b.decode('utf-8', errors='ignore')

    def get_val(name, t):
        m = re.search(r'name=["\']' + re.escape(name) + r'["\'][^>]*value=["\']([^"\']*)["\']', t)
        if not m:
            m = re.search(r'value=["\']([^"\']*)["\'][^>]*name=["\']' + re.escape(name) + r'["\']', t)
        return m.group(1) if m else ''

    _STATE = {
        '__VIEWSTATE': get_val('__VIEWSTATE', txt),
        '__VIEWSTATEGENERATOR': get_val('__VIEWSTATEGENERATOR', txt),
        '__EVENTVALIDATION': get_val('__EVENTVALIDATION', txt),
    }
    return _STATE


def snap(x):
    return int(round(x))


def run(case):
    amt = snap(case.get('amount', 0))
    rel = case.get('relation', 'unrelated')
    rel_code = REL_MAP.get(rel, '14')
    gemeinde = case.get('gemeinde', 'Luzern')

    key_inputs = {
        'gemeinde': gemeinde,
        'jahr': '25',
        'amount': amt,
        'rel': rel_code,
    }

    def fetch_fn():
        st = _get_state()
        data = {
            '__EVENTTARGET': '',
            '__EVENTARGUMENT': '',
            '__LASTFOCUS': '',
            '__VIEWSTATE': st['__VIEWSTATE'],
            '__VIEWSTATEGENERATOR': st['__VIEWSTATEGENERATOR'],
            '__EVENTVALIDATION': st['__EVENTVALIDATION'],
            'maincontent_2$ddlGemeinde': gemeinde,
            'maincontent_2$ddlJahr': '25',
            'maincontent_2$txtGeerbterBetrag': str(amt),
            'maincontent_2$ddlVerhaeltnis': rel_code,
            'maincontent_2$btnSubmit': 'Berechnen',
            'maincontent_2$txtSteuern': '',
            'maincontent_2$txtName2': '',
        }
        status, body = fetch(URL, method='POST', data=data)
        if status != 200:
            raise FetchError(f"HTTP {status} from {URL}")
        return body

    def parse_fn(body):
        txt = body.decode('utf-8', errors='ignore')
        m = re.search(r'name=["\']maincontent_2\$txtSteuern["\'][^>]*value=["\']([^"\']*)["\']', txt)
        if not m:
            m = re.search(r'value=["\']([^"\']*)["\'][^>]*name=["\']maincontent_2\$txtSteuern["\']', txt)
        if not m:
            m = re.search(r'id=["\']maincontent_2_txtSteuern["\'][^>]*value=["\']([^"\']*)["\']', txt)
        if not m:
            m = re.search(r'value=["\']([^"\']*)["\'][^>]*id=["\']maincontent_2_txtSteuern["\']', txt)
        if not m:
            raise FetchError("txtSteuern not found in response")
        val_str = html.unescape(m.group(1)).replace("'", "").replace(" ", "").strip()
        tax = float(val_str)
        return {'4300': tax}

    return cached(ID, key_inputs, fetch_fn, parse_fn, ext='html')
