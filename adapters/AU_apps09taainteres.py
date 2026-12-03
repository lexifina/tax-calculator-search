"""Australia (New South Wales): Revenue NSW Taxation Administration Act 1996 interest calculator.

Live XHR POST form:
  https://www.apps09.revenue.nsw.gov.au/erevenue/calculators/taainterest.php
Statute: Taxation Administration Act 1996 (NSW) s.22 (daily simple interest = market rate + 8% premium;
not payable if interest < $20; due date 3 months after liability date under Duties Act 1997).
2026 quarterly rates (Revenue NSW, updated 08 Sep 2026):
  Q1 (1/01-31/03/2026): 11.65% | Q2 (1/04-30/06/2026): 11.96%
  Q3 (1/07-30/09/2026): 12.43% | Q4 (1/10-31/12/2026): 12.51%
Heading 6000 (other taxes / statutory late-payment interest; model gap).
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'AU_apps09taainteres'
URL = 'https://www.apps09.revenue.nsw.gov.au/erevenue/calculators/taainterest.php'
PRINCIPALS = [500, 10_000, 50_000, 100_000, 250_000, 500_000]

META = {
    'id': ID,
    'country': 'AU',
    'tax': 'New South Wales TAA 1996 late-payment interest calculator, Revenue NSW',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'html-form',
    'case_kind': 'household',
    'currency': 'AUD',
    'points': True,
    'headings': {
        '6000': 'Interest payable under TAA 1996 (AUD)',
    },
    'families': [
        {'name': 'nsw_q2_2026_90d'},
        {'name': 'nsw_q3q4_2026_92d'},
    ],
    'edges': [],
    'law_urls': [
        'https://www.revenue.nsw.gov.au/about/terms-and-conditions/interest-and-penalty-tax',
    ],
    'law_keywords': ['Taxation Administration Act 1996', '11.96%', '12.43%', '12.51%', '$20'],
}

INPUTS = {
    'liabilityDate': 'dd/mm/yyyy (01/01/2026 due 01/04/2026, or 01/04/2026 due 01/07/2026)',
    'paidDate': 'dd/mm/yyyy (30/06/2026 for 90d Q2, or 01/10/2026 for 91d Q3 + 1d Q4)',
    'dutyPayable': 'unpaid duty/tax principal (AUD)',
}


def points():
    pts = []
    for fam, d0, d1 in (
        ('nsw_q2_2026_90d', '01/01/2026', '30/06/2026'),
        ('nsw_q3q4_2026_92d', '01/04/2026', '01/10/2026'),
    ):
        for amt in PRINCIPALS:
            case = {
                'wages': amt,
                'household': {'region': 'NSW'},
                'extra': {
                    'liabilityDate': d0,
                    'paidDate': d1,
                    'dutyPayable': amt,
                },
            }
            pts.append({'family': fam, 'case': case, 'amount': amt, 'edges': []})
    return pts


def run(case):
    ex = case.get('extra') or {}
    amt = int(round(ex.get('dutyPayable', case.get('wages', 0))))
    d0 = ex.get('liabilityDate', '01/01/2026')
    d1 = ex.get('paidDate', '30/06/2026')
    form = {
        'liabilityDate': d0,
        'paidDate': d1,
        'dutyPayable': str(amt),
    }

    def get():
        st, b = fetch(URL, 'POST', form, {'X-Requested-With': 'XMLHttpRequest'})
        if st != 200:
            raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        d = json.loads(b)
        if not d.get('success'):
            raise FetchError('calculator said: %s' % str(d)[:160])
        msg = re.sub(r'<[^>]+>', ' ', d.get('message', ''))
        msg = re.sub(r'\s+', ' ', msg)
        m = re.search(r'Interest payable\s*\$([0-9,]+(?:\.[0-9]+)?)', msg)
        if not m:
            raise FetchError('no Interest payable in: %s' % msg[:220])
        return {'6000': float(m.group(1).replace(',', ''))}

    return cached(ID, form, get, parse)
