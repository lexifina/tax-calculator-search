"""New South Wales: Revenue NSW land tax and surcharge land tax calculator (POST landtax.php, ajax form).

case_kind household (4100).
2026 thresholds & rates (Revenue NSW, Land Tax Act 1956 / Land Tax Management Act 1956):
  - General threshold: $1,075,000 ($100 + 1.6% of land value above $1,075,000)
  - Premium threshold: $6,571,000 ($88,036 + 2.0% of land value above $6,571,000)
  - Surcharge land tax (foreign person, residential land): 5% of residential land value, no threshold
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'AU_apps09landtaxph'
URL = 'https://www.apps09.revenue.nsw.gov.au/erevenue/calculators/landtax.php'
EDGES = [1075000, 6571000]
VALUES = [500000, 1075000, 1500000, 4000000, 6571000, 8000000]

META = {
    'id': ID,
    'country': 'AU',
    'tax': 'New South Wales land tax and surcharge land tax, Revenue NSW',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'html-form',
    'case_kind': 'household',
    'currency': 'AUD',
    'points': True,
    'headings': {
        '4100': 'Estimated land tax and surcharge land tax payable, AUD',
    },
    'families': [
        {'name': 'nsw_land_owner'},
        {'name': 'nsw_foreign_residential'},
    ],
    'edges': EDGES,
    'law_urls': [
        'https://www.revenue.nsw.gov.au/taxes-duties-levies-royalties/land-tax/understanding-land-tax/how-land-tax-is-calculated',
        'https://www.revenue.nsw.gov.au/taxes-duties-levies-royalties/land-tax/understanding-land-tax/thresholds-and-rates',
    ],
    'law_keywords': [
        'Land Tax Act 1956',
        'Land Tax Management Act 1956',
        'general threshold',
        'premium threshold',
        'surcharge land tax',
    ],
}

INPUTS = {
    'taxYear': '2026 (fixed)',
    'foreign': 'N (nsw_land_owner) or Y (nsw_foreign_residential)',
    'taxableValue': 'ext.assets[0].value (taxable land value, AUD)',
    'foreignResidentialValue': 'ext.assets[0].value if foreign == Y else 0',
}


def snap(x):
    return int(round(x))


def points():
    pts = []
    for fam, foreign in (('nsw_land_owner', 'N'), ('nsw_foreign_residential', 'Y')):
        for v in VALUES:
            fv = v if foreign == 'Y' else 0
            case = {
                'ext': {'assets': [{'kind': 'land', 'region': 'NSW', 'value': v}]},
                'taxable_value': v,
                'foreign': foreign,
                'foreign_residential_value': fv,
            }
            if foreign == 'Y':
                case['adults'] = [{'nonResident': True}]
            pts.append({
                'family': fam,
                'case': case,
                'amount': v,
                'edges': EDGES,
            })
    return pts


def run(case):
    assets = (case.get('ext') or {}).get('assets') or []
    val = snap(case.get('taxable_value', assets[0]['value'] if assets else 0))
    foreign = case.get('foreign', 'N')
    fval = snap(case.get('foreign_residential_value', val if foreign == 'Y' else 0))
    form = {
        'taxYear': '2026',
        'foreign': foreign,
        'taxableValue': str(val),
        'foreignResidentialValue': str(fval),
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
        msg = d.get('message', '')
        m = re.search(r'Total payable\s*</td>\s*<td[^>]*>\$([0-9,]+(?:\.[0-9]+)?)', msg)
        if not m:
            raise FetchError('no Total payable in: %s' % msg[:200])
        tot = float(m.group(1).replace(',', ''))
        return {'4100': tot}

    return cached(ID, form, get, parse)
