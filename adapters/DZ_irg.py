"""Algeria: IRG sur salaires (2026) — Route 3 official Journal Officiel tables.

Replaces the unreachable DGI simulator
`https://moussahamatic.mfdgi.gov.dz/CalculateIRGL/index.php` with the official statutory
IRG progressive scale and salary abatement rules in Art. 104 of the Code des
Impots Directs et Taxes Assimilees (CIDTA), as enacted by Loi de finances pour
2022 (JO n° 100 of 30 Dec 2021, Art. 31, F2021100.pdf) and confirmed unchanged
for IRG global scale and salaries by Loi de finances pour 2026 (JO n° 88 of
31 Dec 2025, Art. 11, F2025088.pdf).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'DZ_irg'

META = {
    'id': ID,
    'country': 'DZ',
    'model_year': 2026,
    'tax_year': '2026',
    'tax': 'IRG on salaries',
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
            'not machine-readable'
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
        'IRG_m = IRG1_m * (137/51) - (27,925/8).'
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
    # 9% employee CNAS social security deduction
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


# 16 fixed-point test cases spanning exemption, 2nd abatement, and all 6 brackets
_WAGES = [
    240_000,     # 20k/mo gross -> exempt
    360_000,     # 30k/mo gross (27.3k/mo net) -> exempt
    395_604,     # ~30k/mo net (360k/yr net) -> exempt boundary
    400_000,     # ~30,333/mo net -> 2nd abatement zone
    420_000,     # 31,850/mo net -> 2nd abatement zone
    450_000,     # 34,125/mo net -> 2nd abatement zone
    461_538,     # ~35k/mo net -> 2nd abatement upper boundary
    480_000,     # 36,400/mo net -> 23% bracket, 40% abatement
    527_473,     # ~480,000 net -> 23%/27% boundary
    600_000,     # 546,000 net -> 27% bracket, capped 18k abatement
    900_000,     # 819,000 net -> 27% bracket
    1_054_945,   # ~960,000 net -> 27%/30% boundary
    1_200_000,   # 1,092,000 net -> 30% bracket
    2_109_890,   # ~1,920,000 net -> 30%/33% boundary
    2_400_000,   # 2,184,000 net -> 33% bracket
    4_219_780,   # ~3,840,000 net -> 33%/35% boundary
    5_000_000,   # 4,550,000 net -> 35% bracket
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
