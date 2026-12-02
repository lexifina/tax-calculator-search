"""United States (New York): Department of Taxation and Finance 2023 Personal Income Tax Table (IT-201-I).
URL: https://www.tax.ny.gov/pit/file/tax-tables/it201i-2023.htm#nys
Fixed-point adapter. Source saved once: raw/US_taxit201i2022/page.html.
Official 2023 New York State Tax Table for Form IT-201, line 39.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_taxit201i2022'
URL = 'https://www.tax.ny.gov/pit/file/tax-tables/it201i-2023.htm#nys'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'New York State personal income tax table (IT-201-I)',
    'tax_year': '2023',
    'model_year': 2023,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'New York State personal income tax (IT-201 line 39)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'state': 'NY'}}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'state': 'NY'}}},
    ],
    'range': [500, 65000],
    'step': 50,
    'edges': [8500, 11700, 13900, 21400],
    'note': 'Official 2023 New York State personal income tax table (Form IT-201-I Line 39).',
}

INPUTS = {
    'taxable_income': 'wages (New York taxable income, Form IT-201 line 38)',
    'filing_status': 'Single / Married filing jointly',
}

# Income (low end of bracket): (single_tax, married_tax)
TABLE_DATA = {
    500: (21, 21),
    1000: (41, 41),
    2500: (101, 101),
    5000: (201, 201),
    7500: (301, 301),
    10000: (409, 401),
    12500: (527, 501),
    15000: (662, 601),
    17500: (799, 703),
    20000: (937, 815),
    25000: (1212, 1051),
    30000: (1487, 1319),
    35000: (1762, 1594),
    38250: (1941, 1773),
    40000: (2037, 1869),
    45000: (2312, 2144),
    50000: (2587, 2419),
    55000: (2862, 2694),
    60000: (3137, 2969),
    64950: (3409, 3241),
}

EDGES = [8500, 11700, 13900, 21400]


def points():
    pts = []
    # Single
    for inc, (s_tax, _) in TABLE_DATA.items():
        case = {'wages': inc, 'age': 40, 'married': False, 'children': [], 'household': {'state': 'NY'}}
        pts.append(F.pt('single', case, inc, {'1100:@state': float(s_tax)}, EDGES))
    # Married
    for inc, (_, m_tax) in TABLE_DATA.items():
        case = {'wages': inc, 'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'state': 'NY'}}
        pts.append(F.pt('married', case, inc, {'1100:@state': float(m_tax)}, EDGES))
    return F.number(pts)


_fixed_runner = F.runner(ID, points, raw_name='page.html')


def run(case):
    return _fixed_runner(case)


def snap(x):
    return int(round(x))
