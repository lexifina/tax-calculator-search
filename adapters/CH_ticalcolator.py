"""Switzerland (Canton Ticino): Imposta alla fonte online calculator (Calcolatori d'imposta alla fonte).
Form URL: https://www4.ti.ch/dfe/dc/sportello/calcolatori-dimposta/iaf2024
Heading 1100: Withholding tax on employment income (Imposta alla fonte cantonale, comunale e federale).
"""
import os, sys, re, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'CH_ticalcolator'
URL = 'https://www4.ti.ch/dfe/dc/sportello/calcolatori-dimposta/iaf2024'

META = {
    'id': ID,
    'country': 'CH',
    'tax': "Ticino imposta alla fonte (Calcolatori d'imposta alla fonte)",
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'html-form',
    'currency': 'CHF',
    'url': URL,
    'headings': {'1100': "Imposta alla fonte dovuta"},
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'TI'}}},
        {'name': 'married_0c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [], 'household': {'region': 'TI'}}},
        {'name': 'married_1c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [10], 'household': {'region': 'TI'}}},
        {'name': 'married_2c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [10, 8], 'household': {'region': 'TI'}}},
        {'name': 'single_parent_1c', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [10], 'household': {'region': 'TI'}}},
    ],
    'range': [600, 240000],
    'step': 600,
    'edges': [14400, 21600, 32400],
    'law_urls': [
        'https://m3.ti.ch/CAN/RLegis/versionepdf.php?id=3775',
        'https://www.fedlex.admin.ch/eli/cc/1991/1184_1184_1184/it',
    ],
    'law_keywords': ["Legge tributaria", "LT", "Imposta alla fonte", "LIFD"],
}

INPUTS = {
    'reddito': 'wages',
    'statoCivile': 'married',
    'figli': 'children',
}


def snap(x):
    return int(round(x))


def run(case):
    amt = int(round(case.get('wages', 0)))
    if amt <= 0:
        return {'outputs': {'1100': 0.0}, 'raw_file': None}

    married = case.get('married', False)
    children = case.get('children', [])
    n_kids = min(len(children), 9)

    stato_civile = '6' if married else '1'
    coniuge_lavora = '1'

    form = {
        'tx_tichdfecalcolatori_iaf[disclaimer]': 'on',
        'anno': '2026',
        'attivitaDipendenteCome': '2',
        'statoCivile': stato_civile,
        'figli': str(n_kids),
        'coniugeLavora': coniuge_lavora,
        'contribuenteConRedditoAnnuoMaggiore': '1',
        'reddito': str(amt),
    }

    def get():
        st, b = fetch(URL, method='POST', data=form)
        if st != 200:
            raise FetchError(f'HTTP {st}')
        return b

    def parse(b):
        text = b.decode('utf-8', errors='replace')
        m = re.search(r'name=\"imposta\"\s+value=\"([^\"]+)\"', text)
        if not m:
            raise FetchError('imposta field not found in response')
        val_str = html.unescape(m.group(1)).replace("'", "").replace(' ', '')
        return {'1100': float(val_str)}

    return cached(ID, {'form': form}, get, parse)
