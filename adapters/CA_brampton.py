"""Canada (Ontario / City of Brampton): 2026 Property Tax Rates (City + Region of Peel + Education).
URL: https://www.brampton.ca/EN/residents/Taxes-Assessment/taxation/Pages/Tax-Rates.aspx
Source saved once: raw/CA_brampton/source.html (WPQ3ListData = Residential classes, WPQ4ListData = Non-Residential classes).
Heading 4100 (recurrent taxes on immovable property; model gap: CA model does not compute municipal/regional/education property tax).
2026 Education rates confirmed in O. Reg. 400/98 under the Education Act (s. 1(1) 0.153%, s. 1(2) 0.03825%, Table 1 Peel 0.880000%).
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CA_brampton'
URL = 'https://www.brampton.ca/EN/residents/Taxes-Assessment/taxation/Pages/Tax-Rates.aspx'
CLASSES = [
    ('RT', 'residential', 'Residential'),
    ('MT', 'multi_residential', 'Multi-Residential'),
    ('CT', 'commercial', 'Commercial Taxable Full Rate'),
    ('IT', 'industrial', 'Industrial Taxable Full Rate'),
    ('FT', 'farmland', 'Farmland'),
]
ASSESSED_VALUES = [250000, 500000, 750000, 1000000, 2000000]

META = {
    'id': ID,
    'country': 'CA',
    'tax': 'City of Brampton 2026 Property Tax (City + Region of Peel + Education)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'html-form',
    'case_kind': 'household',
    'points': True,
    'currency': 'CAD',
    'url': URL,
    'headings': {
        '4100': 'Total municipal, regional (Peel), and education property tax (CAD)',
    },
    'families': [
        {
            'name': fam,
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'ON'}},
        }
        for _, fam, _ in CLASSES
    ],
    'range': [250000, 2000000],
    'step': 250000,
    'edges': [],
    'law_urls': [
        'https://www.ontario.ca/laws/regulation/980400',
        URL,
    ],
}

INPUTS = {
    'assessed value (CVA)': 'extra.assessed_value / wages (CAD)',
    'property class': 'family (RT, MT, CT, IT, FT)',
    'municipality / province': 'City of Brampton, Region of Peel, Ontario (ON)',
}


def _parse_wpq_rows(html, var_name):
    marker = f'var {var_name} = '
    idx = html.find(marker)
    if idx < 0:
        raise ValueError(f'{var_name} not found in source.html')
    decoder = json.JSONDecoder()
    data, _ = decoder.raw_decode(html, idx + len(marker))
    return data['Row']


def _load_rates():
    src = os.path.join(F.raw_dir(ID), 'source.html')
    with open(src, encoding='utf-8') as f:
        html = f.read()
    rows = _parse_wpq_rows(html, 'WPQ3ListData') + _parse_wpq_rows(html, 'WPQ4ListData')
    rates = {}
    for r in rows:
        if r.get('Tax_x0020_Year') != '2026':
            continue
        code = r.get('Tax_x0020_Class', '').strip()
        tot_str = r.get('Total_x0020_Tax_x0020_Rate', '').strip().rstrip('%')
        if code and tot_str:
            rates[code] = float(tot_str) / 100.0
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
    for code, fam, label in CLASSES:
        if code not in rates:
            raise KeyError(f'Missing 2026 rate for {code} ({label})')
        rate = rates[code]
        for val in ASSESSED_VALUES:
            case = {
                'wages': val,
                'age': 40,
                'married': False,
                'children': [],
                'household': {'region': 'ON'},
                'extra': {'assessed_value': val, 'property_class': code, 'municipality': 'Brampton'},
            }
            tax = round(val * rate, 2)
            pts.append(F.pt(fam, case, val, {'4100': tax}, note=f'{code} rate {rate*100:.6f}%'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.html')


def snap(x):
    return int(round(x))
