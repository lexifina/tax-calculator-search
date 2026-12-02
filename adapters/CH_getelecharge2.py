"""Switzerland (Geneva / GE): 2026 SA/Sàrl/Coopératives CIT & capital tax (ge.ch/document/735/telecharger).
Workbook saved once: raw/CH_getelecharge2/doc.xlsx.
Default commune: Ville de Genève (code 6621, municipal centimes 45.49%).
Evaluates ICC bénéfice (3.33% base + cantonal/communal/péréquation/complémentaires centimes),
IFD bénéfice (8.5%), and ICC capital (0.18% base less profit tax credit + centimes).
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_getelecharge2'
URL = 'https://www.ge.ch/document/735/telecharger'

META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Genève impôt des SA, Sàrl et coopératives (bénéfice et capital, 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'spreadsheet',
    'case_kind': 'company',
    'points': True,
    'currency': 'CHF',
    'url': URL,
    'headings': {
        '1200': 'Impôt cantonal, communal et fédéral sur le bénéfice (GE, SA/Sàrl 2026)',
        '4200': 'Impôt cantonal et communal sur le capital (GE, SA/Sàrl 2026)',
    },
    'families': [
        {
            'name': 'company_capital_500k',
            'income_key': 'profit',
            'case': {'kind': 'company', 'region': 'GE', 'capital': 500000},
        },
    ],
    'range': [10000, 5000000],
    'step': 10000,
    'edges': [],
}

INPUTS = {
    'Calculette SA ICC 2026!J17 / IFD!K12': 'profit (CHF)',
    'Calculette SA ICC 2026!U17': 'capital (CHF, 500000 in suite)',
    'Commune': 'Ville de Genève (6621, centimes 45.49%)',
}

PROFITS = [10000, 25000, 50000, 100000, 250000, 500000, 1000000, 5000000]
CAPITAL = 500000


def _round05(x):
    return round(x * 20.0) / 20.0


def _calc(profit, capital):
    q27 = _round05(max(0.0, profit) * 0.0333)
    q28 = _round05(q27 * 0.885)
    u28 = q27 + q28
    g31 = _round05(q27 * 0.80)
    q31 = _round05(g31 * 0.4549)
    g32 = q27 - g31
    q32 = _round05(g32 * 0.445)
    q33 = _round05(q27 * 0.285)
    u36 = u28 + q31 + q32 + q33

    h20 = math.floor(max(0.0, profit) / 100.0) * 100.0
    r24 = _round05(h20 * 0.085)
    profit_tax = round(u36 + r24, 2)

    q41 = _round05(max(0.0, capital) * 0.0018)
    q43 = _round05(-min(q27, q41))
    q44 = q41 + q43
    q45 = _round05(q44 * 0.775)
    u45 = q44 + q45
    g48 = _round05(q44 * 0.80)
    q48 = _round05(g48 * 0.4549)
    g49 = q44 - g48
    q49 = _round05(g49 * 0.445)
    cap_tax = round(u45 + q48 + q49, 2)
    return profit_tax, cap_tax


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
