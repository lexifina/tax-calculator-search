"""United States (Utah): Publication 14 — Withholding Tax Guide (Rev. 04/26, 2026 4.45% rate).
Official URL: https://tax.utah.gov/forms/pubs/pub-14.pdf
Archived copy (official page, copy of 2026-11-26):
  https://tax.utah.gov/forms-pubs/pub-14/
Fixed-point adapter combining exact printed Table 7 (Annual Payroll Period) rows and Schedule 7
Annual formula points (4.45% rate, base allowance $485 single / $970 married, phaseout 1.3% above
$9,348 single / $18,696 married).
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_fstaxutahgov0'
ORIG_URL = 'https://tax.utah.gov/forms/pubs/pub-14.pdf'
ARCHIVE_URL = 'https://tax.utah.gov/forms-pubs/pub-14/'
HEADING = '1100:@state'

META = {
    'id': ID,
    'country': 'US',
    'url': ORIG_URL,
    'source_url': ARCHIVE_URL,
    'tax': 'Utah state income tax withholding (Pub 14 Rev. 04/26, 4.45%)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'headings': {
        HEADING: 'Utah state income tax withholding (Pub 14, 2026, 4.45%)',
    },
    'families': [
        {
            'name': 'single',
            'income_key': 'wages',
            'case': {'wages': 0, 'age': 40, 'married': False, 'children': [], 'household': {'usState': 'UT'}},
        },
        {
            'name': 'married_one_earner',
            'income_key': 'wages',
            'case': {'wages': 0, 'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'UT'}},
        },
    ],
}

# Exact printed Pub 14 Table 7 (Annual Payroll Period): (midpoint_wages, single_tax, married_tax)
TABLE7_ROWS = [
    (5050, 0, 0),
    (10950, 23, 0),
    (16050, 316, 0),
    (21150, 610, 3),
    (26250, 903, 296),
    (31350, 1196, 590),
    (41550, 1783, 1176),
    (51750, 2303, 1763),
    (63650, 2832, 2447),
]

SCHED7_HIGH = [75000, 100000, 150000, 250000]


def sched7_single(w):
    return max(0, round(w * 0.0445) - max(0, 485 - round(max(0, w - 9348) * 0.013)))


def sched7_married(w):
    return max(0, round(w * 0.0445) - max(0, 970 - round(max(0, w - 18696) * 0.013)))


def points(year=2026):
    pts = []
    for inc, s_tax, m_tax in TABLE7_ROWS:
        c_s = {'wages': inc, 'age': 40, 'married': False, 'children': [], 'household': {'usState': 'UT'}}
        pts.append(F.pt('single', c_s, inc, {HEADING: float(s_tax)}, [],
                        note=f'UT Pub 14 Rev 04/26 Table 7 Annual single'))
        c_m = {'wages': inc, 'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'UT'}}
        pts.append(F.pt('married_one_earner', c_m, inc, {HEADING: float(m_tax)}, [],
                        note=f'UT Pub 14 Rev 04/26 Table 7 Annual married'))
    for inc in SCHED7_HIGH:
        c_s = {'wages': inc, 'age': 40, 'married': False, 'children': [], 'household': {'usState': 'UT'}}
        pts.append(F.pt('single', c_s, inc, {HEADING: float(sched7_single(inc))}, [],
                        note=f'UT Pub 14 Rev 04/26 Schedule 7 Annual formula single (4.45%)'))
        c_m = {'wages': inc, 'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'UT'}}
        pts.append(F.pt('married_one_earner', c_m, inc, {HEADING: float(sched7_married(inc))}, [],
                        note=f'UT Pub 14 Rev 04/26 Schedule 7 Annual formula married (4.45%)'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='pub14_2026.txt')
