"""Switzerland: Direct federal tax (impôt fédéral direct / direkte Bundessteuer) 2026.
Tableau servant à calculer l’impôt fédéral direct des personnes physiques 2026 (Form. 58 c - 2026, ESTV / DVS).
Published by Neuchâtel tax service (SCCO).
URL: https://www.ne.ch/sites/default/files/2026-03/SCCO_bareme_IFD_PP_2026.pdf
Fixed-point adapter. Source saved once: raw/CH_nesccobarem6/source.txt.
Heading 1100: Impôt fédéral direct pour 1 an.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_nesccobarem6'
META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Direct federal tax (impôt fédéral direct des personnes physiques 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': 'https://www.ne.ch/sites/default/files/2026-03/SCCO_bareme_IFD_PP_2026.pdf',
    'headings': {'1100': 'Impôt fédéral direct pour 1 an'},
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': []}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': []}},
    ],
    'range': [18500, 950000],
    'step': 1000,
    'edges': [18500, 33000, 941200],
    'note': "Tableau servant à calculer l'impôt fédéral direct des personnes physiques (Barème IFD PP 2026, Form. 58 c - 2026, ESTV / DVS).",
}

INPUTS = {
    'revenu imposable': 'wages',
    'situation de famille': 'married',
}

# (taxable income, base federal tax) as published in table
SINGLE_POINTS = [
    (18500, 25.41),
    (19000, 29.26),
    (20000, 36.96),
    (25000, 75.46),
    (30000, 113.96),
    (33000, 137.06),
    (35000, 154.44),
    (40000, 198.44),
    (50000, 400.80),
    (60000, 671.40),
    (75000, 1116.90),
    (90000, 2024.35),
    (100000, 2684.35),
    (125000, 4688.55),
    (155000, 7625.55),
    (200000, 12903.35),
    (300000, 26103.35),
    (500000, 52503.35),
    (700000, 78903.35),
    (941200, 108238.00),
    (941300, 108249.50),
    (950000, 109250.00),
]

MARRIED_POINTS = [
    (33000, 33.00),
    (34000, 43.00),
    (35000, 53.00),
    (40000, 103.00),
    (45000, 153.00),
    (50000, 203.00),
    (60000, 369.00),
    (70000, 656.00),
    (75000, 806.00),
    (90000, 1365.00),
    (100000, 1816.00),
    (125000, 3273.00),
    (155000, 6030.00),
    (200000, 11880.00),
    (300000, 24880.00),
    (400000, 37880.00),
    (500000, 50880.00),
    (700000, 76880.00),
    (800000, 89880.00),
    (941200, 108236.00),
    (941300, 108249.00),
    (950000, 109250.00),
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
