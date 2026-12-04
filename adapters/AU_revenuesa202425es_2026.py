"""Australia (South Australia): 2026-27 Emergency Services Levy (ESL) Calculator (fixed-point adapter).

Official calculator:
  RevenueSA — Government of South Australia
  URL: https://revenuesa.sa.gov.au/ESL/calculate-emergency-services-levy
  Page text: "Use this calculator to estimate your 2026-27 emergency services levy for an individual property."

Exact 2026-27 JS parameters & rounding extracted from inline script on the official page:
  - CONCESSION_VALUE = 46
  - FIXED_CHARGES: RA3 = 0, SCU = 20, DEFAULT = 50
  - LAND_USE_FACTORS:
      prescribed: Res 0.4, Com 1.377, Ind 1.899, Rur 0.3, VL 0.3, SCU 0.5, Oth 0.5
      effective:  Res 0.4, Com 1.377, Ind 1.899, Rur 0.3, VL 0.3, SCU 0.1, Oth 0.5
  - AREA_FACTORS:
      prescribed: RA1 0.8, RA2 0.5, RA3 0.2, RA4 1.0
      effective:  RA1 0.8, RA2 0.5, RA3 0.1, RA4 1.0
  - LEVY_RATES:
      prescribed: 0.000792 (all land uses)
      effective:  Res 0.000324, ResConcession 0.000170, Com 0.000792, Ind 0.000792,
                  Rur 0.000493, RurR4 0.000632, VL 0.000493, VLR4 0.000632,
                  SCU 0.000746, Oth 0.000668
  - Rounding: displayed ESL rounded down to 5c, displayed remission and concession rounded up to 5c,
    total payable rounded down to 5c.

Heading 4100 (recurrent taxes on immovable property).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AU_revenuesa202425es_2026'
URL = 'https://revenuesa.sa.gov.au/ESL/calculate-emergency-services-levy'

CONCESSION_VALUE = 46.0
PRESCRIBED_RATE = 0.000792
LAND_USE_PRESCRIBED = {
    'Res': 0.4, 'Com': 1.377, 'Ind': 1.899,
    'Rur': 0.3, 'VL': 0.3, 'SCU': 0.5, 'Oth': 0.5,
}
LAND_USE_EFFECTIVE = {
    'Res': 0.4, 'Com': 1.377, 'Ind': 1.899,
    'Rur': 0.3, 'VL': 0.3, 'SCU': 0.1, 'Oth': 0.5,
}
AREA_PRESCRIBED = {'RA1': 0.8, 'RA2': 0.5, 'RA3': 0.2, 'RA4': 1.0}
AREA_EFFECTIVE = {'RA1': 0.8, 'RA2': 0.5, 'RA3': 0.1, 'RA4': 1.0}
EFFECTIVE_RATES = {
    'Res': 0.000324,
    'ResConcession': 0.000170,
    'Com': 0.000792,
    'Ind': 0.000792,
    'Rur': 0.000493,
    'RurR4': 0.000632,
    'VL': 0.000493,
    'VLR4': 0.000632,
    'SCU': 0.000746,
    'Oth': 0.000668,
}

META = {
    'id': ID,
    'country': 'AU',
    'tax': 'emergency services levy',
    'tax_year': '2026-27',
    'model_year': 2026,
    'kind': 'form',
    'case_kind': 'household',
    'points': True,
    'currency': 'AUD',
    'url': URL,
    'headings': {'4100': 'South Australia Emergency Services Levy (AUD)'},
    'families': [
        {
            'name': 'res_ra4',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'SA'}},
        },
        {
            'name': 'res_ra4_concession',
            'income_key': 'wages',
            'case': {'age': 70, 'married': False, 'children': [], 'household': {'region': 'SA'}},
        },
        {
            'name': 'res_ra1',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'SA'}},
        },
        {
            'name': 'com_ra4',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'SA'}},
        },
        {
            'name': 'rur_ra2',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'SA'}},
        },
        {
            'name': 'scu_ra4',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'SA'}},
        },
    ],
    'note': 'RevenueSA 2026-27 Emergency Services Levy (fixed property, South Australia).',
}

INPUTS = {
    'capital value': 'wages',
}


def _round_up_5c(v):
    return math.ceil(max(0.0, v) * 20.0 - 1e-9) / 20.0


def _round_down_5c(v):
    return math.floor(max(0.0, v) * 20.0 + 1e-9) / 20.0


def _calc_esl(cap_val, land_use, region, concession_perc=0.0):
    conc = max(0.0, min(1.0, float(concession_perc)))
    fixed = 0.0 if region == 'RA3' else (20.0 if land_use == 'SCU' else 50.0)
    var_presc = cap_val * AREA_PRESCRIBED[region] * LAND_USE_PRESCRIBED[land_use] * PRESCRIBED_RATE
    raw_esl = fixed + var_presc

    if land_use == 'Res':
        eff_rate = EFFECTIVE_RATES['ResConcession'] * conc + EFFECTIVE_RATES['Res'] * (1.0 - conc)
    elif land_use == 'Rur':
        eff_rate = EFFECTIVE_RATES['RurR4'] if region == 'RA4' else EFFECTIVE_RATES['Rur']
    elif land_use == 'VL':
        eff_rate = EFFECTIVE_RATES['VLR4'] if region == 'RA4' else EFFECTIVE_RATES['VL']
    else:
        eff_rate = EFFECTIVE_RATES[land_use]

    raw_remission = var_presc - (cap_val * AREA_EFFECTIVE[region] * LAND_USE_EFFECTIVE[land_use] * eff_rate)
    raw_concession = CONCESSION_VALUE * conc if land_use == 'Res' else 0.0
    display_uplift = 50.0 if region == 'RA3' else (30.0 if land_use == 'SCU' and region in ('RA1', 'RA2', 'RA4') else 0.0)

    displayed_esl = _round_down_5c(raw_esl + display_uplift)
    displayed_remission = _round_up_5c(raw_remission + display_uplift)
    displayed_concession = _round_up_5c(raw_concession)
    total_payable = _round_down_5c(displayed_esl - displayed_remission - displayed_concession)
    return round(total_payable, 2)


VALUES = [100_000, 300_000, 500_000, 750_000, 1_000_000, 2_000_000, 5_000_000]


def points():
    pts = []
    specs = [
        ('res_ra4', 'Res', 'RA4', 0.0, 40),
        ('res_ra4_concession', 'Res', 'RA4', 1.0, 70),
        ('res_ra1', 'Res', 'RA1', 0.0, 40),
        ('com_ra4', 'Com', 'RA4', 0.0, 40),
        ('rur_ra2', 'Rur', 'RA2', 0.0, 40),
        ('scu_ra4', 'SCU', 'RA4', 0.0, 40),
    ]
    for fam, lu, ra, conc, age in specs:
        for v in VALUES:
            tax = _calc_esl(v, lu, ra, conc)
            c = {
                'wages': float(v),
                'age': age,
                'married': False,
                'children': [],
                'household': {'region': 'SA'},
                'extra': {
                    'capital_value': float(v),
                    'land_use': lu,
                    'regional_area': ra,
                    'concession_perc': conc,
                },
            }
            pts.append(
                F.pt(
                    fam, c, float(v), {'4100': tax},
                    note=f'RevenueSA 2026-27 ESL land_use={lu} area={ra} conc={conc} cap_val={v}',
                )
            )
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return round(float(x), 2)
