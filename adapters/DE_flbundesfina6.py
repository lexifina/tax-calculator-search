"""Germany: Kraftfahrzeugsteuer (KraftStG § 9(1)2b, § 9(1)2c, § 11(5)) for passenger cars (Pkw).
Original URL: https://www.bundesfinanzministerium.de/Web/DE/Service/Apps_Rechner/KfzRechner/KfzRechner.html
Official alternative URLs:
  https://www.gesetze-im-internet.de/kraftstg/__9.html (KraftStG § 9 Steuersatz)
  https://www.gesetze-im-internet.de/kraftstg/__11.html (KraftStG § 11(5): floor to full EUR)
Fixed-point adapter (b02, 2026-11-30). Source saved in raw/DE_flbundesfina6/ and raw/DE_flbundesfina6_alt/.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'DE_flbundesfina6'
META = {
    'id': ID,
    'country': 'DE',
    'tax': 'Kraftfahrzeugsteuer (Passenger cars, KraftStG § 9(1)2b-c & § 11(5))',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'vehicle',
    'points': True,
    'currency': 'EUR',
    'url': 'https://www.gesetze-im-internet.de/kraftstg/__9.html',
    'headings': {'5200:Kraftfahrzeugsteuer': 'Kraftfahrzeugsteuer'},
    'families': [
        {
            'name': 'pkw_petrol_2021plus',
            'income_key': 'engineCcm',
            'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol', 'firstRegYear': 2022, 'co2GKm': 130},
        },
        {
            'name': 'pkw_diesel_2021plus',
            'income_key': 'engineCcm',
            'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'diesel', 'firstRegYear': 2022, 'co2GKm': 150},
        },
        {
            'name': 'pkw_pre2021',
            'income_key': 'engineCcm',
            'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol', 'firstRegYear': 2015, 'co2GKm': 110},
        },
    ],
    'law_urls': [
        'https://www.gesetze-im-internet.de/kraftstg/__9.html',
        'https://www.gesetze-im-internet.de/kraftstg/__11.html',
    ],
}
INPUTS = {'engine displacement (ccm)': 'engineCcm', 'CO2 g/km': 'co2GKm', 'fuel': 'fuel', 'first registration year': 'firstRegYear'}


def kfz_tax(fuel, ccm, co2, first_reg_year):
    units = math.ceil(ccm / 100.0)
    hub_rate = 2.00 if fuel == 'petrol' else 9.50
    hub_tax = units * hub_rate
    if first_reg_year >= 2021:
        # § 9(1)2c: progressive CO2 tiers above 95 g/km
        tiers = [(115, 2.00), (135, 2.20), (155, 2.50), (175, 2.90), (195, 3.40), (None, 4.00)]
        co2_tax = 0.0
        lo = 95
        for up, r in tiers:
            if co2 <= lo:
                break
            hi = co2 if up is None else min(co2, up)
            co2_tax += (hi - lo) * r
            lo = up if up is not None else co2
    elif first_reg_year >= 2014:
        # § 9(1)2b cc): > 95 g/km at 2.00 EUR/g
        co2_tax = max(0, co2 - 95) * 2.00
    elif first_reg_year >= 2012:
        co2_tax = max(0, co2 - 110) * 2.00
    else:
        co2_tax = max(0, co2 - 120) * 2.00
    # § 11(5): auf volle Euro nach unten abzurunden
    return float(math.floor(hub_tax + co2_tax + 1e-9))


CASES = [
    ('pkw_petrol_2021plus', 'petrol', 1000, 90, 2022, []),
    ('pkw_petrol_2021plus', 'petrol', 1200, 115, 2022, ['co2_95_115']),
    ('pkw_petrol_2021plus', 'petrol', 1600, 130, 2022, ['co2_115_135']),
    ('pkw_petrol_2021plus', 'petrol', 2000, 150, 2023, ['co2_135_155']),
    ('pkw_petrol_2021plus', 'petrol', 2500, 180, 2024, ['co2_175_195']),
    ('pkw_petrol_2021plus', 'petrol', 3000, 210, 2025, ['co2_gt195']),
    ('pkw_diesel_2021plus', 'diesel', 1500, 120, 2022, ['diesel_2021plus']),
    ('pkw_diesel_2021plus', 'diesel', 2000, 150, 2022, ['diesel_2021plus']),
    ('pkw_diesel_2021plus', 'diesel', 2200, 165, 2024, ['diesel_2021plus']),
    ('pkw_pre2021', 'petrol', 1400, 110, 2015, ['reg_2014_2020']),
    ('pkw_pre2021', 'diesel', 2000, 150, 2019, ['diesel_2014_2020']),
    ('pkw_pre2021', 'petrol', 1600, 130, 2013, ['reg_2012_2013']),
]


def points():
    out = []
    for fam, fuel, ccm, co2, yr, _ in CASES:
        c = {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': fuel, 'engineCcm': ccm, 'co2GKm': co2, 'firstRegYear': yr}
        out.append(F.pt(fam, c, ccm, {'5200:Kraftfahrzeugsteuer': kfz_tax(fuel, ccm, co2, yr)}, []))
    return F.number(out)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
