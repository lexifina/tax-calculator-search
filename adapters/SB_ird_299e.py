"""Solomon Islands — IRD Goods Tax Return Form GT4 (rev. Aug 2025, current 2026)."""
from adapters import _fixed as F

ID = 'SB_ird_299e'
URL = 'https://www.ird.gov.sb/wp-content/uploads/2025/10/Goods-Tax-return-August-2025.pdf'

META = {
    'id': ID,
    'country': 'SB',
    'tax': 'Goods Tax Return (GT4 worksheet lines)',
    'tax_year': 2026,
    'model_year': 2026,
    'kind': 'pdf_table',
    'access': 'table',
    'case_kind': 'supply',
    'points': True,
    'currency': 'SBD',
    'url': URL,
    'headings': {
        '5112': 'Goods Tax per GT4 return worksheet (0% rice, 10% local, 15% imported), SBD',
    },
    'families': [],
    'note': 'IRD Goods Tax Return Form GT4 (revised Aug 2025): worksheet computation lines for rice (0%), local manufactured (10%), and imported goods (15%).',
}


def points():
    pts = []
    for v in [25_000, 100_000]:
        pts.append(F.pt('gt4_rice', {'kind': 'supply', 'category': 'rice', 'valuation': 'wholesale', 'value': v}, v, {'5112': 0.0}, note=f'GT4 rice SBD {v}'))
    for v in [40_000, 100_000, 350_000]:
        pts.append(F.pt('gt4_local_10pct', {'kind': 'supply', 'category': 'local_manufactured', 'valuation': 'wholesale', 'value': v}, v, {'5112': round(v * 0.10, 2)}, note=f'GT4 local 10% SBD {v}'))
    pts.append(F.pt('gt4_local_10pct', {'kind': 'supply', 'category': 'local_manufactured', 'valuation': 'manufacturer_own_use', 'cost_of_production': 50_000, 'excise_duty': 0}, 65_000, {'5112': 6_500.0}, note='GT4 local own use'))
    for v in [60_000, 120_000, 500_000]:
        pts.append(F.pt('gt4_imported_15pct', {'kind': 'supply', 'category': 'imported', 'valuation': 'wholesale', 'value': v}, v, {'5112': round(v * 0.15, 2)}, note=f'GT4 imported 15% SBD {v}'))
    pts.append(F.pt('gt4_imported_15pct', {'kind': 'supply', 'category': 'imported', 'valuation': 'importer_own_use', 'customs_value': 80_000, 'import_duty': 20_000}, 130_000, {'5112': 19_500.0}, note='GT4 imported own use'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
