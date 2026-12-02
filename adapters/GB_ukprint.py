"""United Kingdom: GOV.UK 'Vehicle tax rate tables' print view (cars registered on or after 1 April 2017), rates from 1 April 2026.
URL: https://www.gov.uk/vehicle-tax-rate-tables/print
Fixed-point adapter (worker b115, 30 Nov 2026). Source saved once: raw/GB_ukprint/source.txt.
Published: first tax payment by CO2 band (petrol TC48, RDE2 diesel, alternative fuel and zero emission: column 1; all other
diesel: column 2); second payment onwards 200 a year (12-month single payment); cars with a list price over 40,000 (petrol /
diesel) pay an extra 440 a year for 5 years from the second payment (640 in all). 5200 = vehicle excise duty, 12 months.
Swept: petrol first-year bands and the standard / expensive-car rates. extra_points(): the non-RDE2 diesel column (needs an
RDE2 input) and the electric list-price test of 50,000 for cars registered 1 April 2025 - 31 March 2026 (needs the month)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'GB_ukprint'
META = {'id': ID, 'country': 'UK', 'tax': 'vehicle excise duty (cars)', 'tax_year': '2026-27 (rates from 1 April 2026)', 'model_year': 2026,
        'kind': 'table', 'case_kind': 'vehicle', 'points': True, 'currency': 'GBP', 'url': 'https://www.gov.uk/vehicle-tax-rate-tables/print',
        'headings': {'5200': 'vehicle excise duty, 12 months'},
        'families': [{'name': 'first_year_petrol', 'income_key': 'co2GKm', 'case': {'kind': 'vehicle', 'vehicleKind': 'car'}},
                     {'name': 'standard', 'income_key': 'listPrice', 'case': {'kind': 'vehicle', 'vehicleKind': 'car'}}],
        'extra_inputs': {'rde2': 'diesel meets the RDE2 NOx standard (column 1) or not (column 2)', 'firstRegMonth': 'electric cars registered 1 Apr 2025 - 31 Mar 2026 use the 50,000 test'},
        'note': 'list price 30,000 for first-year points; standard-rate points registered in 2023.'}
INPUTS = {'CO2 g/km': 'co2GKm', 'fuel': 'fuel', 'list price': 'listPrice', 'first registration year': 'firstRegYear'}
# (upper g/km, column 1, column 2)
BANDS = [(0, 10, 10), (50, 115, 135), (75, 135, 280), (90, 280, 365), (100, 365, 405), (110, 405, 455), (130, 455, 560), (150, 560, 1410),
         (170, 1410, 2270), (190, 2270, 3420), (225, 3420, 4850), (255, 4850, 5690), (None, 5690, 5690)]
CO2 = [30, 50, 51, 60, 75, 76, 85, 95, 100, 105, 110, 111, 120, 130, 131, 140, 150, 151, 160, 175, 190, 191, 200, 225, 226, 240, 255, 256, 300]


def band(co2, col):
    for up, a, b in BANDS:
        if up is None or co2 <= up: return a if col == 1 else b


def car(co2, fuel, reg, price, **kw):
    return dict({'kind': 'vehicle', 'vehicleKind': 'car', 'value': price, 'listPrice': price, 'co2GKm': co2, 'fuel': fuel, 'firstRegYear': reg}, **kw)


def points():
    out = [F.pt('first_year_petrol', car(c, 'petrol', 2026, 30_000, registeredThisYear=True), c, {'5200': band(c, 1)}, [50, 75, 90, 100, 110, 130, 150, 170, 190, 225, 255]) for c in CO2]
    out.append(F.pt('first_year_petrol', car(0, 'electric', 2026, 30_000, registeredThisYear=True), 0, {'5200': 10}))
    for price, fuel, due in ((20_000, 'petrol', 200), (30_000, 'petrol', 200), (40_000, 'petrol', 200), (40_001, 'petrol', 640), (45_000, 'petrol', 640),
                             (60_000, 'diesel', 640), (30_000, 'electric', 200)):
        out.append(F.pt('standard', car(120 if fuel != 'electric' else 0, fuel, 2023, price), price, {'5200': due}, [40_000]))
    return F.number(out)


def extra_points():
    return [F.pt('first_year_diesel_non_rde2', car(c, 'diesel', 2026, 30_000, registeredThisYear=True, extra={'rde2': False}), c, {'5200': band(c, 2)}) for c in CO2]


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
