"""Somalia: Ministry of Finance / Somali Revenue Directorate, Income Tax Manual (2025).
URL: https://mof.gov.so/sites/default/files/Publications/Somalia%20Income%20Tax%20Manual_English%20Version.pdf
Fixed-point adapter. Source saved once: raw/SO_mof_0e42/source.txt.

Published resident PIT progressive rates (Section X.4, annual USD):
  0 - 1,200:       0%
  >1,200 - 6,000:  6%
  >6,000 - 18,000: 12%
  >18,000:         18%

Published worked examples (Section XI-XVI):
  Example 3: employment wages USD 13,000 + Gain on Investment Assets (GIA) USD 5,000
             (total chargeable income USD 18,000 <= 18,000 threshold -> normal PIT = USD 1,728).
  Extra examples (require GIA concessional rate / private residence CGT / under-18 / non-resident / PTR inputs):
    Example 2: Private residence CGT (sale 1,900,000 - cost 1,000,000 - allowance 100,000 = 800,000 * 10% = USD 80,000).
    Example 4: Wages 15,000 + GIA 5,000 = 20,000 -> 18,000 PIT (1,728) + excess 2,000 * 15% (300) = USD 2,028.
    Example 5: Wages 25,000 + GIA 5,000 = 30,000 -> 18,000 PIT (1,728) + 5,000 GIA * 15% (750) + 7,000 * 18% (1,260) = USD 3,738.
    Example 6: Presumptive Tax Regime (PTR), Q1 2025 turnover USD 200 (2024 sales 10,000 <= 50,000) -> max(37.5, 1.5% * 200) = USD 37.50.
    Example 7: PTR, Q1 2025 turnover USD 10,000 (2024 sales 45,000 <= 50,000) -> max(37.5, 1.5% * 10,000) = USD 150.00.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'SO_mof_0e42'
META = {
    'id': ID,
    'country': 'SO',
    'tax': 'personal_income_tax_capital_gains',
    'tax_year': '2025',
    'model_year': 2025,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': 'https://mof.gov.so/sites/default/files/Publications/Somalia%20Income%20Tax%20Manual_English%20Version.pdf',
    'headings': {'1100:incomeTax': 'Personal Income Tax (PIT)'},
    'extra_inputs': ['privateResidenceGain', 'investmentAssetGain', 'nonResident', 'under18', 'ptrQuarterTurnover'],
    'families': [
        {'name': 'pit_resident', 'income_key': 'wages', 'case': {'kind': 'household'}},
        {'name': 'pit_gia_at_threshold', 'income_key': 'wages', 'case': {'kind': 'household'}},
    ],
    'note': 'Somalia Income Tax Manual (2025): resident PIT schedule (0/6/12/18%) and Example 3 (wages+GIA<=18000); extra_points cover Examples 2,4,5,6,7.'
}
INPUTS = {'chargeable income': 'wages', 'gain on investment assets': 'capitalGains'}

PIT_BRACKETS = [
    (1_200, 0.00),
    (6_000, 0.06),
    (18_000, 0.12),
    (float('inf'), 0.18),
]
PIT_INCOMES = [0, 600, 1_200, 2_000, 4_000, 6_000, 10_000, 13_000, 18_000, 20_000, 25_000, 30_000, 50_000]


def points():
    pts = []
    for y in PIT_INCOMES:
        tax = F.brackets(y, PIT_BRACKETS)
        pts.append(F.pt(
            'pit_resident',
            {'kind': 'household', 'wages': y},
            y,
            {'1100:incomeTax': tax},
            edges=[1_200, 6_000, 18_000],
            note=f'Resident PIT annual USD {y}'
        ))
    # Example 3: wages 13,000 + GIA 5,000 = 18,000 -> total PIT USD 1,728
    pts.append(F.pt(
        'pit_gia_at_threshold',
        {'kind': 'household', 'wages': 13_000, 'household': {'capitalGains': 5_000}},
        18_000,
        {'1100:incomeTax': 1_728.0},
        edges=[18_000],
        note='Example 3: wages 13,000 + GIA 5,000 = 18,000 -> PIT 1,728'
    ))
    return F.number(pts)


def extra_points():
    return [
        F.pt(
            'cgt_private_residence_ex2',
            {'kind': 'household', 'extra': {'privateResidenceGain': 900_000, 'allowance': 100_000}},
            900_000,
            {'1100:incomeTax': 80_000.0},
            note='Example 2: private residence sale 1.9M - cost 1.0M - 100k allowance = 800k * 10% = 80,000'
        ),
        F.pt(
            'pit_gia_concessional_ex4',
            {'kind': 'household', 'wages': 15_000, 'extra': {'investmentAssetGain': 5_000}},
            20_000,
            {'1100:incomeTax': 2_028.0},
            edges=[18_000],
            note='Example 4: 18k PIT (1,728) + 2k GIA excess at 15% (300) = 2,028'
        ),
        F.pt(
            'pit_gia_concessional_ex5',
            {'kind': 'household', 'wages': 25_000, 'extra': {'investmentAssetGain': 5_000}},
            30_000,
            {'1100:incomeTax': 3_738.0},
            edges=[18_000],
            note='Example 5: 18k PIT (1,728) + 5k GIA at 15% (750) + 7k at 18% (1,260) = 3,738'
        ),
        F.pt(
            'ptr_quarterly_ex6',
            {'kind': 'household', 'extra': {'ptrQuarterTurnover': 200, 'priorYearSales': 10_000}},
            200,
            {'1100:incomeTax': 37.5},
            note='Example 6: PTR quarter turnover 200 -> max(37.5, 1.5% * 200) = 37.50'
        ),
        F.pt(
            'ptr_quarterly_ex7',
            {'kind': 'household', 'extra': {'ptrQuarterTurnover': 10_000, 'priorYearSales': 45_000}},
            10_000,
            {'1100:incomeTax': 150.0},
            note='Example 7: PTR quarter turnover 10,000 -> max(37.5, 1.5% * 10,000) = 150.00'
        ),
    ]


run = F.runner(ID, points)
