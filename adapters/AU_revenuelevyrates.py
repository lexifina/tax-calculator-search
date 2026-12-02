"""AU (NSW): Parking Space Levy (Revenue NSW, 2026-27 financial year).

Official rates page:
  https://www.revenue.nsw.gov.au/taxes-duties-levies-royalties/parking-space-levy/understanding-parking-space-levy/levy-rates-and-calculations
Official statutory notice:
  NSW Government Gazette No. 231 of 12 June 2026 (Parking Space Levy Regulation 2019, cl. 11):
  FY 2026-27 base rates (from 1 July 2026): Category 1 = $3,120/space, Category 2 = $1,110/space.
  (FY 2025-26 base rates from 1 July 2025: Category 1 = $3,030/space, Category 2 = $1,080/space.)
Heading 4100: recurrent taxes on immovable property (AUD).

AU KEPT company model computes NSW Land Tax on land value under heading 4100, not Parking Space Levy
on leviable parking spaces; points() returns [] and extra_points() holds the published FY 2026-27 points.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AU_revenuelevyrates'
URL = 'https://www.revenue.nsw.gov.au/taxes-duties-levies-royalties/parking-space-levy/understanding-parking-space-levy/levy-rates-and-calculations'

RATE_2026_27 = {'cat1': 3120, 'cat2': 1110}
RATE_2025_26 = {'cat1': 3030, 'cat2': 1080}

META = {
    'id': ID,
    'country': 'AU',
    'tax': 'NSW Parking Space Levy',
    'tax_year': '2026-27',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'company',
    'points': True,
    'currency': 'AUD',
    'url': URL,
    'headings': {'4100': 'NSW Parking Space Levy (AUD)'},
    'families': [
        {
            'name': 'nsw_psl_cat1_2026_27',
            'income_key': 'company.profit',
            'case': {'kind': 'company', 'company': {'region': 'NSW'}},
        },
        {
            'name': 'nsw_psl_cat2_2026_27',
            'income_key': 'company.profit',
            'case': {'kind': 'company', 'company': {'region': 'NSW'}},
        },
    ],
    'extra_inputs': {
        'spaces': 'number of leviable parking spaces',
        'category': 'Category 1 or Category 2 parking space levy area',
    },
}


def points():
    return []


def extra_points():
    pts = []
    for cat_num, cat_key in [(1, 'cat1'), (2, 'cat2')]:
        rate = RATE_2026_27[cat_key]
        fam = f'nsw_psl_cat{cat_num}_2026_27'
        for spaces in [1, 5, 10, 50, 100]:
            pts.append(F.pt(
                fam,
                {
                    'kind': 'company',
                    'company': {'region': 'NSW'},
                    'extra': {'category': cat_num, 'spaces': spaces},
                },
                spaces,
                {'4100': spaces * rate},
                [],
                note=f'FY2026-27 Cat {cat_num}: {spaces} spaces @ ${rate}/space',
            ))
    return F.number(pts)


run = F.runner(ID, extra_points)


def snap(x):
    return round(x, 2)
