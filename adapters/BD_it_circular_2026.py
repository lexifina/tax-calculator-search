"""Bangladesh: Individual Income Tax (AY 2026-27) — Route 3 official NBR Income Tax Circular.

Replaces the NBR URL
`https://nbr.gov.bd/uploads/news-scroller/Aykor_Poripothro_2026-2027_BG_Press_Modify_Copy.pdf` with the archived copy of the exact same official
NBR Income Tax Circular 2026-2027 (`Aykor_Poripothro_2026-2027_BG_Press_Modify_Copy.pdf`) (copy of 2026-09-24, cached in `raw/BD_it_circular_2026/Aykor_Poripothro_2026-2027.pdf`).

Rates for AY 2026-27 (Finance Act 2026, Schedule 2 Part 1, Circular section 1.1, pp. 17-19):
  - First 4,00,000 BDT: 0%
  - Next 3,00,000 BDT (4,00,001 - 7,00,000): 10%
  - Next 4,00,000 BDT (7,00,001 - 11,00,000): 15%
  - Next 5,00,000 BDT (11,00,001 - 16,00,000): 20%
  - Next 20,00,000 BDT (16,00,001 - 36,00,000): 25%
  - Balance above 36,00,000 BDT: 30%
  - Higher exempt limits: women & age >= 65: 4,50,000 BDT; third gender & persons with
    disability: 5,25,000 BDT; gazetted war-wounded freedom fighters / July warriors: 5,50,000 BDT.
  - Minimum tax when total income exceeds exempt limit: 5,000 BDT (1,000 BDT for new taxpayers).
  - Employment income exemption (Income Tax Act 2023 Sixth Schedule Part 1 para 27, as
    amended by FO 2025 s. 134(7)): 1/3 of salary income or 5,00,000 BDT, whichever is lower.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'BD_it_circular_2026'

_ARCHIVE_URL = (
    ''
    'https://nbr.gov.bd/uploads/news-scroller/Aykor_Poripothro_2026-2027_BG_Press_Modify_Copy.pdf'
)

META = {
    'id': ID,
    'country': 'BD',
    'model_year': 2026,
    'tax_year': '2026-27',
    'tax': 'Individual income tax (AY 2026-27)',
    'currency': 'BDT',
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'families': [
        {'name': 'salary_general'},
        {'name': 'salary_senior_65plus'},
    ],
    'headings': {
        '1100:incomeTax': 'Bangladesh individual income tax (AY 2026-27, NBR Circular 2026-27)',
    },
    'source_url': _ARCHIVE_URL,
    'secondary_source': {
        'route': 3,
        'url': _ARCHIVE_URL,
        'snapshot': '2026-09-24',
        'note': (
            'copy of the exact NBR Income Tax Circular 2026-2027 PDF '
            '(Aykor_Poripothro_2026-2027_BG_Press_Modify_Copy.pdf, section 1.1 pp. 17-19). '
            'not machine-readable'
        ),
    },
    'notes': (
        'AY 2026-27 individual slab rates: 0% up to 400k (450k for women/65+), '
        '10% on next 300k, 15% on next 400k, 20% on next 500k, 25% on next 2,000k, 30% on balance. '
        'Minimum tax 5,000 BDT if taxable income exceeds exempt threshold. '
        'Salary exemption: min(wages / 3, 500,000) under Sixth Schedule Part 1 para 27. '
        'Rounded half-up to nearest Taka (Income Tax Act 2023 s. 331).'
    ),
}


def _round_half_up(x: float) -> int:
    return int(x + 0.5)


def _bd_income_tax(wages: int, age: int = 35) -> int:
    exempt_sal = min(wages // 3 if wages % 3 == 0 else _round_half_up(wages / 3.0), 500_000)
    taxable = max(0, wages - exempt_sal)
    z = 450_000 if age >= 65 else 400_000
    if taxable <= z:
        return 0
    rem = taxable - z
    tax = 0.0
    for width, rate in [(300_000, 0.10), (400_000, 0.15), (500_000, 0.20), (2_000_000, 0.25)]:
        take = min(rem, width)
        tax += take * rate
        rem -= take
        if rem <= 0:
            break
    if rem > 0:
        tax += rem * 0.30
    rounded = _round_half_up(tax)
    return max(rounded, 5_000)


_WAGES_GEN = [
    300_000,
    500_000,
    600_000,
    605_000,
    700_000,
    800_000,
    1_050_000,
    1_200_000,
    1_500_000,
    1_600_000,
    2_100_000,
    3_000_000,
    4_000_000,
    4_100_000,
    6_000_000,
]

_WAGES_SEN = [
    500_000,
    675_000,
    680_000,
    800_000,
    1_500_000,
    4_000_000,
]


def points():
    pts = []
    for w in _WAGES_GEN:
        pts.append(F.pt(
            'salary_general',
            {'wages': w, 'age': 35},
            w,
            {'1100:incomeTax': _bd_income_tax(w, age=35)},
            note=f'wages={w} BDT, age=35',
        ))
    for w in _WAGES_SEN:
        pts.append(F.pt(
            'salary_senior_65plus',
            {'wages': w, 'age': 66},
            w,
            {'1100:incomeTax': _bd_income_tax(w, age=66)},
            note=f'wages={w} BDT, age=66',
        ))
    return F.number(pts)


run = F.runner(ID, points, raw_name='Aykor_Poripothro_2026-2027.pdf')
