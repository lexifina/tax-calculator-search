"""Jordan ISTD Personal Income Tax Calculator (2020 onwards).
Official URL: https://es.istd.gov.jo/query/NewTaxCalculate.aspx
"""
import os, sys, re, urllib.request, urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from net import fetch, FetchError, Refused

ID = 'JO_esnewtaxcalc'
FORM_URL = 'https://es.istd.gov.jo/query/NewTaxCalculate.aspx'
HOST = net.host_of(FORM_URL)

META = {
    'id': ID,
    'country': 'JO',
    'tax': 'personal income tax',
    'tax_year': '2020',
    'model_year': 2025,
    'url': FORM_URL,
    'kind': 'html-form',
    'currency': 'JOD',
    'headings': {
        '1100': 'Income Tax (ضريبة الدخل المستحقة سنوياً)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 35}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 35, 'married': True}},
    ],
    'range': [5000, 60000],
    'step': 500,
    'edges': [9000, 14000, 18000, 19000, 24000, 29000, 34000],
}

INPUTS = {
    'TextBox1': 'wages',
    'a': 'married',
}

VIEWSTATE = '/wEPDwUJOTk1MDM1NTI4D2QWAgIBD2QWAgIDD2QWAmYPZBYIAgkPFgIeB1Zpc2libGVoZAILDxYCHwBoZAIPDxYCHwBoZAIRDxYCHwBoZBgBBR5fX0NvbnRyb2xzUmVxdWlyZVBvc3RCYWNrS2V5X18WBAUMUmFkaW9CdXR0b24xBQxSYWRpb0J1dHRvbjIFDFJhZGlvQnV0dG9uMgUMSW1hZ2VCdXR0b24xife7m99Pv89ds9/rJnXACtFjyzpPEYrpGk3d/+kUyBE='
VIEWSTATEGENERATOR = '40BE40A3'
EVENTVALIDATION = '/wEdAApZMTI8Bc7Om2WR3D1vjJdJESCFkFW/RuhzY1oLb/NUVL/+sX0iK7No5jJSfouY1gZL7uCJEY2FcYrS1x/YfvI+UtbftlTHOuJohGlPvAevnumQAq8eUWZ5ZSknq1PiLiodp1z+nYWZ+pirZkxjR3dzGdUYX0GGVQ+LuwlZTzymI+4b++gR/L7u4jOLZG/Hp9UsAWVnONJJC4aJYHQVhvE3fEg4EKvDj3SwqSDYRKuNCndfcFikSczE5juj3S/8Q9M='

def snap(x):
    return int(round(x))

def _parse(b):
    body = b.decode('utf-8', errors='replace')
    m = re.search(r'id="TextBox16"[^>]*value="([^"]*)"', body)
    if not m:
        raise FetchError(f'Could not parse TextBox16 from response: {body[:300]}')
    val_str = m.group(1).strip()
    try:
        monthly_tax = float(val_str)
    except ValueError:
        monthly_tax = 0.0
    annual_tax = round(monthly_tax * 12.0, 2)
    return {'1100': annual_tax}

def run(case):
    w = int(round(case.get('wages', 0)))
    is_married = bool(case.get('married', False))
    radio = 'RadioButton2' if is_married else 'RadioButton1'
    
    key = {'wages': w, 'married': is_married}
    
    def fetch_fn():
        payload = {
            'ScriptManager1': 'UpdatePanel|ImageButton1',
            '__VIEWSTATE': VIEWSTATE,
            '__VIEWSTATEGENERATOR': VIEWSTATEGENERATOR,
            '__EVENTVALIDATION': EVENTVALIDATION,
            'TextBox1': str(w),
            'a': radio,
            'TextBox12': '0',
            'ImageButton1.x': '10',
            'ImageButton1.y': '10',
        }
        data = urllib.parse.urlencode(payload)
        headers = {
            'Content-Type': 'application/x-www-form-urlencoded',
        }
        st, b = fetch(FORM_URL, method='POST', data=data, headers=headers)
        if st >= 400:
            raise FetchError(f'HTTP {st} from {FORM_URL}')
        return b

    return cached(ID, key, fetch_fn, _parse, ext='html')
