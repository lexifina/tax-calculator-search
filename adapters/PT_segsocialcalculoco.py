"""Portugal: Social Security Contributions (Taxa Social Única / Código dos Regimes Contributivos, 2026).
Original URL (requires Segurança Social Direta login):
  https://www.seg-social.pt/ptss/pssd/menu/trabalho/remuneracoes-contribuicoes/calculo-contribuicoes
Official alternative URL (Diário da República consolidated law, Lei n.º 110/2009, last version 2026-01-01, official consolidated text; the copy used is not in this repository):
  https://diariodarepublica.pt/dr/legislacao-consolidada/lei/2009-34514575
  - Artigo 53.º (Valor da taxa contributiva global): 34.75% total = 23.75% employer (2200) + 11.00% employee (2100).
  - Artigo 46.º (Delimitação da base de incidência contributiva): gross remuneration, no upper ceiling.
Fixed-point adapter (b01, 2026-11-30). Source saved in raw/PT_segsocialcalculoco_alt/source.txt.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'PT_segsocialcalculoco'
META = {
    'id': ID,
    'country': 'PT',
    'tax': 'Taxa Social Única (Segurança Social employee 11% & employer 23.75%, CRC Art. 53.º, 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'points': True,
    'currency': 'EUR',
    'url': 'https://diariodarepublica.pt/dr/legislacao-consolidada/lei/2009-34514575',
    'headings': {
        '2100': 'Segurança Social trabalhador (11% of gross remuneration, CRC Art. 53.º)',
        '2200': 'Taxa social única entidade empregadora (23.75% of gross remuneration, CRC Art. 53.º)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'filing_status': 'single', 'children': []}},
        {'name': 'married', 'income_key': 'wages', 'case': {'filing_status': 'married', 'spouse_wages': 0, 'children': []}},
    ],
    'law_urls': ['https://diariodarepublica.pt/dr/legislacao-consolidada/lei/2009-34514575'],
}
INPUTS = {'gross annual remuneration (EUR)': 'wages'}

WAGES_SINGLE = [0, 1000, 5000, 10000, 12880, 20000, 30000, 50000, 75000, 100000, 200000]
WAGES_MARRIED = [10000, 25000, 50000]


def points():
    out = []
    for w in WAGES_SINGLE:
        c = {'filing_status': 'single', 'children': [], 'wages': w}
        out.append(F.pt('single', c, w, {'2100': round(w * 0.11, 2), '2200': round(w * 0.2375, 2)}, []))
    for w in WAGES_MARRIED:
        c = {'filing_status': 'married', 'spouse_wages': 0, 'children': [], 'wages': w}
        out.append(F.pt('married', c, w, {'2100': round(w * 0.11, 2), '2200': round(w * 0.2375, 2)}, []))
    return F.number(out)


run = F.runner(ID + '_alt', points)


def snap(x):
    return int(round(x))
