"""Solomon Islands — IRD Goods Tax Return Instructions (GTI 2, rev. Aug 2025, current 2026)."""
from adapters import _fixed as F

ID = 'SB_ird'
URL = 'https://www.ird.gov.sb/wp-content/uploads/2025/10/Goods-Tax-Return-instructions-August-2025.pdf'

META = {
    'id': ID,
    'country': 'SB',
    'tax': 'Goods Tax (GTI 2 valuation & rates)',
    'tax_year': 2026,
    'model_year': 2026,
    'kind': 'pdf_table',
    'access': 'table',
    'case_kind': 'supply',
    'points': True,
    'currency': 'SBD',
    'url': URL,
    'headings': {
        '5112': 'Goods Tax (0% rice, 10% locally manufactured, 15% imported), SBD',
    },
    'families': [],
    'note': 'IRD Goods Tax Return Instructions GTI 2 (revised Aug 2025): wholesale, retail (-70% markup), and own-use (x1.30) valuation rules.',
}


def points():
    pts = []
    # Rice 0%
    for v in [10_000, 50_000, 200_000]:
        pts.append(F.pt(
            'rice_0pct',
            {'kind': 'supply', 'category': 'rice', 'valuation': 'wholesale', 'value': v},
            v, {'5112': 0.0}, note=f'Rice wholesale SBD {v}',
        ))
    # Locally manufactured 10%
    pts.append(F.pt('local_manufactured_10pct', {'kind': 'supply', 'category': 'local_manufactured', 'valuation': 'wholesale', 'value': 50_000}, 50_000, {'5112': 5_000.0}, note='Local wholesale 50k'))
    pts.append(F.pt('local_manufactured_10pct', {'kind': 'supply', 'category': 'local_manufactured', 'valuation': 'wholesale', 'value': 100_000}, 100_000, {'5112': 10_000.0}, note='Local wholesale 100k'))
    pts.append(F.pt('local_manufactured_10pct', {'kind': 'supply', 'category': 'local_manufactured', 'valuation': 'retail', 'retail_value': 120_000, 'retail_markup': 20_000}, 106_000, {'5112': 10_600.0}, note='Local retail -70% markup'))
    pts.append(F.pt('local_manufactured_10pct', {'kind': 'supply', 'category': 'local_manufactured', 'valuation': 'manufacturer_own_use', 'cost_of_production': 60_000, 'excise_duty': 10_000}, 91_000, {'5112': 9_100.0}, note='Mfr own use (cost+excise)*1.3'))
    pts.append(F.pt('local_manufactured_10pct', {'kind': 'supply', 'category': 'local_manufactured', 'valuation': 'purchase_price', 'value': 80_000}, 80_000, {'5112': 8_000.0}, note='Wholesaler own use local'))
    # Imported 15%
    pts.append(F.pt('imported_15pct', {'kind': 'supply', 'category': 'imported', 'valuation': 'wholesale', 'value': 100_000}, 100_000, {'5112': 15_000.0}, note='Imported wholesale 100k'))
    pts.append(F.pt('imported_15pct', {'kind': 'supply', 'category': 'imported', 'valuation': 'wholesale', 'value': 250_000}, 250_000, {'5112': 37_500.0}, note='Imported wholesale 250k'))
    pts.append(F.pt('imported_15pct', {'kind': 'supply', 'category': 'imported', 'valuation': 'importer_own_use', 'customs_value': 80_000, 'import_duty': 20_000}, 130_000, {'5112': 19_500.0}, note='Importer own use (CV+duty)*1.3'))
    pts.append(F.pt('imported_15pct', {'kind': 'supply', 'category': 'imported', 'valuation': 'purchase_price', 'value': 150_000}, 150_000, {'5112': 22_500.0}, note='Importer direct retail purchase price'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
