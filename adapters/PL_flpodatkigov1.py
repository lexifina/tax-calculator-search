"""Poland: VAT (Podatek od towarów i usług, Ustawa z dnia 11 marca 2004 r., Dz.U. 2024 poz. 361).
Original URL: https://www.podatki.gov.pl/kalkulatory-podatkowe/kalkulator-vat/
Official alternative URL:
  https://api.sejm.gov.pl/eli/acts/du/2024/361/text.pdf (ISAP Sejm consolidated VAT Act: Art. 41 & Art. 146ef rates 23%, 8%, 5%, 0% export)
Fixed-point adapter (b01, 2026-11-30). Source saved in raw/PL_flpodatkigov1/ and raw/PL_flpodatkigov1_alt/.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'PL_flpodatkigov1'
META = {
    'id': ID,
    'country': 'PL',
    'tax': 'VAT (Podatek od towarów i usług) - 23% standard, 8% reduced, 5% reduced, 0% export',
    'tax_year': '2025',
    'model_year': 2025,
    'kind': 'table',
    'case_kind': 'supply',
    'points': True,
    'currency': 'PLN',
    'url': 'https://api.sejm.gov.pl/eli/acts/du/2024/361/text.pdf',
    'headings': {'5111': 'VAT (Podatek od towarów i usług), PLN'},
    'families': [
        {'name': 'standard_23', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other'}},
        {'name': 'reduced_8_water', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'water'}},
        {'name': 'reduced_5_food', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'food'}},
        {'name': 'reduced_5_books', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'books'}},
        {'name': 'export_0', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other', 'export': True}},
    ],
    'law_urls': ['https://api.sejm.gov.pl/eli/acts/du/2024/361/text.pdf'],
}
INPUTS = {'net amount': 'net', 'good': 'good', 'export': 'export'}

NETS = [100, 500, 1_000, 2_500, 10_000, 50_000]


def points():
    out = []
    for n in NETS:
        # Art. 41(1) + Art. 146ef(1)(1): 23%
        out.append(F.pt('standard_23', {'kind': 'supply', 'good': 'other', 'net': n}, n, {'5111': round(n * 0.23, 2)}, []))
        # Art. 41(2) + Art. 146ef(1)(2) + Załącznik nr 3: 8%
        out.append(F.pt('reduced_8_water', {'kind': 'supply', 'good': 'water', 'net': n}, n, {'5111': round(n * 0.08, 2)}, []))
        # Art. 41(2a) + Załącznik nr 10: 5%
        out.append(F.pt('reduced_5_food', {'kind': 'supply', 'good': 'food', 'net': n}, n, {'5111': round(n * 0.05, 2)}, []))
        out.append(F.pt('reduced_5_books', {'kind': 'supply', 'good': 'books', 'net': n}, n, {'5111': round(n * 0.05, 2)}, []))
        # Art. 41(4): 0% export
        out.append(F.pt('export_0', {'kind': 'supply', 'good': 'other', 'export': True, 'net': n}, n, {'5111': 0.0}, []))
    return F.number(out)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
