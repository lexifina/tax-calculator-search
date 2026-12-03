"""Australia (Queensland): Insurance Duty (Queensland Revenue Office current rates, fixed-point adapter).

Official source: https://qro.qld.gov.au/duties/insurance-duty/calculate/
Saved in raw/AU_fsqroqldgova9/rates.html (Duties Act 2001 (Qld) Ch. 8, current rates in 2026).

Published rates:
  - General insurance (Class 1 and Class 2): 9% of premium paid (including GST)
  - CTP insurance: $0.10 flat per premium
  - Temporary or term life insurance: 5% of first year's premium
  - Other life insurance (sum insured):
      <= $2,000: 0.05% of sum insured
      >  $2,000: 0.05% of first $2,000 ($1.00) + 0.1% of balance over $2,000
  - Accident insurance (WorkCover policies): 5% of net premium
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AU_fsqroqldgova9'

META = {
    'id': ID,
    'country': 'AU',
    'tax': 'Queensland insurance duty',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'document',
    'points': True,
    'currency': 'AUD',
    'url': 'https://qro.qld.gov.au/duties/insurance-duty/calculate/',
    'headings': {
        '4400': 'Queensland insurance duty (Duties Act 2001 Ch. 8)',
    },
    'families': [
        {
            'name': 'general',
            'income_key': 'amount',
            'case': {'kind': 'document', 'document': 'insurancePolicy', 'region': 'QLD', 'insuranceType': 'general'},
        },
        {
            'name': 'term_life',
            'income_key': 'amount',
            'case': {'kind': 'document', 'document': 'insurancePolicy', 'region': 'QLD', 'insuranceType': 'term_life'},
        },
        {
            'name': 'accident',
            'income_key': 'amount',
            'case': {'kind': 'document', 'document': 'insurancePolicy', 'region': 'QLD', 'insuranceType': 'accident'},
        },
        {
            'name': 'life_sum_insured',
            'income_key': 'amount',
            'case': {'kind': 'document', 'document': 'insurancePolicy', 'region': 'QLD', 'insuranceType': 'life'},
        },
        {
            'name': 'ctp',
            'income_key': 'amount',
            'case': {'kind': 'document', 'document': 'insurancePolicy', 'region': 'QLD', 'insuranceType': 'ctp'},
        },
    ],
    'note': 'Fixed-point adapter from QRO published current insurance duty rates (Duties Act 2001 Ch. 8).',
}

INPUTS = {'premium or sum insured': 'amount', 'insuranceType': 'insuranceType'}


def _life_duty(sum_insured):
    if sum_insured <= 2000:
        return round(sum_insured * 0.0005, 2)
    return round(1.0 + (sum_insured - 2000) * 0.001, 2)


def points():
    pts = []
    for a in (500, 1_000, 2_500, 5_000, 10_000, 50_000):
        pts.append(F.pt('general', {'kind': 'document', 'document': 'insurancePolicy', 'region': 'QLD', 'insuranceType': 'general', 'amount': a, 'value': a}, a, {'4400': a * 0.09}))
    for a in (500, 1_000, 2_500, 10_000):
        pts.append(F.pt('term_life', {'kind': 'document', 'document': 'insurancePolicy', 'region': 'QLD', 'insuranceType': 'term_life', 'amount': a, 'value': a}, a, {'4400': a * 0.05}))
    for a in (1_000, 5_000, 20_000):
        pts.append(F.pt('accident', {'kind': 'document', 'document': 'insurancePolicy', 'region': 'QLD', 'insuranceType': 'accident', 'amount': a, 'value': a}, a, {'4400': a * 0.05}))
    for a in (1_000, 2_000, 5_000, 50_000, 250_000):
        pts.append(F.pt('life_sum_insured', {'kind': 'document', 'document': 'insurancePolicy', 'region': 'QLD', 'insuranceType': 'life', 'amount': a, 'value': a}, a, {'4400': _life_duty(a)}, edges=[2_000]))
    for a in (400, 800):
        pts.append(F.pt('ctp', {'kind': 'document', 'document': 'insurancePolicy', 'region': 'QLD', 'insuranceType': 'ctp', 'amount': a, 'value': a}, a, {'4400': 0.10}))
    return F.number(pts)


run = F.runner(ID, points, raw_name='rates.html')
