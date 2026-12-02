"""Switzerland (Jura / JU): Barème G de perception de l'impôt à la source 2025.
Tarif G: Sur les revenus acquis en compensation versés par les assureurs.
URL: https://www.jura.ch/Htdocs/Files/v/c195fb0e2edc97936b688c612734210f3fde482d9fc86f997a26d178e1e74e1e.pdf/Bareme-G-edition-2025.pdf?download=1
Fixed-point adapter. Source saved once: raw/CH_jurabaremege3/source.txt.
Heading 1100 (income tax: cantonal, communal, direct federal).
"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_jurabaremege3'
META = {
    'id': ID,
    'country': 'CH',
    'tax': "Jura impôt à la source (Tarif G, revenus acquis en compensation) 2025",
    'tax_year': '2025',
    'model_year': 2025,
    'kind': 'pdf-example',
    'points': True,
    'currency': 'CHF',
    'url': 'https://www.jura.ch/Htdocs/Files/v/c195fb0e2edc97936b688c612734210f3fde482d9fc86f997a26d178e1e74e1e.pdf/Bareme-G-edition-2025.pdf?download=1',
    'headings': {'1100': "Impôt à la source annuel (cantonal, communal, fédéral direct)"},
    'families': [
        {'name': 'compensation_single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'JU'}}},
    ],
    'range': [6000, 360000],
    'step': 1000,
    'edges': [18012],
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
        g = float(m.group(3))
        brackets.append((m_lo, m_hi, g))
    brackets.sort(key=lambda b: b[0])
    return brackets


_BRACKETS = None


def get_rates(monthly_wage):
    global _BRACKETS
    if _BRACKETS is None:
        _BRACKETS = _load_brackets()
    for m_lo, m_hi, g in _BRACKETS:
        if m_lo <= monthly_wage <= m_hi:
            return g
    if monthly_wage < _BRACKETS[0][0]:
        return _BRACKETS[0][2]
    return _BRACKETS[-1][2]


W_POINTS = [
    6000, 12000, 15000, 18000, 18600, 21000, 24000, 30000, 36000, 42000, 48000,
    60000, 72000, 90000, 108000, 132000, 168000, 204000, 240000, 300000, 360000
]


def points():
    pts = []
    edges = META['edges']
    for w in W_POINTS:
        m = w / 12.0
        g = get_rates(m)
        case = {'wages': w, 'age': 40, 'married': False, 'children': [], 'household': {'region': 'JU'}}
        tax = round(w * g / 100.0, 2)
        pts.append(F.pt('compensation_single', case, w, {'1100': tax}, edges))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
