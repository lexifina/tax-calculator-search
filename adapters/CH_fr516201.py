"""Switzerland (Fribourg / FR): Barème H de perception de l'impôt à la source 2024.
Tarif H: Personnes seules avec enfants à charge (Alleinstehende Personen mit Kinderunterhaltspflicht).
URL: https://www.fr.ch/document/516201
Fixed-point adapter. Source saved once: raw/CH_fr516201/source.txt.
Heading 1100 (income tax: cantonal, communal, direct federal).
"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_fr516201'
META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Fribourg impôt à la source (Tarif H, personnes seules avec enfants)',
    'tax_year': '2024',
    'model_year': 2025,
    'kind': 'table',
    'points': True,
    'currency': 'CHF',
    'url': 'https://www.fr.ch/document/516201',
    'headings': {'1100': 'Impôt à la source annuel'},
    'families': [
        {'name': 'single_parent_h1', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [8], 'household': {'region': 'FR'}}},
        {'name': 'single_parent_h2', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [8, 10], 'household': {'region': 'FR'}}},
    ],
    'range': [600, 249600],
    'step': 1000,
    'edges': [15000, 16200],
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
    pattern = re.compile(
        r"^\s*([\d\']+)\s*-\s*([\d\']+)\s+([\d\']+)\s*-\s*([\d\']+)\s+"
        r"([\d\.]+)\s+([\d\.]+)\s+([\d\.]+)\s+([\d\.]+)\s+([\d\.]+)\s+"
        r"([\d\.]+)\s+([\d\.]+)\s+([\d\.]+)\s+([\d\.]+)",
        re.MULTILINE
    )
    brackets = []
    for m in pattern.finditer(text):
        a_lo = int(m.group(3).replace("'", ""))
        a_hi = int(m.group(4).replace("'", ""))
        rates = [float(x) for x in m.groups()[4:]]
        brackets.append((a_lo, a_hi, rates))
    brackets.sort(key=lambda b: b[0])
    return brackets


_BRACKETS = None


def get_rate(wage, n_children=1):
    global _BRACKETS
    if _BRACKETS is None:
        _BRACKETS = _load_brackets()
    idx = max(0, min(8, n_children - 1))
    for a_lo, a_hi, rates in _BRACKETS:
        if a_lo <= wage <= a_hi:
            return rates[idx]
    return _BRACKETS[-1][2][idx]


W_POINTS = [
    600, 3000, 6000, 9000, 12000, 15000, 15600, 16200, 18000, 21000, 24000, 30000,
    40000, 50000, 65000, 80000, 100000, 130000, 160000, 200000
]


def points():
    pts = []
    for w in W_POINTS:
        # H1 family (1 child)
        h1_case = {'wages': w, 'age': 40, 'married': False, 'children': [8], 'household': {'region': 'FR'}}
        r1 = get_rate(w, 1)
        t1 = round(w * r1 / 100.0, 2)
        pts.append(F.pt('single_parent_h1', h1_case, w, {'1100': t1}, [15000]))

        # H2 family (2 children)
        h2_case = {'wages': w, 'age': 40, 'married': False, 'children': [8, 10], 'household': {'region': 'FR'}}
        r2 = get_rate(w, 2)
        t2 = round(w * r2 / 100.0, 2)
        pts.append(F.pt('single_parent_h2', h2_case, w, {'1100': t2}, [16200]))

    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
