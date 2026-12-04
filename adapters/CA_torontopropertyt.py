"""Canada (Ontario / City of Toronto): 2026 Property Tax Rates (City + Education + City Building Fund).
URL: https://www.toronto.ca/services-payments/property-taxes-utilities/property-tax/property-tax-calculator/
Rates source saved once: raw/CA_torontopropertyt/rates.html (https://www.toronto.ca/services-payments/property-taxes-utilities/property-tax/property-tax-rates-and-fees/).
Heading 4100 (recurrent taxes on immovable property; model gap: CA model does not compute municipal/education property tax).
"""
import html as _html, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CA_torontopropertyt'
URL = 'https://www.toronto.ca/services-payments/property-taxes-utilities/property-tax/property-tax-calculator/'
RATES_URL = 'https://www.toronto.ca/services-payments/property-taxes-utilities/property-tax/property-tax-rates-and-fees/'
# CaGlobal 4100 models City of Toronto 2026 residential property tax only (via assets[] realEstate + Toronto).
# Non-residential classes (Multi-Residential, Commercial, Industrial, Pipelines, Farmlands, Managed Forests) are not modelled.
CLASSES = [
    ('Residential', 'residential'),
]
ASSESSED_VALUES = [250000, 500000, 750000, 1000000, 2000000]

META = {
    'id': ID,
    'country': 'CA',
    'tax': 'City of Toronto 2026 Property Tax (City + Education + City Building Fund)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'html-form',
    'case_kind': 'household',
    'points': True,
    'currency': 'CAD',
    'url': URL,
    'headings': {
        '4100': 'Total municipal, education, and City Building Fund property tax (CAD)',
    },
    'families': [
        {
            'name': fam,
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'ON'}},
        }
        for _, fam in CLASSES
    ],
    'range': [250000, 2000000],
    'step': 250000,
    'edges': [],
    'law_urls': [URL, RATES_URL],
}

INPUTS = {
    'assessed value (CVA)': 'extra.assessed_value / wages (CAD)',
    'property class': 'family (residential, multi_residential, new_multi_residential, commercial, industrial, pipelines, farmlands, managed_forests)',
    'municipality / province': 'City of Toronto, Ontario (ON)',
}


def _load_rates():
    src = os.path.join(F.raw_dir(ID), 'rates.html')
    with open(src, encoding='utf-8') as f:
        text = f.read()
    if '2026 Property Tax Rates' not in text:
        raise ValueError('2026 Property Tax Rates heading not found in rates.html')
    rates = {}
    for m in re.finditer(r'<tr[^>]*>(.*?)</tr>', text, re.S):
        cells = [_html.unescape(re.sub(r'<[^>]+>', '', c)).strip()
                 for c in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>', m.group(1), re.S)]
        if len(cells) >= 5 and cells[4].endswith('%'):
            cls_name = cells[0].strip()
            rates[cls_name] = float(cells[4].rstrip('%')) / 100.0
    return rates


_RATES = None


def get_rates():
    global _RATES
    if _RATES is None:
        _RATES = _load_rates()
    return _RATES


def points():
    rates = get_rates()
    pts = []
    for cls_name, fam in CLASSES:
        if cls_name not in rates:
            raise KeyError(f'Missing 2026 rate for {cls_name}')
        rate = rates[cls_name]
        for val in ASSESSED_VALUES:
            tax = round(val * rate, 2)
            case = {
                'wages': 0,
                'age': 40,
                'married': False,
                'children': [],
                'household': {'region': 'ON'},
                'ext': {'assets': [{'kind': 'home', 'region': 'Toronto', 'value': val}]},
                'extra': {'assessed_value': val, 'property_class': cls_name, 'municipality': 'Toronto'},
            }
            pts.append(F.pt(fam, case, val, {'4100': tax}, note=f'{cls_name} rate {rate*100:.6f}%'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='rates.html')


def snap(x):
    return int(round(x))
