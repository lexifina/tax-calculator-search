"""New South Wales: Revenue NSW Community development levy calculator (POST cdl.php, ajax form). case_kind transfer (4400).
Calculates community development levy under Aboriginal Land Rights Act 1983 (NSW) s. 44B on land dealings by Local Aboriginal Land Councils."""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'AU_apps09cdlphp_2026'
URL = 'https://www.apps09.revenue.nsw.gov.au/erevenue/calculators/cdl.php'
META = {'id': ID, 'country': 'AU', 'tax': 'NSW Community Development Levy, Revenue NSW',
        'tax_year': '2026-2027 (by execution date)',
        'model_year': 2026, 'url': URL, 'kind': 'html-form', 'case_kind': 'transfer', 'currency': 'AUD',
        'headings': {'4400': 'Levy payable (Community Development Levy), AUD'},
        'families': [
            {'name': 'agreement_sale_sep2026', 'income_key': 'price', 'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'date': '2026-09-15', 'region': 'NSW'}},
            {'name': 'agreement_sale_jul2026', 'income_key': 'price', 'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'date': '2026-07-01', 'region': 'NSW'}},
        ],
        'range': [100000, 3000000], 'step': 1000, 'edges': [],
        'law_urls': ['https://www.revenue.nsw.gov.au/taxes-duties-levies-royalties/community-development-levy'],
        'law_keywords': ['Aboriginal Land Rights Act 1983', 'community development levy', 'land dealings']}
INPUTS = {'executionDate (dd/mm/yyyy)': 'case.date', 'landDealingsType': 'A (Agreement for sale) (fixed)',
          'settlementDate': 'empty (fixed)', 'leviableAmount': 'price (purchases[].price)'}


def snap(x): return int(round(x))


def run(case):
    y, m, d = case['date'].split('-')
    val = snap(case['price'])
    form = {'executionDate': '%s/%s/%s' % (d, m, y), 'landDealingsType': 'A',
            'settlementDate': '', 'leviableAmount': '%d' % val}

    def get():
        st, b = fetch(URL, 'POST', form, {'X-Requested-With': 'XMLHttpRequest', 'Accept': 'application/json'})
        if st != 200: raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        d_ = json.loads(b)
        if not d_.get('success'): raise FetchError('calculator said: %s' % str(d_)[:120])
        msg = d_.get('message', '')
        m_ = re.search(r'Levy payable:\s*</td>\s*<td[^>]*><strong>\$([0-9,]+(?:\.[0-9]+)?)</strong>', msg)
        if not m_: raise FetchError('no Levy payable in response: %s' % msg[:200])
        tot = float(m_.group(1).replace(',', ''))
        return {'4400': tot}

    return cached(ID, {'form': form}, get, parse)
