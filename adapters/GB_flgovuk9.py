"""United Kingdom: GOV.UK 'VAT rates' (standard 20 %, reduced 5 %, zero 0 %).
URL: https://www.gov.uk/vat-rates
Fixed-point adapter (29 Nov 2026). Source saved once: raw/GB_flgovuk9/source.txt.
Swept: standard-rated sales ('other' goods) at 20 % of the net price. extra_points(): reduced-rate (domestic fuel and power,
children's car seats) and zero-rate (most food, children's clothes) supplies, which need the good's VAT category as an input
(the model's 'good' vocabulary is not mapped here)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'GB_flgovuk9'
META = {'id': ID, 'country': 'UK', 'tax': 'VAT', 'tax_year': '2025-26 (rates unchanged since 2011)', 'model_year': 2025,
        'kind': 'table', 'case_kind': 'supply', 'points': True, 'currency': 'GBP', 'url': 'https://www.gov.uk/vat-rates',
        'headings': {'5111': 'VAT on the sale'},
        'families': [{'name': 'standard', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other'}}],
        'extra_inputs': {'registered': 'seller VAT-registered with turnover above the sale (model.py supply cases set turnover = net)', 'good': 'VAT category of the good: reduced (5 %: domestic fuel and power, children\'s car seats) or zero (0 %: most food, children\'s clothes)'}}
INPUTS = {'net price': 'net'}
NETS = [100_000, 250_000, 1_000_000, 10_000_000]   # the case's turnover is its one sale: below the 90,000 registration threshold the model's seller is unregistered
SMALL = [10, 100, 1_000, 10_000, 85_000, 90_000]


def points():
    return F.number([F.pt('standard', {'kind': 'supply', 'good': 'other', 'net': n}, n, {'5111': n * 0.20}) for n in NETS])


def extra_points():
    out = [F.pt('standard_registered_small', {'kind': 'supply', 'good': 'other', 'net': n, 'extra': {'registered': True}}, n, {'5111': n * 0.20}) for n in SMALL]
    out += [F.pt('reduced', {'kind': 'supply', 'net': n, 'extra': {'good': 'domestic fuel and power'}}, n, {'5111': n * 0.05}) for n in NETS]
    out += [F.pt('zero', {'kind': 'supply', 'net': n, 'extra': {'good': 'food (zero-rated)'}}, n, {'5111': 0.0}) for n in NETS]
    return out


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
