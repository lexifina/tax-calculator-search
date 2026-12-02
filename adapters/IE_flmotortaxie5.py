"""Ireland: Motor Tax (Private Cars, Schedule Part I paras. 3(d) & 3(o), Finance (Excise Duties) (Vehicles) Act 1952 as amended, 2026).
Original URL (login/PIN required on motortax.ie): https://www.motortax.ie/OMT/rateslookup.do
Official alternative URL (Law Reform Commission Revised Acts, updated to 1 June 2026):
  https://revisedacts.lawreform.ie/eli/1952/act/24/revised/en/html
  - Schedule Part I para. 3(o): Category M1 vehicles registered on or after 1 Jan 2021 (WLTP CO2 bands):
      0 g/km: EUR 120; >0-50: 140; >50-80: 150; >80-90: 160; >90-100: 170; >100-110: 180;
      >110-120: 190; >120-130: 200; >130-140: 210; >140-150: 270; >150-160: 280; >160-170: 420;
      >170-190: 600; >190-200: 790; >200-225: 1,250; >225: 2,400.
  - Schedule Part I para. 3(d): Category M1 vehicles registered 1 Jul 2008 - 31 Dec 2020 (NEDC CO2 bands):
      0 g/km: EUR 120; >0-80: 170; >80-100: 180; >100-110: 190; >110-120: 200; >120-130: 270;
      >130-140: 280; >140-155: 400; >155-170: 600; >170-190: 790; >190-225: 1,250; >225: 2,400.
Fixed-point adapter (b01, 2026-11-30). Source saved in raw/IE_flmotortaxie5_alt/source.txt.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'IE_flmotortaxie5'
META = {
    'id': ID,
    'country': 'IE',
    'tax': 'Motor Tax (Private Cars CO2 WLTP/NEDC Schedule Part I paras. 3(o) & 3(d), 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'vehicle',
    'points': True,
    'currency': 'EUR',
    'url': 'https://revisedacts.lawreform.ie/eli/1952/act/24/revised/en/html',
    'headings': {'5200': 'Motor tax (annual private vehicle excise duty), EUR'},
    'families': [
        {
            'name': 'car_wltp_2021plus',
            'income_key': 'co2GKm',
            'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol', 'firstRegYear': 2022},
        },
        {
            'name': 'car_ev_2021plus',
            'income_key': 'co2GKm',
            'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'electric', 'firstRegYear': 2024},
        },
        {
            'name': 'car_nedc_2008_2020',
            'income_key': 'co2GKm',
            'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'diesel', 'firstRegYear': 2018},
        },
    ],
    'law_urls': ['https://revisedacts.lawreform.ie/eli/1952/act/24/revised/en/html'],
}
INPUTS = {'CO2 emissions (g/km)': 'co2GKm', 'fuel': 'fuel', 'first registration year': 'firstRegYear'}

WLTP_BANDS = [
    (0, 120),
    (50, 140),
    (80, 150),
    (90, 160),
    (100, 170),
    (110, 180),
    (120, 190),
    (130, 200),
    (140, 210),
    (150, 270),
    (160, 280),
    (170, 420),
    (190, 600),
    (200, 790),
    (225, 1250),
]

NEDC_BANDS = [
    (0, 120),
    (80, 170),
    (100, 180),
    (110, 190),
    (120, 200),
    (130, 270),
    (140, 280),
    (155, 400),
    (170, 600),
    (190, 790),
    (225, 1250),
]


def ie_motor_tax_2026(co2, first_reg_year):
    bands = WLTP_BANDS if first_reg_year >= 2021 else NEDC_BANDS
    for limit, duty in bands:
        if co2 <= limit:
            return duty
    return 2400


CASES = [
    ('car_ev_2021plus', 'electric', 0, 2024, ['ev_0g']),
    ('car_wltp_2021plus', 'petrol', 50, 2023, ['wltp_50']),
    ('car_wltp_2021plus', 'petrol', 80, 2023, ['wltp_80']),
    ('car_wltp_2021plus', 'petrol', 90, 2024, ['wltp_90']),
    ('car_wltp_2021plus', 'petrol', 100, 2024, ['wltp_100']),
    ('car_wltp_2021plus', 'petrol', 110, 2024, ['wltp_110']),
    ('car_wltp_2021plus', 'petrol', 120, 2022, ['wltp_120']),
    ('car_wltp_2021plus', 'petrol', 130, 2022, ['wltp_130']),
    ('car_wltp_2021plus', 'petrol', 140, 2022, ['wltp_140']),
    ('car_wltp_2021plus', 'diesel', 150, 2022, ['wltp_150']),
    ('car_wltp_2021plus', 'diesel', 160, 2022, ['wltp_160']),
    ('car_wltp_2021plus', 'petrol', 170, 2022, ['wltp_170']),
    ('car_wltp_2021plus', 'petrol', 190, 2022, ['wltp_190']),
    ('car_wltp_2021plus', 'petrol', 200, 2022, ['wltp_200']),
    ('car_wltp_2021plus', 'petrol', 225, 2022, ['wltp_225']),
    ('car_wltp_2021plus', 'petrol', 250, 2022, ['wltp_gt225']),
    ('car_nedc_2008_2020', 'diesel', 95, 2018, ['nedc_95']),
    ('car_nedc_2008_2020', 'diesel', 120, 2018, ['nedc_120']),
    ('car_nedc_2008_2020', 'diesel', 155, 2018, ['nedc_155']),
    ('car_nedc_2008_2020', 'petrol', 190, 2015, ['nedc_190']),
    ('car_nedc_2008_2020', 'petrol', 240, 2012, ['nedc_gt225']),
]


def points():
    out = []
    for fam, fuel, co2, yr, tags in CASES:
        c = {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': fuel, 'co2GKm': co2, 'firstRegYear': yr}
        out.append(F.pt(fam, c, co2, {'5200': ie_motor_tax_2026(co2, yr)}, [], ','.join(tags)))
    return F.number(out)


run = F.runner(ID + '_alt', points)
