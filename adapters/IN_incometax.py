"""India: Income Tax Department e-filing help, 'Domestic Company' (AY 2026-27): tax slabs, surcharge and cess.
URL: https://www.incometax.gov.in/iec/foportal/help/company/return-applicable-1
Fixed-point adapter (29 Nov 2026). Source saved once: raw/IN_incometax/source.txt.
Published: s. 115BAA 22 % with a 10 % surcharge; otherwise 25 % (turnover of the previous year up to Rs 400 crore) or 30 %,
surcharge 7 % above Rs 1 crore and 12 % above Rs 10 crore (marginal relief); Health and Education cess 4 % on tax plus surcharge.
Swept points: the s. 115BAA company (the regime the model computes). extra_points(): the default regime (needs the regime and
the previous-year turnover test as inputs; the model notes 'companies not opting for s. 115BAA ... not modelled')."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'IN_incometax'
META = {'id': ID, 'country': 'IN', 'tax': 'corporate income tax (domestic company)', 'tax_year': 'AY 2026-27 (FY 2025-26)', 'model_year': 2025,
        'kind': 'html-form', 'access': 'html-form', 'case_kind': 'company', 'points': True, 'currency': 'INR',
        'url': 'https://www.incometax.gov.in/iec/foportal/help/company/return-applicable-1',
        'headings': {'1200': 'income tax + surcharge + Health and Education cess (domestic company)'},
        'families': [{'name': 's115BAA', 'income_key': 'profit', 'case': {'kind': 'company'}}],
        'extra_inputs': {'regime': 's115BAA | default (25 % if previous-year turnover <= Rs 400 crore, else 30 %)', 'turnover_py': 'turnover of the previous year'},
        'note': 'Rates as published on the help page; MAT (15 % of book profit) and s. 115BAB not captured.'}
INPUTS = {'total income (profit)': 'profit'}
CR = 10_000_000
PROFITS = [100_000, 1_000_000, 5_000_000, 10_000_000, 10_500_000, 50_000_000, 100_000_000, 105_000_000, 500_000_000, 1_000_000_000, 10_000_000_000]


def baa(p):
    return p * 0.22 * 1.10 * 1.04


def default(p, rate):
    base = p * rate
    if p <= CR: s = 0.0
    elif p <= 10 * CR:
        s = base * 0.07; s = min(s, CR * rate + (p - CR) - base)              # marginal relief at Rs 1 crore
    else:
        s = base * 0.12; s = min(s, (10 * CR * rate * 1.07) + (p - 10 * CR) - base)   # marginal relief at Rs 10 crore
    return (base + s) * 1.04


def points():
    return F.number([F.pt('s115BAA', {'kind': 'company', 'profit': p, 'turnover': p * 5}, p, {'1200': baa(p)}) for p in PROFITS])


def extra_points():
    out = []
    for rate, label in ((0.25, 'default_turnover_le_400cr'), (0.30, 'default_other')):
        for p in PROFITS:
            out.append(F.pt(label, {'kind': 'company', 'profit': p, 'turnover': p * 5, 'extra': {'regime': 'default', 'rate': rate}}, p, {'1200': default(p, rate)}, [CR, 10 * CR]))
    return out


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
