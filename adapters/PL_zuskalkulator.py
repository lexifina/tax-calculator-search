"""Official calculator adapter: Poland ZUS roczna składka zdrowotna (annual health contribution calculator).
Kind: html-form. Endpoint: ZUS portal portlet action save."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'PL_zuskalkulator'
URL = 'https://www.zus.pl/firmy/przedsiebiorco-przeczytaj-wazne/kalkulator-rocznej-skladki-zdrowotnej'
PORTLET = 'zusannualhealthcontributionportlet_WAR_zuspolishdealcalculatorportlet_INSTANCE_P6PjMlE8vMRU'
ACTION_URL = (
    'https://www.zus.pl/firmy/przedsiebiorco-przeczytaj-wazne/kalkulator-rocznej-skladki-zdrowotnej'
    '?p_p_id=%s&p_p_lifecycle=0&p_p_state=normal&p_p_mode=view&_%s_action=save' % (PORTLET, PORTLET)
)

META = {
    'id': ID,
    'country': 'PL',
    'tax': 'annual health insurance contribution (roczna składka zdrowotna)',
    'tax_year': '2025',
    'model_year': 2025,
    'url': URL,
    'kind': 'html-form',
    'currency': 'PLN',
    'headings': {
        '2100': 'Roczna składka na ubezpieczenie zdrowotne (PLN)',
    },
    'families': [
        {'name': 'self_employed_scale', 'income_key': 'selfEmployment', 'case': {'age': 40}},
    ],
    'range': [12000, 480000],
    'step': 1000,
    'edges': [41994, 60000, 120000],
    'law_urls': ['https://isap.sejm.gov.pl/isap.nsf/DocDetails.xsp?id=WDU20042102135'],
    'law_keywords': ['składka na ubezpieczenie zdrowotne', 'zasady ogólne', 'roczne rozliczenie'],
}

INPUTS = {
    'periodYear': 'Tax year (2025)',
    'formScale': 'Tax form indicator (true for general principles / tax scale)',
    'formScaleIncome': 'Annual business income (PLN)',
    'formScaleMonths': 'Number of insurance coverage months (12)',
}


def snap(x):
    return int(round(x))


def run(case):
    income = float(case.get('selfEmployment') or case.get('wages') or 0.0)
    income_val = max(0.0, income)

    form_data = {
        'periodYear': META['tax_year'],
        'formScale': 'true',
        '_formScale': 'on',
        'formScaleIncome': ('%.2f' % income_val).replace('.', ','),
        'formScaleMonths': '12',
    }

    def fetch_fn():
        st, b = fetch(ACTION_URL, method='POST', data=form_data)
        if st != 200:
            raise FetchError(f'HTTP {st} from ZUS kalkulator')
        return b

    def parse_fn(b):
        text = b.decode('utf-8', errors='ignore')
        hit = re.search(r'Roczna składka</td>\s*<td data-title="Wartość">\s*([0-9][0-9\s\xa0]*,[0-9]{2})\s*zł', text)
        if not hit:
            raise FetchError('Roczna składka field not found in response')
        val_str = re.sub(r'[\s\xa0]+', '', hit.group(1)).replace(',', '.')
        return {'2100': float(val_str)}

    return cached(ID, {'form': form_data}, fetch_fn, parse_fn, ext='html')
