"""New South Wales: Revenue NSW First Home Buyers Assistance scheme (FHBAS) calculator (POST fhba.php, ajax form). case_kind transfer (4400).
Calculates transfer duty for eligible first home buyers under NSW Duties Act 1997 Chapter 2 Part 8."""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'AU_apps09fhbaphp_2026'
URL = 'https://www.apps09.revenue.nsw.gov.au/erevenue/calculators/fhba.php'
META = {
    'id': ID,
    'country': 'AU',
    'tax': 'New South Wales First Home Buyers Assistance Scheme, Revenue NSW',
    'tax_year': '2026-2027 (by execution date)',
    'model_year': 2026,
    'url': URL,
    'kind': 'html-form',
    'case_kind': 'transfer',
    'currency': 'AUD',
    'headings': {'4400': 'Purchase duty amount, AUD'},
    'families': [
        {
            'name': 'existing_home_sep2026',
            'income_key': 'price',
            'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'first_home': True, 'date': '2026-09-15', 'region': 'NSW'},
            'range': [500000, 1200000],
        },
        {
            'name': 'new_home_sep2026',
            'income_key': 'price',
            'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'first_home': True, 'used': False, 'date': '2026-09-15', 'region': 'NSW'},
            'range': [500000, 1200000],
        },
    ],
    'range': [500000, 1200000],
    'step': 1000,
    'edges': [800000, 1000000],
    'law_urls': ['https://www.revenue.nsw.gov.au/grants-schemes/first-home-buyer/assistance-scheme'],
    'law_keywords': ['Duties Act 1997', 'First Home Buyers Assistance', 'concession', 'exemption'],
}
INPUTS = {
    'executionDate (dd/mm/yyyy)': 'case.date',
    'landUsage': 'MB (Existing home) or NH (New home)',
    'purchasePrice': 'price (purchases[].price)',
    'shared': 'N (fixed)',
}


def snap(x):
    return int(round(x))


def run(case):
    y, m, d = case['date'].split('-')
    val = snap(case['price'])
    usage = 'NH' if case.get('used') is False else 'MB'
    form = {
        'executionDate': f'{d}/{m}/{y}',
        'landUsage': usage,
        'purchasePrice': f'{val}',
        'shared': 'N',
    }

    def get():
        st, b = fetch(URL, 'POST', form, {
            'X-Requested-With': 'XMLHttpRequest',
            'Accept': 'application/json, text/javascript, */*; q=0.01',
        })
        if st != 200:
            raise FetchError(f'HTTP {st}')
        return b

    def parse(b):
        d_ = json.loads(b)
        if not d_.get('success'):
            raise FetchError('calculator said: %s' % str(d_)[:120])
        msg = d_.get('message', '')
        m = re.search(r'Purchase duty amount</td>\s*<td[^>]*>\$([0-9,]+(?:\.[0-9]+)?)', msg)
        if not m:
            raise FetchError('no Purchase duty amount in: %s' % msg[:200])
        tot = float(m.group(1).replace(',', ''))
        return {'4400': tot}

    return cached(ID, form, get, parse)
