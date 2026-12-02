"""Switzerland: Direct federal tax (impôt fédéral direct / direkte Bundessteuer) 2021.
Tableau servant à calculer l'impôt fédéral direct des personnes physiques 2021 (Form. 58 c - 2021, ESTV / DVS).
Published by Neuchâtel tax service (SCCO).
URL: https://www.ne.ch/sites/default/files/2025-07/SCCO_bareme_IFD_PP_2021.pdf
Fixed-point adapter. Source saved once: raw/CH_nesccobarem8/source.txt.
Heading 1100: Impôt fédéral direct pour 1 an.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_nesccobarem8'
META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Direct federal tax (impôt fédéral direct des personnes physiques 2021)',
    'tax_year': '2021',
    'model_year': 2025,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': 'https://www.ne.ch/sites/default/files/2025-07/SCCO_bareme_IFD_PP_2021.pdf',
    'headings': {'1100': "Impôt fédéral direct pour 1 an"},
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': []}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': []}},
    ],
    'range': [17800, 900000],
    'step': 1000,
    'edges': [17800, 30800, 895900],
    'note': "Tableau servant à calculer l'impôt fédéral direct des personnes physiques (Barème IFD PP 2021, Form. 58 c - 2021, ESTV / DVS).",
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
    (30800, 125.51),
    (35000, 161.57),
    (40000, 205.57),
    (50000, 444.94),
    (60000, 724.76),
    (70000, 1021.76),
    (78200, 1435.20),
    (90300, 2233.80),
    (103500, 3105.00),
    (120000, 4554.80),
    (150000, 7533.60),
    (200000, 13561.60),
    (300000, 26761.60),
    (500000, 53161.60),
    (700000, 79561.60),
    (800000, 92000.00),
    (895900, 103028.50),
]

MARRIED_POINTS = [
    (30800, 25.00),
    (31600, 33.00),
    (35000, 67.00),
    (40000, 117.00),
    (45000, 167.00),
    (50000, 217.00),
    (55300, 314.00),
    (60000, 424.00),
    (70000, 724.00),
    (78200, 999.00),
    (90300, 1483.00),
    (103500, 2144.00),
    (120000, 3187.00),
    (150000, 6062.00),
    (200000, 12562.00),
    (300000, 25562.00),
    (400000, 38562.00),
    (500000, 51562.00),
    (700000, 77562.00),
    (800000, 90562.00),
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
