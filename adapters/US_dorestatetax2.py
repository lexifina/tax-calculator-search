"""Washington State Department of Revenue Estate Tax Tables (Table W, 2026/2027).

Source: https://dor.wa.gov/taxes-rates/other-taxes/estate-tax-tables
Published rates and applicable exclusion amounts (fetched 2026):
  - Dates of death 1/1/2026 to 6/30/2026:
      Applicable exclusion amount: $3,076,000
      Table W (7/1/2025 to 6/30/2026):
        $0 - $1M: 10%
        $1M - $2M: $100,000 + 15% over $1M
        $2M - $3M: $250,000 + 17% over $2M
        $3M - $4M: $420,000 + 19% over $3M
        $4M - $6M: $610,000 + 23% over $4M
        $6M - $7M: $1,070,000 + 26% over $6M
        $7M - $9M: $1,330,000 + 30% over $7M
        $9M+:      $1,930,000 + 35% over $9M
  - Dates of death 7/1/2026 to 12/31/2026 (and 2027 and after):
      Applicable exclusion amount: $3,000,000
      Table W (7/1/2026 and after):
        $0 - $1M: 10.0%
        $1M - $2M: $100,000 + 14.0% over $1M
        $2M - $3M: $240,000 + 15.0% over $2M
        $3M - $4M: $390,000 + 16.0% over $3M
        $4M - $6M: $550,000 + 18.0% over $4M
        $6M - $7M: $910,000 + 19.0% over $6M
        $7M - $9M: $1,100,000 + 19.5% over $7M
        $9M+:      $1,490,000 + 20.0% over $9M
"""
from adapters import _fixed as F

ID = 'US_dorestatetax2'
URL = 'https://dor.wa.gov/taxes-rates/other-taxes/estate-tax-tables'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Washington Estate Tax (Table W, 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'fixed-point',
    'points': True,
    'case_kind': 'transfer',
    'currency': 'USD',
    'headings': {'4300': 'Washington estate tax (Table W, USD)'},
    'notes': (
        'Washington DOR Table W for 2026: H1 (1/1/2026-6/30/2026) exclusion $3,076,000 with '
        '10%-35% brackets; H2 (7/1/2026-12/31/2026 and 2027+) exclusion $3,000,000 with 10%-20% brackets.'
    ),
}

# (lower_taxable, base_tax, marginal_rate)
TABLE_H1_2026 = [
    (0,          0.0,       0.10),
    (1_000_000,  100_000.0, 0.15),
    (2_000_000,  250_000.0, 0.17),
    (3_000_000,  420_000.0, 0.19),
    (4_000_000,  610_000.0, 0.23),
    (6_000_000,  1_070_000.0, 0.26),
    (7_000_000,  1_330_000.0, 0.30),
    (9_000_000,  1_930_000.0, 0.35),
]

TABLE_H2_2026 = [
    (0,          0.0,       0.10),
    (1_000_000,  100_000.0, 0.14),
    (2_000_000,  240_000.0, 0.15),
    (3_000_000,  390_000.0, 0.16),
    (4_000_000,  550_000.0, 0.18),
    (6_000_000,  910_000.0, 0.19),
    (7_000_000,  1_100_000.0, 0.195),
    (9_000_000,  1_490_000.0, 0.20),
]


def _wa_estate_tax(gross_estate: float, exclusion: float, table) -> float:
    taxable = gross_estate - exclusion
    if taxable <= 0:
        return 0.0
    base_lo, base_tax, rate = table[0]
    for lo, bt, r in table:
        if taxable > lo:
            base_lo, base_tax, rate = lo, bt, r
    return round(base_tax + (taxable - base_lo) * rate, 2)


def points():
    pts = []
    regimes = [
        ('wa_estate_h1_2026', 3_076_000, TABLE_H1_2026, '2026-01-01 to 2026-06-30'),
        ('wa_estate_h2_2026', 3_000_000, TABLE_H2_2026, '2026-07-01 to 2026-12-31'),
    ]
    amts = [
        2_000_000, 3_000_000, 3_076_000, 3_500_000,
        4_000_000, 5_000_000, 6_000_000, 7_000_000,
        8_000_000, 9_500_000, 11_000_000, 13_000_000, 15_000_000,
    ]
    for fam, excl, tbl, period in regimes:
        edges = [excl + lo for lo, _, _ in tbl]
        for a in amts:
            case = {
                'kind': 'transfer',
                'transfer': 'inheritance',
                'relationship': 'unrelated',
                'amount': a,
                'usState': 'WA',
                'extra': {'period': period, 'exclusion': excl},
            }
            pts.append(F.pt(fam, case, a, {'4300': _wa_estate_tax(a, excl, tbl)}, edges, note=period))
    return F.number(pts)


run = F.runner(ID, points, raw_name='wa_estate_tax_tables_2026.html')
