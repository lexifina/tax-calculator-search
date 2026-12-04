"""Fixed-point adapter for Bahamas Department of Inland Revenue (DIR) VAT FAQs (2026).

Official source: https://inlandrevenue.finance.gov.bs/value-added-tax/faqs/ (fetched to raw/BS_3948e/faqs.html).
Published figures on the official page:
  - FAQ #1: VAT registration threshold is BSD 100,000 of taxable activity in 12 months.
  - FAQ #3: "The standard rate of VAT for most goods and services is 10%. Some goods and services are
    zero-rated, i.e. a 0% rate of VAT applies to them, and some are exempt."
  - FAQ #7 (worked importation example): commercial refrigerator value $1,200 + 35% duty $420 + 1%
    processing fee $12 + freight $600 = total landed cost $2,232; official page prints VAT "$167.40"
    (labelled "at 12%" on the page, though 167.40 / 2232 = 7.5% from an earlier edition).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed

URL = 'https://inlandrevenue.finance.gov.bs/value-added-tax/faqs/'

META = {
    'id': 'BS_3948e',
    'country': 'BS',
    'tax': 'vat',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'worked-example',
    'case_kind': 'supply',
    'url': URL,
    'currency': 'BSD',
    'headings': {
        '5111': 'Value Added Tax (Bahamas DIR VAT FAQs), BSD',
    },
    'points': True,
    'extra_inputs': ['zero_rated', 'unregistered_below_threshold'],
    'notes': 'Fixed-point adapter from Bahamas DIR VAT FAQs: FAQ #3 standard 10% rate and FAQ #7 printed import worked example ($2,232 landed cost -> printed $167.40).',
}

STANDARD_AMOUNTS = [100, 500, 1_000, 2_232, 5_000, 10_000, 50_000, 100_000]


def points():
    pts = []
    for net in STANDARD_AMOUNTS:
        vat = round(net * 0.10, 2)
        case = {'kind': 'supply', 'net': net, 'good': 'other'}
        pts.append(_fixed.pt(
            'standard_rate_10pct',
            case,
            net,
            {'5111': vat},
            edges=(100_000,),
            note='DIR VAT FAQ #3: standard rate 10%',
        ))
    # FAQ #7 verbatim printed importation worked example (total landed cost $2,232 -> printed VAT $167.40)
    pts.append(_fixed.pt(
        'import_worked_example_faq7',
        {'kind': 'supply', 'net': 2_232, 'good': 'other'},
        2_232,
        {'5111': 167.40},
        note='DIR VAT FAQ #7 verbatim printed example: landed cost $2,232, printed VAT $167.40 (text states 12%)',
    ))
    return _fixed.number(pts)


def extra_points():
    return [
        _fixed.pt(
            'zero_rated_supply',
            {'kind': 'supply', 'net': 1_000, 'good': 'other', 'extra': {'zero_rated': True}},
            1_000,
            {'5111': 0.0},
            note='DIR VAT FAQ #3: zero-rated goods and services taxed at 0%',
        ),
        _fixed.pt(
            'below_registration_threshold',
            {'kind': 'supply', 'net': 1_000, 'good': 'other', 'extra': {'unregistered_below_threshold': True, 'annual_turnover': 50_000}},
            1_000,
            {'5111': 0.0},
            note='DIR VAT FAQ #1: taxable activity below $100,000 registration threshold',
        ),
    ]


run = _fixed.runner(META['id'], points, raw_name='faqs.html')
