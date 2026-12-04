"""Canada (Alberta / City of Calgary): 2027 Pre-Roll Property Tax Calculator.
URL: https://www.calgary.ca/property-owners/taxes/pre-roll-calculator.html
Source saved once: raw/CA_calgaryprerollc2/page.html (embedded JS taxRates.current_year, currentYear=2027).
Heading 4100 (recurrent taxes on immovable property; model gap: CA model does not compute municipal/provincial property tax).
"""
import math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CA_calgaryprerollc2'
URL = 'https://www.calgary.ca/property-owners/taxes/pre-roll-calculator.html'
CLASSES = [
    ('res', 'residential', 'Residential'),
    ('nonres', 'non_residential', 'Non-Residential'),
    ('farm', 'farm', 'Farm Land'),
]
ASSESSED_VALUES = [250000, 500000, 750000, 1000000, 2000000]

MUNI_KEYS = [
    'current_municipal_tax_RN',
    'current_municipal_council_budget_decision',
    'current_municipal_rebate',
    'current_municipal_revenue_shift',
    'current_flow_through',
]
PROV_KEYS = [
    'current_provincial_tax_RN',
    'current_provincial_budget_decision',
    'current_provincial_catch_up',
]

META = {
    'id': ID,
    'country': 'CA',
    'tax': 'City of Calgary 2027 Pre-Roll Property Tax (Municipal + Provincial Education)',
    'tax_year': '2027',
    'model_year': 2026,
    'kind': 'html-form',
    'case_kind': 'household',
    'points': True,
    'currency': 'CAD',
    'url': URL,
    'headings': {
        '4100': 'Total municipal and provincial property tax (CAD)',
    },
    'families': [
        {
            'name': fam,
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'AB'}},
        }
        for _, fam, _ in CLASSES
    ],
    'range': [250000, 2000000],
    'step': 250000,
    'edges': [],
    'law_urls': [URL],
}

INPUTS = {
    'assessed value': 'extra.assessed_value / wages (CAD)',
    'property class': 'family (residential, non_residential, farm)',
    'municipality / province': 'City of Calgary, Alberta (AB)',
}


def _js_round2(x):
    return math.floor(float(f'{x:.15g}') * 100.0 + 0.5) / 100.0


def _load_rates():
    src = os.path.join(F.raw_dir(ID), 'page.html')
    with open(src, encoding='utf-8') as f:
        html = f.read()
    m_yr = re.search(r'var\s+currentYear\s*=\s*(\d+)\s*;', html)
    if not m_yr or m_yr.group(1) != '2027':
        raise ValueError(f'Expected currentYear=2027 in page.html, got {m_yr.group(1) if m_yr else None}')
    vars_found = {}
    for m in re.finditer(r'var\s+((?:res|nonres|farm)_current_[A-Za-z0-9_]+)\s*=\s*(-?[0-9.]+)\s*;', html):
        vars_found[m.group(1)] = float(m.group(2))
    rates = {}
    for cls_prefix, _, _ in CLASSES:
        muni = [vars_found[f'{cls_prefix}_{k}'] for k in MUNI_KEYS]
        prov = [vars_found[f'{cls_prefix}_{k}'] for k in PROV_KEYS]
        rates[cls_prefix] = (muni, prov)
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
    for cls_prefix, fam, label in CLASSES:
        muni, prov = rates[cls_prefix]
        tot_rate = sum(muni) + sum(prov)
        for val in ASSESSED_VALUES:
            muni_tax = sum(_js_round2(r * val) for r in muni)
            prov_tax = sum(_js_round2(r * val) for r in prov)
            total_tax = round(muni_tax + prov_tax, 2)
            case = {
                'wages': val,
                'age': 40,
                'married': False,
                'children': [],
                'household': {'region': 'AB'},
                'extra': {'assessed_value': val, 'property_class': label, 'municipality': 'Calgary'},
            }
            pts.append(F.pt(fam, case, val, {'4100': total_tax},
                            note=f'{label} muni={muni_tax:.2f} prov={prov_tax:.2f} rate={tot_rate:.7f}'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='page.html')


def snap(x):
    return int(round(x))
