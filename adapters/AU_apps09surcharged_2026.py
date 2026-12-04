"""New South Wales: Revenue NSW surcharge purchaser duty calculator (POST surchargeduty.php, ajax form). case_kind transfer (4400).
The form takes the execution date; the model gets the same date on the purchase record, with non_resident: true. Prices above the premium threshold open a second question
(premium property duty): the range stops below it."""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'AU_apps09surcharged_2026'
URL = 'https://www.apps09.revenue.nsw.gov.au/erevenue/calculators/surchargeduty.php'
META = {'id': ID, 'country': 'AU', 'tax': 'New South Wales surcharge purchaser duty, Revenue NSW', 'tax_year': '2026-2027 (by execution date)',
        'model_year': 2026, 'url': URL, 'kind': 'html-form', 'case_kind': 'transfer', 'currency': 'AUD',
        'headings': {'4400': 'Total duty (purchase duty + premium property duty + surcharge purchaser duty), AUD'},
        'families': [
            {'name': 'residential_foreign_sep2026', 'income_key': 'price', 'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'date': '2026-09-15', 'region': 'NSW', 'non_resident': True}},
            {'name': 'residential_foreign_mar2026', 'income_key': 'price', 'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'date': '2026-03-01', 'region': 'NSW', 'non_resident': True}},
        ],
        'range': [10000, 3000000], 'step': 1, 'edges': [],
        'law_urls': ['https://www.revenue.nsw.gov.au/taxes-duties-levies-royalties/transfer-duty/surcharge-purchaser-duty'],
        'law_keywords': ['Duties Act 1997', 'surcharge purchaser duty', 'residential-related property', 'foreign person']}
INPUTS = {'executionDate (dd/mm/yyyy)': 'case.date', 'purchasePrice': 'price (purchases[].price)',
          'residentialPropertyValue': 'price (purchases[].price)', 'foreignInterest': '100 (fixed)',
          'landUsage': 'R (residential) (fixed)', 'hiddenField': 'first (fixed)'}


def snap(x): return int(round(x))


def run(case):
    y, m, d = case['date'].split('-')
    val = snap(case['price'])
    form = {'executionDate': '%s/%s/%s' % (d, m, y), 'purchasePrice': '%d' % val,
            'residentialPropertyValue': '%d' % val, 'foreignInterest': '100',
            'landUsage': 'R', 'hiddenField': 'first'}

    def get():
        st, b = fetch(URL, 'POST', form, {'X-Requested-With': 'XMLHttpRequest'})
        if st != 200: raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        d_ = json.loads(b)
        if not d_.get('success'): raise FetchError('calculator said: %s' % str(d_)[:120])
        msg = d_.get('message', '')
        m = re.search(r'Total duty:\s*</td>\s*<td[^>]*>\$([0-9,]+(?:\.[0-9]+)?)', msg)
        if not m: raise FetchError('no Total duty in: %s' % msg[:200])
        tot = float(m.group(1).replace(',', ''))
        return {'4400': tot}

    return cached(ID, form, get, parse)
