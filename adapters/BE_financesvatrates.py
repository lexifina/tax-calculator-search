"""Belgium: FPS Finance 'VAT rates' (standard 21% R03, intermediate 12% R02, reduced 6% R01, zero 0% R00).
URL: https://finance.belgium.be/en/enterprises/vat/vat-obligation/rates-and-calculation/vat-rates
(redirected from https://finances.belgium.be/en/enterprises/vat/vat-obligation/rates-and-calculation/vat-rates)
Fixed-point adapter. Source saved: raw/BE_financesvatrates/source.html.
Swept: standard-rated supplies ('other' goods, 21%) and reduced-rate supplies ('food', 'books', 6%).
extra_points(): intermediate 12% (R02) and zero-rate 0% (R00) supplies per Royal Decree No 20.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'BE_financesvatrates'
META = {
    'id': ID,
    'country': 'BE',
    'tax': 'VAT',
    'tax_year': '2026 (rates per Royal Decree No 20)',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'supply',
    'points': True,
    'currency': 'EUR',
    'url': 'https://finance.belgium.be/en/enterprises/vat/vat-obligation/rates-and-calculation/vat-rates',
    'headings': {'5111': 'Taxe sur la valeur ajoutée'},
    'families': [
        {'name': 'standard', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other'}},
        {'name': 'reduced_food', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'food'}},
        {'name': 'reduced_books', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'books'}},
    ],
    'extra_inputs': {
        'good': 'VAT category under Royal Decree No 20: intermediate (12%, R02) or zero-rated exceptional goods/services (0%, R00)',
    },
}
INPUTS = {'net price': 'net', 'good category': 'good'}
NETS = [100, 1_000, 10_000, 100_000]


def points():
    pts = [F.pt('standard', {'kind': 'supply', 'good': 'other', 'net': n}, n, {'5111': n * 0.21}) for n in NETS]
    pts += [F.pt('reduced_food', {'kind': 'supply', 'good': 'food', 'net': n}, n, {'5111': n * 0.06}) for n in NETS]
    pts += [F.pt('reduced_books', {'kind': 'supply', 'good': 'books', 'net': n}, n, {'5111': n * 0.06}) for n in NETS]
    return F.number(pts)


def extra_points():
    out = [F.pt('intermediate', {'kind': 'supply', 'net': n, 'extra': {'good': 'intermediate (12% R02)'}}, n, {'5111': n * 0.12}) for n in NETS]
    out += [F.pt('zero', {'kind': 'supply', 'net': n, 'extra': {'good': 'zero-rated (0% R00)'}}, n, {'5111': 0.0}) for n in NETS]
    return out


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
