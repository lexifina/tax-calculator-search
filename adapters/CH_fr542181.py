"""Switzerland (Fribourg / FR): Barème G de perception de l'impôt à la source 2025.
Tarif G: Revenus acquis en compensation qui ne sont pas versés par l'intermédiaire de l'employeur (G0).
URL: https://www.fr.ch/document/542181
Fixed-point adapter. Source saved once: raw/CH_fr542181/source.txt.
Heading 1100 (income tax: cantonal, communal, direct federal).
"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_fr542181'
META = {
    'id': ID,
    'country': 'CH',
    'tax': "Fribourg impôt à la source (Tarif G0, revenus acquis en compensation)",
    'tax_year': '2025',
    'model_year': 2025,
    'kind': 'table',
    'points': True,
    'currency': 'CHF',
    'url': 'https://www.fr.ch/document/542181',
    'headings': {'1100': 'Impôt à la source annuel'},
    'families': [
        {'name': 'compensation_single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'FR'}}},
    ],
    'range': [600, 249600],
    'step': 1000,
    'edges': [13800],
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
    for m in re.finditer(r'(\d[\d\']*)\s*-\s*(\d[\d\']*)\s+(\d[\d\']*)\s*-\s*(\d[\d\']*)\s+([0-9.]+)', text):
        a_lo = int(m.group(3).replace("'", ""))
        a_hi = int(m.group(4).replace("'", ""))
        g0 = float(m.group(5))
        brackets.append((a_lo, a_hi, g0))
    brackets.sort(key=lambda b: b[0])
    return brackets


_BRACKETS = None


def get_rates(wage):
    global _BRACKETS
    if _BRACKETS is None:
        _BRACKETS = _load_brackets()
    for a_lo, a_hi, g0 in _BRACKETS:
        if a_lo <= wage <= a_hi:
            return g0
    return _BRACKETS[-1][2]


W_POINTS = [
    600, 5000, 10000, 13800, 14400, 20000, 25000, 30000, 35000, 42000,
    50000, 60000, 75000, 90000, 110000, 135000, 165000, 200000, 225000, 249000
]


def points():
    pts = []
    edges = META['edges']
    for w in W_POINTS:
        g0 = get_rates(w)
        case = {'wages': w, 'age': 40, 'married': False, 'children': [], 'household': {'region': 'FR'}}
        tax = round(w * g0 / 100.0, 2)
        pts.append(F.pt('compensation_single', case, w, {'1100': tax}, edges))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
