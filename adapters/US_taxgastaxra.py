"""US (North Dakota): Gas Tax Rate Table (Gross Production Tax on Gas).

Official rate table: https://www.tax.nd.gov/gas-tax-rate-table
Official statute: North Dakota Century Code (NDCC) s. 57-51-02.2.
Saved source: raw/US_taxgastaxra/page.html (source.txt).
Heading 5121: excise tax (severance / gross production tax on gas, USD).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_taxgastaxra'
URL = 'https://www.tax.nd.gov/gas-tax-rate-table'

# Official ND Office of State Tax Commissioner published rates per MCF:
RATE_FY2025_26 = 0.0555  # 7/2025 - 6/2026
RATE_FY2026_27 = 0.0655  # 7/2026 - 6/2027

META = {
    'id': ID,
    'country': 'US',
    'tax': 'North Dakota Gross Production Tax on Gas',
    'tax_year': '2026-27',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'company',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {'5121:@state': 'North Dakota Gross Production Tax on Gas (USD)'},
    'families': [
        {
            'name': 'nd_gas_tax_fy2026',
            'income_key': 'company.profit',
            'case': {'kind': 'company', 'company': {'region': 'ND'}},
        },
    ],
    'extra_inputs': {
        'mcf': 'taxable gas production in MCF (thousand cubic feet)',
        'period': 'fiscal year period (7/2025-6/2026 or 7/2026-6/2027)',
    },
}


def points():
    pts = []
    for period, rate in [('7/2025-6/2026', RATE_FY2025_26), ('7/2026-6/2027', RATE_FY2026_27)]:
        fam = 'nd_gas_tax_fy2026' if period == '7/2025-6/2026' else 'nd_gas_tax_fy2027'
        for mcf in [1000, 10000, 100000, 1000000]:
            tax = round(mcf * rate, 2)
            pts.append(F.pt(
                fam,
                {'kind': 'company', 'company': {'region': 'ND', 'mcf': mcf, 'period': period}},
                mcf,
                {'5121:@state': tax},
                [],
                note=f'{mcf} MCF @ ${rate:.4f}/MCF ({period})',
            ))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return F.snap_points(META, points(), [])
