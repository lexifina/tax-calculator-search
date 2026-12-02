"""Switzerland (Neuchâtel / NE): Barème de référence impôt sur le revenu des personnes physiques 2021.
Table de calcul applicable dès le 1er janvier 2021.
Impôt de base (coefficient 1.0).
URL: https://www.ne.ch/sites/default/files/2025-07/SCCO_bareme_revenu_PP_2021-2022.pdf
Fixed-point adapter. Source saved once: raw/CH_nesccobarem/source.txt.
Heading 1100: Impôt de base sur le revenu (coefficient 1.0).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_nesccobarem'
META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Neuchâtel barème de référence impôt sur le revenu des personnes physiques (impôt de base)',
    'tax_year': '2021',
    'model_year': 2025,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': 'https://www.ne.ch/sites/default/files/2025-07/SCCO_bareme_revenu_PP_2021-2022.pdf',
    'headings': {'1100': 'Impôt de base sur le revenu (coefficient 1.0)'},
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'NE'}}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [], 'household': {'region': 'NE'}}},
    ],
    'range': [7500, 1000000],
    'step': 1000,
    'edges': [7500, 14600],
    'note': "Table de référence de l'impôt cantonal et communal direct de base (coefficient 1.0) pour le canton de Neuchâtel.",
}

INPUTS = {
    'revenu imposable': 'wages',
    'canton': 'household.region',
    'situation de famille': 'married',
}

# (taxable income, base tax) as published in table
SINGLE_POINTS = [
    (7500, 0.0),
    (8000, 10.0),
    (10000, 50.0),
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
    (10000, 0.0),
    (14600, 0.0),
    (15000, 11.55),
    (18000, 69.7),
    (20000, 126.9),
    (25000, 326.9),
    (30000, 573.1),
    (40000, 1428.45),
    (50000, 2588.45),
    (60000, 3755.4),
    (75000, 5540.4),
    (90000, 7377.7),
    (100000, 8626.9),
    (125000, 11875.0),
    (150000, 15276.9),
    (200000, 22465.4),
    (300000, 37830.75),
    (500000, 67000.0),
    (750000, 101182.7),
    (1000000, 136134.6),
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
