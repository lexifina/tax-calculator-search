"""Turkmenistan: Export Customs Duty and Customs Clearance Fee Calculator (TK portal).
Calculator URL: https://customs.gov.tm/tk/tariff-calc/export (saved in raw/TM_customsexport2/page.html).
Fixed-point adapter derived directly from the live calculator's embedded JS `calculate()` logic:
- Currencies: TMT (1.00), USD (3.50), EUR (3.80), AUD (2.54).
- `#customsValue` = productCost * currencyRate1 + transportCost * currencyRate2.
- `#customsDuty` = 0.00 TMT when no specific HS rate/condition matches (`unitRate = -1`, `!checkCondition()`).
- `#customsFees` (0.2% clearance fee) = ((productCost * currencyRate1) / 100) * 0.2 (omits transportCost).
Heading: 5121 (customs clearance fees / export customs charges).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'TM_customsexport2'

META = {
    'id': ID,
    'country': 'TM',
    'tax': 'Turkmenistan export customs duty and 0.2% clearance fee calculator (TK)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'form',
    'case_kind': 'supply',
    'points': True,
    'currency': 'TMT',
    'url': 'https://customs.gov.tm/tk/tariff-calc/export',
    'headings': {
        '5121': 'Export customs clearance fee and duty (TMT)',
    },
    'families': [
        {'name': 'export_no_transport', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other'}},
        {'name': 'export_with_transport', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other'}},
    ],
}

INPUTS = {
    'productCost': 'goods invoice value (TMT / FX * rate)',
    'transportCost': 'freight/transport value to border (TMT / FX * rate)',
    'unit': 'quantity/units (required numeric field)',
}


def _calc_export(product_tmt, transport_tmt):
    customs_value = round(product_tmt + transport_tmt, 2)
    duty = 0.0
    fee = round((product_tmt / 100.0) * 0.2, 2)
    return customs_value, round(duty + fee, 2), duty, fee


def points():
    pts = []
    for prod in [1_000, 10_000, 50_000, 100_000, 500_000]:
        cv, tot, duty, fee = _calc_export(prod, 0)
        pts.append(F.pt(
            'export_no_transport',
            {'kind': 'supply', 'net': cv, 'good': 'other'},
            cv,
            {'5121': tot},
            note=f'export, product={prod} TMT, transport=0, fee={fee}',
        ))

    for prod, transp in [(10_000, 2_000), (50_000, 10_000), (35_000, 7_000), (100_000, 25_000)]:
        cv, tot, duty, fee = _calc_export(prod, transp)
        pts.append(F.pt(
            'export_with_transport',
            {'kind': 'supply', 'net': cv, 'good': 'other'},
            cv,
            {'5121': tot},
            note=f'export, product={prod} TMT, transport={transp} TMT, customsValue={cv}, calc_fee={fee}',
        ))
    return F.number(pts)


run = F.runner(ID, points, raw_name='page.html')
