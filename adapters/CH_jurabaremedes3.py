"""Switzerland (Jura / JU): Barème de perception de l'impôt à la source sur les prestations de prévoyance en capital (personnes célibataires, édition 2026).
URL: https://www.jura.ch/Htdocs/Files/v/6082e4eea482154f1fa6e2d13cb8b32d4f3005cf1d8b7e2894ab95618f2ae955.pdf/Bareme-des-prestations-de-prevoyance-en-capital-personnes-seules-edition-2026.pdf?download=1
Fixed-point adapter. Source saved once: raw/CH_jurabaremedes3/source.txt.
Heading 1100:Impôt à la source sur prestations en capital (model gap: CH model does not compute cantonal/federal withholding tax on lump-sum pension payouts).
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_jurabaremedes3'
HEAD = '1100:Impôt à la source sur prestations en capital'
URL = 'https://www.jura.ch/Htdocs/Files/v/6082e4eea482154f1fa6e2d13cb8b32d4f3005cf1d8b7e2894ab95618f2ae955.pdf/Bareme-des-prestations-de-prevoyance-en-capital-personnes-seules-edition-2026.pdf?download=1'
AMOUNTS = [5000, 15000, 25000, 45000, 65000, 100000, 150000, 200000, 250000, 295000]

META = {
    'id': ID,
    'country': 'CH',
    'tax': "Jura impôt à la source sur les prestations de prévoyance en capital (personnes célibataires, 2026)",
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': URL,
    'headings': {HEAD: "Impôt à la source sur prestations de prévoyance en capital (personnes célibataires, JU, CHF)"},
    'families': [
        {
            'name': 'single_capital_benefit',
            'income_key': 'wages',
            'case': {'age': 65, 'married': False, 'children': [], 'household': {'region': 'JU'}},
        },
    ],
    'range': [5000, 295000],
    'step': 1000,
    'edges': [],
}

INPUTS = {
    'montant brut de la prestation en capital': 'extra.capital_benefit / wages (CHF)',
    'canton': 'household.region (JU)',
    'état civil': 'married (False)',
}


def _load_brackets():
    src = os.path.join(F.raw_dir(ID), 'source.txt')
    with open(src, encoding='utf-8') as f:
        text = f.read()
    pat = re.compile(r"(?:SFr\.\s+|^\s*|\s{2,})([\d\x27]+)\s+SFr\.\s+([\d\x27]+)\s+(\d+\.\d{2})\b", re.M)
    brackets = []
    for m in pat.finditer(text):
        lo = int(m.group(1).replace("'", ""))
        hi = int(m.group(2).replace("'", ""))
        rate = float(m.group(3))
        brackets.append((lo, hi, rate))
    brackets.sort(key=lambda b: b[0])
    return brackets


_BRACKETS = None


def get_rate(amount):
    global _BRACKETS
    if _BRACKETS is None:
        _BRACKETS = _load_brackets()
    for lo, hi, rate in _BRACKETS:
        if lo <= amount <= hi:
            return rate
    if amount < _BRACKETS[0][0]:
        return _BRACKETS[0][2]
    return _BRACKETS[-1][2]


def points():
    pts = []
    for amt in AMOUNTS:
        rate = get_rate(amt)
        tax = round(amt * rate / 100.0, 2)
        case = {
            'wages': amt,
            'age': 65,
            'married': False,
            'children': [],
            'household': {'region': 'JU'},
            'extra': {'capital_benefit': amt},
        }
        pts.append(F.pt('single_capital_benefit', case, amt, {HEAD: tax}, note=f'rate {rate:.2f}%'))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
