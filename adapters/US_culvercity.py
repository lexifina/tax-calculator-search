"""Culver City, CA: Real Property Transfer Tax calculator (Measure RE).
POST web.culvercity.gov/taxcalculator/ (ASP.NET form). case_kind transfer (4400).
Rates under Measure RE:
  Under $1,500,000: 0.45% ($4.50 per $1,000)
  $1,500,000 to $2,999,999: 1.5% ($15.00 per $1,000)
  $3,000,000 to $9,999,999: 3.0% ($30.00 per $1,000)
  $10,000,000 and above: 4.0% ($40.00 per $1,000)
"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'US_culvercity'
URL = 'https://web.culvercity.gov/taxcalculator/'
META = {
    'id': ID,
    'country': 'US',
    'tax': 'Culver City (CA) Real Property Transfer Tax',
    'tax_year': '2025',
    'model_year': 2025,
    'url': URL,
    'kind': 'html-form',
    'case_kind': 'transfer',
    'currency': 'USD',
    'headings': {'4400': 'Culver City Real Property Transfer Tax, USD'},
    'families': [
        {
            'name': 'residential',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
                'region': 'CA',
            },
        },
    ],
    'range': [50000, 5000000],
    'step': 1000,
    'edges': [1499999, 1500000, 1500001, 2999999, 3000000, 3000001],
    'law_urls': [
        'https://web.culvercity.gov/taxcalculator/',
        'https://www.culvercity.org/City-Hall/Finance/Measure-RE-Real-Property-Transfer-Tax',
    ],
    'law_keywords': ['Measure RE', 'Real Property Transfer Tax', 'Culver City Municipal Code Chapter 11.05'],
}
INPUTS = {
    'txtPrice': 'price (purchases[].price)',
}


def snap(x):
    return int(round(x))


def run(case):
    price = snap(case.get('price', 0))
    form = {
        '__EVENTTARGET': '',
        '__EVENTARGUMENT': '',
        '__VIEWSTATE': '5kkN4kMhzXQvT3/OgFfzdltEUDgcZY1NCOmCx2OgRYR/11BkSqJFu/5Gc814CAXbbfhGogk0R7V0DG2a897d/lMG+pw8hBZl1VuHHku4rYY=',
        '__VIEWSTATEGENERATOR': '314E95FF',
        '__EVENTVALIDATION': 'PZgA74TL9K0vN0gkJ5WpGxTVV7lWHVPQ1rKjHbEGgvcbStQKU9AwWBJHHm/Yci8lCE9c6EAkgzWFi+vojNQ0bgk6XNlBfRcscKXLp/khEBmtolu8PFGjplGfDHZZxBX1laGFNk2DajEsMvBaaYItlw==',
        'txtPrice': str(price),
        'btnCalculate': 'Calculate Tax',
    }

    def get():
        st, b = fetch(URL, 'POST', form)
        if st != 200:
            raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        text = b.decode('utf-8', 'ignore') if isinstance(b, bytes) else b
        m = re.search(r'id="lblTaxInfo"[^>]*>\s*\$?([\d,]+(?:\.\d+)?)', text)
        if not m:
            m = re.search(r'lblTaxInfo.*?>\s*\$?([\d,]+(?:\.\d+)?)', text)
        if not m:
            raise FetchError('no Tax in response: %s' % text[:100])
        return {'4400': float(m.group(1).replace(',', ''))}

    return cached(ID, {'price': price}, get, parse, ext='html')
