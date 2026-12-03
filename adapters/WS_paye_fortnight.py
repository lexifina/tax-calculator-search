"""Samoa: Salary and Wage Tax (PAYE) Fortnightly Schedule (2026).

Fixed-point official secondary source adapter replacing
https://revenue.gov.ws/wp-content/uploads/2022/09/Manual-Schedule-Fortnight-1.pdf.

Official 2026 secondary sources (held verified copies excerpted in raw/WS_paye_fortnight/source.txt):
  1. Samoa Ministry for Revenue Information Sheet IS02: Salary and Wage Tax (or PAYE Tax)
     (held copy: held copy IS02_2026.pdf (not in this repository),
     SHA-256: df3a582ea5fb82213efdb6b51596ab9264e49e932327ee86b7bfc812c8b3d4ad):
     - Fortnightly progressive rates (Income Tax Act 2012, Schedule 1 clause (7)):
       0 - 576 WST -> NIL; 577 - 962 WST -> 20%; 963+ WST -> 27%.
     - Final tax on salary and wage income calculated every fortnight (26 fortnights/year).
  2. Samoa Ministry of Finance Budget Address FY2026/27, Section VI Revenue Measures, p. 18
     (held copy: held copy ba_2026_27.pdf (not in this repository),
     SHA-256: 5a0c2af5e960984ddd3931d84552877c213555113763d3bbe450a8915087760d):
     - Confirms FY2026/27 maintains current Income Tax rates unchanged.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'WS_paye_fortnight'
FORTNIGHTS = 26


def _load_table():
    path = os.path.join(F.raw_dir(ID), 'source.txt')
    text = open(path, encoding='utf-8').read()
    m1 = re.search(r'0\s*-\s*(\d+)\s+NIL', text)
    m2 = re.search(r'(\d+)\s*-\s*(\d+)\s+(\d+)%', text)
    m3 = re.search(r'(\d+)\s*\+\s+(\d+)%', text)
    if not (m1 and m2 and m3):
        raise RuntimeError('Could not parse fortnightly PAYE table from raw/WS_paye_fortnight/source.txt')
    b1 = float(m1.group(1))
    b2 = float(m2.group(2))
    r2 = float(m2.group(3)) / 100.0
    r3 = float(m3.group(2)) / 100.0
    return [(b1, 0.0), (b2, r2), (None, r3)]


TABLE = _load_table()


def _annual_paye(fortnightly_wages):
    per_fortnight = F.brackets(fortnightly_wages, TABLE)
    return round(per_fortnight * FORTNIGHTS, 2)


META = {
    'id': ID,
    'country': 'WS',
    'model_year': 2026,
    'tax_year': '2026',
    'tax': 'Salary and Wage Tax (PAYE) fortnightly withholding schedule (Income Tax Act 2012 Sch. 1 cl. 7, 2026)',
    'currency': 'WST',
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'married': False, 'children': []}},
    ],
    'headings': {
        '1100:incomeTax': 'Final fortnightly Salary and Wage Tax (PAYE), 26 fortnights/year',
    },
    'url': 'https://revenue.gov.ws/wp-content/uploads/2022/09/Manual-Schedule-Fortnight-1.pdf',
    'secondary_source': {
        'route': 3,
        'url': 'https://www.mof.gov.ws/',
        'snapshot': 'Ministry for Revenue IS02 (Income Tax Act 2012 Sch. 1 cl. 7) + MOF FY2026/27 Budget Address s. VI',
        'note': 'Held official copies IS02_2026.pdf and ba_2026_27.pdf excerpted in raw/WS_paye_fortnight/source.txt.',
    },
}


def points():
    pts = []
    # Exact fortnightly amounts spanning all 3 bands (0-576, 577-962, 963+) x 26 fortnights
    fortnightly_grid = [0, 400, 576, 577, 700, 850, 962, 963, 1200, 1500, 2000, 3000]
    edges = [int(TABLE[0][0] * FORTNIGHTS), int(TABLE[1][0] * FORTNIGHTS)]
    for fn in fortnightly_grid:
        annual_wages = fn * FORTNIGHTS
        tax = _annual_paye(fn)
        pts.append(
            F.pt(
                'single',
                {'married': False, 'children': [], 'wages': annual_wages},
                annual_wages,
                {'1100:incomeTax': tax},
                edges=edges,
                note=f'WST {fn}/fortnight x 26 fortnights',
            )
        )
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
