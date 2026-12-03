"""Washington State Department of Revenue Local Sales & Use Tax Rate Table (Q4 2026).

Source:
  https://dor.wa.gov/taxes-rates/sales-use-tax-rates/local-sales-use-tax/local-sales-use-tax-rate-table
Effective period published on official table:
  Quarter 4 - Effective October 1 through December 31, 2026.

State retail sales/use tax rate: 6.50% (.0650).
Local rates range from 1.20% (.0120) to 4.20% (.0420); combined rates from 7.70% to 10.70%.
"""
from adapters import _fixed as F

ID = 'US_dorlocalsale'
URL = 'https://dor.wa.gov/taxes-rates/sales-use-tax-rates/local-sales-use-tax/local-sales-use-tax-rate-table'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Washington State and Local Sales and Use Tax (Q4 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'table',
    'points': True,
    'case_kind': 'transfer',
    'currency': 'USD',
    'headings': {'5112': 'Washington state and local sales/use tax (USD)'},
    'notes': (
        'Published Q4 2026 (Oct 1 - Dec 31, 2026) WA DOR local sales and use tax rate table: '
        '6.50% state rate plus local rates (1.20%-4.20%, combined 7.70%-10.70%).'
    ),
}

# Verified directly from WA DOR Q4 2026 HTML table (Location code, County, Location, local, state, combined)
JURISDICTIONS = [
    ('2001', 'Klickitat', 'Bingen',                       0.0120, 0.0650, 0.0770),
    ('0100', 'Adams',     'Adams County Unincorp. Areas', 0.0150, 0.0650, 0.0800),
    ('3812', 'Whitman',   'Pullman',                      0.0170, 0.0650, 0.0820),
    ('1401', 'Grays Harbor', 'Aberdeen',                  0.0258, 0.0650, 0.0908),
    ('3210', 'Spokane',   'Spokane (City)',               0.0260, 0.0650, 0.0910),
    ('3701', 'Whatcom',   'Bellingham',                   0.0270, 0.0650, 0.0920),
    ('3403', 'Thurston',  'Olympia',                      0.0350, 0.0650, 0.1000),
    ('1704', 'King',      'Bellevue',                     0.0380, 0.0650, 0.1030),
    ('1702', 'King',      'Auburn in King County',        0.0400, 0.0650, 0.1050),
    ('3104', 'Snohomish', 'Edmonds',                      0.0420, 0.0650, 0.1070),
]


def points():
    pts = []
    amounts = [100, 1_000, 10_000]
    for code, county, loc, local_r, state_r, comb_r in JURISDICTIONS:
        for amt in amounts:
            tax = round(amt * comb_r, 2)
            case = {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'other',
                'price': amt,
                'region': 'WA',
                'date': '2026-10-01',
                'record': {
                    'id': 'p1',
                    'salesTaxState': 'WA',
                    'localRateBp': int(round(local_r * 10000)),
                    'exemption': '',
                    'usOrdinaryTaxableRetail': True,
                },
            }
            pts.append(F.pt(
                'wa_sales_use_tax',
                case,
                amt,
                {'5112': tax},
                note=f'{loc} ({code}, {county}): {comb_r*100:.2f}% (state {state_r*100:.2f}% + local {local_r*100:.2f}%)',
            ))
    return F.number(pts)


run = F.runner(ID, points, raw_name='wa_local_sales_use_q4_2026.html')
