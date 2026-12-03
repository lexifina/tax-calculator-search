"""Solomon Islands — IRD Sales Tax Return Instructions (STI 2, rev. Aug 2025, current 2026)."""
from adapters import _fixed as F

ID = 'SB_ird_2fc5'
URL = 'https://www.ird.gov.sb/wp-content/uploads/2025/10/Sales-Tax-Return-instructions-August-2025.pdf'

META = {
    'id': ID,
    'country': 'SB',
    'tax': 'Sales Tax (fuel per-litre, 10% services, fixed per-ticket/unit)',
    'tax_year': 2026,
    'model_year': 2026,
    'kind': 'pdf_table',
    'access': 'table',
    'case_kind': 'supply',
    'points': True,
    'currency': 'SBD',
    'url': URL,
    'headings': {
        '5120': 'Sales Tax (STI 2: $0.10/L fuel, 10% prescribed services, fixed ticket/unit levies), SBD',
    },
    'families': [],
    'note': 'IRD Sales Tax Return Instructions STI 2 (revised Aug 2025): petroleum/diesel $0.10/L, 14 service categories at 10%, air ticket $10, video $2, movie $0.50, casino $5.',
}


def points():
    pts = []
    for svc, qty in [('petroleum', 1_000), ('petroleum', 12_500), ('diesel', 5_000), ('diesel', 20_000)]:
        pts.append(F.pt('fuel_per_litre', {'kind': 'supply', 'service': svc, 'qty': qty}, qty, {'5120': round(qty * 0.10, 2)}, note=f'{svc} {qty}L @ $0.10'))
    for svc, net in [
        ('telecoms', 50_000), ('restaurants', 30_000), ('hairdresser_beauty', 20_000),
        ('vehicle_hire', 45_000), ('professional_services', 100_000), ('real_estate_agency', 80_000),
    ]:
        pts.append(F.pt('ad_valorem_10pct_services', {'kind': 'supply', 'service': svc, 'net': net}, net, {'5120': round(net * 0.10, 2)}, note=f'{svc} 10% of {net}'))
    for svc, qty, rate in [
        ('overseas_air_ticket', 120, 10.0), ('domestic_air_ticket', 85, 10.0),
        ('video_hire', 150, 2.0), ('movie_ticket', 400, 0.50), ('casino_entrance', 60, 5.0),
    ]:
        pts.append(F.pt('fixed_per_service', {'kind': 'supply', 'service': svc, 'qty': qty}, qty, {'5120': round(qty * rate, 2)}, note=f'{svc} {qty} @ ${rate}'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
