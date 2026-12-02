"""New South Wales: Revenue NSW motor vehicle registration duty calculator (POST motorsimple.php, ajax form).
case_kind vehicle (OECD 5200).
Calculates NSW motor vehicle duty for passenger vehicles ($3 per $100 up to $45,000; $1,350 plus $5 per $100 above $45,000)
and non-passenger vehicles (flat $3 per $100)."""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'AU_nsw_fb9c'
URL = 'https://www.apps09.revenue.nsw.gov.au/erevenue/calculators/motorsimple.php'
META = {
    'id': ID,
    'country': 'AU',
    'tax': 'New South Wales motor vehicle registration duty, Revenue NSW',
    'tax_year': '2025-2026',
    'model_year': 2025,
    'url': URL,
    'kind': 'html-form',
    'case_kind': 'vehicle',
    'currency': 'AUD',
    'headings': {'5200': 'Duty payable, AUD'},
    'families': [
        {'name': 'passenger_car', 'income_key': 'value', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'registeredThisYear': True, 'household': {'region': 'NSW'}}},
    ],
    'range': [1000, 100000],
    'step': 100,
    'edges': [45000],
    'law_urls': ['https://www.revenue.nsw.gov.au/taxes-duties-levies-royalties/motor-vehicle-duty'],
    'law_keywords': ['Duties Act 1997', 'motor vehicle duty', 'passenger vehicle', 'dutiable value']
}
INPUTS = {
    'passenger': 'Y if case.vehicleKind == "car" else N',
    'purchasePrice': 'value (assets[].value)',
}


def snap(x):
    return int(round(x))


def run(case):
    val = snap(case.get('value', case.get('listPrice', 0)))
    passenger = 'Y' if case.get('vehicleKind') == 'car' else 'N'
    form = {'passenger': passenger, 'purchasePrice': str(val)}

    def get():
        st, b = fetch(URL, 'POST', form, {'X-Requested-With': 'XMLHttpRequest'})
        if st != 200:
            raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        d_ = json.loads(b)
        if not d_.get('success'):
            raise FetchError('calculator said: %s' % str(d_)[:120])
        m_ = re.search(r'Duty payable\s*</td>\s*<td[^>]*>\$([\d,\.]+)', d_['message'])
        if not m_:
            raise FetchError('no Duty payable in response: %s' % d_['message'][:200])
        return {'5200': float(m_.group(1).replace(',', ''))}

    return cached(ID, {'form': form}, get, parse)
