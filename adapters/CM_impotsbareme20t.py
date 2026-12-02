"""Cameroon: Direction Générale des Impôts (DGI) - Barème indicatif de liquidation
de la Taxe de Développement Local (TDL) retenue sur le salaire de base.
Source URL: https://impots.cm/sites/default/files/documents/BAREME%20TDL_DSSI%20final.pdf
Published monthly scale for employees:
  < 62,000 XAF/mo: 0 XAF (annual 0)
  62,000 - 75,000 XAF/mo: 250 XAF/mo (annual 3,000 XAF)
  75,250 - 100,000 XAF/mo: 500 XAF/mo (annual 6,000 XAF)
  100,250 - 125,000 XAF/mo: 750 XAF/mo (annual 9,000 XAF)
  125,250 - 150,000 XAF/mo: 1,000 XAF/mo (annual 12,000 XAF)
  150,250 - 200,000 XAF/mo: 1,250 XAF/mo (annual 15,000 XAF)
  200,250 - 250,000 XAF/mo: 1,500 XAF/mo (annual 18,000 XAF)
  250,250 - 300,000 XAF/mo: 2,000 XAF/mo (annual 24,000 XAF)
  300,250 - 500,000 XAF/mo: 2,250 XAF/mo (annual 27,000 XAF)
  > 500,000 XAF/mo: 2,500 XAF/mo (annual 30,000 XAF)
Compared with the model head localIncomeTax (TDL + CAC).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CM_impotsbareme20t'
URL = 'https://impots.cm/sites/default/files/documents/BAREME%20TDL_DSSI%20final.pdf'
RAW_FILE = os.path.join(F.raw_dir(ID), 'bareme.pdf')
KEY = '1100:localIncomeTax'

EDGES = [744_000, 900_000, 1_200_000, 1_500_000, 1_800_000, 2_400_000, 3_000_000, 3_600_000, 6_000_000]
WAGES = [
    500_000, 700_000, 744_000, 840_000, 900_000, 1_000_000, 1_200_000,
    1_320_000, 1_500_000, 1_600_000, 1_800_000, 2_000_000, 2_400_000,
    2_600_000, 3_000_000, 3_200_000, 3_600_000, 4_000_000, 6_000_000,
    7_200_000, 10_000_000
]

META = {
    'id': ID,
    'country': 'CM',
    'tax': 'Taxe de Développement Local (TDL)',
    'tax_year': '2025',
    'model_year': 2025,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'XAF',
    'url': URL,
    'headings': {KEY: 'Taxe de Développement Local (TDL)'},
    'families': [{'name': 'single', 'income_key': 'wages', 'case': {'age': 40}}],
    'range': [500_000, 10_000_000],
    'step': 1,
    'edges': EDGES,
    'note': 'DGI Barème indicatif de liquidation de la TDL retenue sur le salaire de base',
}
INPUTS = {'salaire de base': 'wages'}


def tdl_annual(annual_wage):
    m = int(round(annual_wage / 12.0))
    if m < 62_000:
        return 0
    elif m <= 75_000:
        return 3_000
    elif m <= 100_000:
        return 6_000
    elif m <= 125_000:
        return 9_000
    elif m <= 150_000:
        return 12_000
    elif m <= 200_000:
        return 15_000
    elif m <= 250_000:
        return 18_000
    elif m <= 300_000:
        return 24_000
    elif m <= 500_000:
        return 27_000
    else:
        return 30_000


def points():
    out = []
    for w in WAGES:
        o = {KEY: tdl_annual(w)}
        out.append(F.pt('single', {'wages': w, 'age': 40}, w, o, EDGES))
    return F.number(out)


run = F.runner(ID, points, raw_name='bareme.pdf')


def snap(x):
    return int(round(x))
