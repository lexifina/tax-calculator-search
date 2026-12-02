"""Pennsylvania: Bank & Trust Company Shares Tax, Title Insurance Shares Tax, Mutual Thrift Institutions Tax (Route 3 official statute).

Original calculator / rate page:
  https://www.pa.gov/agencies/revenue/resources/tax-rates/corporation-tax-rates

Official statutory source (official page, copy of 2026-09-01 of Pennsylvania General Assembly
Tax Reform Code of 1971, Act of Mar. 4, 1971, P.L. 6, No. 2, 72 P.S. §§ 7701, 7801, 8502):
  https://www.legis.state.pa.us/WU01/LI/LI/US/HTM/1971/0/0002..HTM
Cached excerpt in raw/US_pa/pa_tax_reform_code_1971_s701_801_1502.txt:
  - Section 701(b) (72 P.S. § 7701): Bank and trust company shares tax:
    "for the calendar year beginning January 1, 2017, and each calendar year thereafter at the rate of 0.95 per cent"
  - Section 801(a) (72 P.S. § 7801): Title insurance companies shares tax:
    "for the calendar year beginning January 1, 1990, and each calendar year thereafter at the rate of 1.25 per cent"
  - Section 1502(a) (72 P.S. § 8502): Mutual thrift institutions net income tax:
    "at the rate of eleven and one-half per cent for calendar year 1992 and each calendar year thereafter"
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_pa'

META = {
    'id': ID,
    'country': 'US',
    'model_year': 2026,
    'tax_year': '2026',
    'tax': 'Pennsylvania bank and trust company shares tax (and title insurance / mutual thrift)',
    'currency': 'USD',
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'families': [
        {'name': 'bank_shares'},
        {'name': 'title_insurance_shares'},
        {'name': 'mutual_thrift_net_income'},
    ],
    'headings': {
        '5121:@state': 'Pennsylvania financial institutions shares / mutual thrift tax (72 P.S. §§ 7701, 7801, 8502)',
    },
    'source_url': 'https://www.legis.state.pa.us/WU01/LI/LI/US/HTM/1971/0/0002..HTM',
    'secondary_source': {
        'route': 3,
        'url': 'https://www.legis.state.pa.us/WU01/LI/LI/US/HTM/1971/0/0002..HTM',
        'snapshot': '2026-09-01',
        'note': (
            'Pennsylvania Tax Reform Code of 1971 (Act 2 of 1971), Sec. 701(b) (0.95% bank shares), '
            'Sec. 801(a) (1.25% title insurance shares), Sec. 1502(a) (11.5% mutual thrift net income). '
            'Original pa.gov rate page unavailable.'
        ),
    },
    'notes': (
        '72 P.S. § 7701 (Bank Shares Tax): 0.95% on taxable amount of shares. '
        '72 P.S. § 7801 (Title Insurance Shares Tax): 1.25% on taxable amount of shares. '
        '72 P.S. § 8502 (Mutual Thrift Institutions Tax): 11.5% on annual taxable net income.'
    ),
}

_AMOUNTS = [0, 100_000, 500_000, 1_000_000, 5_000_000, 25_000_000]

_SPECS = [
    ('bank_shares', 'bankTaxableShares', 0.0095),
    ('title_insurance_shares', 'titleInsuranceShares', 0.0125),
    ('mutual_thrift_net_income', 'mutualThriftNetIncome', 0.1150),
]


def points():
    pts = []
    for fam, field, rate in _SPECS:
        for amt in _AMOUNTS:
            case = {
                'age': 40,
                'household': {
                    'state': 'PA',
                    'paFinancialInstitutionsTax': {field: amt},
                },
            }
            tax = round(amt * rate, 2)
            pts.append(
                F.pt(
                    fam,
                    case,
                    amt,
                    {'5121:@state': tax},
                    note=f'{field}={amt} USD @ {rate*100:.2f}% -> {tax} USD',
                )
            )
    return F.number(pts)


run = F.runner(ID, points, raw_name='pa_tax_reform_code_1971_s701_801_1502.txt')
