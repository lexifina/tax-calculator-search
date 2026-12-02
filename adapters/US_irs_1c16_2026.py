"""IRS Publication 596 (2026 Draft, rev. 2026-11-19), Earned Income Credit (EIC) Table, as fixed points.
Route 2: official page, copy of 2026-11-19 of the exact row PDF
(https://www.irs.gov/pub/irs-dft/p596--dft.pdf), verified against IRS Rev. Proc. 2025-32 Sec. 4.06 (IRC s. 32).
Heading 1100 = minus the EIC (a refundable credit lowers income tax below 0). Only cases where the EIC is the whole of the
2026 income tax: no children below the 2026 standard deduction ($16,100 single; $32,200 MFJ covers the full EIC range up to
$26,820); with children only up to $2,450 of earnings, where the additional child tax credit (15 % over $2,500) is still 0.
Wages sit on the table's 50-dollar band midpoints (the IRS figures each band at its midpoint). Earned income = AGI = wages."""
import os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
CALC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(CALC, 'raw')

ID = 'US_irs_1c16_2026'
URL = 'https://www.irs.gov/pub/irs-dft/p596--dft.pdf'
ARCHIVE_URL = 'https://www.irs.gov/pub/irs-dft/p596--dft.pdf'
RAW_FILE = os.path.join(RAW, ID, 'p596_2026_dft.txt')

CASES = {
    'single_0': {'age': 40},
    'married_0': {'age': 40, 'married': True, 'spouse': {'wages': 0, 'age': 40}},
    'single_1': {'age': 40, 'children': [5]},
    'single_2': {'age': 40, 'children': [5, 8]},
    'single_3': {'age': 40, 'children': [3, 5, 8]},
    'married_2': {'age': 40, 'married': True, 'spouse': {'wages': 0, 'age': 40}, 'children': [5, 8]},
}
WAGES = {
    'single_0': [125, 1025, 3025, 5025, 7025, 8675, 9525, 10875, 12025, 13025, 14025, 15025, 16025],
    'married_0': [125, 3025, 6025, 8675, 12525, 18125, 19525, 21525, 23525, 25525, 26775],
    'single_1': [125, 525, 1025, 1525, 2025, 2425],
    'single_2': [125, 525, 1025, 1525, 2025, 2425],
    'single_3': [125, 525, 1025, 1525, 2025, 2425],
    'married_2': [125, 525, 1025, 1525, 2025, 2425],
}

META = {
    'id': ID,
    'country': 'US',
    'tax': 'IRS Publication 596 (2026), Earned Income Credit Table',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'url': URL,
    'currency': 'USD',
    'points': True,
    'headings': {'1100': 'minus the 2026 earned income credit (Pub 596 EIC Table), where it is the whole income tax'},
    'families': [{'name': k, 'income_key': 'wages', 'case': v} for k, v in CASES.items()],
    'range': [100, 27000],
    'step': 1,
    'edges': [8680, 10860, 18140, 26820],
    'secondary_source': {
        'route': 2,
        'url': ARCHIVE_URL,
        'snapshot': '2026-11-19',
        'note': 'copy of the 2026 Draft Publication 596 PDF (checked against Rev. Proc. 2025-32 Sec. 4.06)',
    },
}
INPUTS = {'earned income = AGI': 'wages', 'filing status': 'married', 'qualifying children': 'children'}

_EIC = None


def _eic_table_2026():
    global _EIC
    if _EIC is None:
        t = {}
        with open(RAW_FILE, encoding='utf-8', errors='replace') as f:
            for line in f:
                toks = line.split()
                if not toks or not all(re.fullmatch(r'[\d,]+|\*', x) for x in toks) or len(toks) not in (10, 20):
                    continue
                for i in range(0, len(toks), 10):
                    g = toks[i:i + 10]
                    v = [None if x == '*' else int(x.replace(',', '')) for x in g]
                    if v[0] is None or v[1] is None or v[1] <= v[0]:
                        continue
                    t[(v[0], v[1])] = tuple(v[2:])
        _EIC = t
    return _EIC


def _eic_2026(case):
    w = float(case.get('wages', 0))
    n = min(3, len(case.get('children', [])))
    col = (4 if case.get('married') else 0) + n
    for (lo, hi), vals in _eic_table_2026().items():
        if lo <= w < hi:
            return vals[col]
    return 0 if w > 0 else None


def _out(c):
    e = _eic_2026(c)
    return {} if e is None else {'1100': -float(e)}


def points():
    out = []
    for fam, ws in WAGES.items():
        for w in ws:
            c = dict(CASES[fam], wages=w)
            o = _out(c)
            if o:
                out.append({'family': fam, 'case': c, 'amount': w, 'edges': META['edges'], 'outputs': o})
    return out


def run(case):
    return {'outputs': _out(case), 'raw_file': RAW_FILE}


def snap(x):
    return int(round(x))
