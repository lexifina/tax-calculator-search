"""Switzerland (Fribourg / FR): 2026 personal income tax workbook (fr.ch/document/583511).
Workbook saved once: raw/CH_fr583511/calc2026.xlsm (sheet 'Calculateur', G1=2026).
Evaluates cantonal base tax (C31:F42, coef 96%; communal/parish 0% default) + IFD 2026 (C47:F58 single,
C63:F77 married, child credit CHF 263). Note: workbook takes taxable income (revenu imposable);
model passes gross wages.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_fr583511'
URL = 'https://www.fr.ch/document/583511'

META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Fribourg cantonal and direct federal income tax (2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'spreadsheet',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': URL,
    'headings': {
        '1100': 'Total impôt cantonal et IFD (FR, 2026)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'household': {'region': 'FR'}, 'married': False, 'children': []}},
        {'name': 'married', 'income_key': 'wages', 'case': {'household': {'region': 'FR'}, 'married': True, 'children': []}},
    ],
    'range': [10000, 300000],
    'step': 10000,
    'edges': [18500, 32200, 58000, 108900, 141500, 185100, 207100],
}

INPUTS = {
    'User!D12': '1 if single, 2 if married',
    'User!D14': 'number of children (0 in single/married families)',
    'Calculateur!F13/G13': 'wages (cantonal taxable income)',
    'Calculateur!F14/G14': 'wages (IFD taxable income)',
    'Calculateur!D110': 'cantonal coefficient (96%); communal/parish 0%',
}

CANT_TABLE = [
    (0, 0.0, 0.0),
    (5200, 1.0, 0.0259),
    (17500, 4.1745, 0.0147),
    (31400, 6.2139, 0.0108),
    (48300, 8.0352, 0.0069),
    (63800, 9.1042, 0.0064),
    (77600, 9.9846, 0.0036),
    (102100, 10.8662, 0.0032),
    (128700, 11.7172, 0.0030),
    (156000, 12.5355, 0.0023),
    (181000, 13.1097, 0.0015),
    (207100, 13.5, 0.0),
]

IFD_SINGLE = [
    (0, 0.0, 0.0),
    (18500, 25.41, 0.77),
    (33200, 138.6, 0.88),
    (43500, 229.2, 2.64),
    (58000, 612.0, 2.97),
    (76200, 1152.5, 5.94),
    (82100, 1502.95, 6.6),
    (108900, 3271.75, 8.8),
    (141500, 6140.55, 11.0),
    (185100, 10936.55, 13.2),
    (794000, 91310.0, 11.5),
]

IFD_MARRIED = [
    (0, 0.0, 0.0),
    (32200, 25.0, 1.0),
    (53400, 237.0, 2.0),
    (61300, 395.0, 3.0),
    (79100, 929.0, 4.0),
    (94900, 1561.0, 5.0),
    (108700, 2251.0, 6.0),
    (120600, 2965.0, 7.0),
    (130500, 3658.0, 8.0),
    (138400, 4290.0, 9.0),
    (144300, 4821.0, 10.0),
    (148300, 5221.0, 11.0),
    (150400, 5452.0, 12.0),
    (152400, 5692.0, 13.0),
    (941400, 108261.0, 11.5),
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


def _calc(x, married, children=0):
    r = _floor100(max(0.0, x))
    if not married:
        t, base, step = _vlookup(r, CANT_TABLE)
        rate = base + (r - t) / 100.0 * step
        i13 = _round05(r * rate / 100.0)
        t_ifd, b_ifd, s_ifd = _vlookup(r, IFD_SINGLE)
        ifd = _floor05(b_ifd + (r - t_ifd) / 100.0 * s_ifd)
        cant_base = i13
    else:
        if 5200 <= r <= 10400:
            rate = 1.0
        else:
            r2 = _floor100(r * 0.5)
            t, base, step = _vlookup(r2, CANT_TABLE)
            rate = base + (r2 - t) / 100.0 * step
        k13 = _round05(r * rate / 100.0)
        t_ifd, b_ifd, s_ifd = _vlookup(r, IFD_MARRIED)
        k14 = _floor05(b_ifd + (r - t_ifd) / 100.0 * s_ifd)
        ifd = max(0.0, k14 - children * 263.0)
        cant_base = k13
    d118 = _round05(cant_base * 0.96)
    return round(d118 + ifd, 2)


AMTS = [10000, 18500, 25000, 32200, 45000, 58000, 80000, 108900, 141500, 185100, 207100, 250000, 300000]


def points():
    pts = []
    for fam, married in (('single', False), ('married', True)):
        for amt in AMTS:
            pts.append(F.pt(
                fam,
                {'household': {'region': 'FR', 'wages': amt}, 'married': married, 'children': []},
                amt,
                {'1100': _calc(amt, married, 0)},
                META['edges'],
            ))
    return F.number(pts)


run = F.runner(ID, points, raw_name='calc2026.xlsm')


def snap(x):
    return round(x, 2)
