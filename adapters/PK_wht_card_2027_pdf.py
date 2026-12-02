"""Pakistan: FBR Withholding Tax Rates Card (Tax Year 2027 / FY 2026-27, updated up to 30 June 2026, Finance Act 2026).
URL: https://download1.fbr.gov.pk/Docs/202681113864992WithholdingTaxRatesCard2027.pdf
Fixed-point adapter (worker b65, 30 Nov 2026). Source saved once: raw/PK_wht_card_2027_pdf/source.txt.

Published rates in FBR Withholding Tax Rates Card 2027:
1. Salary (Section 149, Division I Part I First Schedule):
   - Up to PKR 600,000: 0%
   - PKR 600,001 - 1,200,000: 1% of amount exceeding 600,000
   - PKR 1,200,001 - 2,200,000: PKR 6,000 + 11% of amount exceeding 1,200,000
   - PKR 2,200,001 - 3,200,000: PKR 116,000 + 20% of amount exceeding 2,200,000
   - PKR 3,200,001 - 4,100,000: PKR 316,000 + 25% of amount exceeding 3,200,000
   - PKR 4,100,001 - 5,600,000: PKR 541,000 + 29% of amount exceeding 4,100,000
   - PKR 5,600,001 - 7,000,000: PKR 976,000 + 32% of amount exceeding 5,600,000
   - Above PKR 7,000,000: PKR 1,424,000 + 35% of amount exceeding 7,000,000
   (Note: Card's s.149 table does not print the s.4AB 10% surcharge; s.4AB surcharge is printed on s.149(IA) pension.)
2. Pension from ex-employer (Section 149(IA), age below 70 years):
   - Up to PKR 10,000,000: 0%
   - Exceeding PKR 10,000,000: 5.00% of amount exceeding 10,000,000 plus surcharge @ 10.00% (effective 5.50% on excess).
   - Age 70 years or above: exempt (0%).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'PK_wht_card_2027_pdf'
URL = 'https://download1.fbr.gov.pk/Docs/202681113864992WithholdingTaxRatesCard2027.pdf'

META = {
    'id': ID,
    'country': 'PK',
    'tax': 'Withholding Income Tax Rate Card (Salary s.149 & Pension s.149(IA))',
    'tax_year': '2026-27',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'PKR',
    'url': URL,
    'headings': {
        '1100:incomeTax': 'Income Tax withholding (s.149 Salary / s.149(IA) Pension incl. 10% surcharge)',
    },
    'families': [
        {'name': 'salary', 'income_key': 'wages', 'case': {'age': 45, 'married': False, 'children': []}},
        {'name': 'pension_under70', 'income_key': 'pension', 'case': {'age': 65, 'married': False, 'children': []}},
        {'name': 'pension_70plus', 'income_key': 'pension', 'case': {'age': 72, 'married': False, 'children': []}},
    ],
    'law_urls': [URL],
    'law_keywords': ['149', '149(IA)', 'Salary', 'Pension', 'Surcharge'],
    'note': 'FBR Withholding Tax Rates Card (Tax Year 2027, updated to 30 June 2026). Compares 1100:incomeTax to exclude EOBI [2200].',
}

INPUTS = {
    'taxable salary (PKR)': 'wages',
    'pension from ex-employer (PKR)': 'pension',
    'age': 'age (under 70 vs 70+ for pension s.149(IA))',
}

SALARY_SLABS = [
    (600_000, 0.00),
    (1_200_000, 0.01),
    (2_200_000, 0.11),
    (3_200_000, 0.20),
    (4_100_000, 0.25),
    (5_600_000, 0.29),
    (7_000_000, 0.32),
    (None, 0.35),
]
SALARY_EDGES = [600_000, 1_200_000, 2_200_000, 3_200_000, 4_100_000, 5_600_000, 7_000_000]
SALARY_WAGES = [
    300_000, 600_000, 900_000, 1_200_000, 1_700_000, 2_200_000,
    2_700_000, 3_200_000, 3_650_000, 4_100_000, 4_850_000, 5_600_000,
    6_300_000, 7_000_000, 9_000_000, 12_000_000,
]

PENSION_UNDER70 = [5_000_000, 10_000_000, 10_500_000, 12_000_000, 15_000_000, 20_000_000]
PENSION_70PLUS = [5_000_000, 10_000_000, 12_000_000, 15_000_000]


def points():
    pts = []
    for w in SALARY_WAGES:
        tax = F.brackets(w, SALARY_SLABS)
        pts.append(F.pt(
            'salary',
            {'wages': w, 'age': 45, 'married': False, 'children': []},
            w,
            {'1100:incomeTax': round(tax, 2)},
            edges=SALARY_EDGES,
        ))
    for p in PENSION_UNDER70:
        tax = max(0.0, p - 10_000_000) * 0.05 * 1.10
        pts.append(F.pt(
            'pension_under70',
            {'pension': p, 'age': 65, 'married': False, 'children': []},
            p,
            {'1100:incomeTax': round(tax, 2)},
            edges=[10_000_000],
        ))
    for p in PENSION_70PLUS:
        pts.append(F.pt(
            'pension_70plus',
            {'pension': p, 'age': 72, 'married': False, 'children': []},
            p,
            {'1100:incomeTax': 0.0},
            edges=[10_000_000],
        ))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
