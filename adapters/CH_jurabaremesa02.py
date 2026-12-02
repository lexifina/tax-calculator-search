"""Switzerland (Jura / JU): Barèmes A0 et H1 de perception de l'impôt à la source 2023.
Tarif A0: Personnes seules sans enfant (célibataires, concubins, séparés, divorcés, veufs).
Tarif H1: Personnes seules avec 1 enfant à charge.
URL: https://www.jura.ch/Htdocs/Files/v/94ef34a7d8ed2fbb8a7be8e5971bfa4a880b7793fc12fda922e95d5c23a49dac.pdf/Baremes-A0-H1-H8-edition-2023.pdf?download=1
Fixed-point adapter. Source saved once: raw/CH_jurabaremesa02/source.txt.
Heading 1100 (income tax: cantonal, communal, direct federal).
"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_jurabaremesa02'
META = {
    'id': ID,
    'country': 'CH',
    'tax': "Jura impôt à la source (Tarif A0 / H1, personnes seules) 2023",
    'tax_year': '2023',
    'model_year': 2023,
    'kind': 'pdf-example',
    'points': True,
    'currency': 'CHF',
    'url': 'https://www.jura.ch/Htdocs/Files/v/94ef34a7d8ed2fbb8a7be8e5971bfa4a880b7793fc12fda922e95d5c23a49dac.pdf/Baremes-A0-H1-H8-edition-2023.pdf?download=1',
    'headings': {'1100': "Impôt à la source annuel (cantonal, communal, fédéral direct)"},
    'families': [
        {'name': 'single_0c', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'JU'}}},
        {'name': 'single_1c', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [8], 'household': {'region': 'JU'}}},
    ],
    'range': [6000, 360000],
    'step': 1000,
    'edges': [10800, 31200],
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
        r"SFr\.\s+([\d\x27]+)\s+SFr\.\s+([\d\x27]+)\s+([\d\.]+)\s+([\d\.]+)"
    )
    brackets = []
    for m in pattern.finditer(text):
        m_lo = int(m.group(1).replace("'", ""))
        m_hi = int(m.group(2).replace("'", ""))
        a0 = float(m.group(3))
        h1 = float(m.group(4))
        brackets.append((m_lo, m_hi, a0, h1))
    brackets.sort(key=lambda b: b[0])
    return brackets


_BRACKETS = None


def get_rates(monthly_wage):
    global _BRACKETS
    if _BRACKETS is None:
        _BRACKETS = _load_brackets()
    for m_lo, m_hi, a0, h1 in _BRACKETS:
        if m_lo <= monthly_wage <= m_hi:
            return a0, h1
    if monthly_wage < _BRACKETS[0][0]:
        return _BRACKETS[0][2], _BRACKETS[0][3]
    return _BRACKETS[-1][2], _BRACKETS[-1][3]


W_POINTS = [
    6000, 10800, 12000, 18000, 24000, 30000, 31200, 36000, 42000, 48000,
    60000, 72000, 90000, 108000, 132000, 168000, 204000, 240000, 300000, 360000
]


def points():
    pts = []
    edges = META['edges']
    for w in W_POINTS:
        m = w / 12.0
        a0, h1 = get_rates(m)

        # A0: single, 0 children
        case_0c = {'wages': w, 'age': 40, 'married': False, 'children': [], 'household': {'region': 'JU'}}
        tax_0c = round(w * a0 / 100.0, 2)
        pts.append(F.pt('single_0c', case_0c, w, {'1100': tax_0c}, edges))

        # H1: single, 1 child
        case_1c = {'wages': w, 'age': 40, 'married': False, 'children': [8], 'household': {'region': 'JU'}}
        tax_1c = round(w * h1 / 100.0, 2)
        pts.append(F.pt('single_1c', case_1c, w, {'1100': tax_1c}, edges))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
