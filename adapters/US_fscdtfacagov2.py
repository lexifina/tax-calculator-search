"""US (California): CDTFA Special Taxes and Fees 2026 excise rates (fixed-point adapter).

Official source: https://www.cdtfa.ca.gov/taxes-and-fees/tax-rates-stfd.htm
Saved in raw/US_fscdtfacagov2/page3.html (rates effective in 2026, incl. July 1, 2026 tobacco/cigarette rates).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_fscdtfacagov2'
URL = 'https://www.cdtfa.ca.gov/taxes-and-fees/tax-rates-stfd.htm'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'California special taxes and excise duties',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'supply',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {'5121:@state': 'California state excise tax (USD)'},
    'families': [
        {'name': 'ca_excise', 'income_key': 'net', 'case': {'kind': 'supply', 'export': False, 'use': 'taxable'}},
    ],
    'note': 'CDTFA 2026 special taxes: tobacco 51.08% (Jul 1, 2026), CECET e-cig 12.5%, CFET firearms 11%, cannabis 15%, cigarettes $2.87/pack20, alcohol per wine gallon.',
}


def points():
    pts = []
    for slug, good, rate, desc in [
        ('tobacco_wholesale', 'tobacco', 0.5108, 'Tobacco products 51.08% wholesale (eff Jul 1, 2026)'),
        ('ecig_cecet', 'ecigarette', 0.125, 'CECET e-cigarette 12.5% retail'),
        ('firearms_cfet', 'firearms', 0.11, 'CFET firearms/ammunition 11% retail gross receipts'),
        ('cannabis', 'cannabis', 0.15, 'Cannabis excise 15% gross receipts (AB 564, eff Oct 1, 2025)'),
    ]:
        for amt in [100, 1000, 10000]:
            case = {
                'kind': 'supply',
                'net': amt,
                'good': good,
                'export': False,
                'use': 'taxable',
                'extra': {'state': 'CA', 'region': 'CA', 'excise_category': slug},
            }
            pts.append(F.pt(slug, case, amt, {'5121:@state': round(amt * rate, 2)}, note=f'{desc} on ${amt}'))

    for slug, good, unit, rate_per_unit, qtys, desc in [
        ('cigarettes_pack20', 'cigarettes', 'pack20', 2.87, [1, 10, 100], 'Cigarettes $0.1435/cig ($2.87/pack of 20)'),
        ('spirits_le100', 'spirits', 'wine_gallon', 3.30, [1, 10, 100], 'Distilled spirits <=100 proof $3.30/gal'),
        ('spirits_gt100', 'spirits_high_proof', 'wine_gallon', 6.60, [1, 10], 'Distilled spirits >100 proof $6.60/gal'),
        ('beer', 'beer', 'wine_gallon', 0.20, [10, 100], 'Beer $0.20/gal'),
        ('wine', 'wine', 'wine_gallon', 0.20, [10, 100], 'Wine $0.20/gal'),
        ('sparkling_wine', 'sparkling_wine', 'wine_gallon', 0.30, [10, 100], 'Champagne/sparkling wine $0.30/gal'),
    ]:
        for q in qtys:
            case = {
                'kind': 'supply',
                'net': q * 10,
                'good': good,
                'export': False,
                'use': 'taxable',
                'extra': {'state': 'CA', 'region': 'CA', 'quantity': q, 'unit': unit},
            }
            pts.append(F.pt(slug, case, q * 10, {'5121:@state': round(q * rate_per_unit, 2)}, note=f'{desc} x {q} {unit}'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='page3.html')
