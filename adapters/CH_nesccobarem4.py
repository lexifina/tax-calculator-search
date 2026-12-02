"""Switzerland: Direct federal tax (impôt fédéral direct / direkte Bundessteuer) 2024.
Tableau servant à calculer l’impôt fédéral direct des personnes physiques 2024 (Form. 58 c - 2024, ESTV / DVS).
Published by Neuchâtel tax service (SCCO).
URL: https://www.ne.ch/sites/default/files/2026-03/SCCO_bareme_IFD_PP_2024.pdf
Fixed-point adapter. Source saved once: raw/CH_nesccobarem4/source.txt.
Heading 1100: Impôt fédéral direct pour 1 an.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_nesccobarem4'
META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Direct federal tax (impôt fédéral direct des personnes physiques 2024)',
    'tax_year': '2024',
    'model_year': 2025,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': 'https://www.ne.ch/sites/default/files/2026-03/SCCO_bareme_IFD_PP_2024.pdf',
    'headings': {'1100': 'Impôt fédéral direct pour 1 an'},
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': []}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': []}},
    ],
    'range': [18300, 950000],
    'step': 1000,
    'edges': [18300, 31800, 928600],
    'note': "Tableau servant à calculer l'impôt fédéral direct des personnes physiques (Barème IFD PP 2024, Form. 58 c - 2024, ESTV / DVS).",
}

INPUTS = {
    'revenu imposable': 'wages',
    'situation de famille': 'married',
}

# (taxable income, base federal tax) as published in table
SINGLE_POINTS = [
    (18300, 25.41),
    (18500, 26.95),
    (19000, 30.8),
    (20000, 38.5),
    (25000, 77.0),
    (31800, 129.36),
    (35000, 156.41),
    (40000, 200.41),
    (50000, 413.34),
    (60500, 701.41),
    (75200, 1138.0),
    (90000, 2076.5),
    (100000, 2736.5),
    (120000, 4333.7),
    (155000, 7752.5),
    (200000, 13085.3),
    (300000, 26285.3),
    (500000, 52685.3),
    (700000, 79085.3),
    (928600, 106789.0),
    (950000, 109250.0),
]

MARRIED_POINTS = [
    (31800, 25.0),
    (32800, 35.0),
    (35000, 57.0),
    (40000, 107.0),
    (45000, 157.0),
    (50000, 207.0),
    (60500, 390.0),
    (70000, 675.0),
    (75200, 831.0),
    (90000, 1394.0),
    (100000, 1858.0),
    (120000, 2996.0),
    (155000, 6220.0),
    (200000, 12070.0),
    (300000, 25070.0),
    (400000, 38070.0),
    (500000, 51070.0),
    (700000, 77070.0),
    (800000, 90070.0),
    (928600, 106788.0),
    (950000, 109250.0),
]


def points():
    pts = []
    edges = META['edges']
    for inc, tax in SINGLE_POINTS:
        case = {'wages': inc, 'age': 40, 'married': False, 'children': []}
        pts.append(F.pt('single', case, inc, {'1100': tax}, edges))
    for inc, tax in MARRIED_POINTS:
        case = {'wages': inc, 'age': 40, 'married': True, 'children': []}
        pts.append(F.pt('married', case, inc, {'1100': tax}, edges))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
