"""Switzerland (Neuchâtel / NE): Barème de référence impôt sur le revenu des personnes physiques 2020.
Table de calcul applicable dès le 1er janvier 2020.
Impôt de base (coefficient 1.0).
URL: https://www.ne.ch/sites/default/files/2025-07/SCCO_bareme_revenu_PP_2020.pdf
Fixed-point adapter. Source saved once: raw/CH_nesccobarem15/source.txt.
Heading 1100: Impôt de base sur le revenu (coefficient 1.0).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_nesccobarem15'
META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Neuchâtel barème de référence impôt sur le revenu des personnes physiques 2020',
    'tax_year': '2020',
    'model_year': 2025,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': 'https://www.ne.ch/sites/default/files/2025-07/SCCO_bareme_revenu_PP_2020.pdf',
    'headings': {'1100': 'Impôt de base sur le revenu (coefficient 1.0)'},
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'NE'}}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [], 'household': {'region': 'NE'}}},
    ],
    'range': [5000, 1000000],
    'step': 1000,
    'edges': [7500, 13800],
    'note': "Table de référence de l'impôt cantonal et communal direct de base (coefficient 1.0) pour le canton de Neuchâtel 2020.",
}

INPUTS = {
    'revenu imposable': 'wages',
    'canton': 'household.region',
    'situation de famille': 'married',
}

# (taxable income, base tax) as published in table
SINGLE_POINTS = [
    (5000, 0.0),
    (6000, 0.0),
    (7500, 0.0),
    (8000, 10.0),
    (9200, 34.0),
    (10000, 50.0),
    (13800, 202.0),
    (15000, 250.0),
    (20000, 650.0),
    (25000, 1230.0),
    (30000, 1810.0),
    (40000, 3000.0),
    (50000, 4230.0),
    (60000, 5510.0),
    (75000, 7530.0),
    (90000, 9640.0),
    (100000, 11090.0),
    (125000, 14850.0),
    (150000, 18730.0),
    (200000, 26740.0),
    (300000, 40240.0),
    (500000, 67990.0),
    (750000, 102990.0),
    (1000000, 137990.0),
]

MARRIED_POINTS = [
    (5000, 0.0),
    (6000, 0.0),
    (7500, 0.0),
    (8000, 0.0),
    (9200, 0.0),
    (10000, 0.0),
    (13800, 0.0),
    (15000, 25.6),
    (20000, 163.65),
    (25000, 361.3),
    (30000, 672.75),
    (40000, 1603.65),
    (50000, 2763.65),
    (60000, 3940.0),
    (75000, 5729.85),
    (90000, 7579.1),
    (100000, 8854.55),
    (125000, 12130.8),
    (150000, 15590.9),
    (200000, 22854.55),
    (300000, 38354.55),
    (500000, 67027.25),
    (750000, 101345.45),
    (1000000, 136345.45),
]


def points():
    pts = []
    edges = META['edges']
    for inc, tax in SINGLE_POINTS:
        case = {'wages': inc, 'age': 40, 'married': False, 'children': [], 'household': {'region': 'NE'}}
        pts.append(F.pt('single', case, inc, {'1100': tax}, edges))
    for inc, tax in MARRIED_POINTS:
        case = {'wages': inc, 'age': 40, 'married': True, 'children': [], 'household': {'region': 'NE'}}
        pts.append(F.pt('married', case, inc, {'1100': tax}, edges))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
