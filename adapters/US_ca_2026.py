"""United States (California): EDD 2026 Withholding Schedules - Method B (Exact Calculation Method).
URL: https://edd.ca.gov/siteassets/files/pdf_pub_ctr/26methb.pdf
Fixed-point adapter. Source saved in raw/US_ca_2026/source.txt.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_ca_2026'
URL = 'https://edd.ca.gov/siteassets/files/pdf_pub_ctr/26methb.pdf'
RAW_FILE = os.path.join(F.raw_dir(ID), 'source.txt')

META = {
    'id': ID,
    'country': 'US',
    'tax': 'California personal income tax withholding (2026 Method B Annual)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'California personal income tax [1100]',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'usState': 'CA'}}},
        {'name': 'married_no_earner_2c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'CA'}}},
        {'name': 'hoh_1c', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [8], 'household': {'usState': 'CA'}}},
    ],
    'range': [5000, 300000],
    'step': 1000,
    'edges': [16785, 18896, 31970, 33570, 37791, 47158, 63248, 63940, 78430, 94316, 126496, 156860],
    'note': 'CA EDD 2026 Withholding Schedules Method B (26methb.pdf): Tables 1, 3, 4, 5, 6, 7 (Annual) + Example F.',
}

INPUTS = {
    'wages': 'annual gross wages',
    'married': 'Single (Table 5) vs Married (Table 6) vs HOH (Table 7)',
    'children': 'regular withholding allowances on DE 4 (1 self + 1 spouse if married + children) at $168.30 each',
}

EDGES_SINGLE = [16785, 18896, 31970, 47158, 63248, 78430]
EDGES_MARRIED = [33570, 37791, 63940, 94316, 126496, 156860]
EDGES_HOH = [33585, 37791, 63942, 79128, 95217, 110402]

INCOMES = [
    10000, 15000, 18896, 20000, 25000, 31970, 37791, 40000, 47158, 57000,
    60000, 63248, 75000, 78430, 94316, 100000, 126496, 156860, 200000, 300000,
]

# (lo, hi, rate, base_tax)
TABLE5_SINGLE = [
    (0, 11079, 0.0110, 0.00),
    (11079, 26264, 0.0220, 121.87),
    (26264, 41452, 0.0440, 455.94),
    (41452, 57542, 0.0660, 1124.21),
    (57542, 72724, 0.0880, 2186.15),
    (72724, 371479, 0.1023, 3522.17),
    (371479, 445771, 0.1133, 34084.81),
    (445771, 742953, 0.1243, 42502.09),
    (742953, 1000000, 0.1353, 79441.81),
    (1000000, None, 0.1463, 114220.27),
]

TABLE6_MARRIED = [
    (0, 22158, 0.0110, 0.00),
    (22158, 52528, 0.0220, 243.74),
    (52528, 82904, 0.0440, 911.88),
    (82904, 115084, 0.0660, 2248.42),
    (115084, 145448, 0.0880, 4372.30),
    (145448, 742958, 0.1023, 7044.33),
    (742958, 891542, 0.1133, 68169.60),
    (891542, 1000000, 0.1243, 85004.17),
    (1000000, 1485906, 0.1353, 98485.50),
    (1485906, None, 0.1463, 164228.58),
]

TABLE7_HOH = [
    (0, 22173, 0.0110, 0.00),
    (22173, 52530, 0.0220, 243.90),
    (52530, 67716, 0.0440, 911.75),
    (67716, 83805, 0.0660, 1579.93),
    (83805, 98990, 0.0880, 2641.80),
    (98990, 505208, 0.1023, 3978.08),
    (505208, 606251, 0.1133, 45534.18),
    (606251, 1000000, 0.1243, 56982.35),
    (1000000, 1010417, 0.1353, 105925.35),
    (1010417, None, 0.1463, 107334.77),
]


def _lookup_table(taxable, table):
    if taxable <= 0:
        return 0.0
    for lo, hi, rate, base in table:
        if hi is None or taxable <= hi:
            return round((taxable - lo) * rate, 2) + base
    return 0.0


def calc_ca_withholding(gross, married=False, children=0):
    allowances = (2 if married else 1) + children
    if married and allowances >= 2:
        low_ex, std_ded, table = 37791.0, 11412.0, TABLE6_MARRIED
    elif not married and children > 0:
        low_ex, std_ded, table = 37791.0, 11412.0, TABLE7_HOH
    else:
        low_ex, std_ded, table = 18896.0, 5706.0, TABLE5_SINGLE
        if married:
            table = TABLE6_MARRIED
    if gross <= low_ex:
        return 0.0
    taxable = max(0.0, gross - std_ded)
    computed = _lookup_table(taxable, table)
    credit = round(allowances * 168.30, 2)
    return round(max(0.0, computed - credit), 2)


def points():
    pts = []
    for inc in INCOMES:
        t = calc_ca_withholding(inc, married=False, children=0)
        pts.append(F.pt('single', {'wages': inc, 'age': 40, 'married': False, 'children': [], 'household': {'usState': 'CA'}}, inc, {'1100:@state': t}, EDGES_SINGLE))
    for inc in INCOMES:
        t = calc_ca_withholding(inc, married=True, children=2)
        note = 'Pub Example F ($57,000 married, 4 allowances = $86.00)' if inc == 57000 else ''
        pts.append(F.pt('married_no_earner_2c', {'wages': inc, 'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'CA'}}, inc, {'1100:@state': t}, EDGES_MARRIED, note=note))
    for inc in INCOMES:
        t = calc_ca_withholding(inc, married=False, children=1)
        pts.append(F.pt('hoh_1c', {'wages': inc, 'age': 40, 'married': False, 'children': [8], 'household': {'usState': 'CA'}}, inc, {'1100:@state': t}, EDGES_HOH))
    return F.number(pts)


_fixed_runner = F.runner(ID, points, raw_name='source.txt')


def run(case):
    if 'pt' in case:
        return _fixed_runner(case)
    w = float(case.get('wages', 0))
    married = bool(case.get('married', False))
    children = len(case.get('children') or [])
    t = calc_ca_withholding(w, married=married, children=children)
    return {'outputs': {'1100:@state': t}, 'raw_file': RAW_FILE}


def snap(x):
    return int(round(x))
