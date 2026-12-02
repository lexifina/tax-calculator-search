"""Switzerland (Fribourg / FR): Barème A de perception de l'impôt à la source 2025.
Tarif A: Personnes seules sans enfants à charge (A0).
URL: https://www.fr.ch/document/542166
Fixed-point adapter. Source saved once: raw/CH_fr542166/source.txt.
Heading 1100 (income tax: cantonal, communal, direct federal).
"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_fr542166'
META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Fribourg impôt à la source (Tarif A0, personnes seules sans enfants)',
    'tax_year': '2025',
    'model_year': 2025,
    'kind': 'table',
    'points': True,
    'currency': 'CHF',
    'url': 'https://www.fr.ch/document/542166',
    'headings': {'1100': 'Impôt à la source annuel'},
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'FR'}}},
    ],
    'range': [600, 249600],
    'step': 1000,
    'edges': [13200],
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
    for m in re.finditer(r'(\d[\d\']*)\s*-\s*(\d[\d\']*)\s+(\d[\d\']*)\s*-\s*(\d[\d\']*)\s+(\d+\.\d{2})', text):
        a_lo = int(m.group(3).replace("'", ""))
        a_hi = int(m.group(4).replace("'", ""))
        rate = float(m.group(5))
        brackets.append((a_lo, a_hi, rate))
    brackets.sort(key=lambda b: b[0])
    return brackets


_BRACKETS = None


def get_rate(wage):
    global _BRACKETS
    if _BRACKETS is None:
        _BRACKETS = _load_brackets()
    for a_lo, a_hi, rate in _BRACKETS:
        if a_lo <= wage <= a_hi:
            return rate
    return _BRACKETS[-1][2]


W_POINTS = [
    600, 3000, 6000, 9000, 12000, 13200, 13500, 15000, 18000, 21000, 24000, 28000,
    31500, 35000, 40000, 45000, 50000, 55000, 60000, 70000, 80000, 90000, 100000,
    115000, 130000, 145000, 160000, 175000, 190000, 205000, 220000, 235000, 249000
]


def points():
    pts = []
    edges = META['edges']
    for w in W_POINTS:
        case = {'wages': w, 'age': 40, 'married': False, 'children': [], 'household': {'region': 'FR'}}
        rate = get_rate(w)
        tax = round(w * rate / 100.0, 2)
        pts.append(F.pt('single', case, w, {'1100': tax}, edges))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
