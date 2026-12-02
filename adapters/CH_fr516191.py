"""Switzerland (Fribourg / FR): Barème C de perception de l'impôt à la source 2024.
Tarif C: Couples mariés disposant de deux revenus (Doppelverdiener).
URL: https://www.fr.ch/document/516191
Fixed-point adapter. Source saved once: raw/CH_fr516191/source.txt.
Heading 1100 (income tax: cantonal, communal, direct federal).
"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_fr516191'
META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Fribourg impôt à la source (Tarif C, couples mariés deux revenus)',
    'tax_year': '2024',
    'model_year': 2025,
    'kind': 'table',
    'points': True,
    'currency': 'CHF',
    'url': 'https://www.fr.ch/document/516191',
    'headings': {'1100': 'Impôt à la source annuel'},
    'families': [
        {'name': 'married_dual_c0', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'spouse_wages': 50000, 'children': [], 'household': {'region': 'FR'}}},
        {'name': 'married_dual_c2', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'spouse_wages': 50000, 'children': [8, 10], 'household': {'region': 'FR'}}},
    ],
    'range': [600, 249600],
    'step': 1000,
    'edges': [13800, 16800],
}

INPUTS = {
    'revenu brut annuel': 'wages',
    'canton': 'household.region',
    'situation de famille': 'married / children / dual income',
}


def _load_brackets():
    src_path = os.path.join(F.raw_dir(ID), 'source.txt')
    with open(src_path) as f:
        text = f.read()
    pattern = re.compile(
        r'^\s*([\d\']+)\s*-\s*([\d\']+)\s+([\d\']+)\s*-\s*([\d\']+)\s+'
        r'([\d\.]+)\s+([\d\.]+)\s+([\d\.]+)\s+([\d\.]+)\s+([\d\.]+)\s+'
        r'([\d\.]+)\s+([\d\.]+)\s+([\d\.]+)\s+([\d\.]+)\s+([\d\.]+)',
        re.MULTILINE
    )
    brackets = []
    for m in pattern.finditer(text):
        a_lo = int(m.group(3).replace("'", ""))
        a_hi = int(m.group(4).replace("'", ""))
        rates = [float(m.group(i)) for i in range(5, 15)]
        brackets.append((a_lo, a_hi, rates))
    brackets.sort(key=lambda b: b[0])
    return brackets


_BRACKETS = None


def get_rate(wage, n_children=0):
    global _BRACKETS
    if _BRACKETS is None:
        _BRACKETS = _load_brackets()
    idx = max(0, min(9, n_children))
    for a_lo, a_hi, rates in _BRACKETS:
        if a_lo <= wage <= a_hi:
            return rates[idx]
    return _BRACKETS[-1][2][idx]


W_POINTS = [
    600, 3000, 6000, 9000, 12000, 13800, 14400, 16800, 18000, 21000, 24000, 28000,
    35000, 45000, 60000, 80000, 100000, 130000, 160000, 200000, 249000
]


def points():
    pts = []
    for w in W_POINTS:
        # C0 family (0 children)
        c0_case = {'wages': w, 'age': 40, 'married': True, 'spouse_wages': 50000, 'children': [], 'household': {'region': 'FR'}}
        r0 = get_rate(w, 0)
        t0 = round(w * r0 / 100.0, 2)
        pts.append(F.pt('married_dual_c0', c0_case, w, {'1100': t0}, [13800]))

        # C2 family (2 children)
        c2_case = {'wages': w, 'age': 40, 'married': True, 'spouse_wages': 50000, 'children': [8, 10], 'household': {'region': 'FR'}}
        r2 = get_rate(w, 2)
        t2 = round(w * r2 / 100.0, 2)
        pts.append(F.pt('married_dual_c2', c2_case, w, {'1100': t2}, [16800]))

    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
