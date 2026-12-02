"""Solomon Islands: SINPF (National Provident Fund) Contribution Rates.
URL: https://www.sinpf.org.sb/employers/contribution-rates/
Fixed-point adapter. Source saved once: raw/SB_flsinpforgsb2/source.txt.

Published contribution rates (SINPF Act):
  Employee: 5% of gross wages
  Employer: 7.5% of gross wages
  Total:    12.5% of gross wages
  Threshold: liable once employee works >= 6 days and is paid >= SBD 20.00 in a month (SBD 240/year).
XB7 SB models employeeSocial [2100] (5%); employerSocial [2200] is not levied/modelled in XB7 SB.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'SB_flsinpforgsb2'
META = {
    'id': ID,
    'country': 'SB',
    'tax': 'National Provident Fund contributions',
    'tax_year': '2025-2026',
    'model_year': 2025,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'SBD',
    'url': 'https://www.sinpf.org.sb/employers/contribution-rates/',
    'headings': {'2100:employeeSocial': 'Employee SINPF contribution (5% of gross wages)'},
    'extra_inputs': ['employerContribution7_5pct', 'monthlyWageBelow20', 'daysWorkedUnder6'],
    'families': [
        {'name': 'sinpf_employee_5pct', 'income_key': 'wages', 'case': {'kind': 'household'}},
    ],
    'note': 'SINPF Act contribution rates: employee 5% of gross wages (modelled 2100); employer 7.5% and sub-$20/month threshold in extra_points().'
}
INPUTS = {'gross wages': 'wages'}

WAGES = [1_200, 6_000, 12_000, 24_000, 60_000, 100_000, 250_000, 500_000]


def points():
    pts = []
    for w in WAGES:
        pts.append(F.pt(
            'sinpf_employee_5pct',
            {'kind': 'household', 'wages': w},
            w,
            {'2100:employeeSocial': round(w * 0.05, 2)},
            edges=[240],
            note=f'SINPF employee 5% on annual wages SBD {w}'
        ))
    return F.number(pts)


def extra_points():
    return [
        F.pt(
            'sinpf_employer_7_5pct',
            {'kind': 'household', 'wages': 12_000, 'extra': {'employerContribution': True}},
            12_000,
            {'2200:employerSocial': 900.0},
            note='SINPF employer 7.5% on SBD 12,000 = SBD 900 (2200 unmodelled in XB7 SB)'
        ),
        F.pt(
            'sinpf_below_monthly_threshold',
            {'kind': 'household', 'wages': 180, 'extra': {'monthlyWage': 15}},
            180,
            {'2100:employeeSocial': 0.0},
            edges=[240],
            note='Below SBD 20/month threshold -> SBD 0 SINPF contribution'
        ),
    ]


run = F.runner(ID, points)
