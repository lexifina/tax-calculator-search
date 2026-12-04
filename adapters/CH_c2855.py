"""Switzerland: ESTV Steuerrechner Erbschafts- und Schenkungssteuer (Kanton Thurgau, Frauenfeld 8500).
Kind json-api (POST JSON to API_calculateManyInheritanceTaxes).
case_kind transfer (OECD 4300).
Computes cantonal inheritance and gift tax in Canton Thurgau (TaxGroupID 850000000, BfsID 4566) for tax year 2026."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'CH_c2855'
URL = 'https://swisstaxcalculator.estv.admin.ch/delegate/ost-integration/v1/lg-proxy/operation/c3b67379_ESTV/API_calculateManyInheritanceTaxes'
TAX_GROUP_ID = 850000000  # Frauenfeld 8500 (TG, BfsID 4566)

PTS = [2000, 4000, 5000, 10000, 20000, 30000, 50000, 100000, 200000, 500000]

META = {
    'id': ID,
    'country': 'CH',
    'tax': 'ESTV Erbschafts- und Schenkungssteuer (Kanton Thurgau, Frauenfeld 8500)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': 'https://swisstaxcalculator.estv.admin.ch/',
    'kind': 'json-api',
    'case_kind': 'transfer',
    'currency': 'CHF',
    'headings': {'4300': 'TaxTotal (Erbschafts- und Schenkungssteuer Kanton Thurgau, CHF)'},
    'range': [2000, 500000],
    'step': 50000,
    'families': [
        {
            'name': 'inh_child',
            'income_key': 'amount',
            'case': {'kind': 'transfer', 'transfer': 'inheritance', 'relation': 'child', 'asset_kind': 'other', 'date': '2026-06-01', 'region': 'TG'},
            'points': [10000, 100000, 500000],
        },
        {
            'name': 'inh_parent',
            'income_key': 'amount',
            'case': {'kind': 'transfer', 'transfer': 'inheritance', 'relation': 'parent', 'asset_kind': 'other', 'date': '2026-06-01', 'region': 'TG'},
            'points': PTS,
        },
        {
            'name': 'inh_sibling',
            'income_key': 'amount',
            'case': {'kind': 'transfer', 'transfer': 'inheritance', 'relation': 'sibling', 'asset_kind': 'other', 'date': '2026-06-01', 'region': 'TG'},
            'points': PTS,
        },
        {
            'name': 'inh_nieceNephew',
            'income_key': 'amount',
            'case': {'kind': 'transfer', 'transfer': 'inheritance', 'relation': 'nieceNephew', 'asset_kind': 'other', 'date': '2026-06-01', 'region': 'TG'},
            'points': PTS,
        },
        {
            'name': 'inh_unrelated',
            'income_key': 'amount',
            'case': {'kind': 'transfer', 'transfer': 'inheritance', 'relation': 'unrelated', 'asset_kind': 'other', 'date': '2026-06-01', 'region': 'TG'},
            'points': PTS,
        },
        {
            'name': 'gift_unrelated',
            'income_key': 'amount',
            'case': {'kind': 'transfer', 'transfer': 'gift', 'relation': 'unrelated', 'asset_kind': 'other', 'date': '2026-06-01', 'region': 'TG'},
            'points': [4000, 10000, 50000, 100000, 500000],
        },
    ],
    'edges': [4000, 20000, 50000, 100000],
    'law_urls': [],
    'law_keywords': ['Erbschaftssteuer', 'Schenkungssteuer', 'Thurgau', 'Steuertarif'],
}

INPUTS = {
    'TaxYear': '2026 (transfer date year)',
    'TaxGroupID': '850000000 (Frauenfeld 8500, Canton TG)',
    'Donation': 'transfer == gift (False for inheritance)',
    'GroupID / PersonID': 'relation (spouse/child/grandchild/parent/grandparent/sibling/nieceNephew/unrelated)',
    'Amount': 'amount (transfers[].amount)',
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
    key_inputs = {
        'TaxYear': int(META['tax_year']),
        'TaxGroupID': TAX_GROUP_ID,
        'Donation': is_gift,
        'Amount': amt,
    }
    body = {
        'SimKey': None,
        'TaxYear': int(META['tax_year']),
        'TaxGroupID': TAX_GROUP_ID,
        'OnlyGroupID': 0,
        'OnlyPersonID': 0,
        'Donation': is_gift,
        'Amount': amt,
    }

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
