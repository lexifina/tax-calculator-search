"""Canada (Alberta / City of St. Albert): 2026 Property Tax Rates (Municipal + Education + Homeland Housing).
URL: https://stalbert.ca/home/assessment/rates/
Bylaw 18/2026 (2026 Property Tax Rate Bylaw, passed May 2026) and Bylaw 32/2015 (Vacant Residential 7+ years).
Source saved once: raw/CA_stalbert/rates.html.
Heading 4100 (recurrent taxes on immovable property; model gap: CA model does not compute Alberta municipal property tax).
"""
import html as _html
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CA_stalbert'
URL = 'https://stalbert.ca/home/assessment/rates/'
CLASSES = [
    ('residential', 'Total Residential'),
    ('vacant_residential', 'Total Vacant Residential'),
    ('non_residential', 'Total Non-Residential'),
]
ASSESSED_VALUES = [250000, 500000, 750000, 1000000, 2000000]

META = {
    'id': ID,
    'country': 'CA',
    'tax': 'City of St. Albert 2026 Property Tax (Municipal + Education + Homeland Housing)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'html-form',
    'case_kind': 'household',
    'points': True,
    'currency': 'CAD',
    'url': URL,
    'headings': {
        '4100': 'Total municipal, education, and Homeland Housing property tax (CAD)',
    },
    'families': [
        {
            'name': fam,
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'AB'}},
        }
        for fam, _ in CLASSES
    ],
    'range': [250000, 2000000],
    'step': 250000,
    'edges': [],
    'law_urls': [
        'https://stalbert.ca/site/assets/files/1819/bylaw_18-2026_property_tax_rate_bylaw_signed.pdf',
        URL,
    ],
}

INPUTS = {
    'assessed value': 'extra.assessed_value / wages (CAD)',
    'property class': 'family (residential, vacant_residential, non_residential)',
    'municipality / province': 'City of St. Albert, Alberta (AB)',
}


def _load_rates():
    src = os.path.join(F.raw_dir(ID), 'rates.html')
    with open(src, encoding='utf-8') as f:
        raw_html = f.read()
    text = re.sub(r'\s+', ' ', _html.unescape(re.sub(r'<[^>]+>', ' ', raw_html)))
    rates = {}
    for fam, label in CLASSES:
        m = re.search(re.escape(label) + r'\s+([0-9]+\.[0-9]+)', text)
        if not m:
            raise ValueError(f'Missing {label} mill rate in rates.html')
        rates[fam] = float(m.group(1))
    return rates


_RATES = None


def get_rates():
    global _RATES
    if _RATES is None:
        _RATES = _load_rates()
    return _RATES


def points():
    mills = get_rates()
    pts = []
    for fam, label in CLASSES:
        mill = mills[fam]
        for val in ASSESSED_VALUES:
            case = {
                'wages': val,
                'age': 40,
                'married': False,
                'children': [],
                'household': {'region': 'AB'},
                'extra': {'assessed_value': val, 'property_class': fam, 'municipality': 'St. Albert'},
            }
            tax = round(val * mill / 1000.0, 2)
            pts.append(F.pt(fam, case, val, {'4100': tax}, note=f'{label} {mill:.5f} mills'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='rates.html')


def snap(x):
    return int(round(x))
