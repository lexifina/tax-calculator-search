"""Finland: Verohallinto Arvonlisäverolaskuri (VAT Calculator).
case_kind supply (OECD 5111).
Official VAT calculation API for Finnish sales tax under Arvonlisäverolaki (1501/1993) 84 § (25.5 % standard rate)."""
import os, sys, json, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'FI_veroarvonlisc'
URL = 'https://www.vero.fi/api/calculate/vat'
META = {
    'id': ID,
    'country': 'FI',
    'tax': 'Finland Verohallinto Arvonlisäverolaskuri (VAT Calculator)',
    'tax_year': '2025',
    'model_year': 2025,
    'url': 'https://www.vero.fi/yritykset-ja-yhteisot/verot-ja-maksut/arvonlisaverotus/arvonlis%C3%A4verolaskuri/',
    'kind': 'json-api',
    'case_kind': 'supply',
    'currency': 'EUR',
    'headings': {'5111': 'Arvonlisävero (taxAmount), EUR'},
    'families': [
        {'name': 'sale', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other', 'flags': {'consumptionTaxRegistered': True}}},
    ],
    'range': [100, 5000000],
    'step': 1000,
    'edges': [],
    'law_urls': ['https://www.finlex.fi/fi/laki/ajantasa/1993/19931501'],
    'law_keywords': ['Arvonlisäverolaki', '84 §', 'arvonlisävero', '25,5 %']
}
INPUTS = {
    'taxFreePrice': 'net (sales[].net)',
    'taxRate': '25,5 (standard VAT rate under AVL 84 §)',
}


def snap(x):
    return int(round(x))


def run(case):
    net_val = snap(case.get('net', 0))
    params = {
        'taxFreePrice': str(net_val),
        'taxRate': '25,5',
    }
    query_str = urllib.parse.urlencode(params)
    full_url = f'{URL}?{query_str}'

    def get():
        st, b = fetch(full_url, 'GET')
        if st != 200:
            raise FetchError(f'HTTP {st}')
        return b

    def parse(b):
        d_ = json.loads(b)
        if 'taxAmount' not in d_ or d_['taxAmount'] is None:
            raise FetchError(f'calculator missing taxAmount: {str(b)[:120]}')
        return {'5111': float(d_['taxAmount'])}

    return cached(ID, params, get, parse)
