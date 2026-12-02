"""Ecuador: SRI Impuesto a la Renta sobre Herencias, Legados y Donaciones, Año 2026 (Resolución NAC-DGERCGC25-00000043).
URL: https://www.sri.gob.ec/o/sri-portlet-biblioteca-alfresco-internet/descargar/ac3a6ab4-a60b-4892-8ecf-0f5b939169ae/Tablas%20de%20C%c3%a1lculo%20de%20Impuesto%20a%20la%20Renta%20Herencias%20y%20Legados.pdf
Fixed-point adapter (worker b66, 30 Nov 2026). Source saved once: raw/EC_herencias_tablas_2026/source.txt.
Published 2026 table (Año 2026 - En dólares):
  0 - 78,527: 0 + 0%
  78,527 - 157,053: 0 + 5%
  157,053 - 314,108: 3,926 + 10%
  314,108 - 471,193: 19,632 + 15%
  471,193 - 628,268: 43,195 + 20%
  628,268 - 785,321: 74,609 + 25%
  785,321 - 942,353: 113,873 + 30%
  942,353+: 160,982 + 35%
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'EC_herencias_tablas_2026'
URL = 'https://www.sri.gob.ec/o/sri-portlet-biblioteca-alfresco-internet/descargar/ac3a6ab4-a60b-4892-8ecf-0f5b939169ae/Tablas%20de%20C%c3%a1lculo%20de%20Impuesto%20a%20la%20Renta%20Herencias%20y%20Legados.pdf'

META = {
    'id': ID,
    'country': 'EC',
    'tax': 'Impuesto a la Renta sobre Herencias, Legados y Donaciones (2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'transfer',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {'4300': 'Impuesto a la renta sobre herencias, legados y donaciones'},
    'families': [{'name': 'inheritance', 'income_key': 'amount', 'case': {'kind': 'transfer', 'transfer': 'inheritance', 'relation': 'other'}}],
    'law_urls': [URL],
    'law_keywords': ['NAC-DGERCGC25-00000043', 'Herencias', 'Legados', '78.527', '2026'],
    'note': 'Official SRI 2026 progressive table for inheritances, legacies and donations (NAC-DGERCGC25-00000043, 2S R.O. 194 of 30/12/2025).',
}

INPUTS = {'base imponible herencia/donacion (USD)': 'amount'}

BRACKETS = [
    (0, 78_527, 0, 0.00),
    (78_527, 157_053, 0, 0.05),
    (157_053, 314_108, 3_926, 0.10),
    (314_108, 471_193, 19_632, 0.15),
    (471_193, 628_268, 43_195, 0.20),
    (628_268, 785_321, 74_609, 0.25),
    (785_321, 942_353, 113_873, 0.30),
    (942_353, None, 160_982, 0.35),
]
EDGES = [78_527, 157_053, 314_108, 471_193, 628_268, 785_321, 942_353]
AMOUNTS = [
    40_000, 78_527, 100_000, 157_053, 250_000, 314_108, 400_000, 471_193,
    550_000, 628_268, 700_000, 785_321, 860_000, 942_353, 1_100_000, 1_500_000,
]


def calc_her(x):
    for lo, hi, base, rate in BRACKETS:
        if hi is None or x <= hi:
            return base + max(0.0, x - lo) * rate
    return 0.0


def points():
    out = []
    for x in AMOUNTS:
        c = {'kind': 'transfer', 'transfer': 'inheritance', 'amount': x, 'relation': 'other'}
        out.append(F.pt('inheritance', c, x, {'4300': calc_her(x)}, EDGES))
    return F.number(out)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
