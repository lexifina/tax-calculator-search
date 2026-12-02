"""Switzerland (Jura / JU): Barème C de perception de l'impôt à la source 2024.
Tarif C: Personnes mariées, doubles gains en SUISSE ou à L'ETRANGER (C0, C1).
URL: https://www.jura.ch/Htdocs/Files/v/77a74c1168b714b4404035ad335746381c254d5be9d0f624a3239ff955d34849.pdf/Bareme-C-edition-2024.pdf?download=1
Fixed-point adapter. Source saved once: raw/CH_jurabaremece2/source.txt.
Heading 1100 (income tax: cantonal, communal, direct federal).
"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_jurabaremece2'
META = {
    'id': ID,
    'country': 'CH',
    'tax': "Jura impôt à la source (Tarif C, personnes mariées double gain) 2024",
    'tax_year': '2024',
    'model_year': 2025,
    'kind': 'pdf-example',
    'points': True,
    'currency': 'CHF',
    'url': 'https://www.jura.ch/Htdocs/Files/v/77a74c1168b714b4404035ad335746381c254d5be9d0f624a3239ff955d34849.pdf/Bareme-C-edition-2024.pdf?download=1',
    'headings': {'1100': "Impôt à la source annuel (cantonal, communal, fédéral direct)"},
    'families': [
        {'name': 'married_2earners_0c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'spouse': {'wages': 40000, 'age': 40}, 'children': [], 'household': {'region': 'JU'}}},
        {'name': 'married_2earners_1c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'spouse': {'wages': 40000, 'age': 40}, 'children': [8], 'household': {'region': 'JU'}}},
    ],
    'range': [6000, 360000],
    'step': 1000,
    'edges': [13200, 18600],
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
    pattern = re.compile(
        r"SFr\.\s+([\d\x27]+)\s+SFr\.\s+([\d\x27]+)\s+([\d\.]+)\s+([\d\.]+)"
    )
    brackets = []
    for m in pattern.finditer(text):
        m_lo = int(m.group(1).replace("'", ""))
        m_hi = int(m.group(2).replace("'", ""))
        c0 = float(m.group(3))
        c1 = float(m.group(4))
        brackets.append((m_lo, m_hi, c0, c1))
    brackets.sort(key=lambda b: b[0])
    return brackets


_BRACKETS = None


def get_rates(monthly_wage):
    global _BRACKETS
    if _BRACKETS is None:
        _BRACKETS = _load_brackets()
    for m_lo, m_hi, c0, c1 in _BRACKETS:
        if m_lo <= monthly_wage <= m_hi:
            return c0, c1
    if monthly_wage < _BRACKETS[0][0]:
        return _BRACKETS[0][2], _BRACKETS[0][3]
    return _BRACKETS[-1][2], _BRACKETS[-1][3]


W_POINTS = [
    6000, 12000, 15000, 18000, 21000, 24000, 30000, 36000, 42000, 48000,
    60000, 72000, 90000, 108000, 132000, 168000, 204000, 240000, 300000, 360000
]


def points():
    pts = []
    edges = META['edges']
    for w in W_POINTS:
        m = w / 12.0
        c0, c1 = get_rates(m)

        # C0: married 2-earners, 0 children
        case_0c = {'wages': w, 'age': 40, 'married': True, 'spouse': {'wages': 40000, 'age': 40}, 'children': [], 'household': {'region': 'JU'}}
        tax_0c = round(w * c0 / 100.0, 2)
        pts.append(F.pt('married_2earners_0c', case_0c, w, {'1100': tax_0c}, edges))

        # C1: married 2-earners, 1 child
        case_1c = {'wages': w, 'age': 40, 'married': True, 'spouse': {'wages': 40000, 'age': 40}, 'children': [8], 'household': {'region': 'JU'}}
        tax_1c = round(w * c1 / 100.0, 2)
        pts.append(F.pt('married_2earners_1c', case_1c, w, {'1100': tax_1c}, edges))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
