"""Malawi Revenue Authority (MRA) PAYE Calculator (json-api).
Official endpoint discovered from mra.mw React bundle (chunk 4032.da060313.chunk.js).
Monthly bands on widget (Nov 2026): 0% first MWK 170,000; 30% next 1,400,000; 35% next 8,430,000; 40% excess over 10,000,000.
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
from net import fetch, FetchError

ID = 'MW_paye_calc'
API_URL = 'https://www.mra.mw/admin/api/v1/payecalculator'
API_HEADERS = {
    'access-token': 'cbkjssjtyfu73928393nvjbvdsbshd',
    'Content-Type': 'application/json',
}

META = {
    'id': ID,
    'country': 'MW',
    'tax': 'Pay As You Earn (PAYE)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': 'https://www.mra.mw/paye',
    'kind': 'json-api',
    'currency': 'MWK',
    'headings': {'1100:incomeTax': 'paye_annual (MRA PAYE Calculator)'},
    'families': [{'name': 'employee', 'income_key': 'wages', 'case': {'age': 35}}],
    'range': [500_000, 200_000_000],
    'step': 1000,
    'edges': [2_040_000, 18_840_000, 120_000_000],
}

INPUTS = {
    'option': '"1" (Annually, fixed)',
    'amount': 'wages',
}


def snap(x):
    return int(round(x))


def run(case):
    amt = snap(case['wages'])
    key = {'option': '1', 'amount': amt}

    def get():
        st, b = fetch(API_URL, method='POST', data=json.dumps(key).encode(), headers=API_HEADERS)
        if st != 200:
            raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        d = json.loads(b.decode('utf-8', 'replace'))
        val = float(str(d['paye_annual']).replace(',', ''))
        return {'1100:incomeTax': val}

    return cached(ID, key, get, parse)
