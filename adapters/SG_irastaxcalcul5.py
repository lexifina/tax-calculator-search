"""Singapore: IRAS Tax Calculator for Resident Individuals — Year of Assessment 2026 (for income year 2025).
URL: https://www.iras.gov.sg/docs/default-source/individual-income-tax/tax-calculator_residents_ya26.xlsm?sfvrsn=fc1dad32_8
Fixed-point adapter. Source saved once: raw/SG_irastaxcalcul5/source.txt (extracted from .xlsm).
Published YA 2026 resident progressive rate schedule (rows 63-86 of Sheet1):
  First 20,000: 0% (0); Next 10,000 (to 30,000): 2% (200); Next 10,000 (to 40,000): 3.5% (550);
  Next 40,000 (to 80,000): 7% (3,350); Next 40,000 (to 120,000): 11.5% (7,950);
  Next 40,000 (to 160,000): 15% (13,950); Next 40,000 (to 200,000): 18% (21,150);
  Next 40,000 (to 240,000): 19% (28,750); Next 40,000 (to 280,000): 19.5% (36,550);
  Next 40,000 (to 320,000): 20% (44,550); Next 180,000 (to 500,000): 22% (84,150);
  Next 500,000 (to 1,000,000): 23% (199,150); Above 1,000,000: 24%.
Uses rentalIncome as pure chargeable income input (no Earned Income Relief or CPF deduction)."""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'SG_irastaxcalcul5'
META = {
    'id': ID,
    'country': 'SG',
    'tax': 'Personal Income Tax (Resident Individuals)',
    'tax_year': 'YA 2026 (income year 2025)',
    'model_year': 2025,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'SGD',
    'url': 'https://www.iras.gov.sg/docs/default-source/individual-income-tax/tax-calculator_residents_ya26.xlsm?sfvrsn=fc1dad32_8',
    'headings': {'1100:incomeTax': 'Singapore YA 2026 resident income tax (SGD)'},
    'families': [{'name': 'resident_chargeable', 'income_key': 'rentalIncome', 'case': {'household': {'rentalIncome': 0}, 'age': 40}}],
    'note': 'YA 2026 resident progressive rate schedule on chargeable income (SG model year 2025 models YA 2026).',
}
INPUTS = {'chargeable income (SGD)': 'rentalIncome'}
RATES = [
    (20_000, 0.0),
    (30_000, 0.02),
    (40_000, 0.035),
    (80_000, 0.07),
    (120_000, 0.115),
    (160_000, 0.15),
    (200_000, 0.18),
    (240_000, 0.19),
    (280_000, 0.195),
    (320_000, 0.20),
    (500_000, 0.22),
    (1_000_000, 0.23),
    (None, 0.24),
]
EDGES = [20_000, 30_000, 40_000, 80_000, 120_000, 160_000, 200_000, 240_000, 280_000, 320_000, 500_000, 1_000_000]
AMOUNTS = [
    0, 10_000, 20_000, 25_000, 30_000, 35_000, 40_000, 60_000, 80_000,
    100_000, 120_000, 160_000, 200_000, 240_000, 280_000, 320_000,
    400_000, 500_000, 750_000, 1_000_000, 1_500_000, 2_000_000,
]


def points():
    return F.number([
        F.pt(
            'resident_chargeable',
            {'household': {'rentalIncome': x}, 'age': 40},
            x,
            {'1100:incomeTax': F.brackets(x, RATES)},
            EDGES,
        )
        for x in AMOUNTS
    ])


run = F.runner(ID, points)


def snap(x):
    return round(x, 2)
