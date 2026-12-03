"""New Zealand: Inland Revenue Depreciation Rate Finder and Calculator (Route 3 held 2026 statute).
Original calculator: https://myir.ird.govt.nz/tools/?LINK=clcdcr.
Official 2026 statutory source (held locally):
  - File: held copy nz_ita2007_sch_wb20260719.html (not in this repository)
  - SHA-256: 91b1cda0bc19a40406af72fed666e3f449f365642cbf7127fda1c611af13f49b
  - Source: New Zealand Parliamentary Counsel Office (legislation.govt.nz),
    Income Tax Act 2007 (Version as at 10 July 2026), Schedule 11:
    "New banded rates of depreciation (ss EE 27, EE 28) — Other assets (excluding fixed life
    intangible property, excluded depreciable property, and buildings)".
Fixed-point adapter: NzTax/Model.lean does not model business depreciable property deductions.
Thus points() is empty and extra_points() encodes all 14 statutory Schedule 11 Other-asset
diminishing-value (DV) and straight-line (SL) banded depreciation rates and resulting full-year
(12/12 months) Year 1 DV, Year 1 SL, and Year 2 DV depreciation deductions on a NZD 10,000 asset.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'NZ_myirtools3'

# Income Tax Act 2007, Schedule 11 (ss EE 27, EE 28) — Other assets (Column 1 DV %, Column 2 SL %)
SCH11_OTHER_ASSETS = {
    100: 100.0,
    67: 67.0,
    50: 40.0,
    40: 30.0,
    30: 21.0,
    25: 17.5,
    20: 13.5,
    16: 10.5,
    13: 8.5,
    10: 7.0,
    8: 6.0,
    6: 4.0,
    4: 3.0,
    2: 1.5,
}

META = {
    'id': ID,
    'country': 'NZ',
    'tax': 'Depreciation rate finder and calculator (ITA 2007 Schedule 11)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'official-tables',
    'case_kind': 'individual',
    'points': True,
    'currency': 'NZD',
    'url': 'https://myir.ird.govt.nz/tools/?LINK=clcdcr',
    'headings': {
        'dv_rate_pct': 'Schedule 11 Column 1 diminishing value depreciation rate (%)',
        'sl_rate_pct': 'Schedule 11 Column 2 straight-line depreciation rate (%)',
        'dv_year1_depreciation': 'Year 1 diminishing value depreciation deduction (12/12 months, NZD)',
        'sl_year1_depreciation': 'Year 1 straight-line depreciation deduction (12/12 months, NZD)',
        'dv_year2_depreciation': 'Year 2 diminishing value depreciation on adjusted tax value (12/12 months, NZD)',
    },
    'families': [
        {'name': 'depreciable_other_asset', 'income_key': 'businessIncome', 'case': {'age': 45, 'married': False, 'children': []}},
    ],
    'extra_inputs': {
        'asset_cost': 'Depreciable other-asset cost (NZD)',
        'dv_band_pct': 'Schedule 11 Column 1 diminishing value rate band (%)',
        'months_owned': 'Months asset owned and used in income year (1-12)',
    },
    'secondary_source': {
        'route': 3,
        'url': 'https://www.legislation.govt.nz/act/public/2007/97/en/latest/parts/DLM1523173/#DLM1523342',
        'held_copy': 'held copy nz_ita2007_sch_wb20260719.html (not in this repository)',
        'sha256': '91b1cda0bc19a40406af72fed666e3f449f365642cbf7127fda1c611af13f49b',
        'snapshot': '2026-07-10',
        'note': 'Held NZ Income Tax Act 2007 (Version as at 10 July 2026) Schedule 11 (ss EE 27, EE 28) New banded rates of depreciation for Other assets (14 statutory DV/SL bands).',
    },
}

INPUTS = {
    'asset_cost': 'extra.asset_cost',
    'dv_band_pct': 'extra.dv_band_pct',
    'months_owned': 'extra.months_owned',
}


def compute_depreciation(asset_cost, dv_band_pct, months_owned=12):
    cost = float(asset_cost)
    dv_pct = int(dv_band_pct)
    if dv_pct not in SCH11_OTHER_ASSETS:
        raise ValueError(f'Unknown Schedule 11 DV band: {dv_pct}')
    sl_pct = SCH11_OTHER_ASSETS[dv_pct]
    frac = float(months_owned) / 12.0
    dv_y1 = round(cost * (dv_pct / 100.0) * frac, 2)
    sl_y1 = round(cost * (sl_pct / 100.0) * frac, 2)
    atv_y2 = max(0.0, cost - dv_y1)
    dv_y2 = round(atv_y2 * (dv_pct / 100.0) * frac, 2)
    return {
        'dv_rate_pct': float(dv_pct),
        'sl_rate_pct': float(sl_pct),
        'dv_year1_depreciation': dv_y1,
        'sl_year1_depreciation': sl_y1,
        'dv_year2_depreciation': dv_y2,
    }


def points():
    # NzTax/Model.lean does not model business asset depreciation deductions.
    return []


def extra_points():
    pts = []
    cost = 10000.0
    for dv_pct in (100, 67, 50, 40, 30, 25, 20, 16, 13, 10, 8, 6, 4, 2):
        res = compute_depreciation(cost, dv_pct, 12)
        c = {
            'age': 45,
            'married': False,
            'children': [],
            'businessIncome': 100000.0,
            'extra': {
                'asset_cost': cost,
                'dv_band_pct': dv_pct,
                'months_owned': 12,
            },
        }
        pts.append((c, res))
    return pts


def run(case):
    ex = case.get('extra') or {}
    return compute_depreciation(
        ex.get('asset_cost', 10000.0),
        ex.get('dv_band_pct', 20),
        ex.get('months_owned', 12),
    )


def sweep_cases():
    return F.sweep_cases(points, extra_points)
