"""Switzerland: Direct federal tax (impôt fédéral direct / direkte Bundessteuer) 2022.
Tableau servant à calculer l'impôt fédéral direct des personnes physiques 2022 (Form. 58 c - 2022, ESTV / DVS).
Published by Neuchâtel tax service (SCCO).
URL: https://www.ne.ch/sites/default/files/2025-07/SCCO_bareme_IFD_PP_2022.pdf
Fixed-point adapter. Source saved once: raw/CH_nesccobarem9/source.txt.
Heading 1100: Impôt fédéral direct pour 1 an.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_nesccobarem9'
META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Direct federal tax (impôt fédéral direct des personnes physiques 2022)',
    'tax_year': '2022',
    'model_year': 2022,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': 'https://www.ne.ch/sites/default/files/2025-07/SCCO_bareme_IFD_PP_2022.pdf',
    'headings': {'1100': 'Impôt fédéral direct pour 1 an'},
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': []}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': []}},
    ],
    'range': [17800, 895900],
    'step': 1000,
    'edges': [17800, 30800, 755200, 895800, 895900],
    'note': "Tableau servant à calculer l'impôt fédéral direct des personnes physiques (Barème IFD PP 2022, Form. 58 c - 2022, ESTV / DVS).",
}

INPUTS = {
    'revenu imposable': 'wages',
    'situation de famille': 'married',
}

# (taxable income, base federal tax) as published in table
SINGLE_POINTS = [
    (17800, 25.41),
    (18000, 26.95),
    (19000, 34.65),
    (20000, 42.35),
    (25000, 80.85),
    (28200, 105.49),
    (31600, 131.65),
    (35000, 161.57),
    (40000, 205.57),
    (50000, 444.94),
    (60000, 724.76),
    (70000, 1021.76),
    (80000, 1554.00),
    (105000, 3234.80),
    (125000, 4994.80),
    (150000, 7533.60),
    (200000, 13561.60),
    (300000, 26761.60),
    (500000, 53161.60),
    (755200, 86848.00),
    (895900, 103028.50),
]

MARRIED_POINTS = [
    (30800, 25.00),
    (31000, 27.00),
    (32000, 37.00),
    (35000, 67.00),
    (40000, 117.00),
    (45000, 167.00),
    (50000, 217.00),
    (60000, 424.00),
    (70000, 724.00),
    (80000, 1071.00),
    (105000, 2234.00),
    (125000, 3545.00),
    (150000, 6062.00),
    (200000, 12562.00),
    (300000, 25562.00),
    (500000, 51562.00),
    (700000, 77562.00),
    (800000, 90562.00),
    (895800, 103016.00),
    (895900, 103028.50),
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
