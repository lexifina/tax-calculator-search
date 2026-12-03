"""US (Indiana): 2026 State Individual Adjusted Gross Income Tax (Departmental Notice #1) (fixed-point adapter).

Official source: https://www.in.gov/dA/92797e5a5f/dn01.pdf?language_id=1
(linked from https://www.in.gov/dor/tax-forms/withholding-tax-forms/departmental-notice-1/)
Saved in raw/US_fsingov0/page2.bin (Departmental Notice #1, R47/10-26, effective Oct. 1, 2026).

2026 Indiana state individual AGI tax (excluding county income tax):
  - State flat rate: 2.95% (0.0295) of taxable income
  - Table A personal exemption: $1,000 per taxpayer, spouse, and dependent
  - Table B additional dependent exemption: $1,500 per qualifying dependent child
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_fsingov0'
URL = 'https://www.in.gov/dA/92797e5a5f/dn01.pdf?language_id=1'
RATE = 0.0295

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Indiana individual adjusted gross income tax (Departmental Notice #1)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'Indiana adjusted gross income tax (2.95%, USD)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'usState': 'IN', 'state': 'IN'}}},
        {'name': 'single_1c', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [8], 'household': {'usState': 'IN', 'state': 'IN'}}},
        {'name': 'married_0c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'IN', 'state': 'IN'}}},
        {'name': 'married_2c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'IN', 'state': 'IN'}}},
    ],
    'note': 'Indiana DOR Departmental Notice #1 (R47/10-26, eff. 2026): state AGI tax 2.95%, Table A personal exemption $1,000/person, Table B dependent exemption $1,500/child (state portion only, excl. county tax).',
}

SPECS = [
    ('single', {'age': 40, 'married': False, 'children': [], 'household': {'usState': 'IN', 'state': 'IN'}}, 1_000, [0, 1_000, 10_000, 30_000, 60_000, 100_000, 250_000]),
    ('single_1c', {'age': 40, 'married': False, 'children': [8], 'household': {'usState': 'IN', 'state': 'IN'}}, 3_500, [3_500, 20_000, 60_000, 100_000, 250_000]),
    ('married_0c', {'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'IN', 'state': 'IN'}}, 2_000, [2_000, 20_000, 60_000, 100_000, 250_000]),
    ('married_2c', {'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'IN', 'state': 'IN'}}, 7_000, [7_000, 20_000, 60_000, 100_000, 250_000]),
]


def points():
    pts = []
    for fam, base_case, exemp, wages_list in SPECS:
        for w in wages_list:
            taxable = max(0, w - exemp)
            tax = round(taxable * RATE, 2)
            case = dict(base_case)
            case['wages'] = w
            pts.append(F.pt(fam, case, w, {'1100:@state': tax}, edges=[exemp], note=f'IN 2026 AGI tax 2.95% on max(0, ${w:,} - ${exemp:,})'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='page2.bin')
