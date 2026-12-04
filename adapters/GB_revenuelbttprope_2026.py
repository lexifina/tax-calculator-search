"""Scotland: Revenue Scotland Land and Buildings Transaction Tax (LBTT) calculator.

Official calculator at:
https://revenue.scot/calculate-tax/calculate-property-transactions
Computes LBTT payable on residential property purchases in Scotland, including
first-time buyer relief and Additional Dwelling Supplement (ADS).
Heading 4400 (transfer / stamp duty).
"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'GB_revenuelbttprope_2026'
URL = 'https://revenue.scot/calculate-tax/calculate-property-transactions'

META = {
    'id': ID,
    'country': 'UK',
    'tax': 'Revenue Scotland Land and Buildings Transaction Tax (LBTT)',
    'tax_year': '2026-2027',
    'model_year': 2026,
    'url': URL,
    'kind': 'html-form',
    'case_kind': 'transfer',
    'currency': 'GBP',
    'headings': {'4400': 'Land and Buildings Transaction Tax, GBP'},
    'families': [
        {
            'name': 'residential_standard',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
                'region': 'scotland',
                'first_home': False,
                'additional_home': False,
                'date': '2026-06-01',
            },
        },
        {
            'name': 'residential_first_time_buyer',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
                'region': 'scotland',
                'first_home': True,
                'additional_home': False,
                'date': '2026-06-01',
            },
        },
        {
            'name': 'residential_additional_dwelling',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
                'region': 'scotland',
                'first_home': False,
                'additional_home': True,
                'date': '2026-06-01',
            },
        },
    ],
    'range': [50000, 1000000],
    'step': 1000,
    'edges': [145000, 175000, 250000, 325000, 750000],
    'law_urls': ['https://www.legislation.gov.uk/asp/2013/11/contents'],
    'law_keywords': ['Land and Buildings Transaction Tax (Scotland) Act 2013', 'LBTT', 'residential rates', 'additional dwelling supplement'],
}

INPUTS = {
    'calculator[effective_date]': 'case.date',
    'calculator[type_of_property]': 'Residential (case.asset_kind home)',
    'calculator[purchase_price]': 'case.price',
    'calculator[additional_dwelling_boolean]': 'case.additional_home (1 if True else 0)',
    'calculator[additional_dwelling_supplement]': 'case.price (if additional_home else omitted)',
    'calculator[first_time_buyer_boolean]': 'case.first_home (1 if True else 0)',
    'calculator[linked_transaction_boolean]': '0 (fixed)',
    'op': 'Calculate your tax',
    'form_id': 'tax_calc_trans_property_form',
}


def snap(x):
    return int(round(x))


def run(case):
    price = snap(case.get('price', 0))
    date = case.get('date', '2026-06-01')
    first_home = 1 if case.get('first_home') else 0
    additional_home = 1 if case.get('additional_home') else 0

    form = {
        'calculator[effective_date]': date,
        'calculator[type_of_property]': 'Residential',
        'calculator[purchase_price]': str(price),
        'calculator[additional_dwelling_boolean]': str(additional_home),
        'calculator[linked_transaction_boolean]': '0',
        'calculator[first_time_buyer_boolean]': str(first_home),
        'op': 'Calculate your tax',
        'form_id': 'tax_calc_trans_property_form',
    }
    if additional_home:
        form['calculator[additional_dwelling_supplement]'] = str(price)

    def get():
        st, b = fetch(URL, 'POST', form)
        if st != 200:
            raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        html = b.decode('utf-8', errors='ignore')

        def get_val(label):
            m = re.search(r'<div class="title">' + re.escape(label) + r'</div>\s*<div class="data">(.*?)</div>', html, re.DOTALL)
            if not m:
                return None
            v = m.group(1).strip()
            if v == 'N/A':
                return 0.0
            m2 = re.search(r'£([\d,\.]+)', v)
            if m2:
                return float(m2.group(1).replace(',', ''))
            return 0.0

        tot = get_val('Total amount:')
        if tot is not None and tot > 0:
            total_duty = tot
        else:
            lbtt = get_val('Amount of Land and Buildings Transaction Tax:') or 0.0
            ads = get_val('Amount of Additional Dwelling Supplement:') or 0.0
            relief = get_val('Less First-Time Buyer relief:') or 0.0
            total_duty = max(0.0, lbtt + ads - relief)

        return {'4400': total_duty}

    return cached(ID, {'form': form}, get, parse)
