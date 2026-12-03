"""US (California): City & County Sales & Use Tax Rates, effective October 1, 2026 (fixed-point adapter).

Official source: https://www.cdtfa.ca.gov/taxes-and-fees/rates.aspx
Saved in raw/US_fscdtfacagov0/page2.html (548 city/county rows, effective October 1, 2026).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_fscdtfacagov0'
URL = 'https://www.cdtfa.ca.gov/taxes-and-fees/rates.aspx'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'California sales and use tax (city & county rates)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'supply',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {'5112': 'California state and local sales and use tax (USD)'},
    'families': [
        {'name': 'ca_los_angeles', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other', 'export': False, 'use': 'taxable'}},
    ],
    'extra_inputs': {'city': 'California city and county jurisdiction for local sales & use tax rate'},
    'note': 'CDTFA California City & County Sales & Use Tax Rates effective Oct 1, 2026 (Los Angeles 10.250% swept; 14 other major CA cities in extra_points).',
}

LA_AMOUNTS = [100, 500, 1000, 5000, 10000]

OTHER_RATES = [
    ('san_francisco', 'San Francisco', 'San Francisco', 0.08625),
    ('san_diego', 'San Diego', 'San Diego', 0.07750),
    ('san_jose', 'San Jose', 'Santa Clara', 0.10000),
    ('sacramento', 'Sacramento', 'Sacramento', 0.08750),
    ('oakland', 'Oakland', 'Alameda', 0.10750),
    ('fresno', 'Fresno', 'Fresno', 0.08350),
    ('anaheim', 'Anaheim', 'Orange', 0.07750),
    ('irvine', 'Irvine', 'Orange', 0.07750),
    ('bakersfield', 'Bakersfield', 'Kern', 0.08250),
    ('long_beach', 'Long Beach', 'Los Angeles', 0.11000),
    ('santa_monica', 'Santa Monica', 'Los Angeles', 0.11250),
    ('beverly_hills', 'Beverly Hills', 'Los Angeles', 0.10250),
    ('culver_city', 'Culver City', 'Los Angeles', 0.11250),
    ('alameda', 'Alameda', 'Alameda', 0.10750),
]
OTHER_AMOUNTS = [100, 1000, 10000]


def points():
    pts = []
    for amt in LA_AMOUNTS:
        tax = round(amt * 0.10250, 2)
        case = {'kind': 'supply', 'net': amt, 'good': 'other', 'export': False, 'use': 'taxable'}
        pts.append(F.pt('ca_los_angeles', case, amt, {'5112': tax},
                        note=f'CDTFA Oct 1, 2026 Los Angeles (Los Angeles Co.) 10.250% on ${amt}'))
    return F.number(pts)


def extra_points():
    pts = []
    for slug, city, county, rate in OTHER_RATES:
        for amt in OTHER_AMOUNTS:
            tax = round(amt * rate, 2)
            case = {
                'kind': 'supply', 'net': amt, 'good': 'other', 'export': False, 'use': 'taxable',
                'extra': {'state': 'CA', 'city': city, 'county': county},
            }
            pts.append(F.pt(f'ca_{slug}', case, amt, {'5112': tax},
                            note=f'CDTFA Oct 1, 2026 {city} ({county} Co.) {rate*100:.3f}% on ${amt}'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='page2.html')
