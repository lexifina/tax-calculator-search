"""Austria: BMF Brutto-Netto-Rechner 2026 (served by onlinerechner.haude.at), json endpoint. Kind json-api.
Employee (Angestellter) and pensioner (Pensionist) families; 14 payments a year; Vienna; no children, no commuter allowance."""
import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _base import cached
from net import fetch, FetchError

ID = 'AT_3c32a'
GUID = '1219732C-7B65-4E00-9EDA-A1C9543FA890'
META = {
    'id': ID,
    'country': 'AT',
    'tax': 'Lohnsteuer and employee social insurance (BMF Brutto-Netto-Rechner 2026, employee and pensioner KV)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': 'https://onlinerechner.haude.at/BMF-Brutto-Netto-Rechner/',
    'kind': 'json-api',
    'currency': 'EUR',
    'headings': {
        '1100': 'Lohnsteuer_DN.Jahr',
        '2100': 'Sozialversicherung_DN.Jahr',
    },
    'families': [
        {'name': 'employee', 'income_key': 'wages', 'case': {'age': 40}},
        {'name': 'pension', 'income_key': 'pension', 'case': {'age': 67}},
    ],
    'range': [14000, 400000],
    'step': 14,
    'edges': [],
    'law_urls': ['https://www.ris.bka.gv.at/GeltendeFassung.wxe?Abfrage=Bundesnormen&Gesetzesnummer=10004570'],
    'law_keywords': ['Lohnsteuer', 'Höchstbeitragsgrundlage', 'Sonderzahlung', 'Pensionist'],
}
INPUTS = {
    'brutto (monatlich, 14 Zahlungen)': 'wages / 14 (family employee) | pension / 14 (family pension)',
    'Beitragsgruppe': 'Angestellter | Pensionist (from the family)',
    'Bundesland': 'wien (fixed)',
    'Kinder, Pendlerpauschale, AVAB': 'not mapped (zero)',
}


def snap(x):
    return int(round(x / 14.0)) * 14


def run(case):
    amt = case['pension'] if case.get('pension') else case['wages']
    grp = 'Pensionist' if case.get('pension') else 'Angestellter'
    m = int(round(amt / 14.0))
    key = {'year': META['tax_year'], 'monthly': m, 'group': grp, 'land': 'wien'}
    url = (
        'https://onlinerechner.haude.at/haude/brutto-netto-rechner-2013/json/'
        '%s/%d/brutto/monatlich/0/0/%s/0/false/0/0/wien/keine/0/true/false/true/%s/0/0/false/0'
        % (META['tax_year'], m, grp, GUID)
    )

    def get():
        st, b = fetch(url)
        if st != 200:
            raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        d = json.loads(b)
        return {
            '1100': float(d['Lohnsteuer_DN']['Jahr']),
            '2100': float(d['Sozialversicherung_DN']['Jahr']),
        }

    return cached(ID, key, get, parse)
