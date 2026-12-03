"""Greece — e-EFKA employed pensioners (lawyers & engineers) resource, 2026 (Circular 4/2026)."""
from adapters import _fixed as F

ID = 'GR_eefka'
URL = 'https://www.e-efka.gov.gr/sites/default/files/2026-01/%CE%95%CE%93%CE%9A%CE%A5%CE%9A%CE%9B%CE%99%CE%9F%CE%A3%204%20_%20%CE%91%CE%9D%CE%91%CE%A0%CE%A1%CE%9F%CE%A3%CE%91%CE%A1%CE%9C%CE%9F%CE%93%CE%97%20%CE%91%CE%9D%CE%A9%CE%A4%CE%91%CE%A4%CE%9F%CE%A5%20%CE%9F%CE%A1%CE%99%CE%9F%CE%A5%20%CE%9A%CE%91%CE%99%20%CE%91%CE%A3%CE%A6%CE%91%CE%9B%CE%99%CE%A3%CE%A4%CE%99%CE%9A%CE%A9%CE%9D%20%CE%9A%CE%91%CE%A4%CE%97%CE%93%CE%9F%CE%A1%CE%99%CE%A9%CE%9D%20%CE%91%CE%A0%CE%9F%201.1.2026%20%28%CE%A8%CE%9C6%CE%9146%CE%9C%CE%91%CE%A0%CE%A3-%CE%9A%CE%A4%CE%A5%29.pdf'

META = {
    'id': ID,
    'country': 'GR',
    'tax': 'e-EFKA employed pensioners auxiliary resource (40% of chosen category)',
    'tax_year': 2026,
    'model_year': 2026,
    'kind': 'pdf_table',
    'access': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'EUR',
    'url': URL,
    'headings': {
        '2100': 'Employed pensioner resource (40% of auxiliary insurance category), EUR',
    },
    'families': [],
    'note': 'e-EFKA Circular 4/2026 (30.01.2026), effective 01.01.2026: Cat 1 = 18.63, Cat 2 = 22.45, Cat 3 = 26.75 EUR/month.',
}

_TABLE = [(1, 46.57, 18.63), (2, 56.13, 22.45), (3, 66.88, 26.75)]


def points():
    pts = []
    for cat, base, monthly in _TABLE:
        pts.append(F.pt(
            'monthly_resource',
            {'kind': 'household', 'category': cat, 'months': 1, 'base_aux': base},
            base,
            {'2100': monthly},
            note=f'Cat {cat} monthly (1 mo)',
        ))
        pts.append(F.pt(
            'partial_year_resource',
            {'kind': 'household', 'category': cat, 'months': 6, 'base_aux': base},
            round(base * 6, 2),
            {'2100': round(monthly * 6, 2)},
            note=f'Cat {cat} 6 months',
        ))
        pts.append(F.pt(
            'annual_resource',
            {'kind': 'household', 'category': cat, 'months': 12, 'base_aux': base},
            round(base * 12, 2),
            {'2100': round(monthly * 12, 2)},
            note=f'Cat {cat} annual (12 mo)',
        ))
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
