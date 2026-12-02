"""Australia (Queensland): Land Tax and Absentee Surcharge (fixed-point adapter).
Original calculator: http://amun.osr.qld.gov.au/sap/osrqld/wd_ltax_calc
Official Queensland Revenue Office rate pages (saved in raw/AU_amunwdltaxca/) and
Land Tax Act 2010 (Qld) Schedules 1, 2, and 3 (Current as at 22 October 2026):
- Schedule 1 (Individuals):
  < $600k: $0; $600k-<$1M: $500 + 1.0c/$1 > $600k; $1M-<$3M: $4,500 + 1.65c/$1 > $1M;
  $3M-<$5M: $37,500 + 1.25c/$1 > $3M; $5M-<$10M: $62,500 + 1.75c/$1 > $5M;
  $10M+: $150,000 + 2.25c/$1 > $10M.
- Schedule 2 Part 1 (Companies & trustees):
  < $350k: $0; $350k-<$2.25M: $1,450 + 1.7c/$1 > $350k; $2.25M-<$5M: $33,750 + 1.5c/$1 > $2.25M;
  $5M-<$10M: $75,000 + 2.25c/$1 > $5M; $10M+: $187,500 + 2.75c/$1 > $10M.
- Schedule 3 Part 1 (Absentees) + Part 2 (Absentee surcharge):
  < $350k: $0; $350k-<$2.25M: $1,450 + 1.7c/$1 > $350k; $2.25M-<$5M: $33,750 + 1.5c/$1 > $2.25M;
  $5M-<$10M: $75,000 + 2.0c/$1 > $5M; $10M+: $175,000 + 2.5c/$1 > $10M;
  plus absentee surcharge of 3% on taxable value over $350,000 when taxable value >= $350,000.
Heading 4100 (recurrent taxes on immovable property).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AU_amunwdltaxca'

META = {
    'id': ID,
    'country': 'AU',
    'tax': 'Queensland land tax and absentee surcharge',
    'tax_year': '2026-27',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'AUD',
    'url': 'http://amun.osr.qld.gov.au/sap/osrqld/wd_ltax_calc',
    'headings': {'4100': 'Queensland land tax and absentee surcharge (AUD)'},
    'families': [
        {
            'name': 'qld_individual',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'QLD'}},
        },
        {
            'name': 'qld_company_trust',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'QLD'}},
        },
        {
            'name': 'qld_absentee',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'QLD'}},
        },
    ],
    'secondary_source': {
        'route': 3,
        'url': 'https://qro.qld.gov.au/land-tax/calculate/individual/',
        'snapshot': '2026-12-01',
        'note': 'QRO published 2026-27 rate schedules (individual, company_trust, absentee) in raw/AU_amunwdltaxca/.',
    },
}

INPUTS = {
    'Queensland taxable land value': 'extra.taxable_land_value / wages (AUD)',
    'Owner category': 'family (qld_individual, qld_company_trust, qld_absentee)',
    'Jurisdiction': 'household.region (QLD)',
}

INDIVIDUAL_VALUES = [
    300_000, 600_000, 600_001, 800_000, 1_000_000, 2_000_000,
    3_000_000, 4_000_000, 5_000_000, 7_500_000, 10_000_000, 12_000_000,
]

CORP_ABSENTEE_VALUES = [
    200_000, 350_000, 350_001, 1_000_000, 2_250_000, 3_500_000,
    5_000_000, 7_500_000, 10_000_000, 12_000_000,
]


def _calc_individual(v):
    if v < 600_000:
        return 0.0
    if v < 1_000_000:
        return 500.0 + 0.01 * (v - 600_000)
    if v < 3_000_000:
        return 4_500.0 + 0.0165 * (v - 1_000_000)
    if v < 5_000_000:
        return 37_500.0 + 0.0125 * (v - 3_000_000)
    if v < 10_000_000:
        return 62_500.0 + 0.0175 * (v - 5_000_000)
    return 150_000.0 + 0.0225 * (v - 10_000_000)


def _calc_company_trust(v):
    if v < 350_000:
        return 0.0
    if v < 2_250_000:
        return 1_450.0 + 0.017 * (v - 350_000)
    if v < 5_000_000:
        return 33_750.0 + 0.015 * (v - 2_250_000)
    if v < 10_000_000:
        return 75_000.0 + 0.0225 * (v - 5_000_000)
    return 187_500.0 + 0.0275 * (v - 10_000_000)


def _calc_absentee(v):
    if v < 350_000:
        return 0.0
    if v < 2_250_000:
        base = 1_450.0 + 0.017 * (v - 350_000)
    elif v < 5_000_000:
        base = 33_750.0 + 0.015 * (v - 2_250_000)
    elif v < 10_000_000:
        base = 75_000.0 + 0.020 * (v - 5_000_000)
    else:
        base = 175_000.0 + 0.025 * (v - 10_000_000)
    surcharge = 0.03 * (v - 350_000)
    return base + surcharge


def points():
    pts = []
    for v in INDIVIDUAL_VALUES:
        c = {
            'wages': v, 'age': 40, 'married': False, 'children': [],
            'household': {'region': 'QLD'},
            'extra': {'taxable_land_value': v, 'owner_type': 'individual'},
        }
        pts.append(F.pt('qld_individual', c, v, {'4100': _calc_individual(v)},
                        edges=(600_000, 1_000_000, 3_000_000, 5_000_000, 10_000_000),
                        note='Qld Land Tax Schedule 1 (Individual)'))
    for v in CORP_ABSENTEE_VALUES:
        c = {
            'wages': v, 'age': 40, 'married': False, 'children': [],
            'household': {'region': 'QLD'},
            'extra': {'taxable_land_value': v, 'owner_type': 'company_trust'},
        }
        pts.append(F.pt('qld_company_trust', c, v, {'4100': _calc_company_trust(v)},
                        edges=(350_000, 2_250_000, 5_000_000, 10_000_000),
                        note='Qld Land Tax Schedule 2 Part 1 (Company/Trust)'))
    for v in CORP_ABSENTEE_VALUES:
        c = {
            'wages': v, 'age': 40, 'married': False, 'children': [],
            'household': {'region': 'QLD'},
            'extra': {'taxable_land_value': v, 'owner_type': 'absentee'},
        }
        pts.append(F.pt('qld_absentee', c, v, {'4100': _calc_absentee(v)},
                        edges=(350_000, 2_250_000, 5_000_000, 10_000_000),
                        note='Qld Land Tax Schedule 3 Part 1 + 3% Surcharge (Absentee)'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='individual.html')
