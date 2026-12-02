"""Queensland: Queensland Revenue Office Transfer Duty Estimator (alias/redirect URL). case_kind transfer (4400).
URL: https://qro.qld.gov.au/duties/transfer-duty/transfer-duty-estimator/"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
import AU_qrotransferd
import net
from net import FetchError

ID = 'AU_qrotransferd2'
URL = 'https://qro.qld.gov.au/duties/transfer-duty/transfer-duty-estimator/'

META = dict(AU_qrotransferd.META)
META['id'] = ID
META['url'] = URL

INPUTS = dict(AU_qrotransferd.INPUTS)

snap = AU_qrotransferd.snap


def run(case):
    price = snap(case['price'])
    date_iso = case.get('date', '2025-09-15')
    y, m, d = date_iso.split('-')
    date_str = '%s/%s/%s' % (d, m, y)

    if case.get('first_home'):
        prop = 'My first home (a home that has previously been lived in or sold as a place of residence)'
    elif case.get('asset_kind') == 'home':
        prop = 'My home (second or subsequent home)'
    else:
        prop = 'Another type of property (e.g. investment property, vacant land)'

    key = {'prop': prop, 'date': date_str, 'price': price}

    def get():
        if net.NONET:
            raise FetchError('offline (--no-net)')
        val = AU_qrotransferd._eval(prop, date_str, price)
        return json.dumps({'duty': val}).encode()

    def parse(b):
        d_ = json.loads(b)
        return {'4400': round(float(d_['duty']), 2)}

    return cached(ID, key, get, parse)

