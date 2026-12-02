"""Belize: Belize Tax Service (BTS) — Personal Income Tax (Employed Persons, 2026).

Route 3 official-tables adapter replacing https://www.bts.gov.bz/.
Implements the statutory Belize Income and Business Tax Act (Cap. 55) ss. 6(3) and 16(1)-(2)
as amended by Act No. 40 of 2024 (in force 1 January 2025, continuing in 2026):
- Total income < $29,000: not chargeable to tax ($0) [s. 16(2)].
- Total income > $29,000: basic deduction of $20,000 [s. 16(1)], 25% flat tax on chargeable
  income [s. 6(3)], less transitional tax credit of max(0, 2,250 - 0.75 * (income - 29,000))
  for 29,000 < income <= 32,000 [s. 16(1) proviso].
- Exact total income == $29,000: neither < $29,000 (s. 16(2)) nor > $29,000 (s. 16(1)),
  so chargeable on $29,000 at 25% = $7,250 (statutory boundary cliff).
Source held in raw/BZ_bts/source.txt (from belize-law.git commit 43dfad3b11af6ebc8565e0378cfd03eda1d90561).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'BZ_bts'


def _bz_pit(income):
    if income < 29_000:
        return 0.0
    if income == 29_000:
        return round(29_000 * 0.25, 2)
    chargeable = max(0.0, income - 20_000)
    tax = chargeable * 0.25
    if income <= 32_000:
        credit = 2_250.0 - 0.75 * (income - 29_000)
        tax = max(0.0, tax - credit)
    return round(tax, 2)


META = {
    'id': ID,
    'country': 'BZ',
    'model_year': 2026,
    'tax_year': '2026',
    'tax': 'Personal Income Tax (Cap. 55 ss. 6(3), 16(1)-(2) as amended by Act 40 of 2024)',
    'currency': 'BZD',
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 35}},
    ],
    'headings': {'1100:incomeTax': 'Belize Personal Income Tax (Cap. 55 s. 6(3), s. 16)'},
    'url': 'https://www.bts.gov.bz/',
    'secondary_source': {
        'route': 3,
        'url': 'https://www.agm.gov.bz/',
        'snapshot': 'belize-law.git 43dfad3b11af6ebc8565e0378cfd03eda1d90561 (Act 40 of 2024)',
        'note': 'Belize Income and Business Tax (Amendment) Act, 2024 (Act 40 of 2024) ss. 3, 4, 34 amending Cap. 55 ss. 6(3), 16(1)-(2).',
    },
}


def points():
    amounts = [
        0, 15_000, 20_000, 25_000, 28_999,
        29_000, 29_001, 29_500, 30_000, 31_000, 32_000,
        35_000, 40_000, 50_000, 75_000, 100_000, 200_000,
    ]
    edges = [29_000, 32_000]
    pts = [
        F.pt('single', {'age': 35, 'wages': w}, w, {'1100:incomeTax': _bz_pit(w)}, edges=edges)
        for w in amounts
    ]
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
