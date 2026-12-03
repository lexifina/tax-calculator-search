"""Switzerland (Valais / VS): Valais taux d'impôt cantonaux 2026 (Indice 173, impôt cantonal simple).
URL: https://www.vs.ch/documents/d/scc/taux-d-impot-2026_173-_nouv_tranches
Fixed-point adapter. Source saved once: raw/CH_vstauxdimp/source.txt.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_vstauxdimp'
HEAD = '1100:Impôt cantonal simple (Valais)'
URL = 'https://www.vs.ch/documents/d/scc/taux-d-impot-2026_173-_nouv_tranches'
AMOUNTS = [8800, 10000, 15000, 20000, 30000, 40000, 50000, 75000, 100000, 150000, 200000, 300000, 400000, 401700]

META = {
    'id': ID,
    'country': 'CH',
    'tax': "Valais taux d'impôt cantonaux 2026 (Indice 173, impôt cantonal simple)",
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': URL,
    'headings': {HEAD: "Valais taux d'impôt cantonaux 2026 (Indice 173, impôt cantonal simple)"},
    'families': [
        {'name': 'cantonal_basic_tax', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'VS'}}},
    ],
    'range': [8800, 401700],
    'step': 100,
    'edges': [8800, 401500],
}

INPUTS = {
    'revenu imposable (CHF)': 'wages',
    'canton': 'household.region (VS)',
}


def _load_table():
    src = os.path.join(F.raw_dir(ID), 'source.txt')
    with open(src, encoding='utf-8') as f:
        text = f.read()
    tbl = {}
    for m in re.finditer(r"CHF\s+([\d']+)\s+(\d+\.\d+)\s+CHF\s+([\d']+\.\d{2})", text):
        inc = int(m.group(1).replace("'", ''))
        rate = float(m.group(2))
        tax = float(m.group(3).replace("'", ''))
        tbl[inc] = (rate, tax)
    return tbl


def points():
    tbl = _load_table()
    pts = []
    for amt in AMOUNTS:
        rate, tax = tbl[amt]
        case = {'age': 40, 'married': False, 'children': [], 'wages': amt, 'household': {'region': 'VS'}}
        pts.append(F.pt('cantonal_basic_tax', case, amt, {HEAD: tax}, note=f'inc={amt} rate={rate:.4f}%'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
