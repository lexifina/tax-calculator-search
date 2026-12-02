"""Missouri Department of Revenue Motor Vehicle, Trailer, ATV and Watercraft Tax Calculator.
case_kind vehicle (OECD 5200 / 5112).
Calculates Missouri state (4.225%) and local (Cole County / Jefferson City 3.625%) sales/use tax
on motor vehicle purchase (total 7.85%) under Chapter 144 RSMo.
"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'US_sastc'
URL = 'https://sa.dor.mo.gov/mv/stc/Home/CalculateSalesTax'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Missouri motor vehicle sales and use tax, Department of Revenue',
    'tax_year': '2025',
    'model_year': 2025,
    'url': 'https://sa.dor.mo.gov/mv/stc/',
    'kind': 'html-form',
    'case_kind': 'vehicle',
    'currency': 'USD',
    'headings': {'5200': 'Total vehicle sales and use tax due, USD'},
    'families': [
        {
            'name': 'passenger_car_cole',
            'income_key': 'value',
            'case': {
                'kind': 'vehicle',
                'vehicleKind': 'car',
                'registeredThisYear': True,
                'household': {'region': 'MO'},
            },
        },
    ],
    'range': [1000, 100000],
    'step': 1000,
    'edges': [10000, 25000, 50000],
    'law_urls': ['https://revisor.mo.gov/main/OneSection.aspx?section=144.020'],
    'law_keywords': ['RSMo 144.020', 'motor vehicle sales tax', 'Missouri Department of Revenue'],
}

INPUTS = {
    'NetPrice': 'value (assets[].value)',
    'PhysicalAddress.County': 'Cole',
    'Tax.SelectedSalesTax': '0758',
}


def snap(x):
    return int(round(x))


def run(case):
    val = snap(case.get('value', case.get('listPrice', 0)))
    form = {
        'PhysicalAddress.County': 'Cole',
        'NetPrice': str(val),
        'Display': 'True',
        'DisplaySale': 'True',
        'DisplayUse': 'True',
        'TaxInfo.StateTaxRate': '',
        'Revalidate': 'True',
        'IsMissouriDealer': 'True',
        'Tax.InsideTheCity': 'True',
        'Tax.SelectedSalesTax': '0758',
    }

    def get():
        headers = {
            'X-Requested-With': 'XMLHttpRequest',
            'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
        }
        st, b = fetch(URL, 'POST', data=form, headers=headers)
        if st != 200:
            raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        text = b.decode('utf-8', 'ignore') if isinstance(b, bytes) else str(b)
        m = re.search(r'Total Tax Due[^$]*\$([\d,]+\.?\d*)', text)
        if not m:
            raise FetchError('calculator missing Total Tax Due: %s' % text[:200])
        total_tax = float(m.group(1).replace(',', ''))
        return {'5200': total_tax}

    return cached(ID, {'form': form}, get, parse)
