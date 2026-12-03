"""Switzerland (Neuchâtel / NE): Barème de référence — Fortune — Impôt de base (coeff. 1.00, dès 2021, in force 2026).

Official source: https://www.ne.ch/sites/default/files/2025-07/SCCO_bareme_fortune_PP_des2021.pdf
Saved once: raw/CH_nesccobarem12/source.txt.
Parses the official precomputed Neuchâtel SCCO wealth tax lookup table (Personnes seules and Personnes mariées,
base tax coefficient 1.00) directly from source.txt.
Fixed-point adapter.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_nesccobarem12'
HEAD = '4200'
URL = 'https://www.ne.ch/sites/default/files/2025-07/SCCO_bareme_fortune_PP_des2021.pdf'
AMOUNTS = [
    50000, 51000, 60000, 75000, 96000, 97000, 98000, 100000, 150000,
    200000, 250000, 300000, 350000, 400000, 500000, 600000, 750000,
    960000, 1000000,
]

META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Neuchâtel barème de référence — Impôt sur la fortune (impôt de base coeff. 1.00, dès 2021 / 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': URL,
    'headings': {HEAD: 'Impôt de base sur la fortune (Neuchâtel, coeff. 1.00, LCdir art. 56, 2026)'},
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'wages': 0, 'household': {'region': 'NE'}}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'spouse': {'wages': 0}, 'children': [], 'wages': 0, 'household': {'region': 'NE'}}},
    ],
    'edges': [50000, 51000, 98000, 100000, 200000, 350000, 500000, 960000, 1000000],
    'note': 'Official NE SCCO lookup table (re-published 2025-07, in force 2026) at coefficient 1.00 before cantonal/municipal multipliers.',
}


def _load_table():
    src = os.path.join(F.raw_dir(ID), 'source.txt')
    text = open(src, encoding='utf-8').read()
    table = {}
    if re.search(r'0\s+A\s+50900\s+0\.00\s+0\.00\s+0\.00', text):
        table[50000] = (0.0, 0.0)
    pat = re.compile(
        r'^\s*([\d,]+)\s+([\d,]+\.\d{2})\s+[\d.]+\s+([\d,]+\.\d{2})\s+[\d.]+\s*$',
        re.M,
    )
    for m in pat.finditer(text):
        w = int(m.group(1).replace(',', ''))
        s_tax = float(m.group(2).replace(',', ''))
        m_tax = float(m.group(3).replace(',', ''))
        table[w] = (s_tax, m_tax)
    if len(table) < 900:
        raise ValueError(f'Unexpected table rows in {ID}: {len(table)}')
    return table


def points():
    table = _load_table()
    pts = []
    for fam, married, col in [('single', False, 0), ('married', True, 1)]:
        for w in AMOUNTS:
            if w not in table:
                raise KeyError(f'Wealth {w} missing from {ID} table')
            case = {
                'wages': 0,
                'age': 40,
                'married': married,
                'children': [],
                'household': {'region': 'NE'},
                'extra': {'net_wealth': w},
            }
            if married:
                case['spouse'] = {'wages': 0}
            pts.append(F.pt(fam, case, w, {HEAD: table[w][col]}, []))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return (int(x) // 1000) * 1000
