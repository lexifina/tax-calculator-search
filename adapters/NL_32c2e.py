"""Netherlands: Belastingdienst Hulpmiddel Erfbelasting berekenen (2026).
Kind js-table (fetches official erfbelasting.js and evaluates its 2026 schedule).
case_kind transfer (OECD 4300)."""
import json, math, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import RAW
from net import fetch, FetchError, NONET

ID = 'NL_32c2e'
URL = 'https://www.belastingdienst.nl/wps/wcm/connect/nl/erfbelasting/content/hulpmiddel-erfbelasting-berekenen'
JS_URL = 'https://www.belastingdienst.nl/common/js/iah/erfbelasting.js'

META = {
    'id': ID,
    'country': 'NL',
    'tax': 'Belastingdienst Erfbelasting (2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'js-app',
    'case_kind': 'transfer',
    'currency': 'EUR',
    'headings': {'4300': 'Erfbelasting (Belastingdienst calculator, EUR)'},
    'families': [
        {
            'name': 'child',
            'income_key': 'amount',
            'case': {'kind': 'transfer', 'transfer': 'inheritance', 'relation': 'child', 'asset_kind': 'other', 'date': '2026-06-01'},
            'range': [10000, 500000],
            'step': 1000,
        },
        {
            'name': 'spouse',
            'income_key': 'amount',
            'case': {'kind': 'transfer', 'transfer': 'inheritance', 'relation': 'spouse', 'asset_kind': 'other', 'date': '2026-06-01'},
            'range': [500000, 1500000],
            'step': 1000,
        },
        {
            'name': 'grandchild',
            'income_key': 'amount',
            'case': {'kind': 'transfer', 'transfer': 'inheritance', 'relation': 'grandchild', 'asset_kind': 'other', 'date': '2026-06-01'},
            'range': [10000, 500000],
            'step': 1000,
        },
        {
            'name': 'parent',
            'income_key': 'amount',
            'case': {'kind': 'transfer', 'transfer': 'inheritance', 'relation': 'parent', 'asset_kind': 'other', 'date': '2026-06-01'},
            'range': [10000, 500000],
            'step': 1000,
        },
        {
            'name': 'sibling',
            'income_key': 'amount',
            'case': {'kind': 'transfer', 'transfer': 'inheritance', 'relation': 'sibling', 'asset_kind': 'other', 'date': '2026-06-01'},
            'range': [10000, 500000],
            'step': 1000,
        },
        {
            'name': 'unrelated',
            'income_key': 'amount',
            'case': {'kind': 'transfer', 'transfer': 'inheritance', 'relation': 'unrelated', 'asset_kind': 'other', 'date': '2026-06-01'},
            'range': [10000, 500000],
            'step': 1000,
        },
    ],
    'range': [10000, 1500000],
    'step': 1000,
    'edges': [2769, 26230, 62110, 161438, 184899, 220779, 828035, 986704],
    'law_urls': ['https://wetten.overheid.nl/BWBR0002226/'],
    'law_keywords': ['Successiewet 1956', 'erfbelasting', 'vrijstelling', 'tarief'],
}

INPUTS = {
    'v_periode': '2026 (transfer date year)',
    'v_bedrag_verkrijging': 'amount (transfers[].amount)',
    'v_relatie': 'relation (spouse->Echtgenoot, child->Kind / Pleegkind / Stiefkind, grandchild->Kleinkind, parent->Ouder, sibling->Broer / zus, unrelated->Anders)',
    'v_vrij_van_recht': '"nee" (standard inheritance tax borne by recipient)',
}

REL_MAP = {
    'spouse': 'Echtgenoot',
    'child': 'Kind / Pleegkind / Stiefkind',
    'grandchild': 'Kleinkind',
    'parent': 'Ouder',
    'sibling': 'Broer / zus',
    'unrelated': 'Anders',
}

_PARSED = None


def _load_js_tables():
    global _PARSED
    if _PARSED is not None:
        return _PARSED
    d = '%s/%s' % (RAW, ID)
    os.makedirs(d, exist_ok=True)
    p = '%s/erfbelasting.js' % d
    maxage = float(os.environ.get('CALC_MAX_AGE_DAYS', '30')) * 86400
    if os.path.exists(p) and not (time.time() - os.path.getmtime(p) > maxage and not NONET):
        txt = open(p, 'r', encoding='utf-8').read()
    else:
        st, b = fetch(JS_URL, 'GET')
        if st != 200:
            raise FetchError('HTTP %s' % st)
        txt = b.decode('utf-8', 'replace') if isinstance(b, bytes) else b
        tmp = p + '.tmp'
        open(tmp, 'w', encoding='utf-8').write(txt)
        os.replace(tmp, p)

    m_ver = re.search(r'sVersie:"([^"]+)"', txt)
    ver = m_ver.group(1) if m_ver else 'unknown'

    m_rel = re.search(r'tabelRelaties_2026=(\[\[.*?\]\])', txt)
    if not m_rel:
        raise FetchError('tabelRelaties_2026 not found in erfbelasting.js')
    rel_raw = m_rel.group(1).replace('!0', 'true').replace('!1', 'false')
    rel_rows = json.loads(rel_raw)
    rel_exempt = {r[1]: int(r[3]) for r in rel_rows}

    m_sch = re.search(r'tabelSchijven=\{.*?2026:(\[\[.*?\]\])\}', txt)
    if not m_sch:
        raise FetchError('tabelSchijven 2026 not found in erfbelasting.js')
    schijven = json.loads(m_sch.group(1))
    _PARSED = (ver, rel_exempt, schijven)
    return _PARSED


def _tariefgroep(rel_nl):
    if rel_nl in ('Echtgenoot', 'Geregistreerde partner', 'Samenwonende partner',
                  'Ex-partner', 'Kind / Pleegkind / Stiefkind', 'Invalide kind'):
        return 1
    if rel_nl in ('Kleinkind', 'Achterkleinkind', 'Kind van pleegkind'):
        return 2
    return 3


def snap(x):
    return int(round(x))


def run(case):
    amt = snap(case.get('amount', 0))
    rel = case.get('relation', 'unrelated')
    rel_nl = REL_MAP.get(rel, 'Anders')
    key_inputs = {
        'v_periode': 2026,
        'v_relatie': rel_nl,
        'v_bedrag_verkrijging': amt,
        'v_vrij_van_recht': 'nee',
    }

    def get():
        ver, rel_exempt, schijven = _load_js_tables()
        if rel_nl not in rel_exempt:
            raise FetchError('Relation %s missing from tabelRelaties_2026' % rel_nl)
        vrijstelling = rel_exempt[rel_nl]
        groep = _tariefgroep(rel_nl)
        taxable = max(amt - vrijstelling, 0)
        row = schijven[0]
        for s in schijven:
            if taxable >= s[0]:
                row = s
        if groep == 1:
            offset, pct = row[2], row[3] / 100.0
        elif groep == 2:
            offset, pct = row[4], row[5] / 100.0
        else:
            offset, pct = row[6], row[7] / 100.0
        grens = schijven[0][1]
        if amt <= vrijstelling:
            tax = 0
        elif amt - vrijstelling >= grens:
            tax = math.floor((amt - vrijstelling - grens + 1) * pct + offset)
        else:
            tax = math.floor((amt - vrijstelling) * pct)
        rec = {
            'source_js': JS_URL,
            'sVersie': ver,
            'inputs': key_inputs,
            'vrijstelling': vrijstelling,
            'tariefgroep': groep,
            'grensbedrag': grens,
            'offset_bedrag': offset,
            'percentage': pct,
            'v_belasting': tax,
        }
        return json.dumps(rec).encode('utf-8')

    def parse(b):
        rec = json.loads(b)
        return {'4300': float(rec['v_belasting'])}

    return cached(ID, key_inputs, get, parse)
