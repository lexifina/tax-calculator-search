"""Algeria: IRG scale for salaries (2026) — Route 3 official Journal Officiel tables.

Replaces the unreachable DGI IRG scale page
`https://www.mfdgi.gov.dz/fr/particuliers/irg-traitements-et-salaires` with the official statutory IRG progressive scale and salary
abatement rules in Art. 104 of the Code des Impots Directs et Taxes Assimilees (CIDTA),
enacted by Loi de finances pour 2022 (JO n° 100 of 30 Dec 2021, Art. 31, F2021100.pdf)
and confirmed unchanged by Loi de finances pour 2026 (JO n° 88 of 31 Dec 2025,
Art. 11, F2025088.pdf).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'DZ_irgtab'

META = {
    'id': ID,
    'country': 'DZ',
    'model_year': 2026,
    'tax_year': '2026',
    'tax': 'IRG scale for salaries (monthly table with abatements)',
    'currency': 'DZD',
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'families': [{'name': 'salary_single'}],
    'headings': {
        '1100:incomeTax': 'Algerian IRG on employment income (Art. 104 CIDTA, LF 2022 Art. 31 / LF 2026 Art. 11)',
    },
    'source_url': 'https://www.joradp.dz/FTP/jo-francais/2025/F2025088.pdf',
    'secondary_source': {
        'route': 3,
        'url': 'https://www.joradp.dz/FTP/jo-francais/2025/F2025088.pdf',
        'snapshot': '2025-12-31',
        'note': (
            'Official Journal Officiel de la Republique Algerienne: LF 2026 '
            '(JO n° 88, 31 Dec 2025, Art. 11) keeps Art. 104 I (bareme) and II.3 '
            '(salaries) sans changement from LF 2022 (JO n° 100, 30 Dec 2021, Art. 31, '
            'https://www.joradp.dz/FTP/jo-francais/2021/F2021100.pdf). '
            'Original DGI IRG scale page timed out and is unreachable.'
        ),
    },
    'notes': (
        'CIDTA Art. 104 (LF 2022 Art. 31, unchanged in LF 2026 Art. 11): '
        'Taxable salary after 9% employee CNAS social security deduction. '
        'Annual brackets: 0-240,000 DA @ 0%; 240,001-480,000 @ 23%; '
        '480,001-960,000 @ 27%; 960,001-1,920,000 @ 30%; 1,920,001-3,840,000 @ 33%; '
        '>3,840,000 @ 35%. First abatement: 40% of gross tax, bounded [12,000, 18,000] DA/year '
        '(1,000-1,500 DA/month). Monthly taxable <= 30,000 DA (360,000 DA/year) is exempt. '
        'Monthly taxable in (30,000, 35,000) DA gets second abatement: '
        'IRG_m = IRG1_m * (137/51) - (27,925/8); annualised (12x monthly) for DZ KEPT comparison.'
    ),
}

BRACKETS = [
    (240_000, 0.00),
    (480_000, 0.23),
    (960_000, 0.27),
    (1_920_000, 0.30),
    (3_840_000, 0.33),
    (float('inf'), 0.35),
]


def _irg_salary(gross_wages: float) -> float:
    net_taxable = gross_wages * 0.91
    monthly_taxable = net_taxable / 12.0
    if monthly_taxable <= 30_000.0:
        return 0.0
    gross_tax = 0.0
    prev = 0.0
    for limit, rate in BRACKETS:
        if net_taxable <= prev:
            break
        slice_amt = min(net_taxable, limit) - prev
        gross_tax += slice_amt * rate
        prev = limit
    abatement = min(18_000.0, max(12_000.0, 0.40 * gross_tax))
    irg1_annual = max(0.0, gross_tax - abatement)
    if monthly_taxable < 35_000.0:
        irg1_m = irg1_annual / 12.0
        irg_m = max(0.0, irg1_m * (137.0 / 51.0) - (27_925.0 / 8.0))
        return round(irg_m * 12.0, 2)
    return round(irg1_annual, 2)


_WAGES = [
    240_000,
    360_000,
    395_604,
    400_000,
    420_000,
    450_000,
    461_538,
    480_000,
    527_473,
    600_000,
    900_000,
    1_054_945,
    1_200_000,
    2_109_890,
    2_400_000,
    4_219_780,
    5_000_000,
]


def points():
    pts = [
        F.pt(
            'salary_single',
            {'wages': w},
            w,
            {'1100:incomeTax': _irg_salary(w)},
            note=f'gross={w} DZD, net_taxable={w*0.91:.1f} DZD',
        )
        for w in _WAGES
    ]
    return F.number(pts)


run = F.runner(ID, points, raw_name='F2025088.pdf')
