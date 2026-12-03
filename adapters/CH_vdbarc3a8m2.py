"""Switzerland (Vaud / VD): Barème de l'impôt sur le revenu 2026 (Coefficient 100 %, impôt de base).
URL: https://www.vd.ch/fileadmin/user_upload/organisation/dfin/aci/fichiers_pdf/Bar%C3%A8mes_Revenu_2026.pdf
Fixed-point adapter. Source saved once: raw/CH_vdbarc3a8m2/source.txt.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_vdbarc3a8m2'
HEAD = '1100'
URL = 'https://www.vd.ch/fileadmin/user_upload/organisation/dfin/aci/fichiers_pdf/Bar%C3%A8mes_Revenu_2026.pdf'

META = {
    'id': ID,
    'country': 'CH',
    'tax': "Vaud barème de l'impôt sur le revenu 2026 (Coefficient 100 %, impôt de base)",
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': URL,
    'headings': {HEAD: 'Impôt de base sur le revenu (coefficient 100 %)'},
    'families': [
        {'name': 'single_q1', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'VD'}}},
    ],
    'range': [1000, 500000],
    'step': 100,
    'edges': [300000],
    'note': "Barème de base 2026 (coefficient 100 %, quotient familial 1.0) pour le canton de Vaud; au-dessus de CHF 300'000, 15.5 % sur chaque centaine supplémentaire (exemple officiel: 427'900 -> 56'160.00).",
}

INPUTS = {
    'revenu imposable': 'wages (CHF)',
    'canton': 'household.region (VD)',
}

INCOME_POINTS = [
    1000, 5000, 10000, 15000, 20000, 25000, 30000, 40000, 50000, 60000,
    75000, 90000, 100000, 125000, 150000, 200000, 250000, 300000, 427900, 500000,
]


def _load_table():
    src = os.path.join(F.raw_dir(ID), 'source.txt')
    with open(src, encoding='utf-8') as f:
        text = f.read()
    table = {}
    for m in re.finditer(r"(\d{1,3}(?:'\d{3})*)\s+(\d{1,3}(?:'\d{3})*\.\d{2})\s+(\d+\.\d{3})", text):
        inc = int(m.group(1).replace("'", ""))
        tax = float(m.group(2).replace("'", ""))
        table[inc] = tax
    return table


def _lookup(table, inc):
    if inc <= 300000:
        return table[inc]
    base300 = table[300000]
    extra_hundreds = (inc - 300000) // 100 * 100
    return round(base300 + extra_hundreds * 0.155, 2)


def points():
    table = _load_table()
    pts = []
    edges = META['edges']
    for inc in INCOME_POINTS:
        tax = _lookup(table, inc)
        case = {'wages': inc, 'age': 40, 'married': False, 'children': [], 'household': {'region': 'VD'}}
        pts.append(F.pt('single_q1', case, inc, {HEAD: tax}, edges))
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
