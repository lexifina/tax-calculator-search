"""Finland: Corporate Income Tax (Yhteisön tulovero), Tuloverolaki (1535/1992) § 124(2): flat 20%.
Original URL (404 decommissioned): https://avoinomavero.vero.fi/?Language=FIN&Link=CITPrepayment
Official alternative URL: https://finlex.fi/fi/lainsaadanto/1992/1535 (Tuloverolaki 124 §: Yhteisön tuloveroprosentti on 20)
Fixed-point adapter (b02, 2026-11-30). Source saved in raw/FI_avoinomave2/ and raw/FI_avoinomave2_alt/.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'FI_avoinomave2'
META = {
    'id': ID,
    'country': 'FI',
    'tax': 'Yhteisön tulovero (Corporate income tax, TVL 124 §: 20%)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'company',
    'points': True,
    'currency': 'EUR',
    'url': 'https://finlex.fi/fi/lainsaadanto/1992/1535',
    'headings': {'1200': 'Yhteisön tulovero'},
    'families': [
        {
            'name': 'cit_company',
            'income_key': 'profit',
            'case': {'kind': 'company'},
        },
    ],
    'law_urls': ['https://finlex.fi/fi/lainsaadanto/1992/1535'],
}
INPUTS = {'taxable profit': 'profit'}

PROFITS = [0, 10_000, 25_000, 50_000, 100_000, 250_000, 500_000, 1_000_000, 5_000_000]


def points():
    out = []
    for p in PROFITS:
        out.append(F.pt('cit_company', {'kind': 'company', 'profit': p}, p, {'1200': round(p * 0.20, 2)}, []))
    return F.number(out)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
