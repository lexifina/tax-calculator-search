"""Norway: Engangsavgift og vrakpantavgift ved import av motorvogn (2026) — Route 3 official statutes.
Original calculator URL: https://www.skatteetaten.no/person/avgifter/bil/importere/regn-ut/
Official statutory sources (lovdata.no, saved in raw/NO_flskatteetat3/):
  - Stortingsvedtak om engangsavgift på motorvogner mv. for 2026 (FOR-2025-12-18-2755):
    https://lovdata.no/dokument/STV/forskrift/2025-12-18-2755
    § 2 (avgiftsgruppe a — alle inkl. elbil): 12,71 kr/kg over 500 kg egenvekt.
    § 3a (forbrenningsmotor, avgiftsgruppe a): egenvekt 260 kr/kg over 1 200 kg;
        CO2: 0–100 g/km 800 kr, 101–150 1 600 kr, 151–225 3 200 kr, >225 5 000 kr.
    § 5 Vrakpantavgift: 2 400 kr for avgiftsgruppe a.
  - Forskrift om engangsavgift på motorvogner (FOR-2001-03-19-268):
    https://lovdata.no/dokument/SF/forskrift/2001-03-19-268
    § 3-3 Bruksfradrag ved første gangs registrering av brukte motorvogner (2% >1 mnd .. 100% >=20 år).
Fixed-point adapter (b03, 2026-12-01).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'NO_flskatteetat3'
ORIG_URL = 'https://www.skatteetaten.no/person/avgifter/bil/importere/regn-ut/'
ALT_URL = 'https://lovdata.no/dokument/STV/forskrift/2025-12-18-2755'

META = {
    'id': ID,
    'country': 'NO',
    'tax': 'Engangsavgift og vrakpantavgift ved import av bil (2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'vehicle',
    'points': True,
    'currency': 'NOK',
    'url': ORIG_URL,
    'secondary_source': {
        'route': 3,
        'url': ALT_URL,
        'snapshot': 'FOR-2025-12-18-2755 / FOR-2001-03-19-268 (Lovdata, 2026)',
        'note': 'www.skatteetaten.no blocks automated access and its SPA calls a backend API; statutory rates for 2026 engangsavgift (§§ 2, 3a, 5) and bruksfradrag (§ 3-3) fetched from Lovdata.',
    },
    'headings': {
        '5200:Engangsavgift på motorvogner': 'Engangsavgift og vrakpantavgift ved førstegangsregistrering, NOK',
    },
    'families': [
        {'name': 'new_ice_car', 'income_key': 'massKg', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol', 'registeredThisYear': True}},
        {'name': 'new_ev_car', 'income_key': 'massKg', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'electric', 'co2GKm': 0, 'registeredThisYear': True}},
        {'name': 'used_ice_car', 'income_key': 'massKg', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol', 'registeredThisYear': True}},
    ],
    'law_urls': [
        'https://lovdata.no/dokument/STV/forskrift/2025-12-18-2755',
        'https://lovdata.no/dokument/SF/forskrift/2001-03-19-268',
    ],
    'law_keywords': ['engangsavgift', 'vrakpantavgift', 'bruksfradrag', 'egenvekt', 'CO2-utslipp'],
}
INPUTS = {
    'massKg': 'Vehicle kerb weight (egenvekt) in kg',
    'co2GKm': 'CO2 emissions (WLTP combined) in g/km',
    'fuel': 'petrol / diesel / electric',
    'firstRegYear': 'Year of first registration (for bruksfradrag)',
    'firstRegMonth': 'Month of first registration (for bruksfradrag)',
}

CO2_BRACKETS_A = [(100, 800.0), (150, 1600.0), (225, 3200.0), (None, 5000.0)]

# Bruksfradrag table (§ 3-3): (min_age_months_exclusive_unless_240, pct)
# Checked against reference date 2026-07-01
BRUKSFRADRAG_2026 = [
    (240, 100), (216, 98), (192, 96), (180, 95), (168, 94), (156, 93),
    (144, 92), (132, 91), (120, 90), (108, 82), (102, 78), (96, 74),
    (90, 70), (84, 66), (78, 62), (72, 58), (66, 54), (60, 50),
    (54, 44), (48, 40), (42, 37), (36, 33), (30, 30), (24, 26),
    (22, 24), (20, 23), (18, 22), (16, 21), (14, 20), (12, 19),
    (11, 18), (10, 17), (9, 16), (8, 15), (7, 14), (6, 12),
    (5, 10), (4, 8), (3, 6), (2, 4), (1, 2),
]


def _engangsavgift_a(mass_kg, co2_gkm, fuel):
    w_all = max(0, mass_kg - 500) * 12.71
    if fuel == 'electric':
        return w_all
    w_ice = max(0, mass_kg - 1200) * 260.0
    co2 = F.brackets(co2_gkm, CO2_BRACKETS_A)
    return w_all + w_ice + co2


def _bruksfradrag_pct(age_months):
    if age_months >= 240:
        return 100
    for m, pct in BRUKSFRADRAG_2026:
        if age_months > m:
            return pct
    return 0


def _import_tax(mass_kg, co2_gkm, fuel, age_months=0):
    base = _engangsavgift_a(mass_kg, co2_gkm, fuel)
    pct = _bruksfradrag_pct(age_months) if age_months > 0 else 0
    engangs = round(base * (1.0 - pct / 100.0))
    vrakpant = 2400.0
    return engangs + vrakpant


def points():
    pts = []
    # 1. New ICE passenger cars (2026, 0% bruksfradrag)
    ice_cases = [
        (1100, 90), (1200, 100), (1400, 130), (1600, 150),
        (1800, 180), (2000, 225), (2200, 250),
    ]
    for mass, co2 in ice_cases:
        tax = _import_tax(mass, co2, 'petrol', 0)
        pts.append(F.pt(
            'new_ice_car',
            {
                'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol',
                'massKg': mass, 'co2GKm': co2, 'value': 450000, 'listPrice': 450000,
                'firstRegYear': 2026, 'firstRegMonth': 7, 'firstRegDate': '2026-07-01',
                'registeredThisYear': True,
                'record': {
                    'noNewCombustionVehicleRegistration': {
                        'verifiedOrdinaryNewPassengerCar': True,
                        'registrationDate': '2026-07-01',
                        'registeredUnladenKg': mass,
                        'approvedWltpCo2GKm': co2,
                    }
                },
            },
            mass,
            {'5200:Engangsavgift på motorvogner': tax},
            edges=[500, 1200],
            note=f'New petrol car {mass} kg, {co2} g/km CO2',
        ))

    # 2. New electric cars (§ 2 weight fee 12.71 kr/kg > 500 kg + vrakpant 2,400 kr)
    for mass in (1600, 2000, 2400):
        tax = _import_tax(mass, 0, 'electric', 0)
        pts.append(F.pt(
            'new_ev_car',
            {
                'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'electric',
                'massKg': mass, 'co2GKm': 0, 'value': 500000, 'listPrice': 500000,
                'firstRegYear': 2026, 'firstRegMonth': 7, 'firstRegDate': '2026-07-01',
                'registeredThisYear': True,
            },
            mass,
            {'5200:Engangsavgift på motorvogner': tax},
            edges=[500],
            note=f'New electric car {mass} kg',
        ))

    # 3. Used ICE cars imported at 2026-07-01 (testing § 3-3 bruksfradrag brackets)
    used_cases = [
        # (firstRegYear, firstRegMonth, age_months_at_2026_07_for_exact_bracket, note_age)
        # Note: 'over 6 måneder' -> 12% if registered 2025-12-01 (7 mos > 6 mos)
        (2025, 12, 7, '7m (12% fradrag)'),
        (2024, 1, 30, '2y6m -> >2y (26% fradrag)'),
        (2023, 1, 42, '3y6m -> >3y (33% fradrag)'),
        (2021, 1, 66, '5y6m -> >5y (50% fradrag)'),
        (2016, 1, 126, '10y6m -> >10y (90% fradrag)'),
        (2005, 1, 258, '21y -> >=20y (100% fradrag, vrakpant only)'),
    ]
    for yr, mo, age_m, desc in used_cases:
        mass, co2 = 1600, 150
        # Use age_m - 0.5? Wait: '2024-01' to '2026-07' is 30 months = exactly 2y6m (NOT > 2y6m, so > 2y = 26%!).
        # _bruksfradrag_pct checks `age_months > m`, so passing 30 gives >24 -> 26%! Exact!
        # Wait: 2026-07 minus 2024-01 is 30 months; >24 is 26%, not >30!
        tax = _import_tax(mass, co2, 'petrol', age_m)
        pts.append(F.pt(
            'used_ice_car',
            {
                'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol',
                'massKg': mass, 'co2GKm': co2, 'value': 250000, 'listPrice': 450000,
                'firstRegYear': yr, 'firstRegMonth': mo,
                'firstRegDate': f'{yr:04d}-{mo:02d}-01',
                'heldFrom': '2026-07-01',
                'registeredThisYear': True,
            },
            mass,
            {'5200:Engangsavgift på motorvogner': tax},
            edges=[500, 1200],
            note=f'Used petrol car {mass} kg, {co2} g/km, reg {yr:04d}-{mo:02d}-01 ({desc})',
        ))

    return F.number(pts)


run = F.runner(ID, points, raw_name='stv_2025_12_18_2755.txt')


def snap(x):
    return round(x)
