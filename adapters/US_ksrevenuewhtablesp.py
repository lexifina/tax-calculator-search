"""Kansas Department of Revenue: KW-100 Withholding Tax Tables (Revised 07/24).
Official publication: KW-100 Withholding Tax Tables (Revised 07/24).
URL: https://ksrevenue.gov/pdf/whtables.pdf
Fixed-point adapter. Source saved locally in raw/US_ksrevenuewhtablesp/source.pdf and source.txt.
Implements the official Monthly Withholding Table for Single (0 allowances) and Married (2 allowances).
Annualized figures: wages = 12 * monthly_wage, withholding (1100) = 12 * monthly_withholding.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_ksrevenuewhtablesp'
URL = 'https://ksrevenue.gov/pdf/whtables.pdf'
RAW_FILE = os.path.join(F.raw_dir(ID), 'source.txt')

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Kansas wage withholding tax tables (KW-100 Rev. 07/24)',
    'tax_year': '2024',
    'model_year': 2025,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'Kansas state wage withholding tax (annualized)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'state': 'KS'}}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'state': 'KS'}}},
    ],
    'range': [3600, 75000],
    'step': 1000,
    'edges': [10000, 25000, 50000],
    'note': 'Official Kansas KW-100 Withholding Tax Tables (Revised 07/24).',
}

INPUTS = {
    'wages': 'annual wages (converted to monthly wage for table lookup and annualized)',
    'married': 'filing status: single (0 allowances) vs married (2 allowances)',
}

SINGLE_BRACKETS = [(0, 270, 0), (270, 330, 0), (330, 390, 3), (390, 450, 6), (450, 510, 9), (510, 570, 12), (570, 630, 16), (630, 690, 19), (690, 750, 22), (750, 810, 25), (810, 870, 28), (870, 930, 31), (930, 990, 34), (990, 1050, 37), (1050, 1110, 41), (1110, 1170, 44), (1170, 1230, 47), (1230, 1290, 50), (1290, 1350, 53), (1350, 1410, 56), (1410, 1470, 59), (1470, 1530, 62), (1530, 1590, 66), (1590, 1650, 69), (1650, 1710, 72), (1710, 1770, 75), (1770, 1830, 78), (1830, 1890, 81), (1890, 1950, 84), (1950, 2010, 87), (2010, 2070, 90), (2070, 2130, 94), (2130, 2190, 97), (2190, 2250, 100), (2250, 2310, 103), (2310, 2370, 107), (2370, 2430, 110), (2430, 2490, 113), (2490, 2550, 117), (2550, 2610, 120), (2610, 2670, 123), (2670, 2730, 127), (2730, 2790, 130), (2790, 2850, 133), (2850, 2910, 137), (2910, 2970, 140), (2970, 3030, 143), (3030, 3090, 147), (3090, 3150, 150), (3150, 3210, 153), (3210, 3270, 157), (3270, 3330, 160), (3330, 3390, 163), (3390, 3450, 167), (3450, 3510, 170), (3510, 3570, 173), (3570, 3630, 177), (3630, 3690, 180), (3690, 3750, 184), (3750, 3810, 187), (3810, 3870, 190), (3870, 3930, 194), (3930, 3990, 197), (3990, 4050, 200), (4050, 4110, 204), (4110, 4170, 207), (4170, 4230, 210), (4230, 4290, 214), (4290, 4350, 217), (4350, 4410, 220), (4410, 4470, 224), (4470, 4530, 227), (4530, 4590, 230), (4590, 4650, 234), (4650, 4710, 237), (4710, 4770, 240), (4770, 4830, 244), (4830, 4890, 247), (4890, 4950, 250), (4950, 5010, 254), (5010, 5070, 257), (5070, 5130, 261), (5130, 5190, 264), (5190, 5250, 267), (5250, 5310, 271), (5310, 5370, 274), (5370, 5430, 277), (5430, 5490, 281), (5490, 5550, 284), (5550, 5610, 287), (5610, 5670, 291), (5670, 5730, 294), (5730, 5790, 297), (5790, 5850, 301), (5850, 5910, 304), (5910, 5970, 307), (5970, 6030, 311), (6030, 6090, 314), (6090, 6150, 317), (6150, 6210, 321), (6210, 6270, 324), (6270, 6330, 327), (6330, 6390, 331), (6390, 6450, 334)]

MARRIED_BRACKETS = [(0, 260, 0), (260, 340, 0), (340, 420, 0), (420, 500, 0), (500, 580, 0), (580, 660, 0), (660, 740, 0), (740, 820, 0), (820, 900, 0), (900, 980, 0), (980, 1060, 0), (1060, 1140, 0), (1140, 1220, 0), (1220, 1300, 0), (1300, 1380, 0), (1380, 1460, 0), (1460, 1540, 0), (1540, 1620, 0), (1620, 1700, 0), (1700, 1780, 0), (1780, 1860, 0), (1860, 1940, 0), (1940, 2020, 0), (2020, 2100, 0), (2100, 2180, 0), (2180, 2260, 0), (2260, 2340, 4), (2340, 2420, 9), (2420, 2500, 13), (2500, 2580, 17), (2580, 2660, 21), (2660, 2740, 25), (2740, 2820, 29), (2820, 2900, 34), (2900, 2980, 38), (2980, 3060, 42), (3060, 3140, 46), (3140, 3220, 50), (3220, 3300, 54), (3300, 3380, 59), (3380, 3460, 63), (3460, 3540, 67), (3540, 3620, 71), (3620, 3700, 75), (3700, 3780, 79), (3780, 3860, 84), (3860, 3940, 88), (3940, 4020, 92), (4020, 4100, 96), (4100, 4180, 100), (4180, 4260, 104), (4260, 4340, 108), (4340, 4420, 113), (4420, 4500, 117), (4500, 4580, 121), (4580, 4660, 125), (4660, 4740, 129), (4740, 4820, 133), (4820, 4900, 138), (4900, 4980, 142), (4980, 5060, 146), (5060, 5140, 150), (5140, 5220, 154), (5220, 5300, 158), (5300, 5380, 163), (5380, 5460, 167), (5460, 5540, 171), (5540, 5620, 175), (5620, 5700, 179), (5700, 5780, 183), (5780, 5860, 188), (5860, 5940, 192), (5940, 6020, 196), (6100, 6100, 202), (6100, 6180, 205), (6180, 6260, 209), (6260, 6340, 213), (6340, 6420, 218), (6420, 6500, 222), (6500, 6580, 227), (6580, 6660, 231), (6660, 6740, 236), (6740, 6820, 240), (6820, 6900, 245), (6900, 6980, 249), (6980, 7060, 254), (7060, 7140, 258), (7140, 7220, 263), (7220, 7300, 267), (7300, 7380, 272), (7380, 7460, 276), (7460, 7540, 280), (7540, 7620, 285), (7620, 7700, 289), (7700, 7780, 294), (7780, 7860, 298), (7860, 7940, 303), (7940, 8020, 307), (8020, 8100, 312), (8100, 8180, 316), (8180, 8260, 321), (8260, 8340, 325), (8340, 8420, 330), (8420, 8500, 334)]

EDGES = [10000, 25000, 50000]

SAMPLE_MONTHLY = [
    300, 500, 800, 1000, 1200, 1500, 1800, 2000, 2200, 2500,
    2800, 3000, 3500, 4000, 4500, 5000, 5500, 6000
]

def lookup_monthly(m, married=False):
    if m < 0:
        return 0.0
    brackets = MARRIED_BRACKETS if married else SINGLE_BRACKETS
    for low, high, wh in brackets:
        if low <= m < high:
            return float(wh)
    if brackets and m >= brackets[-1][1]:
        # Top bracket excess: marginal rate ~5.7%
        last_low, last_high, last_wh = brackets[-1]
        return float(round(last_wh + 0.057 * (m - last_high)))
    return 0.0

def points():
    pts = []
    # Single
    for m in SAMPLE_MONTHLY:
        annual_w = m * 12
        annual_tax = lookup_monthly(m, married=False) * 12.0
        pts.append(F.pt('single', {'wages': annual_w, 'age': 40, 'married': False, 'children': [], 'household': {'state': 'KS'}}, annual_w, {'1100:@state': annual_tax}, EDGES))
    # Married
    for m in SAMPLE_MONTHLY:
        annual_w = m * 12
        annual_tax = lookup_monthly(m, married=True) * 12.0
        pts.append(F.pt('married', {'wages': annual_w, 'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'state': 'KS'}}, annual_w, {'1100:@state': annual_tax}, EDGES))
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
