"""Australia (South Australia): Stamp Duty on Motor Vehicles (fixed-point adapter).

Official source: https://www.revenuesa.sa.gov.au/stampduty/vehicles/rates
Saved in raw/AU_fsrevenuesas1/rates.html (current rates in 2026-27).

Published rates (per $100 or part of $100):
  Non-Commercial Vehicle:
    - <= $1,000: $1 per $100 or part (min $5)
    - $1,000 < v <= $2,000: $10 + $2 per $100 or part over $1,000
    - $2,000 < v <= $3,000: $30 + $3 per $100 or part over $2,000
    - > $3,000: $60 + $4 per $100 or part over $3,000
  Commercial Vehicle:
    - <= $1,000: $1 per $100 or part (min $5)
    - $1,000 < v <= $2,000: $10 + $2 per $100 or part over $1,000
    - > $2,000: $30 + $3 per $100 or part over $2,000
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AU_fsrevenuesas1'

META = {
    'id': ID,
    'country': 'AU',
    'tax': 'South Australia motor vehicle stamp duty',
    'tax_year': '2026-27',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'vehicle',
    'points': True,
    'currency': 'AUD',
    'url': 'https://www.revenuesa.sa.gov.au/stampduty/vehicles/rates',
    'headings': {'5200': 'South Australia motor vehicle stamp duty (AUD)'},
    'families': [
        {
            'name': 'non_commercial',
            'income_key': 'value',
            'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'registeredThisYear': True, 'household': {'region': 'SA'}},
        },
        {
            'name': 'commercial',
            'income_key': 'value',
            'case': {'kind': 'vehicle', 'vehicleKind': 'truck', 'registeredThisYear': True, 'household': {'region': 'SA'}},
        },
    ],
    'note': 'RevenueSA published stamp duty schedule on transfer/registration of non-commercial and commercial vehicles.',
}

INPUTS = {'vehicle value': 'value', 'vehicleKind': 'vehicleKind'}


def _duty_non_commercial(v):
    if v <= 1000:
        return max(5, 1 * math.ceil(v / 100))
    if v <= 2000:
        return 10 + 2 * math.ceil((v - 1000) / 100)
    if v <= 3000:
        return 30 + 3 * math.ceil((v - 2000) / 100)
    return 60 + 4 * math.ceil((v - 3000) / 100)


def _duty_commercial(v):
    if v <= 1000:
        return max(5, 1 * math.ceil(v / 100))
    if v <= 2000:
        return 10 + 2 * math.ceil((v - 1000) / 100)
    return 30 + 3 * math.ceil((v - 2000) / 100)


def points():
    pts = []
    for v in (400, 1_000, 1_050, 2_000, 2_500, 3_000, 3_001, 15_000, 35_000, 75_000, 120_000):
        pts.append(F.pt('non_commercial', {'kind': 'vehicle', 'vehicleKind': 'car', 'registeredThisYear': True, 'value': v, 'household': {'region': 'SA'}}, v, {'5200': _duty_non_commercial(v)}, edges=[1_000, 2_000, 3_000]))
    for v in (400, 1_000, 2_000, 2_500, 15_000, 50_000, 100_000):
        pts.append(F.pt('commercial', {'kind': 'vehicle', 'vehicleKind': 'truck', 'registeredThisYear': True, 'value': v, 'household': {'region': 'SA'}}, v, {'5200': _duty_commercial(v)}, edges=[1_000, 2_000]))
    return F.number(pts)


run = F.runner(ID, points, raw_name='rates.html')
