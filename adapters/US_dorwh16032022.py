"""South Carolina Department of Revenue: WH-1603 Withholding Tax Tables (2027, Rev. 11/19/26).
URL: https://dor.sc.gov/sites/dor/files/forms/WH1603_2027.pdf
Fixed-point adapter (b70, 1 Dec 2026). Source saved once: raw/US_dorwh16032022/source.txt.

2027 Monthly Table (pages 11-12 of WH-1603, 93 wage brackets from $0 to $3,300/month, allowances 0..10;
over $3,300/month: amount on $3,260-$3,300 line plus 5.21% of excess over $3,300).
Annualized figures multiply monthly withholding by 12.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_dorwh16032022'
URL = 'https://dor.sc.gov/sites/dor/files/forms/WH1603_2027.pdf'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'South Carolina individual income tax withholding (WH-1603)',
    'tax_year': '2027',
    'model_year': 2027,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'South Carolina individual income tax withholding (annualized WH-1603 monthly table)',
    },
    'families': [
        {
            'name': 'single',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'household': {'state': 'SC'}},
        },
    ],
    'edges': [18960, 39600],
    'note': '2027 Monthly Withholding Table (WH-1603 Rev. 11/19/26) annualized (x12); 0 allowances in points(), 1-10 in extra_points().',
}

INPUTS = {'wages': 'annual wages / salary'}


def _load_monthly_table():
    raw_path = os.path.join(F.raw_dir(ID), 'source.txt')
    with open(raw_path, encoding='utf-8') as f:
        lines = f.read().splitlines()
    rows = []
    for i in range(250, 296):
        nums = [int(t.replace(',', '')) for t in lines[i].split() if t.replace(',', '').isdigit()]
        assert len(nums) == 26, (i, len(nums))
        rows.append(tuple(nums[:13]))
        rows.append(tuple(nums[13:]))
    nums_296 = [int(t.replace(',', '')) for t in lines[296].split() if t.replace(',', '').isdigit()]
    rows.append(tuple(nums_296[:13]))
    rows.sort(key=lambda r: r[0])
    assert len(rows) == 93
    return rows


_MONTHLY_ROWS = _load_monthly_table()


def monthly_withholding(monthly_wage, allowances=0):
    if not 0 <= allowances <= 10:
        raise ValueError('allowances must be 0..10')
    if monthly_wage >= 3300:
        base = _MONTHLY_ROWS[-1][2 + allowances]
        return round(base + 0.0521 * (monthly_wage - 3300.0))
    for r in _MONTHLY_ROWS:
        if r[0] <= monthly_wage < r[1]:
            return r[2 + allowances]
    return 0


def annual_withholding(annual_wage, allowances=0):
    return 12 * monthly_withholding(annual_wage / 12.0, allowances)


# Annual wages chosen at exact monthly midpoints (and above $3,300/mo)
_ANNUAL_WAGES = [
    150, 1200, 3000, 6240, 12000, 15360, 18240, 19200, 24000,
    30240, 36000, 39360, 48000, 60000, 96000, 120000,
]


def points():
    pts = []
    for w in _ANNUAL_WAGES:
        case = {'wages': w, 'age': 40, 'married': False, 'children': [], 'household': {'state': 'SC'}}
        pts.append(F.pt('single', case, w, {'1100:@state': annual_withholding(w, 0)}, edges=[18960, 39600], note=f'monthly={w/12:.2f}, allow=0'))
    return F.number(pts)


def extra_points():
    pts = []
    for allow in (1, 2, 4):
        for w in (12000, 24000, 39360, 60000, 96000):
            case = {'wages': w, 'age': 40, 'married': False, 'children': [], 'household': {'state': 'SC'}, 'extra': {'allowances': allow}}
            pts.append(F.pt('single', case, w, {'1100:@state': annual_withholding(w, allow)}, note=f'monthly={w/12:.2f}, allow={allow}'))
    return pts


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
