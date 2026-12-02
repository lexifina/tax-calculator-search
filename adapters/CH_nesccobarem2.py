"""Switzerland (Neuchâtel / NE): Barème de référence impôt sur le revenu des personnes physiques 2023.
Table de calcul applicable dès le 1er janvier 2023.
Impôt de base (coefficient 1.0).
URL: https://www.ne.ch/sites/default/files/2025-07/SCCO_bareme_revenu_PP_2023.pdf
Fixed-point adapter. Source saved once: raw/CH_nesccobarem2/source.txt.
Heading 1100: Impôt de base sur le revenu (coefficient 1.0).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_nesccobarem2'
META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Neuchâtel barème de référence impôt sur le revenu des personnes physiques 2023',
    'tax_year': '2023',
    'model_year': 2025,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': 'https://www.ne.ch/sites/default/files/2025-07/SCCO_bareme_revenu_PP_2023.pdf',
    'headings': {'1100': 'Impôt de base sur le revenu (coefficient 1.0)'},
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'NE'}}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [], 'household': {'region': 'NE'}}},
    ],
    'range': [7700, 1000000],
    'step': 1000,
    'edges': [7700, 14900],
    'note': "Table de référence de l'impôt cantonal et communal direct de base (coefficient 1.0) pour le canton de Neuchâtel 2023.",
}

INPUTS = {
    'revenu imposable': 'wages',
    'canton': 'household.region',
    'situation de famille': 'married',
}

SINGLE_POINTS = [
    (7700, 0.0),
    (8000, 6.0),
    (10000, 46.0),
    (15000, 240.0),
    (20000, 620.0),
    (25000, 1178.4),
    (30000, 1758.4),
    (40000, 2945.9),
    (50000, 4171.4),
    (60000, 5443.0),
    (75000, 7444.2),
    (90000, 9544.2),
    (100000, 10986.5),
    (125000, 14716.6),
    (150000, 18588.8),
    (200000, 26568.6),
    (300000, 40231.0),
    (500000, 67928.0),
    (750000, 102928.0),
    (1000000, 137928.0),
]

MARRIED_POINTS = [
    (8000, 0.0),
    (10000, 0.0),
    (14900, 0.0),
    (15000, 3.85),
    (20000, 107.7),
    (25000, 307.7),
    (30000, 515.4),
    (40000, 1329.25),
    (50000, 2489.25),
    (60000, 3651.35),
    (75000, 5436.35),
    (90000, 7265.0),
    (100000, 8498.1),
    (125000, 11730.0),
    (150000, 15111.9),
    (200000, 22248.1),
    (300000, 37549.05),
    (500000, 66982.7),
    (750000, 101122.1),
    (1000000, 136015.4),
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
