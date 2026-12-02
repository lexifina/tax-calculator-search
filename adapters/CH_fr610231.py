"""Switzerland (Fribourg / FR): Barème C de perception de l'impôt à la source 2027.
Tarif C: Couples mariés disposant de deux revenus (C0, C1).
URL: https://www.fr.ch/document/610231
Fixed-point adapter. Source saved once: raw/CH_fr610231/source.txt.
Heading 1100 (income tax: cantonal, communal, direct federal).
"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_fr610231'
META = {
    'id': ID,
    'country': 'CH',
    'tax': "Fribourg impôt à la source (Tarif C, couples mariés avec deux revenus 2027)",
    'tax_year': '2027',
    'model_year': 2026,
    'kind': 'table',
    'points': True,
    'currency': 'CHF',
    'url': 'https://www.fr.ch/document/610231',
    'headings': {'1100': 'Impôt à la source annuel'},
    'families': [
        {'name': 'married_2earners_0c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'spouse': {'wages': 40000, 'age': 40}, 'children': [], 'household': {'region': 'FR'}}},
        {'name': 'married_2earners_1c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'spouse': {'wages': 40000, 'age': 40}, 'children': [8], 'household': {'region': 'FR'}}},
    ],
    'range': [600, 249600],
    'step': 1000,
    'edges': [18000, 24600],
}

INPUTS = {
    'revenu brut annuel': 'wages',
    'canton': 'household.region',
    'situation de famille': 'married / spouse / children',
}


def _load_brackets():
    src_path = os.path.join(F.raw_dir(ID), 'source.txt')
    with open(src_path) as f:
        text = f.read()
    brackets = []
    for m in re.finditer(r'(\d[\d\x27]*)\s*-\s*(\d[\d\x27]*)\s+(\d[\d\x27]*)\s*-\s*(\d[\d\x27]*)\s+([0-9.]+)\s+([0-9.]+)', text):
        a_lo = int(m.group(3).replace("'", ""))
        a_hi = int(m.group(4).replace("'", ""))
        c0 = float(m.group(5))
        c1 = float(m.group(6))
        brackets.append((a_lo, a_hi, c0, c1))
    brackets.sort(key=lambda b: b[0])
    return brackets


_BRACKETS = None


def get_rates(wage):
    global _BRACKETS
    if _BRACKETS is None:
        _BRACKETS = _load_brackets()
    for a_lo, a_hi, c0, c1 in _BRACKETS:
        if a_lo <= wage <= a_hi:
            return c0, c1
    return _BRACKETS[-1][2], _BRACKETS[-1][3]


W_POINTS = [
    600, 5000, 10000, 14000, 18000, 18600, 22000, 24600, 25200, 30000,
    36000, 45000, 55000, 70000, 85000, 105000, 130000, 160000, 200000, 249000
]


def points():
    pts = []
    edges = META['edges']
    for w in W_POINTS:
        c0, c1 = get_rates(w)
        # C0: married 2-earners, 0 children
        case_0c = {'wages': w, 'age': 40, 'married': True, 'spouse': {'wages': 40000, 'age': 40}, 'children': [], 'household': {'region': 'FR'}}
        tax_0c = round(w * c0 / 100.0, 2)
        pts.append(F.pt('married_2earners_0c', case_0c, w, {'1100': tax_0c}, edges))

        # C1: married 2-earners, 1 child
        case_1c = {'wages': w, 'age': 40, 'married': True, 'spouse': {'wages': 40000, 'age': 40}, 'children': [8], 'household': {'region': 'FR'}}
        tax_1c = round(w * c1 / 100.0, 2)
        pts.append(F.pt('married_2earners_1c', case_1c, w, {'1100': tax_1c}, edges))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
