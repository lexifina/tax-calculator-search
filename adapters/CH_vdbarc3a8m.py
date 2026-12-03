"""Switzerland (Vaud / VD): Barème de l'impôt sur la fortune 2026 (Coefficient 100 %, impôt de base).
URL: https://www.vd.ch/fileadmin/user_upload/organisation/dfin/aci/fichiers_pdf/Bar%C3%A8mes_Fortune_2026.pdf
Fixed-point adapter. Source saved once: raw/CH_vdbarc3a8m/source.txt.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_vdbarc3a8m'
HEAD = '4200'
URL = 'https://www.vd.ch/fileadmin/user_upload/organisation/dfin/aci/fichiers_pdf/Bar%C3%A8mes_Fortune_2026.pdf'
AMOUNTS = [
    50000, 60000, 75000, 100000, 125000, 150000, 200000, 250000,
    300000, 400000, 500000, 600000, 750000, 1000000, 1250000,
    1500000, 1750000, 1999000,
]

META = {
    'id': ID,
    'country': 'CH',
    'tax': "Vaud barème de l'impôt sur la fortune 2026 (Coefficient 100 %, impôt de base)",
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': URL,
    'headings': {HEAD: "Impôt de base sur la fortune (coefficient 100 %, VD, 2026)"},
    'families': [
        {
            'name': 'single_vd_wealth',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'wages': 0, 'household': {'region': 'VD'}},
        },
    ],
    'range': [50000, 1999000],
    'step': 1000,
    'edges': [50000, 100000, 200000, 500000, 1000000],
    'note': "Vaud 2026 Barème de l'impôt sur la fortune (Coefficient 100 %, impôt de base, single, CHF 50k..1.999M).",
}


def _load_table():
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', ID, 'source.txt')
    txt = open(p, encoding='utf-8').read()
    tbl = {}
    for m in re.finditer(r"(\d{1,3}(?:'\d{3})*)\s+(\d{1,3}(?:'\d{3})*\.\d{2})\s+(\d+\.\d{3})", txt):
        w = int(m.group(1).replace("'", ""))
        tax = float(m.group(2).replace("'", ""))
        tbl[w] = tax
    return tbl


def points():
    tbl = _load_table()
    pts = []
    for amt in AMOUNTS:
        assert amt in tbl, f"missing fortune {amt}"
        tax = tbl[amt]
        case = {
            'age': 40,
            'married': False,
            'children': [],
            'wages': 0,
            'household': {'region': 'VD'},
            'ext': {'assets': [{'kind': 'financial', 'value': amt}]},
        }
        pts.append(F.pt('single_vd_wealth', case, amt, {HEAD: tax},
                        note=f"VD wealth tax base (coeff 100%) on CHF {amt:,}: CHF {tax:,.2f}"))
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
