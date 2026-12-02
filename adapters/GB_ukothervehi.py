"""United Kingdom: GOV.UK 'Vehicle tax rate tables' (other vehicle tax rates), rates from 1 April 2026.
URL: https://www.gov.uk/vehicle-tax-rate-tables/other-vehicle-tax-rates
Fixed-point adapter (worker b09, 30 Nov 2026). Source saved once: raw/GB_ukothervehi/source.txt.
Published:
- Motorcycles (TC17): zero emission £27, not over 150cc £27, 151-400cc £59, 401-600cc £90, over 600cc £125.
- Tricycles (TC50): zero emission £27, not over 150cc £27, all other tricycles £125.
- Light goods vehicles (TC39): post-2001 <= 3,500kg £360; Euro 4 (2003-2006) £140; Euro 5 (2009-2010) £140.
Heading 5200 = vehicle excise duty, 12 months single payment.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'GB_ukothervehi'
META = {
    'id': ID,
    'country': 'UK',
    'tax': 'vehicle excise duty (other vehicles)',
    'tax_year': '2026-27 (rates from 1 April 2026)',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'vehicle',
    'points': True,
    'currency': 'GBP',
    'url': 'https://www.gov.uk/vehicle-tax-rate-tables/other-vehicle-tax-rates',
    'headings': {'5200': 'vehicle excise duty, 12 months'},
    'families': [
        {'name': 'motorcycle', 'income_key': 'engineCcm', 'case': {'kind': 'vehicle', 'vehicleKind': 'motorcycle'}},
        {'name': 'tricycle', 'income_key': 'engineCcm', 'case': {'kind': 'vehicle', 'vehicleKind': 'tricycle'}},
        {'name': 'light_goods', 'income_key': 'massKg', 'case': {'kind': 'vehicle', 'vehicleKind': 'lightGoodsVehicle'}},
    ],
    'note': 'motorcycles and tricycles by engine size, light goods vehicles post-2001 and Euro 4/5.',
}

INPUTS = {
    'vehicle kind': 'vehicleKind',
    'engine size (cc)': 'engineCcm',
    'revenue weight (kg)': 'massKg',
    'fuel': 'fuel',
    'first registration year': 'firstRegYear',
    'Euro class': 'euroClass',
}


def moto_due(cc, fuel):
    if fuel == 'electric' or cc <= 150:
        return 27
    if cc <= 400:
        return 59
    if cc <= 600:
        return 90
    return 125


def trike_due(cc, fuel):
    if fuel == 'electric' or cc <= 150:
        return 27
    return 125


def points():
    out = []
    # Motorcycles
    for cc in [50, 125, 150, 151, 250, 400, 401, 500, 600, 601, 750, 1000]:
        c = {'kind': 'vehicle', 'vehicleKind': 'motorcycle', 'engineCcm': cc, 'fuel': 'petrol', 'firstRegYear': 2023}
        out.append(F.pt('motorcycle', c, cc, {'5200': moto_due(cc, 'petrol')}, [150, 400, 600]))
    c_elec_moto = {'kind': 'vehicle', 'vehicleKind': 'motorcycle', 'engineCcm': 0, 'fuel': 'electric', 'firstRegYear': 2023}
    out.append(F.pt('motorcycle', c_elec_moto, 0, {'5200': 27}, [150, 400, 600]))

    # Tricycles
    for cc in [100, 150, 151, 250, 500, 750]:
        c = {'kind': 'vehicle', 'vehicleKind': 'tricycle', 'engineCcm': cc, 'fuel': 'petrol', 'firstRegYear': 2023}
        out.append(F.pt('tricycle', c, cc, {'5200': trike_due(cc, 'petrol')}, [150]))
    c_elec_trike = {'kind': 'vehicle', 'vehicleKind': 'tricycle', 'engineCcm': 0, 'fuel': 'electric', 'firstRegYear': 2023}
    out.append(F.pt('tricycle', c_elec_trike, 0, {'5200': 27}, [150]))

    # Light goods vehicles post-2001 (TC39)
    for mass in [1500, 2000, 2500, 3000, 3500]:
        c = {'kind': 'vehicle', 'vehicleKind': 'lightGoodsVehicle', 'massKg': mass, 'fuel': 'diesel', 'firstRegYear': 2023}
        out.append(F.pt('light_goods', c, mass, {'5200': 360}))

    # Euro 4 / Euro 5 light goods (TC36)
    for mass in [2000, 3000]:
        c4 = {'kind': 'vehicle', 'vehicleKind': 'lightGoodsVehicle', 'massKg': mass, 'fuel': 'diesel', 'firstRegYear': 2005, 'euroClass': 4}
        out.append(F.pt('light_goods', c4, mass, {'5200': 140}))
        c5 = {'kind': 'vehicle', 'vehicleKind': 'lightGoodsVehicle', 'massKg': mass, 'fuel': 'diesel', 'firstRegYear': 2010, 'euroClass': 5}
        out.append(F.pt('light_goods', c5, mass, {'5200': 140}))

    return F.number(out)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
