"""United States (South Carolina): Department of Revenue 2026 Withholding Tax Tables (Form WH-1603).
Official publication: Form WH-1603 (Rev. 10/30/25), 2026 Withholding Tax Tables.
URL: https://dor.sc.gov/sites/dor/files/forms/WH1603_2026.pdf
Fixed-point adapter. Source saved once: raw/US_dorwh1603202/source.txt.
Published 2026 Monthly Withholding Tax Table and formula for excess over $3,300/month.
Annualized figures: wages = 12 * monthly_wage, withholding (1100) = 12 * monthly_withholding.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_dorwh1603202'
URL = 'https://dor.sc.gov/sites/dor/files/forms/WH1603_2026.pdf'
RAW_FILE = os.path.join(F.raw_dir(ID), 'source.txt')

META = {
    'id': ID,
    'country': 'US',
    'tax': 'South Carolina 2026 wage withholding tax tables (Form WH-1603)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'South Carolina state wage withholding tax (annualized)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'state': 'SC'}}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'state': 'SC'}}},
    ],
    'range': [6000, 150000],
    'step': 500,
    'edges': [10000, 20000, 39600, 50000, 100000],
    'note': 'Official South Carolina 2026 Withholding Tax Tables (Form WH-1603 Rev. 10/30/25).',
}

INPUTS = {
    'annual wages': 'wages (annual wages = 12 * monthly wage)',
    'allowances': 'filing status (single = 0 allowances, married = 2 allowances)',
}

EDGES = [10000, 20000, 39600, 50000, 100000]

# Monthly table brackets: (low, high, [allowance_0, allowance_1, allowance_2, ...])
# Parsed from 2026 MONTHLY TABLE in WH-1603 (Rev. 10/30/25)
MONTHLY_BRACKETS = [
    (0, 25, 0, 0),
    (25, 50, 0, 0),
    (50, 70, 0, 0),
    (70, 90, 0, 0),
    (90, 110, 0, 0),
    (110, 130, 0, 0),
    (130, 150, 0, 0),
    (150, 170, 0, 0),
    (170, 190, 0, 0),
    (190, 210, 0, 0),
    (210, 230, 0, 0),
    (230, 250, 0, 0),
    (250, 270, 0, 0),
    (270, 290, 0, 0),
    (290, 310, 0, 0),
    (310, 330, 1, 0),
    (330, 350, 2, 0),
    (350, 370, 2, 0),
    (370, 390, 3, 0),
    (390, 410, 3, 0),
    (410, 430, 4, 0),
    (430, 460, 5, 0),
    (460, 500, 6, 0),
    (500, 540, 7, 0),
    (540, 580, 8, 0),
    (580, 620, 9, 0),
    (620, 660, 11, 0),
    (660, 700, 12, 0),
    (700, 740, 13, 0),
    (740, 780, 14, 0),
    (780, 820, 15, 0),
    (820, 860, 17, 0),
    (860, 900, 18, 0),
    (900, 940, 19, 0),
    (940, 980, 20, 0),
    (980, 1020, 21, 0),
    (1020, 1060, 23, 0),
    (1060, 1100, 24, 0),
    (1100, 1140, 25, 0),
    (1140, 1180, 26, 0),
    (1180, 1220, 27, 0),
    (1220, 1260, 29, 0),
    (1260, 1300, 30, 1),
    (1300, 1340, 31, 2),
    (1340, 1380, 32, 3),
    (1380, 1420, 33, 4),
    (1420, 1460, 35, 5),
    (1460, 1500, 36, 6),
    (1500, 1540, 37, 7),
    (1540, 1580, 39, 9),
    (1580, 1620, 42, 10),
    (1620, 1660, 44, 11),
    (1660, 1700, 47, 12),
    (1700, 1740, 49, 13),
    (1740, 1780, 51, 14),
    (1780, 1820, 54, 15),
    (1820, 1860, 56, 16),
    (1860, 1900, 59, 17),
    (1900, 1940, 61, 18),
    (1940, 1980, 63, 19),
    (1980, 2020, 66, 20),
    (2020, 2060, 68, 21),
    (2060, 2100, 71, 23),
    (2100, 2140, 73, 24),
    (2140, 2180, 75, 25),
    (2180, 2220, 78, 26),
    (2220, 2260, 80, 27),
    (2260, 2300, 83, 28),
    (2300, 2340, 85, 29),
    (2340, 2380, 87, 30),
    (2380, 2420, 90, 31),
    (2420, 2460, 92, 32),
    (2460, 2500, 95, 33),
    (2500, 2540, 97, 34),
    (2540, 2580, 99, 36),
    (2580, 2620, 102, 37),
    (2620, 2660, 104, 38),
    (2660, 2700, 107, 41),
    (2700, 2740, 109, 43),
    (2740, 2780, 111, 45),
    (2780, 2820, 114, 47),
    (2820, 2860, 116, 49),
    (2860, 2900, 119, 51),
    (2900, 2940, 121, 54),
    (2940, 2980, 123, 56),
    (2980, 3020, 126, 58),
    (3020, 3060, 128, 60),
    (3060, 3100, 131, 62),
    (3100, 3140, 133, 64),
    (3140, 3180, 135, 66),
    (3180, 3220, 138, 69),
    (3220, 3260, 140, 71),
    (3260, 3300, 143, 73),
]


def monthly_withholding(monthly_wage, allowance_idx):
    if monthly_wage < 0:
        return 0.0
    for low, high, a0, a2 in MONTHLY_BRACKETS:
        if low <= monthly_wage < high:
            return float(a0 if allowance_idx == 0 else a2)
    # Over 3,300: amount shown on line above plus 6.0% of excess over $3,300
    base = 143.0 if allowance_idx == 0 else 73.0
    excess = max(0.0, monthly_wage - 3300.0)
    return round(base + 0.06 * excess)


def calculate_annual_withholding(annual_wage, married=False):
    monthly_wage = float(annual_wage) / 12.0
    allowance_idx = 2 if married else 0
    m_wh = monthly_withholding(monthly_wage, allowance_idx)
    return float(m_wh * 12.0)


# Representative annual wage points (monthly wages from $500 to $10,000)
POINTS_ANNUAL_WAGES = [
    6000,    # $500/mo
    12000,   # $1,000/mo
    18000,   # $1,500/mo
    24000,   # $2,000/mo
    30000,   # $2,500/mo
    36000,   # $3,000/mo
    39360,   # $3,280/mo (just below $3,300/mo limit)
    48000,   # $4,000/mo
    60000,   # $5,000/mo
    96000,   # $8,000/mo
    120000,  # $10,000/mo
]


def points():
    pts = []
    # Single (0 allowances)
    for w in POINTS_ANNUAL_WAGES:
        wh = calculate_annual_withholding(w, married=False)
        pts.append(F.pt(
            'single',
            {'wages': w, 'age': 40, 'married': False, 'children': [], 'household': {'state': 'SC'}},
            w,
            {'1100:@state': wh},
            EDGES,
            note=f'WH-1603 2026 Monthly table: annual wage ${w}'
        ))
    # Married (2 allowances)
    for w in POINTS_ANNUAL_WAGES:
        wh = calculate_annual_withholding(w, married=True)
        pts.append(F.pt(
            'married',
            {'wages': w, 'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'state': 'SC'}},
            w,
            {'1100:@state': wh},
            EDGES,
            note=f'WH-1603 2026 Monthly table: annual wage ${w}'
        ))
    return F.number(pts)


_fixed_runner = F.runner(ID, points, raw_name='source.txt')


def run(case):
    if 'pt' in case:
        return _fixed_runner(case)
    w = float(case.get('wages', 0))
    married = bool(case.get('married', False))
    wh = calculate_annual_withholding(w, married=married)
    return {
        'outputs': {'1100:@state': wh},
        'raw_file': RAW_FILE,
    }


def snap(x):
    return int(round(x))
