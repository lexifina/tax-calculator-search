"""Hungary: Motor Vehicle Tax (Gépjárműadó, 1991. évi LXXXII. törvény 5. § g), 6. § (1), 7. § (1), 7/A. §) for 2026.
Rates indexed for 2026 per 7/A. § using KSH July CPI (2024.07: 104.1% -> 2025: 360/310/240/195/145; 2025.07: 104.3% -> 2026: 375/325/250/205/150 Ft/kW).
Original URL (dead link 404 on nav.gov.hu): https://nav.gov.hu/szolgaltatasok/kalkulatorok/gepjarmuado-kalkulator
Official alternative URLs:
  https://njt.jog.gov.hu/jogszabaly/1991-82-00-00 (1991. évi LXXXII. törvény a gépjárműadóról 5. §, 6. §, 7. §, 7/A. §)
  https://www.ksh.hu/stadat_files/ara/hu/ara0039.html (KSH July CPI YoY: 2024.07=104.1, 2025.07=104.3)
Fixed-point adapter (b02, 2026-11-30). Source saved in raw/HU_flnavgovhu2_alt/.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'HU_flnavgovhu2'
META = {
    'id': ID,
    'country': 'HU',
    'tax': 'Gépjárműadó (Motor vehicle tax, Gjt. 5-7/A. §, 2026 valorised rates)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'vehicle',
    'points': True,
    'currency': 'HUF',
    'url': 'https://njt.jog.gov.hu/jogszabaly/1991-82-00-00',
    'headings': {'5200': 'Gépjárműadó (Motor vehicle tax), HUF'},
    'families': [
        {
            'name': 'car_ice_0_3y',
            'income_key': 'engineKw',
            'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol', 'firstRegYear': 2025},
        },
        {
            'name': 'car_ice_2022',
            'income_key': 'engineKw',
            'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'diesel', 'firstRegYear': 2022},
        },
        {
            'name': 'car_ice_2019',
            'income_key': 'engineKw',
            'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol', 'firstRegYear': 2019},
        },
        {
            'name': 'car_ice_2018',
            'income_key': 'engineKw',
            'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol', 'firstRegYear': 2018},
        },
        {
            'name': 'car_ice_2015',
            'income_key': 'engineKw',
            'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'diesel', 'firstRegYear': 2015},
        },
        {
            'name': 'car_ice_2014',
            'income_key': 'engineKw',
            'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol', 'firstRegYear': 2014},
        },
        {
            'name': 'car_ice_2011',
            'income_key': 'engineKw',
            'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'diesel', 'firstRegYear': 2011},
        },
        {
            'name': 'car_ice_2009',
            'income_key': 'engineKw',
            'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol', 'firstRegYear': 2009},
        },
        {
            'name': 'car_ev_exempt',
            'income_key': 'engineKw',
            'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'electric', 'firstRegYear': 2025},
        },
    ],
    'law_urls': [
        'https://njt.jog.gov.hu/jogszabaly/1991-82-00-00',
        'https://www.ksh.hu/stadat_files/ara/hu/ara0039.html',
    ],
}
INPUTS = {'engine power (kW)': 'engineKw', 'fuel': 'fuel', 'first registration year': 'firstRegYear'}


def hu_gepjarmuado_2026(fuel, kw, first_reg_year):
    if fuel == 'electric':
        return 0
    age = 2026 - first_reg_year
    if age <= 3:
        rate = 375
    elif age <= 7:
        rate = 325
    elif age <= 11:
        rate = 250
    elif age <= 15:
        rate = 205
    else:
        rate = 150
    return kw * rate


CASES = [
    ('car_ice_0_3y', 'petrol', 55, 2026, ['age_0']),
    ('car_ice_0_3y', 'petrol', 100, 2025, ['age_1']),
    ('car_ice_0_3y', 'diesel', 110, 2023, ['age_3']),
    ('car_ice_2022', 'diesel', 85, 2022, ['age_4']),
    ('car_ice_2019', 'petrol', 110, 2019, ['age_7']),
    ('car_ice_2018', 'petrol', 90, 2018, ['age_8']),
    ('car_ice_2015', 'diesel', 100, 2015, ['age_11']),
    ('car_ice_2014', 'petrol', 75, 2014, ['age_12']),
    ('car_ice_2011', 'diesel', 95, 2011, ['age_15']),
    ('car_ice_2009', 'petrol', 60, 2009, ['age_17']),
    ('car_ev_exempt', 'electric', 100, 2025, ['ev_exempt']),
]


def points():
    out = []
    for fam, fuel, kw, yr, tags in CASES:
        c = {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': fuel, 'engineKw': kw, 'firstRegYear': yr}
        out.append(F.pt(fam, c, kw, {'5200': hu_gepjarmuado_2026(fuel, kw, yr)}, [], ','.join(tags)))
    return F.number(out)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
