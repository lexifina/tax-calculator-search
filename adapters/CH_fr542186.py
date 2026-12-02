"""Switzerland (Fribourg / FR): Barème H de perception de l'impôt à la source 2025.
Tarif H: Personnes seules avec enfants à charge (H1, H2).
URL: https://www.fr.ch/document/542186
Fixed-point adapter. Source saved once: raw/CH_fr542186/source.txt.
Heading 1100 (income tax: cantonal, communal, direct federal).
"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_fr542186'
META = {
    'id': ID,
    'country': 'CH',
    'tax': "Fribourg impôt à la source (Tarif H, personnes seules avec enfants à charge)",
    'tax_year': '2025',
    'model_year': 2025,
    'kind': 'table',
    'points': True,
    'currency': 'CHF',
    'url': 'https://www.fr.ch/document/542186',
    'headings': {'1100': 'Impôt à la source annuel'},
    'families': [
        {'name': 'single_1c', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [8], 'household': {'region': 'FR'}}},
        {'name': 'single_2c', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [8, 10], 'household': {'region': 'FR'}}},
    ],
    'range': [600, 249600],
    'step': 1000,
    'edges': [31800, 43200],
}

INPUTS = {
    'revenu brut annuel': 'wages',
    'canton': 'household.region',
    'situation de famille': 'married / children',
}


def _load_brackets():
    src_path = os.path.join(F.raw_dir(ID), 'source.txt')
    with open(src_path) as f:
        text = f.read()
    brackets = []
    pattern = r"(\d[\d']*)\s*-\s*(\d[\d']*)\s+(\d[\d']*)\s*-\s*(\d[\d']*)\s+([0-9.]+)\s+([0-9.]+)"
    for m in re.finditer(pattern, text):
        a_lo = int(m.group(3).replace("'", ""))
        a_hi = int(m.group(4).replace("'", ""))
        h1 = float(m.group(5))
        h2 = float(m.group(6))
        brackets.append((a_lo, a_hi, h1, h2))
    brackets.sort(key=lambda b: b[0])
    return brackets


_BRACKETS = None


def get_rates(wage):
    global _BRACKETS
    if _BRACKETS is None:
        _BRACKETS = _load_brackets()
    for a_lo, a_hi, h1, h2 in _BRACKETS:
        if a_lo <= wage <= a_hi:
            return h1, h2
    return _BRACKETS[-1][2], _BRACKETS[-1][3]


W_POINTS = [
    600, 5000, 10000, 15000, 20000, 25000, 31200, 31800, 35000, 42600,
    43200, 50000, 60000, 75000, 90000, 110000, 135000, 165000, 200000, 249000
]


def points():
    pts = []
    edges = META['edges']
    for w in W_POINTS:
        h1, h2 = get_rates(w)
        # H1: single, 1 child
        case_1c = {'wages': w, 'age': 40, 'married': False, 'children': [8], 'household': {'region': 'FR'}}
        tax_1c = round(w * h1 / 100.0, 2)
        pts.append(F.pt('single_1c', case_1c, w, {'1100': tax_1c}, edges))

        # H2: single, 2 children
        case_2c = {'wages': w, 'age': 40, 'married': False, 'children': [8, 10], 'household': {'region': 'FR'}}
        tax_2c = round(w * h2 / 100.0, 2)
        pts.append(F.pt('single_2c', case_2c, w, {'1100': tax_2c}, edges))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
