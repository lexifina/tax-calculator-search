"""Singapore: IRAS Basic Corporate Income Tax Calculator (Form C) — Year of Assessment 2026.
Landing page: https://www.iras.gov.sg/taxes/corporate-income-tax/form-c-s-form-c-s-(lite)-form-c-filing/preparing-a-tax-computation
Workbook URL: https://www.iras.gov.sg/docs/default-source/uploadedfiles/xls/btc-2026-form-c.xlsm?sfvrsn=d0919dfa_11
Source saved once to raw/SG_iraspreparing/btc-2026-form-c.xlsm (SHA/bytes from net.py fetch, no macros executed).

Exact formulas transcribed from Sheet 5 ('Tax Computation') of btc-2026-form-c.xlsm:
  F112: Chargeable Income before Exempt Amount (x >= 0)
  F113 (Partial Tax Exemption, 'Company''s Particulars'!E11 = ""):
        IF(F112<=10000, ROUND(F112*0.75, 0),
           IF(7500+0.5*(F112-10000)>102500, 102500, ROUND(7500+0.5*(F112-10000), 0)))
  F113 (Start-Up Tax Exemption, 'Company''s Particulars'!E11 <> ""):
        IF(F112<=100000, ROUND(0.75*F112, 0),
           IF(75000+0.5*(F112-100000)>125000, 125000, ROUND(75000+0.5*(F112-100000), 0)))
  F114: F112 - ROUND(F113, 0)
  F116: ROUND(F114, 0) * 0.17
  F118: F116 - F117 (Foreign Tax Credit = 0)
  E120: ROUND(IF(F118*50% > 40000, 40000, F118*50%), 2)  [YA 2026 50% CIT Rebate, capped at $40,000]
  E123: IF(E122="Yes", 2000, 0)  [default E122="" -> 0 cash grant; full rebate applied to tax]
  F123: IF((E120-E123)<=0, 0, E120-E123)
  F124 / F127: F118 - F123 (Net Tax Payable, assuming 0 tax deducted at source)
"""
from decimal import Decimal, ROUND_HALF_UP
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'SG_iraspreparing'
URL = 'https://www.iras.gov.sg/taxes/corporate-income-tax/form-c-s-form-c-s-(lite)-form-c-filing/preparing-a-tax-computation'
WB_URL = 'https://www.iras.gov.sg/docs/default-source/uploadedfiles/xls/btc-2026-form-c.xlsm?sfvrsn=d0919dfa_11'

META = {
    'id': ID,
    'country': 'SG',
    'tax': 'corporate income tax (IRAS YA 2026 Basic Tax Calculator, Form C)',
    'tax_year': 'YA 2026',
    'model_year': 2026,
    'url': URL,
    'workbook_url': WB_URL,
    'kind': 'table',
    'case_kind': 'company',
    'points': True,
    'currency': 'SGD',
    'headings': {
        '1200': 'Net Tax Payable (F127: 17% CIT after Partial Tax Exemption and YA 2026 50% CIT Rebate capped at $40,000), SGD',
    },
    'extra_inputs': ['startup_exemption'],
}


def _r0(x: Decimal) -> Decimal:
    return x.quantize(Decimal('1'), rounding=ROUND_HALF_UP)


def _r2(x: Decimal) -> Decimal:
    return x.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)


def _compute(ci: int, startup: bool = False) -> float:
    f112 = Decimal(ci) if ci > 0 else Decimal(0)
    if startup:
        if f112 <= 100000:
            f113 = _r0(Decimal('0.75') * f112)
        else:
            raw = Decimal('75000') + Decimal('0.5') * (f112 - Decimal('100000'))
            f113 = Decimal('125000') if raw > Decimal('125000') else _r0(raw)
    else:
        if f112 <= 10000:
            f113 = _r0(f112 * Decimal('0.75'))
        else:
            raw = Decimal('7500') + Decimal('0.5') * (f112 - Decimal('10000'))
            f113 = Decimal('102500') if raw > Decimal('102500') else _r0(raw)
    f114 = f112 - _r0(f113)
    f116 = _r0(f114) * Decimal('0.17')
    f118 = f116
    half = f118 * Decimal('0.5')
    e120 = _r2(Decimal('40000') if half > Decimal('40000') else half)
    f124 = f118 - e120
    return float(_r2(f124))


AMOUNTS = [
    1000, 5000, 9999, 10000, 10001, 20000, 50000, 100000, 150000,
    199999, 200000, 200001, 250000, 300000, 400000, 500000,
    573087, 573088, 573089, 600000, 750000, 1000000, 2000000, 5000000,
]

EDGES = [10000, 200000, 573088]


def points():
    pts = []
    for x in AMOUNTS:
        pts.append(F.pt(
            'company_partial_exemption',
            {'kind': 'company', 'profit': x, 'turnover': max(x * 2, 100000)},
            x,
            {'1200': _compute(x, startup=False)},
            edges=EDGES,
        ))
    return F.number(pts)


def extra_points():
    pts = []
    for x in [10000, 50000, 100000, 150000, 200000, 300000, 500000, 1000000]:
        pts.append(F.pt(
            'company_startup_exemption',
            {'kind': 'company', 'profit': x, 'turnover': max(x * 2, 100000), 'extra': {'startup_exemption': True}},
            x,
            {'1200': _compute(x, startup=True)},
        ))
    return F.number(pts)


run = F.runner(ID, points, raw_name='btc-2026-form-c.xlsm')
