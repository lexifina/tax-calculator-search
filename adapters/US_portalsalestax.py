"""United States (Connecticut): DMV Motor Vehicle & Vessel Sales Tax Calculator / Rate Schedule (2026).

Source:
  https://portal.ct.gov/dmv/vehicle-services/sales-tax-registrations/sales-tax-calculator
Saved raw page: raw/US_portalsalestax/source.html.

Published Connecticut DMV sales tax rates:
  - Motor vehicle <= $50,000: 6.35%
  - Passenger / combination motor vehicle > $50,000 ($50,000.01 or more): 7.75% on entire selling price
  - Vessels and trailers that transport vessels: 2.99%
  - Extended warranties / service warranties: always 6.35% (never taxed at 7.75%)
  - Exempt motor vehicles (e.g., farm vehicle with permit, qualifying ambulance, qualifying gift): 0.00%
"""
from adapters import _fixed as F

ID = 'US_portalsalestax'
URL = 'https://portal.ct.gov/dmv/vehicle-services/sales-tax-registrations/sales-tax-calculator'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Connecticut DMV Motor Vehicle and Vessel Sales Tax (2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'table',
    'points': True,
    'case_kind': 'supply',
    'currency': 'USD',
    'headings': {'5112': 'Connecticut sales tax on motor vehicles, vessels, and warranties (USD)'},
    'notes': (
        'CT DMV published sales tax rules: 6.35% standard motor vehicles <= $50,000; '
        '7.75% passenger/combination vehicles > $50,000 ($50,000.01+); '
        '2.99% vessels and vessel trailers; 6.35% extended/service warranties; 0% exempt vehicles.'
    ),
}

VEHICLE_AMOUNTS = [1000, 10000, 25000, 50000, 50001, 60000, 100000]
VESSEL_AMOUNTS = [5000, 25000, 100000]
WARRANTY_AMOUNTS = [1000, 3000]
EXEMPT_AMOUNTS = [10000, 50000]


def points():
    pts = []
    for amt in VEHICLE_AMOUNTS:
        rate = 0.0775 if amt > 50000 else 0.0635
        tax = round(amt * rate, 2)
        case = {
            'kind': 'supply',
            'net': amt,
            'good': 'motor_vehicle',
            'export': False,
            'use': 'taxable',
            'extra': {'state': 'CT', 'category': 'passenger_vehicle', 'rate': rate},
        }
        pts.append(F.pt(
            'ct_dmv_motor_vehicle',
            case,
            amt,
            {'5112': tax},
            edges=[50000],
            note=f'CT passenger vehicle ${amt:,}: {rate*100:.2f}% = ${tax:,.2f}',
        ))

    for amt in VESSEL_AMOUNTS:
        rate = 0.0299
        tax = round(amt * rate, 2)
        case = {
            'kind': 'supply',
            'net': amt,
            'good': 'vessel',
            'export': False,
            'use': 'taxable',
            'extra': {'state': 'CT', 'category': 'vessel_or_trailer', 'rate': rate},
        }
        pts.append(F.pt(
            'ct_dmv_vessel',
            case,
            amt,
            {'5112': tax},
            note=f'CT vessel/vessel trailer ${amt:,}: 2.99% = ${tax:,.2f}',
        ))

    for amt in WARRANTY_AMOUNTS:
        rate = 0.0635
        tax = round(amt * rate, 2)
        case = {
            'kind': 'supply',
            'net': amt,
            'good': 'service',
            'export': False,
            'use': 'taxable',
            'extra': {'state': 'CT', 'category': 'extended_warranty', 'rate': rate},
        }
        pts.append(F.pt(
            'ct_dmv_warranty',
            case,
            amt,
            {'5112': tax},
            note=f'CT extended/service warranty ${amt:,}: 6.35% = ${tax:,.2f}',
        ))

    for amt in EXEMPT_AMOUNTS:
        case = {
            'kind': 'supply',
            'net': amt,
            'good': 'motor_vehicle',
            'export': False,
            'use': 'exempt',
            'extra': {'state': 'CT', 'category': 'exempt_vehicle', 'rate': 0.0},
        }
        pts.append(F.pt(
            'ct_dmv_exempt',
            case,
            amt,
            {'5112': 0.0},
            note=f'CT exempt motor vehicle ${amt:,}: 0.00%',
        ))

    return F.number(pts)


run = F.runner(ID, points, raw_name='source.html')
