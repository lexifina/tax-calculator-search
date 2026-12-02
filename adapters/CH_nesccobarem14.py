"""Switzerland (Neuchâtel / NE): Barème de référence impôt sur le revenu des personnes physiques 2017-2019.
Table de calcul applicable dès le 1er janvier 2017.
Impôt de base (coefficient 1.0).
URL: https://www.ne.ch/sites/default/files/2025-07/SCCO_bareme_revenu_PP_2017-2019.pdf
Fixed-point adapter. Source saved once: raw/CH_nesccobarem14/source.txt.
Heading 1100: Impôt de base sur le revenu (coefficient 1.0).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_nesccobarem14'
META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Neuchâtel barème de référence impôt sur le revenu des personnes physiques 2017',
    'tax_year': '2017',
    'model_year': 2025,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': 'https://www.ne.ch/sites/default/files/2025-07/SCCO_bareme_revenu_PP_2017-2019.pdf',
    'headings': {'1100': 'Impôt de base sur le revenu (coefficient 1.0)'},
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'NE'}}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [], 'household': {'region': 'NE'}}},
    ],
    'range': [5000, 1000000],
    'step': 1000,
    'edges': [5000, 9200],
    'note': "Table de référence de l'impôt cantonal et communal direct de base (coefficient 1.0) pour le canton de Neuchâtel 2017-2019.",
}

INPUTS = {
    'revenu imposable': 'wages',
    'canton': 'household.region',
    'situation de famille': 'married',
}

# (taxable income, base tax) as published in table
SINGLE_POINTS = [
    (5000, 0.0),
    (6000, 20.0),
    (7500, 50.0),
    (8000, 60.0),
    (9200, 84.0),
    (10000, 100.0),
    (13800, 252.0),
    (15000, 300.0),
    (20000, 700.0),
    (25000, 1300.0),
    (30000, 1900.0),
    (40000, 3150.0),
    (50000, 4450.0),
    (60000, 5800.0),
    (75000, 7900.0),
    (90000, 10069.5),
    (100000, 11557.0),
    (125000, 15432.0),
    (150000, 19404.5),
    (200000, 27604.5),
    (300000, 41604.5),
    (500000, 69604.5),
    (750000, 104604.5),
    (1000000, 139604.5),
]

MARRIED_POINTS = [
    (5000, 0.0),
    (6000, 0.0),
    (7500, 0.0),
    (8000, 0.0),
    (9200, 0.0),
    (10000, 18.2),
    (13800, 92.0),
    (15000, 117.05),
    (20000, 254.55),
    (25000, 452.55),
    (30000, 763.65),
    (40000, 1709.1),
    (50000, 2909.1),
    (60000, 4136.35),
    (75000, 6018.2),
    (90000, 7972.75),
    (100000, 9318.2),
    (125000, 12749.5),
    (150000, 16321.35),
    (200000, 23785.45),
    (300000, 39690.0),
    (500000, 69280.9),
    (750000, 104280.9),
    (1000000, 139280.9),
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
