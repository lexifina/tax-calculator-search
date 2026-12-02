"""Jamaica: Jamaica Customs Agency (JCA) 'What's My Duty?' calculator.
URL: https://jca.gov.jm/e-services/whats-my-duty/
Endpoint: /wp-content/themes/egovenz-child/admin-assets/inc/ajax.php?action=calculate_duty
Kind: html-form (POST ajax).
Case kind: supply (net = goods value in JMD).
Headings:
  5111: General Consumption Tax (GCT, 15 %)
  5112: Environmental Levy (ENV, 0.85 %)
  5121: Import Customs Duty (ICD, 20 %)
"""
import os, sys, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'JM_jcawhatsmyd'
URL = 'https://jca.gov.jm/e-services/whats-my-duty/'
AJAX_URL = 'https://jca.gov.jm/wp-content/themes/egovenz-child/admin-assets/inc/ajax.php?action=calculate_duty'

META = {
    'id': ID,
    'country': 'JM',
    'tax': 'Jamaica Customs Agency import duties and GCT (What\'s My Duty?)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'html-form',
    'case_kind': 'supply',
    'currency': 'JMD',
    'headings': {
        '5111': 'General Consumption Tax (GCT, 15 %)',
        '5112': 'Environmental Levy (ENV, 0.85 %)',
        '5121': 'Import Customs Duty (ICD, 20 %)',
    },
    'families': [
        {
            'name': 'domestic_appliances',
            'income_key': 'net',
            'case': {
                'kind': 'supply',
                'good': 'other',
            },
        },
    ],
    'range': [10000, 1000000],
    'step': 1000,
    'edges': [],
    'law_urls': ['https://jca.gov.jm/'],
    'law_keywords': ['Customs Act', 'General Consumption Tax Act', 'Environmental Protection Levy'],
}

INPUTS = {
    'consignment_value[]': 'net (goods value in JMD)',
    'item_currency': 'JMD (fixed)',
    'freight_charge': '0 (fixed)',
    'insurance_amount': '0 (fixed)',
    'transport_mode': 'AIR (fixed)',
    'tarrif_code[]': '8450111000 (domestic use, fixed)',
    'package_type[]': 'Pallet (fixed)',
}


def snap(x):
    return int(round(x))


def run(case):
    net_val = snap(case.get('net', 50000))
    form = {
        'csrf_token[]': 'nonce_0.123456789',
        'item_currency': 'JMD',
        'freight_charge': '0',
        'insurance_amount': '0',
        'transport_mode': 'AIR',
        'tarrif_code[]': '8450111000',
        'consignment_value[]': str(net_val),
        'supply_unit[]': '1',
        'package_type[]': 'Pallet',
    }

    def get():
        headers = {'X-Requested-With': 'XMLHttpRequest'}
        st, b = fetch(AJAX_URL, 'POST', form, headers)
        if st != 200:
            raise FetchError(f'HTTP {st} from JCA calculator')
        return b

    def parse(b):
        txt = b.decode('utf-8', errors='replace')
        out = {}
        m = re.search(r'GCT\s*@.*?<span class="value">\s*JA\$([0-9,.]+)', txt)
        if m:
            out['5111'] = float(m.group(1).replace(',', ''))
        m = re.search(r'ENV\s*@.*?<span class="value">\s*JA\$([0-9,.]+)', txt)
        if m:
            out['5112'] = float(m.group(1).replace(',', ''))
        m = re.search(r'ICD\s*@.*?<span class="value">\s*JA\$([0-9,.]+)', txt)
        if m:
            out['5121'] = float(m.group(1).replace(',', ''))
        if not out:
            m_tot = re.search(r'Total Duties.*?<span class="value">\s*JA\$([0-9,.]+)', txt)
            if m_tot and float(m_tot.group(1).replace(',', '')) == 0.0:
                out['5111'] = 0.0
                out['5112'] = 0.0
                out['5121'] = 0.0
            else:
                raise FetchError(f'no duty figures parsed: {txt[:200]}')
        return out

    return cached(ID, {'net': net_val}, get, parse)
