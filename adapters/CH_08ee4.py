"""Switzerland: Kantonales Steueramt Zürich — Steuerrechner Erbschafts- und Schenkungssteuer.
Kind json-api (POST JSON to webcalc.services.zh.ch/ZH-Web-Calculators/calculators/INHERITANCE/calculate).
case_kind transfer (OECD 4300).
Computes Canton Zürich inheritance and gift tax (ESchG ZH) for tax year 2026."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'CH_08ee4'
URL = 'https://webcalc.services.zh.ch/ZH-Web-Calculators/calculators/INHERITANCE/calculate'

PTS = [2500, 5000, 5001, 10000, 15000, 20000, 50000, 100000, 200000, 250000, 500000]

META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Kanton Zürich Erbschafts- und Schenkungssteuer (webcalc.services.zh.ch)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': 'https://www.zh.ch/de/steuern-finanzen/steuern/steuern-natuerliche-personen/steuererklaerung-natuerliche-personen/steuerrechner.html',
    'kind': 'json-api',
    'case_kind': 'transfer',
    'currency': 'CHF',
    'headings': {'4300': 'totalTax (Erbschafts- und Schenkungssteuer Kanton Zürich, CHF)'},
    'range': [2500, 500000],
    'step': 50000,
    'families': [
        {
            'name': 'parent',
            'income_key': 'amount',
            'case': {'kind': 'transfer', 'transfer': 'inheritance', 'relation': 'parent', 'asset_kind': 'other', 'date': '2026-06-01', 'region': 'ZH'},
            'points': [50000, 150000, 200000, 250000, 500000],
        },
        {
            'name': 'grandparent',
            'income_key': 'amount',
            'case': {'kind': 'transfer', 'transfer': 'inheritance', 'relation': 'grandparent', 'asset_kind': 'other', 'date': '2026-06-01', 'region': 'ZH'},
            'points': [10000, 15000, 20000, 50000, 100000, 500000],
        },
        {
            'name': 'sibling',
            'income_key': 'amount',
            'case': {'kind': 'transfer', 'transfer': 'inheritance', 'relation': 'sibling', 'asset_kind': 'other', 'date': '2026-06-01', 'region': 'ZH'},
            'points': PTS,
        },
        {
            'name': 'nieceNephew',
            'income_key': 'amount',
            'case': {'kind': 'transfer', 'transfer': 'inheritance', 'relation': 'nieceNephew', 'asset_kind': 'other', 'date': '2026-06-01', 'region': 'ZH'},
            'points': PTS,
        },
        {
            'name': 'unrelated',
            'income_key': 'amount',
            'case': {'kind': 'transfer', 'transfer': 'inheritance', 'relation': 'unrelated', 'asset_kind': 'other', 'date': '2026-06-01', 'region': 'ZH'},
            'points': PTS,
        },
    ],
    'edges': [5000, 5001, 15000, 200000],
    'law_urls': [],
    'law_keywords': ['Erbschaftssteuer', 'Schenkungssteuer', 'ESchG', 'Zürich'],
}

INPUTS = {
    'inheritanceAmount': 'amount (transfers[].amount, integer CHF)',
    'taxFreeAmount': 'statutory allowance by relation (PARENT=200k, BRODER=15k, NO_ALLOWANCE=0)',
    'kinshipDegree': 'statutory multiplier by relation (PARENTS 100%, GRANDPARENTS 200%, BROTHERS_AND_SISTERS 300%, UNCLE 500%, ENTITLED_TO_INHERIT 600%)',
}

REL_MAP = {
    'parent': ('PARENT', 'PARENTS'),
    'grandparent': ('BRODER', 'GRANDPARENTS'),
    'sibling': ('BRODER', 'BROTHERS_AND_SISTERS'),
    'nieceNephew': ('NO_ALLOWANCE', 'UNCLE'),
    'unrelated': ('NO_ALLOWANCE', 'ENTITLED_TO_INHERIT'),
}


def snap(x):
    return int(round(x))


def run(case):
    amt = snap(case.get('amount', 0))
    rel = case.get('relation', 'unrelated')
    tfa, kd = REL_MAP.get(rel, ('NO_ALLOWANCE', 'ENTITLED_TO_INHERIT'))
    body = {
        'inheritanceAmount': str(amt),
        'taxFreeAmount': tfa,
        'kinshipDegree': kd,
    }

    def get():
        st, b = fetch(URL, 'POST', body, {'Content-Type': 'application/json', 'Accept': 'application/json'})
        if st != 200:
            raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        d = json.loads(b)
        tot = d.get('totalTax') or {}
        if 'value' not in tot or tot['value'] is None:
            raise FetchError('Missing totalTax.value in response')
        return {'4300': float(tot['value'])}

    return cached(ID, body, get, parse)
