"""Switzerland (Fribourg / FR): Barème B de perception de l'impôt à la source 2027.
Tarif B: Couples mariés disposant d'un seul revenu (B0, B1).
URL: https://www.fr.ch/document/610236
Fixed-point adapter. Source saved once: raw/CH_fr610236/source.txt.
Heading 1100 (income tax: cantonal, communal, direct federal).
"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_fr610236'
META = {
    'id': ID,
    'country': 'CH',
    'tax': "Fribourg impôt à la source (Tarif B, couples mariés avec un seul revenu 2027)",
    'tax_year': '2027',
    'model_year': 2026,
    'kind': 'table',
    'points': True,
    'currency': 'CHF',
    'url': 'https://www.fr.ch/document/610236',
    'headings': {'1100': 'Impôt à la source annuel'},
    'families': [
        {'name': 'married_0c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [], 'household': {'region': 'FR'}}},
        {'name': 'married_1c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [8], 'household': {'region': 'FR'}}},
    ],
    'range': [600, 249600],
    'step': 1000,
    'edges': [27600, 40200],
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
    for m in re.finditer(r'(\d[\d\x27]*)\s*-\s*(\d[\d\x27]*)\s+(\d[\d\x27]*)\s*-\s*(\d[\d\x27]*)\s+([0-9.]+)\s+([0-9.]+)', text):
        a_lo = int(m.group(3).replace("'", ""))
        a_hi = int(m.group(4).replace("'", ""))
        b0 = float(m.group(5))
        b1 = float(m.group(6))
        brackets.append((a_lo, a_hi, b0, b1))
    brackets.sort(key=lambda b: b[0])
    return brackets


_BRACKETS = None


def get_rates(wage):
    global _BRACKETS
    if _BRACKETS is None:
        _BRACKETS = _load_brackets()
    for a_lo, a_hi, b0, b1 in _BRACKETS:
        if a_lo <= wage <= a_hi:
            return b0, b1
    return _BRACKETS[-1][2], _BRACKETS[-1][3]


W_POINTS = [
    600, 5000, 10000, 15000, 20000, 27600, 28200, 34000, 40200, 40800,
    50000, 60000, 75000, 90000, 110000, 135000, 165000, 200000, 225000, 249000
]


def points():
    pts = []
    edges = META['edges']
    for w in W_POINTS:
        b0, b1 = get_rates(w)
        # B0: married, 0 children
        case_0c = {'wages': w, 'age': 40, 'married': True, 'children': [], 'household': {'region': 'FR'}}
        tax_0c = round(w * b0 / 100.0, 2)
        pts.append(F.pt('married_0c', case_0c, w, {'1100': tax_0c}, edges))

        # B1: married, 1 child
        case_1c = {'wages': w, 'age': 40, 'married': True, 'children': [8], 'household': {'region': 'FR'}}
        tax_1c = round(w * b1 / 100.0, 2)
        pts.append(F.pt('married_1c', case_1c, w, {'1100': tax_1c}, edges))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
