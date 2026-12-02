"""Switzerland (Fribourg / FR): 2026 capital benefits tax workbook (fr.ch/document/583531).
Workbook saved once: raw/CH_fr583531/calc2026.xlsx (sheet 'IPC dès 2011 f').
Note: This 2026-titled workbook embeds 2025 IFD bracket thresholds (17,700 single / 30,600 married)
rather than 2026 thresholds (18,500 / 32,200). Adapter reproduces the workbook formulas faithfully.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_fr583531'
URL = 'https://www.fr.ch/document/583531'
HEAD_KEY = '1100:incomeTax,Impôt sur les prestations en capital'

META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Fribourg capital benefits tax (prestations en capital, 2026 workbook)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'spreadsheet',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': URL,
    'headings': {
        HEAD_KEY: 'Total impôt cantonal, communal (Fribourg), ecclésiastique et IFD',
    },
    'families': [
        {'name': 'single', 'income_key': 'capitalWithdrawal', 'case': {'household': {'region': 'FR'}, 'married': False, 'children': []}},
        {'name': 'married', 'income_key': 'capitalWithdrawal', 'case': {'household': {'region': 'FR'}, 'married': True, 'children': []}},
    ],
    'range': [20000, 500000],
    'step': 10000,
    'edges': [40000, 80000, 130000, 190000],
}

INPUTS = {
    'C4': 'capitalWithdrawal (capital benefit CHF)',
    'D5/D6': 'Fribourg commune (0.87) and Catholic parish (0.075)',
}

IFD_SINGLE = [
    (0, 0.0, 0.0), (17700, 25.41, 0.77), (31600, 132.53, 0.88), (41300, 219.64, 2.64),
    (55100, 584.27, 2.97), (72300, 1098.04, 5.94), (77800, 1425.4, 6.6), (103100, 3097.4, 8.8),
    (134000, 5818.8, 11.0), (175100, 10342.0, 13.2), (751300, 86399.5, 0.0), (751400, 86411.0, 11.5),
]

IFD_MARRIED = [
    (0, 0.0, 0.0), (30600, 25.0, 1.0), (50500, 225.0, 2.0), (58000, 376.0, 3.0),
    (74800, 881.0, 4.0), (89800, 1482.0, 5.0), (102800, 2133.0, 6.0), (114000, 2806.0, 7.0),
    (123400, 3465.0, 8.0), (130900, 4066.0, 9.0), (136400, 4562.0, 10.0), (140300, 4953.0, 11.0),
    (142200, 5163.0, 12.0), (144100, 5392.0, 13.0), (889500, 102292.5, 11.5),
]


def _round05(x):
    return round(x * 20.0) / 20.0


def _floor05(x):
    return math.floor(x * 20.0 + 1e-9) / 20.0


def _floor100(x):
    return math.floor(x / 100.0) * 100.0


def _vlookup(val, table):
    row = table[0]
    for r in table:
        if val >= r[0]:
            row = r
        else:
            break
    return row


def _cant_scale(x):
    if x < 5000:
        return 0.0
    if x <= 40000:
        return x * 0.02
    if x <= 80000:
        return 800.0 + (x - 40000) * 0.03
    if x <= 130000:
        return 2000.0 + (x - 80000) * 0.04
    if x <= 190000:
        return 4000.0 + (x - 130000) * 0.05
    return 7000.0 + (x - 190000) * 0.06


def _calc(x, married):
    c_base = _floor100(max(0.0, x - (5000.0 if married else 0.0)))
    h = _cant_scale(c_base)
    cant = _round05(h)
    comm = _round05(cant * 0.87)
    parish = _round05(cant * 0.075)
    icc = cant + comm + parish
    r_ifd = _floor100(max(0.0, x))
    if not married:
        t, b, s = _vlookup(r_ifd, IFD_SINGLE)
        ifd = _round05(_floor05(b + (r_ifd - t) / 100.0 * s) / 5.0)
    else:
        t, b, s = _vlookup(r_ifd, IFD_MARRIED)
        ifd = _floor05(b + (r_ifd - t) / 100.0 * s) / 5.0
    return round(icc + ifd, 2)


AMTS = [20000, 40000, 56300, 80000, 100000, 130000, 190000, 250000, 350000, 500000]


def points():
    pts = []
    for fam, married in (('single', False), ('married', True)):
        for amt in AMTS:
            pts.append(F.pt(
                fam,
                {'household': {'region': 'FR', 'capitalWithdrawal': amt}, 'married': married, 'children': []},
                amt,
                {HEAD_KEY: _calc(amt, married)},
                META['edges'],
            ))
    return F.number(pts)


run = F.runner(ID, points, raw_name='calc2026.xlsx')


def snap(x):
    return round(x, 2)
