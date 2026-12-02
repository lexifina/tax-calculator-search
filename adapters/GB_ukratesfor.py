"""United Kingdom: GOV.UK 'Vehicle tax rate tables' (rates for motorhomes), rates from 1 April 2026.
URL: https://www.gov.uk/vehicle-tax-rate-tables/rates-for-motorhomes
Fixed-point adapter (worker b09, 30 Nov 2026). Source saved once: raw/GB_ukratesfor/source.txt.
Published:
- Private or light goods (TC11, revenue weight <= 3,500kg):
  Engine size not over 1549 cc: £230
  Engine size over 1549 cc: £375
- Private heavy goods (TC10, revenue weight > 3,500kg):
  Single 12-month payment: £177 (independent of engine size)
Heading 5200 = vehicle excise duty, 12 months single payment.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'GB_ukratesfor'
META = {
    'id': ID,
    'country': 'UK',
    'tax': 'vehicle excise duty (motorhomes)',
    'tax_year': '2026-27 (rates from 1 April 2026)',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'vehicle',
    'points': True,
    'currency': 'GBP',
    'url': 'https://www.gov.uk/vehicle-tax-rate-tables/rates-for-motorhomes',
    'headings': {'5200': 'vehicle excise duty, 12 months'},
    'families': [
        {'name': 'light_goods_tc11', 'income_key': 'engineCcm', 'case': {'kind': 'vehicle', 'vehicleKind': 'motorhome', 'massKg': 3000}},
        {'name': 'heavy_goods_tc10', 'income_key': 'massKg', 'case': {'kind': 'vehicle', 'vehicleKind': 'motorhome', 'engineCcm': 2000}},
    ],
    'note': 'motorhomes by revenue weight and engine size.',
}

INPUTS = {
    'vehicle kind': 'vehicleKind',
    'revenue weight (kg)': 'massKg',
    'engine size (cc)': 'engineCcm',
    'fuel': 'fuel',
    'first registration year': 'firstRegYear',
}


def motorhome(cc, mass, fuel='diesel', reg=2023):
    return {
        'kind': 'vehicle',
        'vehicleKind': 'motorhome',
        'engineCcm': cc,
        'massKg': mass,
        'fuel': fuel,
        'firstRegYear': reg,
    }


def points():
    out = []
    # TC11: weight <= 3500kg
    for cc in [1000, 1200, 1400, 1549, 1550, 1600, 2000, 2500, 3000]:
        c = motorhome(cc, 3000)
        tax = 230 if cc <= 1549 else 375
        out.append(F.pt('light_goods_tc11', c, cc, {'5200': tax}, [1549]))

    # TC10: weight > 3500kg
    for mass in [3501, 4000, 5000, 6000, 7500]:
        c = motorhome(2000, mass)
        out.append(F.pt('heavy_goods_tc10', c, mass, {'5200': 177}, [3500]))

    return F.number(out)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
