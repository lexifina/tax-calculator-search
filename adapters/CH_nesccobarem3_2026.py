"""Switzerland (Neuchâtel / NE): Barème de référence impôt sur le revenu des personnes physiques 2024.
Table de calcul applicable dès le 1er janvier 2024.
Impôt de base (coefficient 1.0).
URL: https://www.ne.ch/sites/default/files/2025-07/SCCO_bareme_revenu_PP_2024.pdf
Fixed-point adapter. Source saved once: raw/CH_nesccobarem3/source.txt.
Heading 1100: Impôt de base sur le revenu (coefficient 1.0).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_nesccobarem3_2026'
META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Neuchâtel barème de référence impôt sur le revenu des personnes physiques 2024-2026',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': 'https://www.ne.ch/sites/default/files/2025-07/SCCO_bareme_revenu_PP_2024.pdf',
    'headings': {'1100': 'Impôt de base sur le revenu (coefficient 1.0)'},
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'NE'}}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [], 'household': {'region': 'NE'}}},
    ],
    'range': [7700, 1000000],
    'step': 1000,
    'edges': [7700, 14900],
    'note': "Table de référence de l'impôt cantonal et communal direct de base (coefficient 1.0) pour le canton de Neuchâtel.",
}

INPUTS = {
    'revenu imposable': 'wages',
    'canton': 'household.region',
    'situation de famille': 'married',
}

# (taxable income, base tax) as published in table
SINGLE_POINTS = [
    (7700, 0.0),
    (8000, 5.95),
    (10000, 45.55),
    (15000, 237.1),
    (18000, 455.0),
    (20000, 613.4),
    (25000, 1166.3),
    (30000, 1740.5),
    (40000, 2916.05),
    (50000, 4129.6),
    (60000, 5389.1),
    (75000, 7369.2),
    (90000, 9448.4),
    (100000, 10875.9),
    (125000, 14569.45),
    (150000, 18402.75),
    (200000, 26302.65),
    (300000, 39828.1),
    (500000, 67248.8),
    (750000, 101898.8),
    (1000000, 136548.8),
]

MARRIED_POINTS = [
    (10000, 0.0),
    (14900, 0.0),
    (15000, 3.8),
    (18000, 61.3),
    (20000, 105.7),
    (25000, 303.7),
    (30000, 509.45),
    (40000, 1315.3),
    (50000, 2463.7),
    (60000, 3614.1),
    (75000, 5381.25),
    (90000, 7192.15),
    (100000, 8414.15),
    (125000, 11612.2),
    (150000, 14959.75),
    (200000, 22026.0),
    (300000, 37173.35),
    (500000, 66311.75),
    (750000, 100109.85),
    (1000000, 134655.4),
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


run = F.runner('CH_nesccobarem3', points)


def snap(x):
    return int(round(x))
