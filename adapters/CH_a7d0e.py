"""Switzerland: ESTV Steuerrechner Erbschafts- und Schenkungssteuer (Canton Ticino, Bellinzona 6500).
Kind json-api (POST JSON to API_calculateManyInheritanceTaxes).
case_kind transfer (OECD 4300).
Computes cantonal inheritance and gift tax in Canton Ticino (TaxGroupID 650000000) for tax year 2026."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'CH_a7d0e'
URL = 'https://swisstaxcalculator.estv.admin.ch/delegate/ost-integration/v1/lg-proxy/operation/c3b67379_ESTV/API_calculateManyInheritanceTaxes'
TAX_GROUP_ID = 650000000  # Bellinzona 6500 (TI)

PTS_INH = [1000, 2000, 5000, 10000, 50000, 100000, 101000, 102000, 105000, 200000, 205000, 500000, 1000000]
PTS_GIFT = [5000, 10000, 10100, 50000, 100000, 200000, 500000]

META = {
    'id': ID,
    'country': 'CH',
    'tax': 'ESTV Erbschafts- und Schenkungssteuer (Canton Ticino, Bellinzona 6500)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': 'https://swisstaxcalculator.estv.admin.ch/',
    'kind': 'json-api',
    'case_kind': 'transfer',
    'currency': 'CHF',
    'headings': {'4300': 'TaxTotal (Imposta di successione e donazione Canton Ticino, CHF)'},
    'range': [10000, 1000000],
    'step': 100000,
    'families': [
        {
            'name': 'inh_child',
            'income_key': 'amount',
            'case': {'kind': 'transfer', 'transfer': 'inheritance', 'relation': 'child', 'asset_kind': 'other', 'date': '2026-06-01', 'region': 'TI', 'record': {'taxCanton': 'TI'}},
            'points': [10000, 100000, 500000],
        },
        {
            'name': 'inh_parent',
            'income_key': 'amount',
            'case': {'kind': 'transfer', 'transfer': 'inheritance', 'relation': 'parent', 'asset_kind': 'other', 'date': '2026-06-01', 'region': 'TI', 'record': {'taxCanton': 'TI'}},
            'points': [10000, 100000, 200000, 500000],
        },
        {
            'name': 'inh_sibling',
            'income_key': 'amount',
            'case': {'kind': 'transfer', 'transfer': 'inheritance', 'relation': 'sibling', 'asset_kind': 'other', 'date': '2026-06-01', 'region': 'TI', 'record': {'taxCanton': 'TI'}},
            'points': PTS_INH,
        },
        {
            'name': 'inh_nieceNephew',
            'income_key': 'amount',
            'case': {'kind': 'transfer', 'transfer': 'inheritance', 'relation': 'nieceNephew', 'asset_kind': 'other', 'date': '2026-06-01', 'region': 'TI', 'record': {'taxCanton': 'TI'}},
            'points': [10000, 100000, 200000, 500000],
        },
        {
            'name': 'inh_unrelated',
            'income_key': 'amount',
            'case': {'kind': 'transfer', 'transfer': 'inheritance', 'relation': 'unrelated', 'asset_kind': 'other', 'date': '2026-06-01', 'region': 'TI', 'record': {'taxCanton': 'TI'}},
            'points': PTS_INH,
        },
        {
            'name': 'gift_unrelated',
            'income_key': 'amount',
            'case': {'kind': 'transfer', 'transfer': 'gift', 'relation': 'unrelated', 'asset_kind': 'other', 'date': '2026-06-01', 'region': 'TI', 'record': {'taxCanton': 'TI'}},
            'points': PTS_GIFT,
        },
        {
            'name': 'gift_sibling',
            'income_key': 'amount',
            'case': {'kind': 'transfer', 'transfer': 'gift', 'relation': 'sibling', 'asset_kind': 'other', 'date': '2026-06-01', 'region': 'TI', 'record': {'taxCanton': 'TI'}},
            'points': PTS_GIFT,
        },
    ],
    'law_keywords': ['Imposta di successione', 'donazione', 'Legge tributaria', 'Canton Ticino'],
}

INPUTS = {
    'TaxYear': '2026',
    'TaxGroupID': '650000000 (Bellinzona 6500, TI)',
    'Donation': 'transfer == gift (False for inheritance)',
    'GroupID / PersonID': 'relation (spouse/child/grandchild/parent/grandparent/sibling/nieceNephew/unrelated)',
    'Amount': 'amount',
}

REL_MAP = {
    'spouse': (1, 1),
    'child': (3, 1),
    'grandchild': (3, 2),
    'parent': (4, 1),
    'grandparent': (5, 1),
    'sibling': (6, 1),
    'nieceNephew': (7, 4),
    'unrelated': (8, 1),
}

def snap(x):
    return int(round(x))

def run(case):
    amt = snap(case.get('amount', 0))
    is_gift = (case.get('transfer') == 'gift')
    rel = case.get('relation', 'unrelated')
    grp_id, per_id = REL_MAP.get(rel, (8, 1))
    key_inputs = {'TaxYear': int(META['tax_year']), 'TaxGroupID': TAX_GROUP_ID, 'Donation': is_gift, 'Amount': amt}
    body = {'SimKey': None, 'TaxYear': int(META['tax_year']), 'TaxGroupID': TAX_GROUP_ID, 'OnlyGroupID': 0, 'OnlyPersonID': 0, 'Donation': is_gift, 'Amount': amt}
    def get():
        st, b = fetch(URL, 'POST', body, {'Content-Type': 'application/json', 'Accept': 'application/json'})
        if st != 200:
            raise FetchError('HTTP %s' % st)
        return b
    def parse(b):
        rows = json.loads(b)['response']
        for r in rows:
            if r.get('GroupID') == grp_id and r.get('PersonID') == per_id:
                return {'4300': float(r['TaxTotal'])}
        raise FetchError(f'Missing GroupID={grp_id} PersonID={per_id} in response')
    return cached(ID, key_inputs, get, parse)
