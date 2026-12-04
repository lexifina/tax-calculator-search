"""Gabon: Direction Générale des Impôts (DGI) — IRPP barème & quotient familial (2026).

Official source: https://dgi.ga/particuliers/assiette-et-liquidation-de-lirpp/
(Copyright 2026 Direction Générale des Impôts, Art. 168 & 174 CGI).
Published schedule (FCFA / XAF) on Q = floor(R_net / 1000) * 1000 / P, IRPP brut = K * P:
  0          to  1,500,000 : 0
  1,500,001  to  1,920,000 :  5% * Q -    75,000
  1,920,001  to  2,700,000 : 10% * Q -   171,000
  2,700,001  to  3,600,000 : 15% * Q -   306,000
  3,600,001  to  5,160,000 : 20% * Q -   486,000
  5,160,001  to  7,500,000 : 25% * Q -   744,000
  7,500,001  to 11,000,000 : 30% * Q - 1,119,000
  > 11,000,000             : 35% * Q - 1,669,000
Quotient familial P: single without dependents = 1; married without dependents = 2; +0.5 per dependent child (max 6).
Tested on selfEmployment (direct net taxable income, without unprinted CNSS/TCS payroll rates).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'GA_33d61'

BRACKETS = [
    (1_500_000, 0.00, 0),
    (1_920_000, 0.05, 75_000),
    (2_700_000, 0.10, 171_000),
    (3_600_000, 0.15, 306_000),
    (5_160_000, 0.20, 486_000),
    (7_500_000, 0.25, 744_000),
    (11_000_000, 0.30, 1_119_000),
    (None, 0.35, 1_669_000),
]

BASE_EDGES = [1_500_000, 1_920_000, 2_700_000, 3_600_000, 5_160_000, 7_500_000, 11_000_000]


def _irpp(net_income, parts):
    r = (int(net_income) // 1000) * 1000
    if r <= 0:
        return 0.0
    q = r / float(parts)
    for upper, rate, deduct in BRACKETS:
        if upper is None or q <= upper:
            return round((rate * q - deduct) * parts, 2)
    return 0.0


META = {
    'id': ID,
    'country': 'GA',
    'tax': 'IRPP (Impôt sur le Revenu des Personnes Physiques, DGI Gabon barème)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': 'https://dgi.ga/particuliers/assiette-et-liquidation-de-lirpp/',
    'kind': 'html-table',
    'case_kind': 'household',
    'points': True,
    'currency': 'XAF',
    'headings': {
        '1100:incomeTax': 'IRPP brut (DGI Gabon barème, Art. 168 & 174 CGI)',
    },
    'families': [
        {'name': 'single', 'income_key': 'selfEmployment', 'case': {'age': 35}},
        {'name': 'married', 'income_key': 'selfEmployment', 'case': {'age': 35, 'married': True}},
        {'name': 'married_1ch', 'income_key': 'selfEmployment', 'case': {'age': 35, 'married': True, 'children': [6]}},
        {'name': 'married_2ch', 'income_key': 'selfEmployment', 'case': {'age': 35, 'married': True, 'children': [6, 9]}},
    ],
}

INPUTS = {
    'revenu net imposable (R)': 'selfEmployment (arrondi au millier de FCFA inférieur)',
    'situation de famille / enfants': 'married, children -> nombre de parts P (1 / 2 / 2.5 / 3)',
}


def points():
    pts = []
    specs = [
        ('single', {'age': 35}, 1.0,
         [0, 1_500_000, 1_700_000, 1_920_000, 2_300_000, 2_700_000, 3_200_000,
          3_600_000, 4_500_000, 5_000_000, 5_160_000, 6_500_000, 7_500_000,
          9_000_000, 11_000_000, 15_000_000, 25_000_000]),
        ('married', {'age': 35, 'married': True}, 2.0,
         [3_000_000, 3_840_000, 5_000_000, 5_400_000, 7_200_000, 10_320_000,
          15_000_000, 22_000_000, 30_000_000]),
        ('married_1ch', {'age': 35, 'married': True, 'children': [6]}, 2.5,
         [3_750_000, 4_800_000, 6_750_000, 9_000_000, 12_900_000, 18_750_000,
          27_500_000, 35_000_000]),
        ('married_2ch', {'age': 35, 'married': True, 'children': [6, 9]}, 3.0,
         [4_500_000, 5_760_000, 8_100_000, 10_000_000, 10_800_000, 15_480_000,
          22_500_000, 33_000_000, 45_000_000]),
    ]
    for fam, base_case, parts, amounts in specs:
        edges = [int(round(e * parts)) for e in BASE_EDGES]
        for amt in amounts:
            c = dict(base_case)
            c['selfEmployment'] = amt
            pts.append(F.pt(fam, c, amt, {'1100:incomeTax': _irpp(amt, parts)}, edges=edges))
    return F.number(pts)


run = F.runner(ID, points, raw_name='dgi_ga_irpp_2026.html')
