"""Curacao Belastingdienst: Maandtabel Loonbelasting 2026 (Exclusief basiskorting).
URL: https://belastingdienst.cw/wp-content/uploads/2026/01/lb-maandtabel-2026.pdf
Landsverordening op de loonbelasting 1976 (Art. 8) referring to Landsverordening op de inkomstenbelasting 1943 (Art. 24(1), Art. 24A).
Fixed-point adapter. Source cached: raw/CW_lb_maandtabel_2026/table.txt.
Monthly wages and tax are annualized (x12) for comparison with annual tax models; adult.resident=False reflects 'Exclusief basiskorting' (Art. 24A).
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CW_lb_maandtabel_2026'
URL = 'https://belastingdienst.cw/wp-content/uploads/2026/01/lb-maandtabel-2026.pdf'
_EDGES = [39094, 52127, 78190, 110769, 162894]
_SAMPLE_MONTHLY = [0.0, 1000.0, 2000.0, 3255.0, 3260.0, 4340.0, 4345.0, 6515.0, 6520.0, 9230.0, 9235.0, 13570.0, 13575.0, 16670.0]

META = {
    'id': ID,
    'country': 'CW',
    'tax': 'wage withholding tax (Loonbelasting Maandtabel 2026, Exclusief basiskorting)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'currency': 'XCG',
    'points': True,
    'url': URL,
    'headings': {'1100': 'wage withholding tax (Loonbelasting 2026, annualized XCG)'},
    'families': [
        {
            'name': 'non_resident_wages',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'adult': {'resident': False}},
            'edges': _EDGES,
        },
    ],
    'note': 'Curacao 2026 Maandtabel Loonbelasting (Exclusief basiskorting); monthly figures annualized x12.',
}

INPUTS = {
    'annualized wages (12 x monthly Loon, XCG)': 'wages',
    'residency (exclusief basiskorting)': 'adult.resident=False',
}


def _load_table():
    src = os.path.join(F.raw_dir(ID), 'table.txt')
    with open(src, encoding='utf-8') as f:
        txt = f.read()
    pairs = re.findall(r'(\d+(?:\.\d+)?,\d{2})\s+(\d+(?:\.\d+)?,\d{2})', txt)
    tbl = {}
    for loon_s, tax_s in pairs:
        loon = float(loon_s.replace('.', '').replace(',', '.'))
        tax = float(tax_s.replace('.', '').replace(',', '.'))
        tbl[loon] = tax
    return tbl


def points():
    tbl = _load_table()
    pts = []
    for m in _SAMPLE_MONTHLY:
        mt = tbl[m]
        ann_wages = round(m * 12.0, 2)
        ann_tax = round(mt * 12.0, 2)
        case = {
            'age': 40,
            'married': False,
            'children': [],
            'adult': {'resident': False},
            'wages': ann_wages,
            'extra': {'monthly_wages': m, 'monthly_tax': mt},
        }
        pts.append(F.pt('non_resident_wages', case, ann_wages, {'1100': ann_tax}, _EDGES,
                        note=f'monthly {m:.2f} -> {mt:.2f} XCG'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='table.txt')


def snap(x):
    return round(x, 2)
