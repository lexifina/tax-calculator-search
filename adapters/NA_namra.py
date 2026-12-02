"""Namibia: NamRA 'Information Brochure - Tax on Individuals' (Individual Tax Rates as of 01 March 2024).
URL: https://www.namra.org.na/documents/cms/uploaded/information-brochure--tax-on-individuals-060399fedd.pdf
Fixed-point adapter (b23, 30 Nov 2026). Source saved once: raw/NA_namra/source.txt.
Published schedule (Taxable Amount -> Rates of Tax):
  <= 100,000: 0
  100,000 - 150,000: 18% above 100,000
  150,000 - 350,000: 9,000 + 25% above 150,000
  350,000 - 550,000: 59,000 + 28% above 350,000
  550,000 - 850,000: 115,000 + 30% above 550,000
  850,000 - 1,550,000: 205,000 + 32% above 850,000 (brochure has '800 000' typo in range label, formula subtracts 850,000)
  > 1,550,000: 429,000 + 37% above 1,550,000
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'NA_namra'
META = {
    'id': ID, 'country': 'NA', 'tax': 'Individual income tax', 'tax_year': '2024-25', 'model_year': 2025,
    'kind': 'pdf-table', 'case_kind': 'household', 'points': True, 'currency': 'NAD',
    'url': 'https://www.namra.org.na/documents/cms/uploaded/information-brochure--tax-on-individuals-060399fedd.pdf',
    'headings': {'1100:incomeTax': 'Individual income tax (NamRA rate schedule)'},
    'families': [{'name': 'employee', 'income_key': 'wages', 'case': {'age': 35}}],
    'note': 'Published NamRA individual tax rate schedule as of 01 March 2024 (2024/25 tax year; mapped to model year 2025).',
}
INPUTS = {'taxable salary': 'wages'}

EDGES = [100_000, 150_000, 350_000, 550_000, 850_000, 1_550_000]
BRACKETS = [
    (100_000, 0.00),
    (150_000, 0.18),
    (350_000, 0.25),
    (550_000, 0.28),
    (850_000, 0.30),
    (1_550_000, 0.32),
    (None, 0.37),
]
WAGES = [0, 50_000, 100_000, 125_000, 150_000, 250_000, 350_000, 450_000, 550_000, 700_000, 850_000, 1_000_000, 1_550_000, 2_000_000]


def points():
    return F.number([
        F.pt('employee', {'wages': w, 'age': 35}, w, {'1100:incomeTax': F.brackets(w, BRACKETS)}, EDGES)
        for w in WAGES
    ])


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
