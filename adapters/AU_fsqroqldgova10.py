"""Australia (Queensland): Betting tax (Queensland Revenue Office 2026 published rate & threshold, fixed-point adapter).

Official source: https://qro.qld.gov.au/betting-tax/ (original URL https://qro.qld.gov.au/betting-tax/calculate/ returns 301).
Saved in raw/AU_fsqroqldgova10/parent.html (dateModified 2026-08-05, Betting Tax Act 2018 (Qld)).

Published 2026 rule:
  "What is the betting tax rate? The current rate is 20%. It's applied to a betting operator's taxable wagering
   revenue that exceeds the annual threshold ($300,000)."
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AU_fsqroqldgova10'

META = {
    'id': ID,
    'country': 'AU',
    'tax': 'Queensland betting tax',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'company',
    'points': True,
    'currency': 'AUD',
    'url': 'https://qro.qld.gov.au/betting-tax/',
    'headings': {
        '5120': 'Queensland betting tax (Betting Tax Act 2018)',
    },
    'families': [
        {
            'name': 'betting_operator',
            'income_key': 'turnover',
            'case': {'kind': 'company', 'region': 'QLD'},
        },
    ],
    'note': 'Fixed-point adapter from QRO published 2026 betting tax rate (20% over $300,000 annual taxable wagering revenue).',
}

INPUTS = {'taxable wagering revenue': 'turnover'}


def _betting_tax(rev):
    return round(max(0.0, rev - 300_000.0) * 0.20, 2)


def points():
    pts = []
    for rev in (0, 100_000, 299_999, 300_000, 300_001, 400_000, 500_000, 1_000_000, 5_000_000, 10_000_000):
        pts.append(F.pt(
            'betting_operator',
            {'kind': 'company', 'region': 'QLD', 'turnover': rev, 'profit': rev},
            rev,
            {'5120': _betting_tax(rev)},
            edges=[300_000],
        ))
    return F.number(pts)


run = F.runner(ID, points, raw_name='parent.html')
