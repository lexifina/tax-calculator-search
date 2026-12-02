"""Switzerland (Geneva / GE): 2026 Associations & Foundations CIT & capital tax (ge.ch/document/612/telecharger).
Workbook saved once: raw/CH_getelecharge/doc.xlsx.
Default commune: Ville de Genève (code 6621, municipal centimes 45.49%).
Note: In the published workbook, 'Calculette AF ICC 2026'!O36 points to 'AF Data'!G31 which is 0,
making capital ICC = 0 across all inputs; reproduced faithfully.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_getelecharge'
URL = 'https://www.ge.ch/document/612/telecharger'

META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Genève impôt des associations et fondations (bénéfice et capital, 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'spreadsheet',
    'case_kind': 'company',
    'points': True,
    'currency': 'CHF',
    'url': URL,
    'headings': {
        '1200': 'Impôt cantonal, communal et fédéral sur le bénéfice (GE, AF 2026)',
        '4200': 'Impôt cantonal et communal sur le capital (GE, AF 2026)',
    },
    'families': [
        {
            'name': 'company_capital_500k',
            'income_key': 'profit',
            'case': {'kind': 'company', 'region': 'GE', 'capital': 500000},
        },
    ],
    'range': [1000, 1000000],
    'step': 10000,
    'edges': [5000],
}

INPUTS = {
    'Calculette AF ICC 2026!J15 / IFD!K12': 'profit (CHF)',
    'Calculette AF ICC 2026!T15': 'capital (CHF, 500000 in suite)',
    'Commune': 'Ville de Genève (6621, centimes 45.49%)',
}

PROFITS = [1000, 4900, 5000, 10000, 50000, 100000, 500000, 1000000]
CAPITAL = 500000


def _round05(x):
    return round(x * 20.0) / 20.0


def _calc(profit, capital):
    q23 = _round05(max(0.0, profit) * 0.04951)
    q24 = _round05(q23 * 0.885)
    t24 = q23 + q24
    g27 = _round05(q23 * 0.80)
    q27 = _round05(g27 * 0.4549)
    g28 = q23 - g27
    q28 = _round05(g28 * 0.445)
    q29 = _round05(q23 * 0.285)
    t31 = t24 + q27 + q28 + q29

    h20 = math.floor(max(0.0, profit) / 100.0) * 100.0
    o20 = 0.0 if h20 < 5000 else 0.0425
    r22 = _round05(h20 * o20)

    # Capital ICC: 'AF Data'!G31 = 0 in workbook -> 0.0
    cap_icc = 0.0
    return round(t31 + r22, 2), cap_icc


def points():
    pts = []
    for p in PROFITS:
        ptax, ctax = _calc(p, CAPITAL)
        pts.append(F.pt(
            'company_capital_500k',
            {'kind': 'company', 'region': 'GE', 'profit': p, 'turnover': p * 5, 'capital': CAPITAL},
            p,
            {'1200': ptax, '4200': ctax},
            META['edges'],
        ))
    return F.number(pts)


run = F.runner(ID, points, raw_name='doc.xlsx')


def snap(x):
    return round(x, 2)
