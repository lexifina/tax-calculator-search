"""Ecuador: SRI Impuesto a la Renta Personas Naturales, Año 2026 (Resolución NAC-DGERCGC25-00000043).
URL: https://www.sri.gob.ec/o/sri-portlet-biblioteca-alfresco-internet/descargar/58a7f4f6-ab51-48b6-b9ff-a8e97e1a28ef/Tablas%20de%20c%c3%a1lculo%20de%20Impuesto%20a%20la%20Renta.pdf
Fixed-point adapter (worker b66, 30 Nov 2026). Source saved once: raw/EC_ir_tablas_2026/source.txt.
Published 2026 progressive table (Año 2026 - En dólares):
  0 - 12,208: 0 + 0%
  12,208 - 15,549: 0 + 5%
  15,549 - 20,188: 167 + 10%
  20,188 - 26,700: 631 + 12%
  26,700 - 35,136: 1,412 + 15%
  35,136 - 46,575: 2,678 + 20%
  46,575 - 62,005: 4,965 + 25%
  62,005 - 82,679: 8,823 + 30%
  82,679 - 109,956: 15,025 + 35%
  109,956+: 24,572 + 37%
Note: Table applies to taxable base (base imponible); selfEmployment in EC model uses gross without IESS deduction
against IR base or let sweep verify exact alignment on 1100:incomeTax.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'EC_ir_tablas_2026'
URL = 'https://www.sri.gob.ec/o/sri-portlet-biblioteca-alfresco-internet/descargar/58a7f4f6-ab51-48b6-b9ff-a8e97e1a28ef/Tablas%20de%20c%c3%a1lculo%20de%20Impuesto%20a%20la%20Renta.pdf'

META = {
    'id': ID,
    'country': 'EC',
    'tax': 'Impuesto a la Renta Personas Naturales (tabla 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {'1100:incomeTax': 'Impuesto a la Renta Personas Naturales (tabla 2026)'},
    'families': [{'name': 'individual', 'income_key': 'selfEmployment', 'case': {'age': 40}}],
    'law_urls': [URL],
    'law_keywords': ['NAC-DGERCGC25-00000043', 'Impuesto a la Renta', 'Fracción Básica', '12.208', '2026'],
    'note': 'Official SRI 2026 progressive table for individuals (NAC-DGERCGC25-00000043, 2S R.O. 194 of 30/12/2025).',
}

INPUTS = {'base imponible anual (USD)': 'selfEmployment'}

# (lower, upper, base_tax, rate)
BRACKETS = [
    (0, 12_208, 0, 0.00),
    (12_208, 15_549, 0, 0.05),
    (15_549, 20_188, 167, 0.10),
    (20_188, 26_700, 631, 0.12),
    (26_700, 35_136, 1_412, 0.15),
    (35_136, 46_575, 2_678, 0.20),
    (46_575, 62_005, 4_965, 0.25),
    (62_005, 82_679, 8_823, 0.30),
    (82_679, 109_956, 15_025, 0.35),
    (109_956, None, 24_572, 0.37),
]
EDGES = [12_208, 15_549, 20_188, 26_700, 35_136, 46_575, 62_005, 82_679, 109_956]
AMOUNTS = [
    8_000, 12_208, 14_000, 15_000, 15_549, 18_000, 20_188, 24_000, 26_700,
    30_000, 35_136, 40_000, 46_575, 50_000, 62_005, 75_000, 82_679, 95_000,
    109_956, 130_000, 150_000,
]


def calc_ir(x):
    for lo, hi, base, rate in BRACKETS:
        if hi is None or x <= hi:
            return base + max(0.0, x - lo) * rate
    return 0.0


def points():
    out = []
    for x in AMOUNTS:
        out.append(F.pt('individual', {'age': 40, 'selfEmployment': x}, x, {'1100:incomeTax': calc_ir(x)}, EDGES))
    return F.number(out)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
