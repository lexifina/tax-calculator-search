"""Singapore: IRAS Interactive Property Tax Calculators (Route 3 official tables).

Original guide page:
  https://www.iras.gov.sg/taxes/property-tax/other-services/interactive-property-tax-calculators.
Official IRAS pages (cached in raw/SG_irasinteractiv/):
  - property_tax_rates.html: https://www.iras.gov.sg/taxes/property-tax/property-owners/property-tax-rates
    (Last updated 4 November 2026):
    * Owner-occupier residential rates (effective 1 Jan 2025, ongoing in 2026):
      0% <= 12,000; 4% <= 40,000; 6% <= 50,000; 10% <= 75,000; 14% <= 85,000;
      20% <= 100,000; 26% <= 140,000; 32% > 140,000.
    * Non-owner-occupier residential rates (effective 1 Jan 2024, ongoing in 2026):
      12% <= 30,000; 20% <= 45,000; 28% <= 60,000; 36% > 60,000.
    * Commercial and industrial (non-residential): 10% flat of Annual Value.
  - property_tax_reliefs.html: https://www.iras.gov.sg/taxes/property-tax/property-owners/property-tax-reliefs
    (Last updated 24 November 2026):
    * 2026 Property Tax Rebate (1 Jan 2026 to 31 Dec 2026):
      Owner-occupied HDB flat: 15% of 2026 property tax payable;
      Owner-occupied private residential property: 10% of 2026 property tax payable, capped at $500.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'SG_irasinteractiv'

OWNER_OCCUPIED_BRACKETS = [
    (12_000, 0.00),
    (40_000, 0.04),
    (50_000, 0.06),
    (75_000, 0.10),
    (85_000, 0.14),
    (100_000, 0.20),
    (140_000, 0.26),
    (None, 0.32),
]

NON_OWNER_RESIDENTIAL_BRACKETS = [
    (30_000, 0.12),
    (45_000, 0.20),
    (60_000, 0.28),
    (None, 0.36),
]

META = {
    'id': ID,
    'country': 'SG',
    'tax': 'Property tax on residential and non-residential properties (2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'SGD',
    'url': 'https://www.iras.gov.sg/taxes/property-tax/other-services/interactive-property-tax-calculators',
    'headings': {
        '4100': 'Property tax payable (SGD)',
    },
    'families': [
        {'name': 'owner_occupied_hdb', 'income_key': 'ext.assets[0].annualValue', 'case': {'kind': 'household', 'ext': {'assets': [{'kind': 'home', 'annualValue': 0, 'sgPropertyTaxProfile': 'ownerOccupiedHdb'}]}}},
        {'name': 'owner_occupied_private', 'income_key': 'ext.assets[0].annualValue', 'case': {'kind': 'household', 'ext': {'assets': [{'kind': 'home', 'annualValue': 0, 'sgPropertyTaxProfile': 'ownerOccupiedPrivate'}]}}},
        {'name': 'non_owner_residential', 'income_key': 'ext.assets[0].annualValue', 'case': {'kind': 'household', 'ext': {'assets': [{'kind': 'home', 'annualValue': 0, 'sgPropertyTaxProfile': 'nonOwnerResidential'}]}}},
        {'name': 'non_residential', 'income_key': 'ext.assets[0].annualValue', 'case': {'kind': 'household', 'ext': {'assets': [{'kind': 'realEstate', 'annualValue': 0}]}}},
    ],
    'edges': [12_000, 30_000, 40_000, 45_000, 50_000, 60_000, 75_000, 85_000, 100_000, 140_000],
    'secondary_source': {
        'route': 3,
        'url': 'https://www.iras.gov.sg/taxes/property-tax/property-owners/property-tax-rates',
        'snapshot': '2026-11-04 / 2026-11-24',
        'note': 'Official IRAS Property Tax Rates (effective 1 Jan 2025 / 1 Jan 2024, updated 4 Nov 2026) and 2026 Property Tax Rebates (15% OO HDB, 10% capped at $500 OO private, updated 24 Nov 2026).',
    },
}

INPUTS = {
    'annual value (SGD)': 'ext.assets[0].annualValue',
    'property kind': 'ext.assets[0].kind',
    'residential profile': 'ext.assets[0].sgPropertyTaxProfile',
}


def compute_tax(av, fam):
    if fam == 'owner_occupied_hdb':
        gross = F.brackets(av, OWNER_OCCUPIED_BRACKETS)
        rebate = round(gross * 0.15, 2)
        return round(gross - rebate, 2)
    if fam == 'owner_occupied_private':
        gross = F.brackets(av, OWNER_OCCUPIED_BRACKETS)
        rebate = min(500.0, round(gross * 0.10, 2))
        return round(gross - rebate, 2)
    if fam == 'non_owner_residential':
        return round(F.brackets(av, NON_OWNER_RESIDENTIAL_BRACKETS), 2)
    if fam == 'non_residential':
        return round(av * 0.10, 2)
    raise ValueError(f'Unknown family: {fam}')


def points():
    pts = []
    oo_avs = [12_000, 24_000, 36_000, 50_000, 75_000, 84_000, 100_000, 140_000, 200_000]
    oo_edges = [12_000, 40_000, 50_000, 75_000, 85_000, 100_000, 140_000]
    for fam, prof in [('owner_occupied_hdb', 'ownerOccupiedHdb'), ('owner_occupied_private', 'ownerOccupiedPrivate')]:
        for av in oo_avs:
            c = {'kind': 'household', 'ext': {'assets': [{'kind': 'home', 'annualValue': av, 'sgPropertyTaxProfile': prof}]}}
            edges = [av] if av in oo_edges else []
            pts.append(F.pt(fam, c, av, {'4100': compute_tax(av, fam)}, edges))

    no_avs = [18_000, 30_000, 36_000, 45_000, 60_000, 84_000, 120_000]
    no_edges = [30_000, 45_000, 60_000]
    for av in no_avs:
        c = {'kind': 'household', 'ext': {'assets': [{'kind': 'home', 'annualValue': av, 'sgPropertyTaxProfile': 'nonOwnerResidential'}]}}
        edges = [av] if av in no_edges else []
        pts.append(F.pt('non_owner_residential', c, av, {'4100': compute_tax(av, 'non_owner_residential')}, edges))

    nr_avs = [12_000, 30_000, 60_000, 150_000]
    for av in nr_avs:
        c = {'kind': 'household', 'ext': {'assets': [{'kind': 'realEstate', 'annualValue': av}]}}
        pts.append(F.pt('non_residential', c, av, {'4100': compute_tax(av, 'non_residential')}, []))

    return F.number(pts)


run = F.runner(ID, points, raw_name='property_tax_rates.html')
