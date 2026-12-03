"""Canada (British Columbia): Employer Health Tax Calculator (fixed-point adapter from live Gravity Forms GFCalc(83)).

Official BC Government calculator (raw/CA_formsemployerh/page.bin):
  https://forms.gov.bc.ca/taxes/employer-health-tax-calculator

Formulas extracted directly from inline GFCalc(83, ...) in the live page (current 2026 schedule, in force from 2024):
  Regular non-associated employer:
    - remuneration <= $1,000,000: $0
    - $1,000,000 < remuneration < $1,500,000: 0.0585 * (remuneration - 1,000,000)  [field_id 3]
    - remuneration == $1,500,000: $29,250                                         [field_id 11]
    - remuneration > $1,500,000: 0.0195 * remuneration                            [field_id 5]
  Charity / non-profit non-associated employer (in extra_points):
    - remuneration <= $1,500,000: $0
    - $1,500,000 < remuneration < $4,500,000: 0.02925 * (remuneration - 1,500,000) [field_id 9]
    - remuneration == $4,500,000: $87,750                                          [field_id 19]
    - remuneration > $4,500,000: 0.0195 * remuneration                             [field_id 12]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CA_formsemployerh'
URL = 'https://forms.gov.bc.ca/taxes/employer-health-tax-calculator'

META = {
    'id': ID,
    'country': 'CA',
    'tax': 'British Columbia Employer Health Tax',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'form',
    'case_kind': 'company',
    'points': True,
    'currency': 'CAD',
    'url': URL,
    'headings': {'3000': 'British Columbia Employer Health Tax, CAD'},
    'families': [
        {
            'name': 'bc_employer',
            'income_key': 'company.payroll',
            'case': {'kind': 'company', 'company': {'region': 'BC'}},
        },
    ],
    'extra_inputs': ['employer_type (charity_nonprofit)'],
    'law_urls': ['https://www.bclaws.gov.bc.ca/civix/document/id/complete/statreg/18042'],
    'law_keywords': ['Employer Health Tax Act', 'British Columbia', 'remuneration'],
}

INPUTS = {
    'Annual B.C. remuneration (field 2)': 'company.payroll',
    'Province': 'company.region (BC)',
}

PAYROLLS = [
    250_000,
    500_000,
    1_000_000,
    1_000_001,
    1_100_000,
    1_250_000,
    1_400_000,
    1_500_000,
    1_500_001,
    2_000_000,
    5_000_000,
    10_000_000,
]

CHARITY_PAYROLLS = [
    1_000_000,
    1_500_000,
    2_000_000,
    3_000_000,
    4_500_000,
    6_000_000,
]


def bc_eht_regular(r):
    if r <= 1_000_000:
        return 0.0
    if r < 1_500_000:
        return round(0.0585 * (r - 1_000_000), 2)
    return round(0.0195 * r, 2)


def bc_eht_charity(r):
    if r <= 1_500_000:
        return 0.0
    if r < 4_500_000:
        return round(0.02925 * (r - 1_500_000), 2)
    return round(0.0195 * r, 2)


def points():
    out = []
    breaks = [1_000_000, 1_500_000]
    for r in PAYROLLS:
        case = {'kind': 'company', 'company': {'payroll': r, 'region': 'BC'}}
        out.append(F.pt('bc_employer', case, r, {'3000': bc_eht_regular(r)}, breaks))
    return F.number(out)


def extra_points():
    out = []
    breaks = [1_500_000, 4_500_000]
    for r in CHARITY_PAYROLLS:
        case = {
            'kind': 'company',
            'company': {'payroll': r, 'region': 'BC'},
            'extra': {'employer_type': 'charity_nonprofit'},
        }
        out.append(F.pt('bc_charity', case, r, {'3000': bc_eht_charity(r)}, breaks))
    return out


run = F.runner(ID, points, raw_name='page.bin')
