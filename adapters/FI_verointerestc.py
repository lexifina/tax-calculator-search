"""Finland: Verohallinto (Finnish Tax Administration) Late-Payment Interest Calculator (Viivästyskorkolaskuri).

Live JSON API:
  https://www.vero.fi/api/calculate/interest?language=en&dueDate=DD.MM.YYYY&paymentDate=DD.MM.YYYY&taxAmount=<amt>&isInheritanceTax=<true|false>
Statute: Laki veronlisäyksestä ja viivekorosta (1556/1995) § 5a-5b;
  Verohallinto 2026 rates: 9.5% p.a. (other taxes, reference rate 2.5% + 7 pp),
  4.5% p.a. (inheritance tax, reference rate 2.5% + 2 pp); actual/actual day count.
Heading 6000 (other taxes / statutory late-payment interest; model gap).
"""
import json
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'FI_verointerestc'
PAGE_URL = 'https://www.vero.fi/en/businesses-and-corporations/taxes-and-charges/payments/interest-calculator/'
API_URL = 'https://www.vero.fi/api/calculate/interest'

META = {
    'id': ID,
    'country': 'FI',
    'tax': 'Late-payment interest (Viivästyskorko, Laki 1556/1995 § 5a-5b)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': PAGE_URL,
    'kind': 'json-api',
    'case_kind': 'household',
    'currency': 'EUR',
    'points': True,
    'headings': {
        '6000': 'Late-payment interest (EUR)',
    },
    'families': [
        {'name': 'other_tax_181d'},
        {'name': 'inheritance_tax_181d'},
        {'name': 'other_tax_90d'},
    ],
    'edges': [],
    'law_urls': [
        'https://www.vero.fi/en/businesses-and-corporations/taxes-and-charges/payments/interest-on-late-payments/',
    ],
    'law_keywords': ['1556/1995', 'viivästyskorko', '9.5%', '4.5%', '2026'],
}

INPUTS = {
    'dueDate': 'due date (DD.MM.YYYY, banking day in 2026)',
    'paymentDate': 'payment date (DD.MM.YYYY, in 2026)',
    'taxAmount': 'overdue tax principal (EUR)',
    'isInheritanceTax': 'false (other taxes, 9.5%) or true (inheritance tax, 4.5%)',
}


def points():
    pts = []
    configs = [
        ('other_tax_181d', '12.01.2026', '12.07.2026', False, [1_000, 5_000, 10_000, 25_000, 100_000]),
        ('inheritance_tax_181d', '12.01.2026', '12.07.2026', True, [5_000, 25_000, 100_000]),
        ('other_tax_90d', '01.04.2026', '30.06.2026', False, [1_000, 10_000, 50_000, 100_000]),
    ]
    for fam, d0, d1, inh, amts in configs:
        for amt in amts:
            pts.append({
                'family': fam,
                'label': f'amt_{amt}',
                'amount': amt, 'edges': [],
                'case': {
                    'wages': amt,
                    'household': {},
                    'extra': {
                        'dueDate': d0,
                        'paymentDate': d1,
                        'taxAmount': amt,
                        'isInheritanceTax': inh,
                    },
                },
            })
    return pts


def _parse_fi_num(s):
    return float(str(s).replace('\xa0', '').replace(' ', '').replace(',', '.'))


def run(case):
    ex = case.get('extra') or {}
    d0 = ex.get('dueDate', '12.01.2026')
    d1 = ex.get('paymentDate', '12.07.2026')
    amt = ex.get('taxAmount', case.get('wages', 0))
    inh = bool(ex.get('isInheritanceTax', False))
    key = {'dueDate': d0, 'paymentDate': d1, 'taxAmount': amt, 'isInheritanceTax': inh}

    def _fetch():
        qs = urllib.parse.urlencode({
            'language': 'en',
            'dueDate': d0,
            'paymentDate': d1,
            'taxAmount': str(amt),
            'isInheritanceTax': 'true' if inh else 'false',
        })
        st, body = fetch(f'{API_URL}?{qs}', headers={'Accept': 'application/json'})
        if st != 200:
            raise FetchError(f'HTTP {st} from {API_URL}')
        return body

    def _parse(body):
        data = json.loads(body.decode('utf-8'))
        interest = round(_parse_fi_num(data['interest']), 2)
        return {'6000': interest, 'total': interest}

    return cached(ID, key, _fetch, _parse)
