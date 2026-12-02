"""Turkmenistan: Import Customs Duty and Customs Clearance Fee Calculator (TK portal).
Calculator URL: https://customs.gov.tm/tk/tariff-calc/import (saved in raw/TM_customsimport2/source.txt).
Fixed-point adapter derived directly from the live calculator's embedded JS `calculate()` logic:
- Currencies: TMT (1.00), USD (3.50), EUR (3.80), AUD (2.54).
- `#customsValue` = productCost * currencyRate1 + transportCost * currencyRate2.
- `#customsFees` (0.2% clearance fee) = ((productCost * currencyRate1) / 100) * 0.2 (omits transportCost).
- `#customsDuty`:
  - Legal entity (`#legal`) with no specific HS rate selected: 0.00 TMT.
  - Individual (`#private`) with no specific HS rate selected: ((productCost * currencyRate1) / 100) * 2 (2% of productCost only, omits transportCost).
Heading: 5121 (import customs duties & clearance fees).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'TM_customsimport2'

META = {
    'id': ID,
    'country': 'TM',
    'tax': 'Turkmenistan import customs duty and 0.2% clearance fee calculator (TK)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'form',
    'case_kind': 'supply',
    'points': True,
    'currency': 'TMT',
    'url': 'https://customs.gov.tm/tk/tariff-calc/import',
    'headings': {
        '5121': 'Import customs duty and 0.2% customs clearance fee (TMT)',
    },
    'families': [
        {'name': 'legal_import_no_transport', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other'}},
        {'name': 'legal_import_with_transport', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other'}},
        {'name': 'private_import_no_transport', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other'}},
        {'name': 'private_import_with_transport', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other'}},
    ],
}

INPUTS = {
    'productCost': 'goods invoice value (TMT / FX * rate)',
    'transportCost': 'freight/transport value to border (TMT / FX * rate)',
    'entityType': 'legal (#legal) vs individual (#private)',
}


def _calc_import(product_tmt, transport_tmt, private=False):
    customs_value = round(product_tmt + transport_tmt, 2)
    duty = round((product_tmt / 100.0) * 2.0, 2) if private else 0.0
    fee = round((product_tmt / 100.0) * 0.2, 2)
    return customs_value, round(duty + fee, 2), duty, fee


def points():
    pts = []
    # 1. Legal entity, no transport cost (productCost = customsValue)
    for prod in [1_000, 10_000, 50_000, 100_000, 500_000]:
        cv, tot, duty, fee = _calc_import(prod, 0, private=False)
        pts.append(F.pt(
            'legal_import_no_transport',
            {'kind': 'supply', 'net': cv, 'good': 'other'},
            cv,
            {'5121': tot},
            note=f'legal, product={prod} TMT, transport=0, fee={fee}',
        ))

    # 2. Legal entity, with transport cost (product + transport = customsValue)
    for prod, transp in [(10_000, 2_000), (50_000, 10_000), (35_000, 7_000), (100_000, 25_000)]:
        cv, tot, duty, fee = _calc_import(prod, transp, private=False)
        pts.append(F.pt(
            'legal_import_with_transport',
            {'kind': 'supply', 'net': cv, 'good': 'other'},
            cv,
            {'5121': tot},
            note=f'legal, product={prod} TMT, transport={transp} TMT, customsValue={cv}, calc_fee={fee}',
        ))

    # 3. Private individual, no transport cost (2% duty + 0.2% fee)
    for prod in [5_000, 10_000, 50_000, 100_000]:
        cv, tot, duty, fee = _calc_import(prod, 0, private=True)
        pts.append(F.pt(
            'private_import_no_transport',
            {'kind': 'supply', 'net': cv, 'good': 'other'},
            cv,
            {'5121': tot},
            note=f'private, product={prod} TMT, transport=0, duty={duty}, fee={fee}',
        ))

    # 4. Private individual, with transport cost
    for prod, transp in [(10_000, 2_000), (50_000, 10_000), (100_000, 20_000)]:
        cv, tot, duty, fee = _calc_import(prod, transp, private=True)
        pts.append(F.pt(
            'private_import_with_transport',
            {'kind': 'supply', 'net': cv, 'good': 'other'},
            cv,
            {'5121': tot},
            note=f'private, product={prod} TMT, transport={transp} TMT, duty={duty}, fee={fee}',
        ))
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
