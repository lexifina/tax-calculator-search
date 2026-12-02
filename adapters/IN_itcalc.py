"""India, Income Tax Department tax calculator (AY 2026-27, new regime): official figures as fixed points (29 Nov 2026;
route: same official figure published elsewhere). incometaxindia.gov.in is not machine-readable. Source:
Union Budget 2025-26 speech (indiabudget.gov.in), Annexure to Part-B (i): the new-regime slabs (nil to 4 lakh, 5 / 10 / 15 / 20 / 25 %
to 24 lakh, 30 % above), the rebate making total income up to 12 lakh tax-free, and its worked table (total income 8, 9, 10, 11, 12,
16, 20, 24, 50 lakh -> tax after rebate 0, 0, 0, 0, 0, 1,20,000, 2,00,000, 3,00,000, 10,80,000); para 156: 12.75 lakh for salaried
taxpayers, standard deduction 75,000. Heading 1100 = tax after rebate plus the 4 % Health and Education Cess (Finance Act 2025 s. 2;
the speech's table is before cess). Salaried case: wages = total income + 75,000. Points from the slab table are added only above
12.71 lakh, where the marginal relief no longer binds, and below 50 lakh (no surcharge)."""
import os, sys

ID = 'IN_itcalc'
URL = 'https://www.incometax.gov.in/iec/foportal/income-tax-calculator'
RAW_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', ID, 'budget_speech_2025-26.pdf')
STD = 75000
SLABS = [(0, 0.0), (400000, .05), (800000, .10), (1200000, .15), (1600000, .20), (2000000, .25), (2400000, .30)]
# Budget 2025-26 speech, Annexure to Part-B, table: total income -> tax after rebate (before cess)
TABLE = {800000: 0, 900000: 0, 1000000: 0, 1100000: 0, 1200000: 0, 1600000: 120000, 2000000: 200000, 2400000: 300000, 5000000: 1080000}
EXTRA = [1300000, 1400000, 1800000, 2200000, 3000000, 4000000]   # slab table only (no marginal relief, no surcharge)
META = {
    'id': ID, 'country': 'IN', 'tax': 'Income Tax Department Income and Tax Calculator (old vs new regime)', 'tax_year': 'AY 2026-27 (FY 2025-26)',
    'model_year': 2025, 'kind': 'pdf-example', 'url': URL, 'source_url': 'https://www.indiabudget.gov.in/budget2025-26/doc/budget_speech.pdf',
    'currency': 'INR', 'points': True,
    'headings': {'1100': 'income tax after rebate u/s 87A + 4 % cess, new regime (Budget 2025-26 speech annex table and slabs)'},
    'families': [{'name': 'salaried_new_regime', 'income_key': 'wages', 'case': {'age': 40}}],
    'range': [875000, 5075000], 'step': 1, 'edges': [1275000, 1675000, 2075000, 2475000],
    'note': 'the calculator is not machine-readable; its AY 2026-27 new-regime figure from the Budget 2025-26 speech annex; see alt/ALT.tsv',
}
INPUTS = {'gross salary': 'wages (total income + 75,000 standard deduction)', 'regime': 'new (default)'}


def slab_tax(ti):
    t = 0.0
    for i, (lo, r) in enumerate(SLABS):
        hi = SLABS[i + 1][0] if i + 1 < len(SLABS) else float('inf')
        if ti > lo: t += r * (min(ti, hi) - lo)
    return t


def tax_after_rebate(ti):
    if ti in TABLE: return float(TABLE[ti])
    if ti <= 1200000: return 0.0
    t = slab_tax(ti)
    if ti <= 1270588: return None          # marginal relief zone: not stated numerically in the source
    if ti > 5000000: return None           # surcharge: not in the source
    return t


def _out(case):
    ti = float(case.get('wages', 0)) - STD
    t = tax_after_rebate(int(round(ti)))
    return {} if t is None else {'1100': round(t * 1.04, 2)}


def points():
    out = []
    for ti in sorted(list(TABLE) + EXTRA):
        c = {'wages': ti + STD, 'age': 40}
        o = _out(c)
        if o: out.append({'family': 'salaried_new_regime', 'case': c, 'amount': ti + STD, 'edges': META['edges'], 'outputs': o})
    return out


def run(case):
    return {'outputs': _out(case), 'raw_file': RAW_FILE}


def snap(x):
    return int(round(x))
