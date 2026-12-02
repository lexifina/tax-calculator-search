"""Switzerland (Jura / JU): Barème G de perception de l'impôt à la source 2024.
Tarif G: sur les revenus acquis en compensation versés par les assureurs.
URL: https://www.jura.ch/Htdocs/Files/v/4d43e0d33d7a6f36969f9485bc4c08545230bce384ba4ef54c79bc67c727c86c.pdf/Bareme-G-edition-2024.pdf?download=1
Fixed-point adapter. Source saved once: raw/CH_jurabaremege2/source.txt.
Heading 1100 (income tax: cantonal, communal, direct federal).
"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_jurabaremege2'
META = {
    'id': ID,
    'country': 'CH',
    'tax': "Jura impôt à la source (Tarif G, revenus acquis en compensation) 2024",
    'tax_year': '2024',
    'model_year': 2025,
    'kind': 'pdf-example',
    'points': True,
    'currency': 'CHF',
    'url': 'https://www.jura.ch/Htdocs/Files/v/4d43e0d33d7a6f36969f9485bc4c08545230bce384ba4ef54c79bc67c727c86c.pdf/Bareme-G-edition-2024.pdf?download=1',
    'headings': {'1100': "Impôt à la source annuel (cantonal, communal, fédéral direct)"},
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'JU'}}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [], 'household': {'region': 'JU'}}},
    ],
    'range': [6000, 360000],
    'step': 1000,
    'edges': [18000],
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
        r"SFr\.\s+([\d\x27]+)\s+SFr\.\s+([\d\x27]+)\s+([\d\.]+)"
    )
    brackets = []
    for m in pattern.finditer(text):
        m_lo = int(m.group(1).replace("'", ""))
        m_hi = int(m.group(2).replace("'", ""))
        rate = float(m.group(3))
        brackets.append((m_lo, m_hi, rate))
    brackets.sort(key=lambda b: b[0])
    return brackets


_BRACKETS = None


def get_rate(monthly_wage):
    global _BRACKETS
    if _BRACKETS is None:
        _BRACKETS = _load_brackets()
    for m_lo, m_hi, rate in _BRACKETS:
        if m_lo <= monthly_wage <= m_hi:
            return rate
    if monthly_wage < _BRACKETS[0][0]:
        return _BRACKETS[0][2]
    return _BRACKETS[-1][2]


W_POINTS = [
    6000, 12000, 18000, 24000, 30000, 36000, 42000, 48000, 54000, 60000,
    72000, 84000, 96000, 108000, 120000, 150000, 180000, 240000, 300000, 360000
]


def points():
    pts = []
    edges = META['edges']
    for w in W_POINTS:
        m = w / 12.0
        rate = get_rate(m)
        tax = round(w * rate / 100.0, 2)

        # Single
        case_s = {'wages': w, 'age': 40, 'married': False, 'children': [], 'household': {'region': 'JU'}}
        pts.append(F.pt('single', case_s, w, {'1100': tax}, edges))

        # Married
        case_m = {'wages': w, 'age': 40, 'married': True, 'children': [], 'household': {'region': 'JU'}}
        pts.append(F.pt('married', case_m, w, {'1100': tax}, edges))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
