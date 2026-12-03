"""Georgia: Revenue Service (rs.ge) Import Customs Duty Calculator.

Calculator URL: https://www.rs.ge/EservicesTaxCalculator?cat=1&tab=1
Live POST endpoint: https://www.rs.ge/RsGe.Module/CustomsCalculator/ButtonClick
Heading:
- 5123: Import duty (Tax Code of Georgia Art. 197, GEL)
"""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'GE_rseservicest'
URL = 'https://www.rs.ge/EservicesTaxCalculator?cat=1&tab=1'
POST_URL = 'https://www.rs.ge/RsGe.Module/CustomsCalculator/ButtonClick'

META = {
    'id': ID,
    'country': 'GE',
    'tax': 'Import customs duty (rs.ge EservicesTaxCalculator)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'html-form',
    'case_kind': 'supply',
    'currency': 'GEL',
    'range': [500, 10000],
    'step': 2500,
    'headings': {
        '5123': 'Import duty (Tax Code of Georgia Art. 197, GEL)',
    },
    'families': [
        {
            'name': 'duty_12pct_tomatoes',
            'income_key': 'net',
            'spacing': 'linear',
            'range': [500, 10000],
            'step': 2500,
            'edges': [500, 1000, 2000, 5000, 10000],
            'case': {
                'kind': 'supply',
                'cnHeading': '07020000000',
                'rateClass': 12,
                'transport': 0,
                'other': 0,
                'exemptImportDuty': False,
            },
        },
        {
            'name': 'duty_12pct_with_freight',
            'income_key': 'net',
            'spacing': 'linear',
            'range': [1000, 5000],
            'step': 2000,
            'edges': [1000, 2000, 5000],
            'case': {
                'kind': 'supply',
                'cnHeading': '07020000000',
                'rateClass': 12,
                'transport': 500,
                'other': 100,
                'exemptImportDuty': False,
            },
        },
        {
            'name': 'duty_5pct_cheese',
            'income_key': 'net',
            'spacing': 'linear',
            'range': [500, 10000],
            'step': 2500,
            'edges': [500, 1000, 2000, 5000, 10000],
            'case': {
                'kind': 'supply',
                'cnHeading': '04061030000',
                'rateClass': 5,
                'transport': 200,
                'other': 0,
                'exemptImportDuty': False,
            },
        },
        {
            'name': 'duty_0pct_notebooks',
            'income_key': 'net',
            'spacing': 'linear',
            'range': [1000, 5000],
            'step': 2000,
            'edges': [1000, 2000, 5000],
            'case': {
                'kind': 'supply',
                'cnHeading': '84713000000',
                'rateClass': 0,
                'transport': 300,
                'other': 0,
                'exemptImportDuty': False,
            },
        },
        {
            'name': 'duty_12pct_exempt',
            'income_key': 'net',
            'spacing': 'linear',
            'range': [1000, 5000],
            'step': 2000,
            'edges': [1000, 2000, 5000],
            'case': {
                'kind': 'supply',
                'cnHeading': '07020000000',
                'rateClass': 12,
                'transport': 0,
                'other': 0,
                'exemptImportDuty': True,
            },
        },
    ],
}

INPUTS = {
    'txtCode1': '11-digit Georgian HS/CN commodity code (cnHeading)',
    'txtPrice1': 'Goods price in GEL (net)',
    'txtTransport1': 'Transport cost in GEL (transport)',
    'txtOther1': 'Other customs-value costs in GEL (other)',
    'CheckBox2': 'Import duty exemption flag (exemptImportDuty)',
}

_TOKEN_CACHE = None


def _get_token(refresh=False):
    global _TOKEN_CACHE
    if _TOKEN_CACHE and not refresh:
        return _TOKEN_CACHE
    st, html = fetch(URL)
    if st != 200:
        raise FetchError('token page HTTP %s' % st)
    if isinstance(html, bytes):
        html = html.decode('utf-8', 'ignore')
    toks = re.findall(r'name="__RequestVerificationToken"[^>]*value="([^"]+)"', html)
    if not toks:
        raise FetchError('no __RequestVerificationToken in EservicesTaxCalculator page')
    _TOKEN_CACHE = toks[-1]
    return _TOKEN_CACHE


def snap(x):
    return round(float(x), 2)


def run(case):
    code = str(case.get('cnHeading', '07020000000'))
    price = snap(case.get('net', 1000))
    tr = snap(case.get('transport', 0))
    oth = snap(case.get('other', 0))
    exempt = bool(case.get('exemptImportDuty', False))

    key_data = {
        'code': code,
        'price': price,
        'transport': tr,
        'other': oth,
        'exempt': exempt,
    }

    def get():
        tok = _get_token()
        form = {
            'lang': 'en',
            'IDN': '',
            'txtCode1': code,
            'txtPrice1': f'{price:.2f}',
            'lstPriceCur': 'GEL',
            'txtTransport1': f'{tr:.2f}',
            'lstTranCur': 'GEL',
            'txtOther1': f'{oth:.2f}',
            'lstOtherCur': 'GEL',
            'txtParam1': '',
            'txtParam2': '',
            'txtParam3': '',
            'CheckBox3': 'false',
            'CheckBox2': 'true' if exempt else 'false',
            'CheckBox4': 'false',
            '__RequestVerificationToken': tok,
        }
        hdrs = {'X-Requested-With': 'XMLHttpRequest', 'Referer': URL}
        st, b = fetch(POST_URL, 'POST', form, hdrs)
        if st != 200:
            tok = _get_token(refresh=True)
            form['__RequestVerificationToken'] = tok
            st, b = fetch(POST_URL, 'POST', form, hdrs)
        if st != 200:
            raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        d = json.loads(b)
        if 'Label1' not in d or d['Label1'] in (None, ''):
            raise FetchError('missing Label1 in response: %r' % (d,))
        duty = float(str(d['Label1']).replace(',', '').strip())
        return {'5123': duty}

    return cached(ID, key_data, get, parse)
