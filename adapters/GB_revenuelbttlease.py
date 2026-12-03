"""Scotland: Revenue Scotland LBTT Lease Transactions calculator.

Official calculator at:
https://revenue.scot/calculate-tax/calculate-lease-transactions
Computes Net Present Value (NPV) of rent and LBTT payable on non-residential
leases in Scotland (heading 4400).
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'GB_revenuelbttlease'
URL = 'https://revenue.scot/calculate-tax/calculate-lease-transactions'
AJAX_URL = URL + '?ajax_form=1'

META = {
    'id': ID,
    'country': 'UK',
    'tax': 'Revenue Scotland LBTT (Lease Transactions)',
    'tax_year': '2026-2027',
    'model_year': 2026,
    'url': URL,
    'kind': 'html-form',
    'case_kind': 'transfer',
    'points': True,
    'currency': 'GBP',
    'headings': {'4400': 'Land and Buildings Transaction Tax (lease), GBP'},
    'families': [
        {
            'name': 'lease_5yr',
            'income_key': 'amount',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'commercial',
                'price': 0,
                'region': 'Scotland',
                'termMonths': 60,
                'date': '2026-06-01',
                'start_date': '2026-06-01',
                'end_date': '2031-05-31',
            },
        },
        {
            'name': 'lease_10yr',
            'income_key': 'amount',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'commercial',
                'price': 0,
                'region': 'Scotland',
                'termMonths': 120,
                'date': '2026-06-01',
                'start_date': '2026-06-01',
                'end_date': '2036-05-31',
            },
        },
    ],
    'range': [10000, 1000000],
    'step': 500,
    'edges': [18036, 33222, 240483, 442963],
    'law_urls': ['https://www.legislation.gov.uk/asp/2013/11/schedule/19'],
    'law_keywords': ['Land and Buildings Transaction Tax (Scotland) Act 2013', 'Schedule 19', 'leases', 'NPV'],
}

INPUTS = {
    'calculator[effective_date]': 'case.date (default 2026-06-01)',
    'calculator[chargeable_consideration]': 'case.premium (default 0)',
    'calculator[relevant_figure]': '0 (default)',
    'calculator[lease_start_date]': 'case.start_date (default 2026-06-01)',
    'calculator[lease_end_date]': 'case.end_date (computed from termMonths if absent)',
    'calculator[lease_review]': '0 (fixed)',
    'calculator[year_rent][i]': 'case.amount (annual rent for each year i)',
}


def snap(x):
    return int(round(x))


def _end_date_for(start_date, term_months):
    y, m, d = [int(p) for p in start_date.split('-')]
    total_m = (y * 12 + (m - 1)) + int(round(term_months))
    ny, nm = divmod(total_m, 12)
    nm += 1
    # 2026-06-01 + 60 months -> 2031-05-31
    if d == 1:
        nm -= 1
        if nm == 0:
            nm = 12
            ny -= 1
        days = [31, 29 if ny % 4 == 0 and (ny % 100 != 0 or ny % 400 == 0) else 28,
                31, 30, 31, 30, 31, 31, 30, 31, 30, 31][nm - 1]
        return '%04d-%02d-%02d' % (ny, nm, days)
    return '%04d-%02d-%02d' % (ny, nm, d)


_LEASE_5YR_RENTS = [10000, 11000, 13000, 14000, 16000, 17536, 17856, 18000, 18036, 18216, 18536, 20000, 23000, 26000, 29000, 32722, 32890, 33000, 33222, 33554, 33722, 37000, 41000, 46000, 52000, 59000, 66000, 74000, 84000, 94000, 110000, 120000, 130000, 150000, 170000, 190000, 220000, 238078, 239983, 240000, 240483, 240983, 242888, 270000, 310000, 350000, 390000, 438533, 440000, 442463, 442963, 443463, 447393, 490000, 550000, 620000, 700000, 790000, 890000, 1000000]
_LEASE_10YR_RENTS = [10000, 11000, 13000, 14000, 16000, 17536, 17856, 18000, 18036, 18216, 18536, 20000, 23000, 26000, 29000, 32722, 32890, 33000, 33222, 33554, 33722, 37000, 41000, 46000, 52000, 59000, 66000, 74000, 84000, 94000, 110000, 120000, 130000, 150000, 170000, 190000, 220000, 238078, 239983, 240000, 240483, 240983, 242888, 270000, 310000, 350000, 390000, 438533, 440000, 442463, 442963, 443463, 447393, 490000, 550000, 620000, 700000, 790000, 890000, 1000000]


def points():
    edges = META['edges']
    out = []
    for fam, rents, yrs, months, end_date in (
        ('lease_5yr', _LEASE_5YR_RENTS, 5, 60, '2031-05-31'),
        ('lease_10yr', _LEASE_10YR_RENTS, 10, 120, '2036-05-31'),
    ):
        for r in rents:
            out.append({
                'family': fam,
                'case': {
                    'kind': 'transfer',
                    'transfer': 'property',
                    'asset_kind': 'commercial',
                    'price': 0,
                    'region': 'Scotland',
                    'termMonths': months,
                    'date': '2026-06-01',
                    'start_date': '2026-06-01',
                    'end_date': end_date,
                    'amount': r,
                    'record': {'leaseAnnualRent': r, 'leaseTermYears': yrs},
                },
                'amount': r,
                'edges': edges,
            })
    return out


def run(case):
    rent = snap(case.get('amount', 0))
    premium = snap(case.get('premium', 0))
    eff_date = case.get('date', '2026-06-01')
    start_date = case.get('start_date', eff_date)
    end_date = case.get('end_date') or _end_date_for(start_date, case.get('termMonths', 60))

    key_data = {
        'eff_date': eff_date,
        'start_date': start_date,
        'end_date': end_date,
        'rent': rent,
        'premium': premium,
    }

    def get():
        st, b = fetch(URL, 'GET')
        if st != 200:
            raise FetchError('GET HTTP %s' % st)
        html0 = b.decode('utf-8', errors='ignore')
        m = re.search(r'name="form_build_id"\s+value="([^"]+)"', html0)
        if not m:
            raise FetchError('missing form_build_id')
        build_id = m.group(1)

        ajax_form = {
            'calculator[effective_date]': eff_date,
            'calculator[chargeable_consideration]': str(premium),
            'calculator[relevant_figure]': '0',
            'calculator[lease_start_date]': start_date,
            'calculator[lease_end_date]': end_date,
            'calculator[lease_review]': '0',
            'form_build_id': build_id,
            'form_id': 'tax_calc_trans_lease_form',
            '_triggering_element_name': 'calculator[lease_end_date]',
            '_drupal_ajax': '1',
        }
        st2, b2 = fetch(AJAX_URL, 'POST', ajax_form)
        if st2 != 200:
            raise FetchError('AJAX HTTP %s' % st2)
        cmds = json.loads(b2.decode('utf-8', errors='ignore'))
        new_build = build_id
        rent_fields = []
        for cmd in cmds:
            if cmd.get('command') == 'update_build_id' and cmd.get('new'):
                new_build = cmd['new']
            if cmd.get('command') == 'insert' and isinstance(cmd.get('data'), str):
                rent_fields.extend(re.findall(r'name="(calculator\[year_rent\]\[\d+\])"', cmd['data']))
        if not rent_fields:
            raise FetchError('no year_rent fields in AJAX response')

        submit_form = {
            'calculator[effective_date]': eff_date,
            'calculator[chargeable_consideration]': str(premium),
            'calculator[relevant_figure]': '0',
            'calculator[lease_start_date]': start_date,
            'calculator[lease_end_date]': end_date,
            'calculator[lease_review]': '0',
            'form_build_id': new_build,
            'form_id': 'tax_calc_trans_lease_form',
            'op': 'Calculate your tax',
        }
        for rf in sorted(set(rent_fields)):
            submit_form[rf] = str(rent)

        st3, b3 = fetch(URL, 'POST', submit_form)
        if st3 != 200:
            raise FetchError('POST HTTP %s' % st3)
        return b3

    def parse(b):
        html = b.decode('utf-8', errors='ignore')

        def get_val(label):
            m = re.search(
                r'<div class="title">' + re.escape(label) + r'</div>\s*<div class="data">(.*?)</div>',
                html,
                re.DOTALL,
            )
            if not m:
                return None
            v = m.group(1).strip()
            m2 = re.search(r'£([\d,\.]+)', v)
            return float(m2.group(1).replace(',', '')) if m2 else 0.0

        tot = get_val('Land and Buildings Transaction Tax Due:')
        if tot is None:
            rent_tax = get_val('LBTT on Rent:')
            other_tax = get_val('LBTT on consideration other than rent:')
            if rent_tax is None and other_tax is None:
                raise FetchError('result fields missing')
            tot = (rent_tax or 0.0) + (other_tax or 0.0)
        return {'4400': tot}

    return cached(ID, key_data, get, parse)
