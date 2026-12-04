"""New South Wales: Revenue NSW transfer duty calculator (POST landsalesimple.php, ajax form). case_kind transfer (4400).
The form takes the execution date; the model gets the same date on the purchase record. Prices above the premium threshold open a second question
(premium property duty): the range stops below it."""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'AU_nsw_2026'
URL = 'https://www.apps09.revenue.nsw.gov.au/erevenue/calculators/landsalesimple.php'
META = {'id': ID, 'country': 'AU', 'tax': 'New South Wales transfer duty (land), Revenue NSW', 'tax_year': '2026-2027 (by execution date)',
        'model_year': 2026, 'url': URL, 'kind': 'html-form', 'case_kind': 'transfer', 'currency': 'AUD',
        'headings': {'4400': 'Total duty (purchase duty + premium property duty), AUD'},
        'families': [
            {'name': 'land_sep2026', 'income_key': 'price', 'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'date': '2026-09-15'}},
            {'name': 'land_mar2026', 'income_key': 'price', 'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'date': '2026-03-01'}},
        ],
        'range': [10000, 3000000], 'step': 1, 'edges': [],
        'law_urls': ['https://www.revenue.nsw.gov.au/taxes-duties-levies-royalties/transfer-duty'],
        'law_keywords': ['Duties Act 1997', 'transfer duty', 'dutiable value', 'ordinary rates']}
INPUTS = {'executionDate (dd/mm/yyyy)': 'case.date', 'landOrBusiness': 'L (land) (fixed)', 'purchasePrice': 'price (purchases[].price)',
          'hiddenField': 'first (fixed)'}


def snap(x): return int(round(x))


def run(case):
    y, m, d = case['date'].split('-')
    form = {'executionDate': '%s/%s/%s' % (d, m, y), 'landOrBusiness': 'L', 'purchasePrice': '%d' % snap(case['price']), 'hiddenField': 'first'}

    def get():
        st, b = fetch(URL, 'POST', form, {'X-Requested-With': 'XMLHttpRequest'})
        if st != 200: raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        d_ = json.loads(b)
        if not d_.get('success'): raise FetchError('calculator said: %s' % str(d_)[:120])
        m_ = re.search(r'Total duty:</td><td class="focus right">\$([\d,\.]+)', d_['message'])
        if not m_: raise FetchError('no Total duty in response')
        return {'4400': float(m_.group(1).replace(',', ''))}
    return cached(ID, {'form': form}, get, parse)
