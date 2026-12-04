"""United States (Massachusetts): Circular M Income Tax Withholding Tables (5.0%, eff. Jan 1, 2025;
confirmed current for 2026 by MA DOR April 23, 2026 guide).
Official URL: https://www.mass.gov/doc/massachusetts-circular-m-income-tax-withholding-tables/download
Archived copy (official page, copy of 2025-09-01):
  https://www.mass.gov/doc/massachusetts-circular-m-income-tax-withholding-tables-at-50-effective-january-1-2025/download
Fixed-point adapter from exact printed Monthly Wage-Bracket Table rows (annualized x 12, midpoint wages),
for 1 exemption (single) and 5 exemptions (married claiming spouse = 1 + 4 exemptions per Note 1).
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_fsmassgov1'
ORIG_URL = 'https://www.mass.gov/doc/massachusetts-circular-m-income-tax-withholding-tables/download'
ARCHIVE_URL = 'https://www.mass.gov/doc/massachusetts-circular-m-income-tax-withholding-tables-at-50-effective-january-1-2025/download'
HEADING = '1100:@state'

META = {
    'id': ID,
    'country': 'US',
    'url': ORIG_URL,
    'source_url': ARCHIVE_URL,
    'tax': 'Massachusetts Circular M monthly withholding tables (annualized, 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'headings': {
        HEADING: 'Massachusetts Circular M monthly withholding table (annualized, 5.0%)',
    },
    'families': [
        {
            'name': 'single',
            'income_key': 'wages',
            'case': {'wages': 0, 'age': 40, 'married': False, 'children': [], 'household': {'usState': 'MA'}},
        },
        {
            'name': 'married_one_earner',
            'income_key': 'wages',
            'case': {'wages': 0, 'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'MA'}},
        },
    ],
}

# Printed Circular M Monthly Wage-Bracket rows: (monthly_lo, monthly_hi, ex1_monthly_tax, ex5_monthly_tax)
MONTHLY_ROWS = [
    (640, 680, 12.14, 0.00),
    (760, 800, 17.68, 1.02),
    (880, 920, 23.22, 6.56),
    (1000, 1040, 28.77, 12.10),
    (1120, 1160, 34.31, 17.64),
    (1360, 1400, 45.39, 28.72),
    (1480, 1520, 50.93, 34.26),
    (1600, 1640, 56.47, 39.80),
    (1840, 1880, 67.55, 50.89),
    (2000, 2040, 74.94, 58.27),
    (2080, 2120, 78.63, 61.97),
    (2320, 2360, 90.33, 73.67),
    (2440, 2480, 96.33, 79.67),
    (2600, 2640, 104.33, 87.67),
    (2680, 2720, 108.33, 91.67),
    (2840, 2880, 116.33, 99.67),
    (3080, 3120, 128.33, 111.67),
    (3320, 3360, 140.33, 123.67),
    (3480, 3520, 148.33, 131.67),
    (3560, 3600, 152.33, 135.67),
    (3800, 3840, 164.33, 147.67),
    (4040, 4080, 176.33, 159.67),
    (4280, 4320, 188.33, 171.67),
]


def points(year=2026):
    pts = []
    for lo, hi, ex1, ex5 in MONTHLY_ROWS:
        ann_wages = int(((lo + hi) / 2.0) * 12)
        c_s = {'wages': ann_wages, 'age': 40, 'married': False, 'children': [], 'household': {'usState': 'MA'}}
        pts.append(F.pt('single', c_s, ann_wages, {HEADING: round(ex1 * 12, 2)}, [],
                        note=f'Circular M monthly ${lo}-${hi} ex=1: ${ex1:.2f}/mo x 12'))
        c_m = {'wages': ann_wages, 'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'MA'}}
        pts.append(F.pt('married_one_earner', c_m, ann_wages, {HEADING: round(ex5 * 12, 2)}, [],
                        note=f'Circular M monthly ${lo}-${hi} ex=5: ${ex5:.2f}/mo x 12'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='circular_m_2025_2026.txt')
