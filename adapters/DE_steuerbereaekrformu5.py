"""Germany (Bavaria): Alterseinkünfte-Rechner 2022 für Alleinstehende (Bayerisches Landesamt für Steuern).
Kind html-form (POST aekr_ergebnis1.asp)."""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from net import fetch, FetchError

ID = 'DE_steuerbereaekrformu5'
URL = 'https://www.steuerberechnung.bayern.de/Alterseinkuenfte-Rechner/2022/aekr_formular.asp?VLG=1'
POST_URL = 'https://www.steuerberechnung.bayern.de/Alterseinkuenfte-Rechner/2022/aekr_ergebnis1.asp'

META = {
    'id': ID,
    'country': 'DE',
    'tax': 'personal income tax',
    'tax_year': '2022',
    'model_year': 2022,
    'url': URL,
    'kind': 'html-form',
    'currency': 'EUR',
    'headings': {
        '1100': 'Einkommensteuer (Bayerisches Landesamt für Steuern 2022, EUR)',
    },
    'families': [
        {'name': 'single_pension', 'income_key': 'pension', 'case': {'age': 67}},
        {'name': 'single_wage', 'income_key': 'wages', 'case': {'age': 40}},
    ],
    'range': [5000, 150000],
    'step': 100,
    'edges': [10347, 14926, 58596],
    'law_urls': ['https://www.gesetze-im-internet.de/estg/__32a.html'],
    'law_keywords': ['Einkommensteuer', 'Alterseinkünfte', 'Grundfreibetrag'],
}

INPUTS = {
    'txtRENTE1': 'pension (Jahresbruttobetrag 2022 in Euro)',
    'txtNA1': 'wages (Bruttolohn im Jahr 2022 in Euro)',
    'selRENTENBEGINN1': 'constant 2022',
    'hidJAHR': 'constant 2022',
}


def snap(x):
    return int(round(x))


def run(case):
    pension = int(round(case.get('pension', 0)))
    wages = int(round(case.get('wages', 0)))
    form = {
        'hidJAHR': '2022',
        'txtRENTE1': str(pension) if pension > 0 else '0',
        'selRENTENBEGINN1': '2022',
        'selPERTRAGSANTEIL1': '0',
        'selALERTRAGSANTEIL1': '999',
        'selVBEZMONATE1': '12',
        'selVBEZJAHR1': '2022',
        'txtNA1': str(wages) if wages > 0 else '',
        'btnBerechnen': 'Berechnen',
    }

    def get():
        st, b = fetch(POST_URL, 'POST', form)
        if st != 200:
            raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        html = b.decode('latin1', errors='replace')
        m = re.search(r'Einkommensteuer:\s*([\d\.\,]+)\s*Euro', html)
        if not m:
            raise FetchError('Cannot find Einkommensteuer in response')
        val = float(m.group(1).replace('.', '').replace(',', ''))
        return {'1100': val}

    return cached(ID, {'form': form}, get, parse)
