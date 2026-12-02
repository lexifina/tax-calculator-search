"""Missouri Department of Revenue: 2026 Missouri Income Tax Withholding Table.
URL: https://dor.mo.gov/forms/Withholding%20Table%20-%20ALL_2026.pdf
Statute: Missouri Revised Statutes (RSMo) § 143.191 (Employer withholding requirements) and § 143.011 (Tax rates).
Fixed-point adapter. Source saved locally in raw/US_dorwithholdin2/source.pdf and source.txt.
Implements the official 2026 Monthly Withholding Table and excess formula (4.7% over $4,890/month).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_dorwithholdin2'
URL = 'https://dor.mo.gov/forms/Withholding Table - ALL_2026.pdf'
RAW_FILE = os.path.join(F.raw_dir(ID), 'source.txt')

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Missouri state income tax withholding table 2026 (RSMo § 143.191)',
    'tax_year': '2026',
    'model_year': 2026,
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
    'edges': [17640, 33840, 58680],
    'note': 'Official Missouri DOR 2026 Income Tax Withholding Table (updated 11/01/2025, RSMo § 143.191).',
}

INPUTS = {
    'wages': 'annual wages (converted to monthly wage for table lookup and annualized)',
    'married': 'filing status: single vs married filing combined (spouse does not work)',
}

# Monthly brackets: (low, high, single_wh, hoh_wh, mfc_wh)
# Table published by Missouri Department of Revenue for 2026
BRACKETS = [(0, 1470, 0, 0, 0), (1470, 1500, 1, 0, 0), (1500, 1530, 1, 0, 0), (1530, 1560, 2, 0, 0), (1560, 1590, 2, 0, 0), (1590, 1620, 3, 0, 0), (1620, 1650, 4, 0, 0), (1650, 1680, 5, 0, 0), (1680, 1710, 6, 0, 0), (1710, 1740, 6, 0, 0), (1740, 1770, 7, 0, 0), (1770, 1800, 8, 0, 0), (1800, 1830, 9, 0, 0), (1830, 1860, 10, 0, 0), (1860, 1890, 11, 0, 0), (1890, 1920, 12, 0, 0), (1920, 1950, 14, 0, 0), (1950, 1980, 15, 0, 0), (1980, 2010, 16, 0, 0), (2010, 2040, 17, 0, 0), (2040, 2070, 19, 0, 0), (2070, 2100, 20, 0, 0), (2100, 2130, 21, 0, 0), (2130, 2160, 23, 0, 0), (2160, 2190, 24, 1, 0), (2190, 2220, 26, 2, 0), (2220, 2250, 27, 2, 0), (2250, 2280, 28, 3, 0), (2280, 2310, 30, 4, 0), (2310, 2340, 31, 4, 0), (2340, 2370, 33, 5, 0), (2370, 2400, 34, 6, 0), (2400, 2430, 35, 7, 0), (2430, 2460, 37, 8, 0), (2460, 2490, 38, 9, 0), (2490, 2520, 40, 10, 0), (2520, 2550, 41, 11, 0), (2550, 2580, 42, 12, 0), (2580, 2610, 44, 13, 0), (2610, 2640, 45, 14, 0), (2640, 2670, 47, 16, 0), (2670, 2700, 48, 17, 0), (2700, 2730, 50, 18, 0), (2730, 2760, 51, 19, 0), (2760, 2790, 52, 21, 0), (2790, 2820, 54, 22, 0), (2820, 2850, 55, 24, 1), (2850, 2880, 57, 25, 1), (2880, 2910, 58, 26, 2), (2910, 2940, 59, 28, 3), (2940, 2970, 61, 29, 3), (2970, 3000, 62, 31, 4), (3000, 3030, 64, 32, 5), (3030, 3060, 65, 33, 6), (3060, 3090, 66, 35, 7), (3090, 3120, 68, 36, 8), (3120, 3150, 69, 38, 8), (3150, 3180, 71, 39, 10), (3180, 3210, 72, 41, 11), (3210, 3240, 73, 42, 12), (3240, 3270, 75, 43, 13), (3270, 3300, 76, 45, 14), (3300, 3330, 78, 46, 15), (3330, 3360, 79, 48, 16), (3360, 3390, 81, 49, 18), (3390, 3420, 82, 50, 19), (3420, 3450, 83, 52, 20), (3450, 3480, 85, 53, 22), (3480, 3510, 86, 55, 23), (3510, 3540, 88, 56, 25), (3540, 3570, 89, 57, 26), (3570, 3600, 90, 59, 27), (3600, 3630, 92, 60, 29), (3630, 3660, 93, 62, 30), (3660, 3690, 95, 63, 32), (3690, 3720, 96, 65, 33), (3720, 3750, 97, 66, 34), (3750, 3780, 99, 67, 36), (3780, 3810, 100, 69, 37), (3810, 3840, 102, 70, 39), (3840, 3870, 103, 72, 40), (3870, 3900, 104, 73, 41), (3900, 3930, 106, 74, 43), (3930, 3960, 107, 76, 44), (3960, 3990, 109, 77, 46), (3990, 4020, 110, 79, 47), (4020, 4050, 112, 80, 48), (4050, 4080, 113, 81, 50), (4080, 4110, 114, 83, 51), (4110, 4140, 116, 84, 53), (4140, 4170, 117, 86, 54), (4170, 4200, 119, 87, 56), (4200, 4230, 120, 88, 57), (4230, 4260, 121, 90, 58), (4260, 4290, 123, 91, 60), (4290, 4320, 124, 93, 61), (4320, 4350, 126, 94, 63), (4350, 4380, 127, 96, 64), (4380, 4410, 128, 97, 65), (4410, 4440, 130, 98, 67), (4440, 4470, 131, 100, 68), (4470, 4500, 133, 101, 70), (4500, 4530, 134, 103, 71), (4530, 4560, 136, 104, 72), (4560, 4590, 137, 105, 74), (4590, 4620, 138, 107, 75), (4620, 4650, 140, 108, 77), (4650, 4680, 141, 110, 78), (4680, 4710, 143, 111, 80), (4710, 4740, 144, 112, 81), (4740, 4770, 145, 114, 82), (4770, 4800, 147, 115, 84), (4800, 4830, 148, 117, 85), (4830, 4860, 150, 118, 87), (4860, 4890, 151, 119, 88)]

EDGES = [17640, 33840, 58680]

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
    if m >= 4890:
        base = 89.0 if married else 152.0
        return float(round(base + 0.047 * (m - 4890)))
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
