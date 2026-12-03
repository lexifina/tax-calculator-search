"""United States (Wisconsin): Department of Revenue Use Tax Calculator Worksheet SU-102 (Current / 2026).

Source:
  https://www.revenue.wi.gov/DORForms/su-102.xlsx (Form SU-102, R. 04-25, current live download).
Saved raw workbook: raw/US_revenuesu102xls/source.xlsx.

Rates verified from sheet 'Rates' (sheet3.xml) and 'Worksheet':
  - State use tax rate: 5.0% (0.05)
  - Waukesha County / Winnebago County (no county tax): 0.0% local -> 5.0% combined
  - Standard WI counties (other 69 counties, e.g., Dane, Brown, Adams): 0.5% county -> 5.5% combined
  - Milwaukee County (outside City of Milwaukee): 0.9% county -> 5.9% combined
  - City of Milwaukee (in Milwaukee County): 0.9% county + 2.0% city -> 7.9% combined
"""
from adapters import _fixed as F

ID = 'US_revenuesu102xls'
URL = 'https://www.revenue.wi.gov/DORForms/su-102.xlsx'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Wisconsin State, County, and City Use Tax Calculator (Form SU-102, 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'xlsx',
    'points': True,
    'case_kind': 'supply',
    'currency': 'USD',
    'headings': {'5112': 'Wisconsin state, county, and city use tax (USD)'},
    'notes': (
        'WI DOR Form SU-102 (R. 04-25, current 2026 download): '
        '5.0% state rate; +0.0% Waukesha/Winnebago (5.0%); +0.5% standard counties e.g. Dane/Brown (5.5%); '
        '+0.9% Milwaukee County outside City of Milwaukee (5.9%); +0.9% county + 2.0% City of Milwaukee (7.9%).'
    ),
}

JURISDICTIONS = [
    ('Waukesha',  'Waukesha County (other)',       0.050, 0.000, 0.000, 0.050),
    ('Winnebago', 'Winnebago County (other)',      0.050, 0.000, 0.000, 0.050),
    ('Dane',      'Dane County (Madison)',         0.050, 0.005, 0.000, 0.055),
    ('Brown',     'Brown County (Green Bay)',      0.050, 0.005, 0.000, 0.055),
    ('Milwaukee', 'Milwaukee County (non-city)',   0.050, 0.009, 0.000, 0.059),
    ('Milwaukee', 'City of Milwaukee',             0.050, 0.009, 0.020, 0.079),
]


def points():
    pts = []
    amounts = [100, 1000, 10000, 50000]
    for county, loc, state_r, county_r, city_r, comb_r in JURISDICTIONS:
        for amt in amounts:
            tax = round(amt * comb_r, 2)
            case = {
                'kind': 'supply',
                'net': amt,
                'good': 'other',
                'export': False,
                'use': 'taxable',
                'extra': {
                    'state': 'WI',
                    'county': county,
                    'location': loc,
                    'state_rate': state_r,
                    'county_rate': county_r,
                    'city_rate': city_r,
                    'combined_rate': comb_r,
                },
            }
            pts.append(F.pt(
                'wi_use_tax',
                case,
                amt,
                {'5112': tax},
                note=f'WI {loc}: {comb_r*100:.1f}% (state {state_r*100:.1f}% + county {county_r*100:.1f}% + city {city_r*100:.1f}%)',
            ))
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.xlsx')
