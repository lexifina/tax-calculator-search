"""ATO Simple tax calculator (2025-26): tax on taxable income before offsets and without the Medicare levy, as fixed points (30 Nov 2026; route: same official figure published elsewhere). ato.gov.au is not machine-readable; the Treasury page
"Cost-of-living tax cuts" gives the resident
rates for 2024-25 onwards (Income Tax Rates Act 1986 Sch 7 as amended by the Treasury Laws Amendment (Cost of Living Tax Cuts) Act
2024): 0-18,200 tax free; 16 % to 45,000; 30 % to 135,000; 37 % to 190,000; 45 % above.
Compared with the model's incomeTax head (named heading 1100:incomeTax; the Medicare levy is its own head). That head is AFTER the low
income tax offset (model 2026: 30,000 -> 1,188 = 1,888 - 700 LITO), while the calculator's figure is before offsets, so points are taken
only where LITO is nil: up to 18,200 (no tax) and from 66,667 (LITO fully withdrawn). Model year 2026 = income year 2025-26."""
import os

ID = 'AU_simple'
URL = 'https://www.ato.gov.au/calculators-and-tools/tax-return-simple-tax-calculator'
RAW_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', 'AU_simple', 'treasury_tax_cuts.html')
KEY = '1100:incomeTax'
BANDS = [(18200, 0.16), (45000, 0.30), (135000, 0.37), (190000, 0.45)]
INCOMES = [5000, 12000, 18200, 66700, 70000, 80000, 90000, 100000, 120000, 134900, 135100, 150000, 175000, 189900, 190100, 250000, 500000]
META = {
    'id': ID, 'country': 'AU', 'tax': 'ATO simple tax calculator: tax on taxable income before offsets, no Medicare levy', 'tax_year': '2025-26',
    'model_year': 2026, 'kind': 'pdf-example', 'url': URL, 'source_url': 'https://treasury.gov.au/tax-cuts', 'currency': 'AUD', 'points': True,
    'headings': {KEY: 'resident tax on taxable income before offsets (2024-25 onwards rates); model head incomeTax, where LITO is nil'},
    'families': [{'name': 'resident', 'income_key': 'wages', 'case': {'age': 40}}],
    'range': [5000, 500000], 'step': 1, 'edges': [18200, 45000, 66667, 135000, 190000],
    'note': 'Treasury rates page; points only where LITO is nil; see alt/ALT.tsv',
}
INPUTS = {'taxable income': 'wages', 'residency': 'resident full year'}


def tax(ti):
    t, v = float(ti), 0.0
    for i, (lo, rate) in enumerate(BANDS):
        hi = BANDS[i + 1][0] if i + 1 < len(BANDS) else float('inf')
        if t > lo: v += rate * (min(t, hi) - lo)
    return round(v, 2)


def points():
    return [{'family': 'resident', 'case': {'wages': w, 'age': 40}, 'amount': w, 'edges': META['edges'], 'outputs': {KEY: tax(w)}} for w in INCOMES]


def run(case):
    return {'outputs': {KEY: tax(case.get('wages', 0))}, 'raw_file': RAW_FILE}


def snap(x):
    return int(round(x))
