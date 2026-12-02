"""Curacao Belastingdienst: Motorrijtuigenbelasting Tarief 2026 (Motor Vehicle Tax, full year & half year).
URL: https://belastingdienst.cw/wp-content/uploads/2026/01/Tarief-2026-half-en-heel-jaar-1.pdf
Fixed-point adapter. Source cached: raw/CW_mrb_tarief_2026/source.txt.

2026 Heel jaar (Full year = Belasting + Kentekenplaten + Sticker, in XCG):
- Cat A (car, petrol, bouwjaren t/m 2017): 268 + 25 + 3 = 296.00
- Cat B (car, petrol, bouwjaren 2018 en later): 391 + 25 + 3 = 419.00
- Cat G (car, diesel): 1149 + 25 + 3 = 1177.00
- Cat H (truck/bus, petrol): 1512 + 25 + 3 = 1540.00
- Cat I (truck/bus, diesel): 1886 + 25 + 3 = 1914.00
- Motorrijwiel (motorcycle): 198 + 15 = 213.00
- Bromfiets (moped): 64 + 15 = 79.00
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CW_mrb_tarief_2026'
META = {
    'id': ID,
    'country': 'CW',
    'tax': 'motor vehicle tax (Motorrijtuigenbelasting 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'vehicle',
    'currency': 'XCG',
    'points': True,
    'url': 'https://belastingdienst.cw/wp-content/uploads/2026/01/Tarief-2026-half-en-heel-jaar-1.pdf',
    'headings': {'5200': 'motor vehicle tax, full year incl. plate & sticker (XCG)'},
    'families': [
        {'name': 'car_petrol_by_reg_year', 'income_key': 'firstRegYear', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol'}},
        {'name': 'car_diesel', 'income_key': 'listPrice', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'diesel'}},
        {'name': 'truck_petrol', 'income_key': 'listPrice', 'case': {'kind': 'vehicle', 'vehicleKind': 'truck', 'fuel': 'petrol'}},
        {'name': 'truck_diesel', 'income_key': 'listPrice', 'case': {'kind': 'vehicle', 'vehicleKind': 'truck', 'fuel': 'diesel'}},
        {'name': 'motorcycle', 'income_key': 'listPrice', 'case': {'kind': 'vehicle', 'vehicleKind': 'motorcycle', 'fuel': 'petrol'}},
        {'name': 'moped', 'income_key': 'listPrice', 'case': {'kind': 'vehicle', 'vehicleKind': 'moped', 'fuel': 'petrol'}},
    ],
    'extra_inputs': {
        'category': 'special tariff categories C/D (public transport <=15 seats), E/F (special tariff), half-year, or special plates',
    },
    'note': 'Full-year 2026 Motorrijtuigenbelasting including Kentekenplaten (25 or 15 XCG) and Sticker (3 XCG).',
}
INPUTS = {
    'vehicleKind': 'vehicleKind (car / truck / motorcycle / moped)',
    'fuel': 'fuel (petrol / diesel)',
    'firstRegYear': 'firstRegYear (<= 2017 Cat A vs >= 2018 Cat B for petrol cars)',
}


def veh(kind, fuel, reg_year=2024, price=30000, **kw):
    return dict({'kind': 'vehicle', 'vehicleKind': kind, 'fuel': fuel, 'firstRegYear': reg_year, 'listPrice': price, 'value': price}, **kw)


def points():
    pts = [
        F.pt('car_petrol_by_reg_year', veh('car', 'petrol', 2015), 2015, {'5200': 296.00}, [2017, 2018]),
        F.pt('car_petrol_by_reg_year', veh('car', 'petrol', 2017), 2017, {'5200': 296.00}, [2017, 2018]),
        F.pt('car_petrol_by_reg_year', veh('car', 'petrol', 2018), 2018, {'5200': 419.00}, [2017, 2018]),
        F.pt('car_petrol_by_reg_year', veh('car', 'petrol', 2026), 2026, {'5200': 419.00}, [2017, 2018]),
        F.pt('car_diesel', veh('car', 'diesel', 2024, 30000), 30000, {'5200': 1177.00}),
        F.pt('truck_petrol', veh('truck', 'petrol', 2024, 50000), 50000, {'5200': 1540.00}),
        F.pt('truck_diesel', veh('truck', 'diesel', 2024, 50000), 50000, {'5200': 1914.00}),
        F.pt('motorcycle', veh('motorcycle', 'petrol', 2024, 15000), 15000, {'5200': 213.00}),
        F.pt('moped', veh('moped', 'petrol', 2024, 5000), 5000, {'5200': 79.00}),
    ]
    return F.number(pts)


def extra_points():
    return [
        F.pt('public_transport_petrol', veh('car', 'petrol', 2024, extra={'category': 'C'}), 0, {'5200': 146.00}),
        F.pt('public_transport_diesel', veh('car', 'diesel', 2024, extra={'category': 'D'}), 0, {'5200': 625.00}),
        F.pt('special_tariff_petrol', veh('car', 'petrol', 2024, extra={'category': 'E'}), 0, {'5200': 177.00}),
        F.pt('special_tariff_diesel', veh('car', 'diesel', 2024, extra={'category': 'F'}), 0, {'5200': 805.00}),
        F.pt('special_plates_cat_a', veh('car', 'petrol', 2017, extra={'category': 'A_bijzondere_plaat'}), 0, {'5200': 881.00}),
        F.pt('special_plates_cat_b', veh('car', 'petrol', 2024, extra={'category': 'B_bijzondere_plaat'}), 0, {'5200': 1004.00}),
        F.pt('special_plates_cat_g', veh('car', 'diesel', 2024, extra={'category': 'G_bijzondere_plaat'}), 0, {'5200': 1762.00}),
    ]


run = F.runner(ID, points)


def snap(x):
    return round(x, 2)
