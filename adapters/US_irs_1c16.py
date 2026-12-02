"""IRS Publication 596 (2025), Earned Income Credit (EIC) Table, as fixed points (29 Nov 2026; the table is read from raw/US_irs_1c16/p596_2025.txt, pdftotext -layout).
Heading 1100 = minus the EIC (a refundable credit lowers income tax below 0). Only cases where the EIC is the whole of the 2025
income tax: no children below the single standard deduction (15,750) and for couples (31,500, all of the EIC range); with
children only up to 2,450 of earnings, where the additional child tax credit (15 % of earnings over 2,500) is still 0.
Wages sit on the table's 50-dollar band midpoints (the IRS figures each band at its midpoint). Earned income = AGI = wages."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _us_irs_alt as U

ID = 'US_irs_1c16'
URL = 'https://www.irs.gov/pub/irs-pdf/p596.pdf'
RAW_FILE = os.path.join(U.RAW, ID, 'p596_2025.pdf')
CASES = {'single_0': {'age': 40}, 'married_0': {'age': 40, 'married': True, 'spouse': {'wages': 0, 'age': 40}},
         'single_1': {'age': 40, 'children': [5]}, 'single_2': {'age': 40, 'children': [5, 8]}, 'single_3': {'age': 40, 'children': [3, 5, 8]},
         'married_2': {'age': 40, 'married': True, 'spouse': {'wages': 0, 'age': 40}, 'children': [5, 8]}}
WAGES = {'single_0': [125, 1025, 3025, 5025, 7025, 8475, 9525, 10625, 11525, 12525, 13525, 14525, 15525],
         'married_0': [125, 3025, 6025, 8475, 12525, 17725, 18525, 20525, 22525, 24525, 25975],
         'single_1': [125, 525, 1025, 1525, 2025, 2425], 'single_2': [125, 525, 1025, 1525, 2025, 2425],
         'single_3': [125, 525, 1025, 1525, 2025, 2425], 'married_2': [125, 525, 1025, 1525, 2025, 2425]}
META = {
    'id': ID, 'country': 'US', 'tax': 'IRS Publication 596 (2025), Earned Income Credit Table', 'tax_year': '2025', 'model_year': 2025,
    'kind': 'table', 'url': URL, 'currency': 'USD', 'points': True,
    'headings': {'1100': 'minus the 2025 earned income credit (Pub 596 EIC Table), where it is the whole income tax'},
    'families': [{'name': k, 'income_key': 'wages', 'case': v} for k, v in CASES.items()],
    'range': [100, 26000], 'step': 1, 'edges': [8490, 10620, 17730],
    'note': 'fixed points from the row PDF itself; see alt/ALT.tsv',
}
INPUTS = {'earned income = AGI': 'wages', 'filing status': 'married', 'qualifying children': 'children'}


def _out(c):
    e = U.eic_2025(c)
    return {} if e is None else {'1100': -float(e)}


def points():
    out = []
    for fam, ws in WAGES.items():
        for w in ws:
            c = dict(CASES[fam], wages=w)
            o = _out(c)
            if o: out.append({'family': fam, 'case': c, 'amount': w, 'edges': META['edges'], 'outputs': o})
    return out


def run(case):
    return {'outputs': _out(case), 'raw_file': RAW_FILE}


def snap(x):
    return int(round(x))
