"""Australia (South Australia): 2026-27 Emergency Services Levy (ESL) Calculator (fixed-point adapter).

Official source: https://www.revenuesa.sa.gov.au/esl/calculate-your-esl/2026-27-esl-calculator
Saved in raw/AU_fsrevenuesas3/page.html (inline JS transcribed verbatim).

Formulas from RevenueSA 2026-27 inline JS:
  - Fixed charge: RA3 -> $0, SCU -> $20, Default -> $50
  - Display uplift: RA3 -> $50, SCU in RA1/RA2/RA4 -> $30, else $0
  - Prescribed variable: capitalValue * AREA_FACTORS.prescribed[region] * LAND_USE_FACTORS.prescribed[landUse] * 0.000792
  - Effective variable:  capitalValue * AREA_FACTORS.effective[region] * LAND_USE_FACTORS.effective[landUse] * effRate
  - Displayed ESL = roundDown5c(fixed + prescribed_var + uplift)
  - Displayed Remission = roundUp5c((prescribed_var - effective_var) + uplift)
  - Displayed Concession = roundUp5c(46 * concessionPerc)
  - Total Payable = roundDown5c(Displayed ESL - Displayed Remission - Displayed Concession)
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AU_fsrevenuesas3'

META = {
    'id': ID,
    'country': 'AU',
    'tax': 'South Australia Emergency Services Levy (ESL)',
    'tax_year': '2026-27',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'AUD',
    'url': 'https://www.revenuesa.sa.gov.au/esl/calculate-your-esl/2026-27-esl-calculator',
    'headings': {'4100': 'South Australia Emergency Services Levy (AUD)'},
    'families': [
        {
            'name': 'res_ra4_metro',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'SA'}},
        },
        {
            'name': 'com_ra4_metro',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'SA'}},
        },
        {
            'name': 'res_ra1_regional',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'SA'}},
        },
        {
            'name': 'rur_ra2_rural',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'SA'}},
        },
    ],
    'note': 'Transcribed verbatim from RevenueSA 2026-27 ESL calculator inline JavaScript.',
}

INPUTS = {'capital value': 'ext.assets[0].value'}

CONCESSION_VALUE = 46
FIXED_CHARGES = {'RA3': 0, 'SCU': 20, 'DEFAULT': 50}
LAND_USE_FACTORS = {
    'prescribed': {'Res': 0.4, 'Com': 1.377, 'Ind': 1.899, 'Rur': 0.3, 'VL': 0.3, 'SCU': 0.5, 'Oth': 0.5},
    'effective': {'Res': 0.4, 'Com': 1.377, 'Ind': 1.899, 'Rur': 0.3, 'VL': 0.3, 'SCU': 0.1, 'Oth': 0.5},
}
AREA_FACTORS = {
    'prescribed': {'RA1': 0.8, 'RA2': 0.5, 'RA3': 0.2, 'RA4': 1.0},
    'effective': {'RA1': 0.8, 'RA2': 0.5, 'RA3': 0.1, 'RA4': 1.0},
}
LEVY_RATES = {
    'prescribed': {k: 0.000792 for k in ('Res', 'Com', 'Ind', 'Rur', 'VL', 'SCU', 'Oth')},
    'effective': {
        'Res': 0.000324, 'ResConcession': 0.000170, 'Com': 0.000792, 'Ind': 0.000792,
        'Rur': 0.000493, 'RurR4': 0.000632, 'VL': 0.000493, 'VLR4': 0.000632,
        'SCU': 0.000746, 'Oth': 0.000668,
    },
}


def _round_5c(val, direction):
    v = max(0.0, float(val))
    s = v * 20.0
    if direction == 'up':
        return math.ceil(s - 1e-9) / 20.0
    if direction == 'down':
        return math.floor(s + 1e-9) / 20.0
    return round(s) / 20.0


def _esl_total(cap_val, land_use, region, conc_perc=0.0):
    fixed = FIXED_CHARGES['RA3'] if region == 'RA3' else (FIXED_CHARGES['SCU'] if land_use == 'SCU' else FIXED_CHARGES['DEFAULT'])
    var_pres = cap_val * AREA_FACTORS['prescribed'][region] * LAND_USE_FACTORS['prescribed'][land_use] * LEVY_RATES['prescribed'][land_use]
    if land_use == 'Res':
        eff_rate = LEVY_RATES['effective']['ResConcession'] * conc_perc + LEVY_RATES['effective']['Res'] * (1.0 - conc_perc)
    elif land_use == 'Rur':
        eff_rate = LEVY_RATES['effective']['RurR4'] if region == 'RA4' else LEVY_RATES['effective']['Rur']
    elif land_use == 'VL':
        eff_rate = LEVY_RATES['effective']['VLR4'] if region == 'RA4' else LEVY_RATES['effective']['VL']
    else:
        eff_rate = LEVY_RATES['effective'][land_use]
    var_eff = cap_val * AREA_FACTORS['effective'][region] * LAND_USE_FACTORS['effective'][land_use] * eff_rate
    raw_esl = fixed + var_pres
    raw_rem = var_pres - var_eff
    raw_conc = CONCESSION_VALUE * min(1.0, max(0.0, conc_perc))
    uplift = 50 if region == 'RA3' else (30 if (land_use == 'SCU' and region in ('RA1', 'RA2', 'RA4')) else 0)
    disp_esl = _round_5c(raw_esl + uplift, 'down')
    disp_rem = _round_5c(raw_rem + uplift, 'up')
    disp_conc = _round_5c(raw_conc, 'up')
    return round(_round_5c(disp_esl - disp_rem - disp_conc, 'down'), 2)


def points():
    pts = []
    specs = [
        ('res_ra4_metro', 'Res', 'RA4', 'home', (300_000, 500_000, 750_000, 1_000_000, 2_000_000)),
        ('com_ra4_metro', 'Com', 'RA4', 'commercialProperty', (500_000, 1_000_000, 2_500_000, 5_000_000)),
        ('res_ra1_regional', 'Res', 'RA1', 'home', (300_000, 600_000, 1_000_000)),
        ('rur_ra2_rural', 'Rur', 'RA2', 'land', (500_000, 1_000_000, 2_000_000)),
    ]
    for fam, lu, reg, akind, vals in specs:
        for v in vals:
            case = {
                'age': 40, 'married': False, 'children': [],
                'household': {'region': 'SA'},
                'ext': {'assets': [{'kind': akind, 'region': 'SA', 'value': v}]},
                'extra': {'esl_land_use': lu, 'esl_regional_area': reg},
            }
            pts.append(F.pt(fam, case, v, {'4100': _esl_total(v, lu, reg)}))
    return F.number(pts)


run = F.runner(ID, points, raw_name='page.html')
