"""Timor-Leste: Autoridade Tributaria Timor-Leste (ATTL), Withholding Tax Schedule.
URL: https://attl.gov.tl/withholding-tax/
Fixed-point adapter. Source saved once: raw/TL_flattlgovtl1/source.txt.

Published resident & PE withholding tax rates (Taxes and Duties Act):
  - Rent from land and buildings: 10% (final tax when individual recipient self-withholds)
  - Royalties: 10% (extra_points: not in household model inputs)
  - Prizes and lotteries: 10% (extra_points)
  - Construction and building activities: 2% (extra_points)
  - Construction consulting services: 4% (extra_points)
  - Air or sea transportation services: 2.64% (extra_points)
  - Mining and mining support services: 4.5% (extra_points)
  - Non-residents without PE in Timor-Leste: 10% (extra_points)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'TL_flattlgovtl1'
META = {
    'id': ID,
    'country': 'TL',
    'tax': 'Withholding Tax',
    'tax_year': '2025',
    'model_year': 2025,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': 'https://attl.gov.tl/withholding-tax/',
    'headings': {'1100:incomeTax': 'Rental withholding tax (10%)'},
    'extra_inputs': ['royalties', 'prizesLotteries', 'constructionActivity', 'constructionConsulting', 'airSeaTransport', 'miningSupport', 'nonResidentNoPE'],
    'families': [
        {'name': 'rent_wht_10pct', 'income_key': 'rentalIncome', 'case': {'kind': 'household', 'wages': 0, 'resident': True}},
    ],
    'note': 'ATTL withholding tax schedule: 10% final WHT on rent from land/buildings (household rentalIncome); non-employment categories in extra_points().'
}
INPUTS = {'rent from land and buildings': 'household.rentalIncome'}

RENTS = [2_000, 5_000, 6_000, 10_000, 25_000, 50_000, 100_000]


def points():
    pts = []
    for r in RENTS:
        pts.append(F.pt(
            'rent_wht_10pct',
            {'kind': 'household', 'wages': 0, 'resident': True, 'household': {'rentalIncome': r}},
            r,
            {'1100:incomeTax': round(r * 0.10, 2)},
            note=f'ATTL 10% WHT on gross rental income USD {r}'
        ))
    return F.number(pts)


def extra_points():
    return [
        F.pt('wht_royalties', {'kind': 'household', 'wages': 0, 'extra': {'royalties': 10_000}}, 10_000, {'1100:incomeTax': 1_000.0}, note='Royalties 10%'),
        F.pt('wht_prizes', {'kind': 'household', 'wages': 0, 'extra': {'prizesLotteries': 10_000}}, 10_000, {'1100:incomeTax': 1_000.0}, note='Prizes and lotteries 10%'),
        F.pt('wht_construction', {'kind': 'household', 'wages': 0, 'extra': {'constructionActivity': 100_000}}, 100_000, {'1100:incomeTax': 2_000.0}, note='Construction and building activities 2%'),
        F.pt('wht_consulting', {'kind': 'household', 'wages': 0, 'extra': {'constructionConsulting': 50_000}}, 50_000, {'1100:incomeTax': 2_000.0}, note='Construction consulting 4%'),
        F.pt('wht_transport', {'kind': 'household', 'wages': 0, 'extra': {'airSeaTransport': 100_000}}, 100_000, {'1100:incomeTax': 2_640.0}, note='Air or sea transportation 2.64%'),
        F.pt('wht_mining', {'kind': 'household', 'wages': 0, 'extra': {'miningSupport': 100_000}}, 100_000, {'1100:incomeTax': 4_500.0}, note='Mining and mining support services 4.5%'),
        F.pt('wht_nonresident_no_pe', {'kind': 'household', 'wages': 0, 'resident': False, 'extra': {'nonResidentNoPE': 10_000}}, 10_000, {'1100:incomeTax': 1_000.0}, note='Non-resident without PE 10%'),
    ]


run = F.runner(ID, points)
