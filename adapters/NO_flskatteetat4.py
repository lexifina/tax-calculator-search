"""Norway: Tilleggsavgift ved ombygging / endring av avgiftsmessig status (2026) — Route 3 official statutes.
Original calculator URL: https://www.skatteetaten.no/person/avgifter/bil/bygge-om/regn-ut/
Official statutory sources (lovdata.no, saved in raw/NO_flskatteetat4/):
  - Stortingsvedtak om engangsavgift på motorvogner mv. for 2026 (FOR-2025-12-18-2755):
    https://lovdata.no/dokument/STV/forskrift/2025-12-18-2755
    § 3a (avgiftsgruppe a — personbil) vs § 3b (avgiftsgruppe b — varebil klasse 2:
        egenvekt 30 kr/kg > 1 200 kg; CO2: 0–100 450 kr, 101–150 600 kr, >150 1 200 kr),
    plus § 2 (12,71 kr/kg > 500 kg for avgiftsgruppe a).
  - Forskrift om engangsavgift på motorvogner (FOR-2001-03-19-268):
    https://lovdata.no/dokument/SF/forskrift/2001-03-19-268
    § 5-1 & § 5-2: Tilleggsavgift = (engangsavgift ny status - engangsavgift opprinnelig status) * (1 - bruksfradrag § 3-3);
        0 kr dersom registrert i Norge før 1. januar 2014.
Fixed-point adapter (b03, 2026-12-01).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'NO_flskatteetat4'
ORIG_URL = 'https://www.skatteetaten.no/person/avgifter/bil/bygge-om/regn-ut/'
ALT_URL = 'https://lovdata.no/dokument/SF/forskrift/2001-03-19-268'

META = {
    'id': ID,
    'country': 'NO',
    'tax': 'Tilleggsavgift ved ombygging av motorvogn (varebil kl. 2 til personbil, 2026)',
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
        'note': 'Statutory § 5-2 status-change differential (group b van -> group a car) and 2026 §§ 2, 3a, 3b rates fetched from Lovdata.',
    },
    'headings': {
        '5200': 'Tilleggsavgift ved statusendring varebil kl. 2 -> personbil, NOK',
    },
    'families': [
        {'name': 'van_to_car_ice', 'income_key': 'massKg', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'diesel', 'registeredThisYear': False}},
    ],
    'extra_inputs': ['prevVehicleKind'],
    'law_urls': [
        'https://lovdata.no/dokument/SF/forskrift/2001-03-19-268',
        'https://lovdata.no/dokument/STV/forskrift/2025-12-18-2755',
    ],
    'law_keywords': ['statusendring', 'tilleggsavgift', 'ombygging', 'varebil klasse 2', 'bruksfradrag'],
}
INPUTS = {
    'massKg': 'Vehicle kerb weight (egenvekt) in kg',
    'co2GKm': 'CO2 emissions (WLTP combined) in g/km',
    'fuel': 'diesel / petrol',
    'firstRegYear': 'Year of first registration in Norway',
    'firstRegMonth': 'Month of first registration in Norway',
}

CO2_A = [(100, 800.0), (150, 1600.0), (225, 3200.0), (None, 5000.0)]
CO2_B = [(100, 450.0), (150, 600.0), (None, 1200.0)]

BRUKSFRADRAG = [
    (240, 100), (216, 98), (192, 96), (180, 95), (168, 94), (156, 93),
    (144, 92), (132, 91), (120, 90), (108, 82), (102, 78), (96, 74),
    (90, 70), (84, 66), (78, 62), (72, 58), (66, 54), (60, 50),
    (54, 44), (48, 40), (42, 37), (36, 33), (30, 30), (24, 26),
    (22, 24), (20, 23), (18, 22), (16, 21), (14, 20), (12, 19),
    (11, 18), (10, 17), (9, 16), (8, 15), (7, 14), (6, 12),
    (5, 10), (4, 8), (3, 6), (2, 4), (1, 2),
]


def _engangs_a(mass_kg, co2_gkm):
    return max(0, mass_kg - 500) * 12.71 + max(0, mass_kg - 1200) * 260.0 + F.brackets(co2_gkm, CO2_A)


def _engangs_b(mass_kg, co2_gkm):
    return max(0, mass_kg - 1200) * 30.0 + F.brackets(co2_gkm, CO2_B)


def _fradrag_pct(age_months):
    for m, pct in BRUKSFRADRAG:
        if age_months > m:
            return pct
    return 0


def _rebuild_tax(mass_kg, co2_gkm, first_reg_yr, age_months):
    # § 5-2: For motorvogner registrert i Norge før 1. januar 2014 skal det ikke beregnes tilleggsavgift
    if first_reg_yr < 2014:
        return 0.0
    diff = max(0.0, _engangs_a(mass_kg, co2_gkm) - _engangs_b(mass_kg, co2_gkm))
    pct = _fradrag_pct(age_months)
    return round(diff * (1.0 - pct / 100.0))


def points():
    pts = []
    # Rebuilding varebil kl. 2 -> personbil on 2026-07-01
    cases = [
        (1600, 140, 2025, 1, 18, '1y6m -> >1y4m (21% fradrag)'),
        (1800, 160, 2024, 1, 30, '2y6m -> >2y (26% fradrag)'),
        (1800, 160, 2022, 1, 54, '4y6m -> >4y (40% fradrag)'),
        (2000, 180, 2020, 1, 78, '6y6m -> >6y (58% fradrag)'),
        (2000, 180, 2016, 1, 126, '10y6m -> >10y (90% fradrag)'),
        (2000, 180, 2013, 6, 157, 'registered before 2014-01-01 -> 0 kr (§ 5-2)'),
    ]
    for mass, co2, yr, mo, age_m, desc in cases:
        tax = _rebuild_tax(mass, co2, yr, age_m)
        pts.append(F.pt(
            'van_to_car_ice',
            {
                'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'diesel',
                'massKg': mass, 'co2GKm': co2, 'value': 250000,
                'firstRegYear': yr, 'firstRegMonth': mo,
                'firstRegDate': f'{yr:04d}-{mo:02d}-01',
                'registeredThisYear': False,
            },
            mass,
            {'5200': tax},
            edges=[500, 1200],
            note=f'Varebil kl. 2 -> personbil, {mass} kg, {co2} g/km, reg {yr:04d}-{mo:02d}-01 ({desc})',
        ))
    return F.number(pts)


run = F.runner(ID, points, raw_name='sf_2001_03_19_268.txt')


def snap(x):
    return round(x)
