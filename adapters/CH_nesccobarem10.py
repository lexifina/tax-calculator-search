"""Switzerland: Direct federal tax (impôt fédéral direct / direkte Bundessteuer) 2023.
Tableau servant à calculer l’impôt fédéral direct des personnes physiques 2023 (Form. 58 c - 2023, ESTV / DVS).
Published by Neuchâtel tax service (SCCO).
URL: https://www.ne.ch/sites/default/files/2025-07/SCCO_bareme_IFD_PP_2023.pdf
Fixed-point adapter. Source saved once: raw/CH_nesccobarem10/source.txt.
Heading 1100: Impôt fédéral direct pour 1 an.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_nesccobarem10'
META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Direct federal tax (impôt fédéral direct des personnes physiques 2023)',
    'tax_year': '2023',
    'model_year': 2025,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': 'https://www.ne.ch/sites/default/files/2025-07/SCCO_bareme_IFD_PP_2023.pdf',
    'headings': {'1100': 'Impôt fédéral direct pour 1 an'},
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': []}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': []}},
    ],
    'range': [18100, 912700],
    'step': 1000,
    'edges': [18100, 30600, 912700],
    'note': "Tableau servant à calculer l'impôt fédéral direct des personnes physiques (Barème IFD PP 2023, Form. 58 c - 2023, ESTV / DVS).",
}

INPUTS = {
    'revenu imposable': 'wages',
    'situation de famille': 'married',
}

# (taxable income, base federal tax) as published in table
SINGLE_POINTS = [
    (18100, 25.41),
    (18500, 28.49),
    (19000, 32.34),
    (20000, 40.04),
    (25000, 78.54),
    (30600, 121.66),
    (35000, 158.59),
    (40000, 202.59),
    (50000, 427.87),
    (60000, 704.41),
    (75000, 1182.54),
    (90000, 2142.15),
    (100000, 2802.15),
    (120000, 4441.15),
    (150000, 7362.75),
    (200000, 13315.95),
    (300000, 26515.95),
    (500000, 52915.95),
    (700000, 79315.95),
    (912700, 104960.50),
]

MARRIED_POINTS = [
    (30600, 18.00),
    (32200, 34.00),
    (35000, 62.00),
    (40000, 112.00),
    (45000, 162.00),
    (50000, 212.00),
    (60000, 400.00),
    (70000, 700.00),
    (75000, 850.00),
    (90000, 1433.00),
    (100000, 1913.00),
    (120000, 3090.00),
    (150000, 5811.00),
    (200000, 12311.00),
    (300000, 25311.00),
    (400000, 38311.00),
    (500000, 51311.00),
    (700000, 77311.00),
    (800000, 90311.00),
    (912700, 104960.50),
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
