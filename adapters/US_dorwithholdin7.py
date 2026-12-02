"""Missouri Department of Revenue: 2025 Missouri Income Tax Withholding Table.
URL: https://dor.mo.gov/forms/Withholding%20Table%20-%20Monthly_2025.pdf
Statute: Missouri Revised Statutes (RSMo) § 143.191 (Employer withholding requirements) and § 143.011 (Tax rates).
Fixed-point adapter. Source saved locally in raw/US_dorwithholdin7/source.pdf and source.txt.
Implements the official 2025 Monthly Withholding Table and excess formula (4.7% over $4,800/month).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_dorwithholdin7'
URL = 'https://dor.mo.gov/forms/Withholding Table - Monthly_2025.pdf'
RAW_FILE = os.path.join(F.raw_dir(ID), 'source.txt')

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Missouri state income tax withholding table 2025 (RSMo § 143.191)',
    'tax_year': '2025',
    'model_year': 2025,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'Missouri state income tax withholding (annualized)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'state': 'MO'}}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'state': 'MO'}}},
    ],
    'range': [10000, 150000],
    'step': 1000,
    'edges': [16560, 33120, 57600],
    'note': 'Official Missouri DOR 2025 Income Tax Withholding Table (updated 11/18/2024, RSMo § 143.191).',
}

INPUTS = {
    'wages': 'annual wages (converted to monthly wage for table lookup and annualized)',
    'married': 'filing status: single vs married filing combined (spouse does not work)',
}

# Monthly brackets: (low, high, single_wh, hoh_wh, mfc_wh)
# Table published by Missouri Department of Revenue for 2025
BRACKETS = [
    (0, 1380, 0, 0, 0),
    (1380, 1410, 1, 0, 0),
    (1410, 1440, 1, 0, 0),
    (1440, 1470, 2, 0, 0),
    (1470, 1500, 3, 0, 0),
    (1500, 1530, 3, 0, 0),
    (1530, 1560, 4, 0, 0),
    (1560, 1590, 5, 0, 0),
    (1590, 1620, 6, 0, 0),
    (1620, 1650, 7, 0, 0),
    (1650, 1680, 8, 0, 0),
    (1680, 1710, 8, 0, 0),
    (1710, 1740, 9, 0, 0),
    (1740, 1770, 11, 0, 0),
    (1770, 1800, 12, 0, 0),
    (1800, 1830, 13, 0, 0),
    (1830, 1860, 14, 0, 0),
    (1860, 1890, 15, 0, 0),
    (1890, 1920, 16, 0, 0),
    (1920, 1950, 18, 0, 0),
    (1950, 1980, 19, 0, 0),
    (1980, 2010, 20, 0, 0),
    (2010, 2040, 22, 1, 0),
    (2040, 2070, 23, 1, 0),
    (2070, 2100, 24, 2, 0),
    (2100, 2130, 26, 3, 0),
    (2130, 2160, 27, 3, 0),
    (2160, 2190, 28, 4, 0),
    (2190, 2220, 30, 5, 0),
    (2220, 2250, 31, 6, 0),
    (2250, 2280, 33, 7, 0),
    (2280, 2310, 34, 8, 0),
    (2310, 2340, 35, 8, 0),
    (2340, 2370, 37, 9, 0),
    (2370, 2400, 38, 11, 0),
    (2400, 2430, 40, 12, 0),
    (2430, 2460, 41, 13, 0),
    (2460, 2490, 42, 14, 0),
    (2490, 2520, 44, 15, 0),
    (2520, 2550, 45, 16, 0),
    (2550, 2580, 46, 18, 0),
    (2580, 2610, 48, 19, 0),
    (2610, 2640, 49, 20, 0),
    (2640, 2670, 51, 22, 1),
    (2670, 2700, 52, 23, 2),
    (2700, 2730, 54, 24, 2),
    (2730, 2760, 55, 26, 3),
    (2760, 2790, 57, 27, 4),
    (2790, 2820, 58, 28, 4),
    (2820, 2850, 60, 30, 5),
    (2850, 2880, 61, 31, 6),
    (2880, 2910, 63, 33, 7),
    (2910, 2940, 64, 34, 8),
    (2940, 2970, 66, 35, 9),
    (2970, 3000, 67, 37, 10),
    (3000, 3030, 68, 38, 11),
    (3030, 3060, 70, 40, 12),
    (3060, 3090, 71, 41, 13),
    (3090, 3120, 72, 42, 14),
    (3120, 3150, 74, 44, 16),
    (3150, 3180, 75, 46, 17),
    (3180, 3210, 77, 47, 18),
    (3210, 3240, 78, 49, 19),
    (3240, 3270, 80, 50, 21),
    (3270, 3300, 81, 52, 22),
    (3300, 3330, 82, 53, 24),
    (3330, 3360, 84, 54, 25),
    (3360, 3390, 85, 56, 26),
    (3390, 3420, 87, 57, 28),
    (3420, 3450, 88, 59, 29),
    (3450, 3480, 89, 60, 31),
    (3480, 3510, 91, 61, 32),
    (3510, 3540, 92, 63, 34),
    (3540, 3570, 94, 64, 35),
    (3570, 3600, 95, 66, 36),
    (3600, 3630, 96, 67, 38),
    (3630, 3660, 98, 69, 39),
    (3660, 3690, 99, 70, 41),
    (3690, 3720, 101, 71, 42),
    (3720, 3750, 102, 73, 43),
    (3750, 3780, 104, 74, 45),
    (3780, 3810, 105, 76, 46),
    (3810, 3840, 106, 77, 48),
    (3840, 3870, 108, 78, 49),
    (3870, 3900, 109, 80, 50),
    (3900, 3930, 111, 81, 52),
    (3930, 3960, 112, 83, 53),
    (3960, 3990, 113, 84, 55),
    (3990, 4020, 115, 85, 56),
    (4020, 4050, 116, 87, 57),
    (4050, 4080, 118, 88, 59),
    (4080, 4110, 119, 90, 60),
    (4110, 4140, 120, 91, 62),
    (4140, 4170, 122, 92, 63),
    (4170, 4200, 123, 94, 65),
    (4200, 4230, 125, 95, 66),
    (4230, 4260, 126, 97, 67),
    (4260, 4290, 128, 98, 69),
    (4290, 4320, 129, 100, 70),
    (4320, 4350, 130, 101, 72),
    (4350, 4380, 132, 102, 73),
    (4380, 4410, 133, 104, 74),
    (4410, 4440, 135, 105, 76),
    (4440, 4470, 136, 107, 77),
    (4470, 4500, 137, 108, 79),
    (4500, 4530, 139, 109, 80),
    (4530, 4560, 140, 111, 81),
    (4560, 4590, 142, 112, 83),
    (4590, 4620, 143, 114, 84),
    (4620, 4650, 144, 115, 86),
    (4650, 4680, 146, 116, 87),
    (4680, 4710, 147, 118, 89),
    (4710, 4740, 149, 119, 90),
    (4740, 4770, 150, 121, 91),
    (4770, 4800, 151, 122, 93),
]

EDGES = [16560, 33120, 57600]

# Monthly wage points for representative sample
SAMPLE_MONTHLY = [
    1000, 1500, 1800, 2000, 2200, 2500, 2800, 3000, 3200,
    3500, 3800, 4000, 4200, 4500, 4800, 5000, 6000, 8000, 10000
]

def lookup_monthly(m, married=False):
    if m < 0:
        return 0.0
    for low, high, s, hoh, mfc in BRACKETS:
        if low <= m < high:
            return float(mfc if married else s)
    if m >= 4800:
        base = 93.0 if married else 152.0
        return float(round(base + 0.047 * (m - 4800)))
    return 0.0

def points():
    pts = []
    # Single
    for m in SAMPLE_MONTHLY:
        annual_w = m * 12
        annual_tax = lookup_monthly(m, married=False) * 12.0
        pts.append(F.pt('single', {'wages': annual_w, 'age': 40, 'married': False, 'children': [], 'household': {'state': 'MO'}}, annual_w, {'1100:@state': annual_tax}, EDGES))
    # Married
    for m in SAMPLE_MONTHLY:
        annual_w = m * 12
        annual_tax = lookup_monthly(m, married=True) * 12.0
        pts.append(F.pt('married', {'wages': annual_w, 'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'state': 'MO'}}, annual_w, {'1100:@state': annual_tax}, EDGES))
    return F.number(pts)

_fixed_runner = F.runner(ID, points, raw_name='source.txt')

def run(case):
    if 'pt' in case:
        return _fixed_runner(case)
    w = float(case.get('wages', 0))
    m = w / 12.0
    married = bool(case.get('married', False))
    annual_tax = lookup_monthly(m, married=married) * 12.0
    return {
        'outputs': {'1100:@state': float(round(annual_tax))},
        'raw_file': RAW_FILE,
    }

def snap(x):
    return int(round(x))
