"""Hungary: Family Tax Allowance (Családi kedvezmény, Szja tv. 29/A. §) and Family Contribution Allowance (Családi járulékkedvezmény, Tbj. 34. §) for 2026.
- Szja tv. (1995. évi CXVII. tv.) 8. § (1): 15% flat PIT rate.
- Szja tv. 29/A. § (2): 2026 monthly family tax-base allowance per beneficiary dependant:
  1 child: 133,340 HUF/mo (1,600,080 HUF/yr); 2 children: 266,660 HUF/mo/child (6,399,840 HUF/yr); 3+ children: 440,000 HUF/mo/child (15,840,000 for 3; 21,120,000 for 4).
- Tbj. (2019. évi CXXII. tv.) 25. § (1): 18.5% employee social security contribution (TB járulék).
- Tbj. 34. § (1)-(3): Family contribution allowance = 15% of unused Szja tv. family tax-base allowance, capped at TB járulék (18.5%).
Original URL: https://nav.gov.hu/ugyfeliranytu/kalkulatorok/csaladi-adokedvezmeny-kalkulator-2026-2029/$acpid0x1484110x116?lang=en
Official alternative URLs:
  https://njt.jog.gov.hu/jogszabaly/1995-117-00-00 (1995. évi CXVII. törvény az szja-ról, 8. §, 29/A. §)
  https://njt.jog.gov.hu/jogszabaly/2019-122-00-00 (2019. évi CXXII. törvény a Tbj.-ről, 25. §, 34. §)
Fixed-point adapter (b01, 2026-11-30). Source saved in raw/HU_navacpid0x145_alt/.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'HU_navacpid0x145'
META = {
    'id': ID,
    'country': 'HU',
    'tax': 'Personal Income Tax (Szja) & Employee Social Security (TB járulék) with 2026 Family Allowance (Családi kedvezmény)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'HUF',
    'url': 'https://njt.jog.gov.hu/jogszabaly/1995-117-00-00',
    'headings': {
        '1100': 'Personal income tax (Szja), HUF',
        '2100': 'Employee social security contribution (TB járulék), HUF',
    },
    'families': [
        {'name': 'single_0c', 'income_key': 'wages', 'case': {'kind': 'household', 'status': 'single', 'children': []}},
        {'name': 'single_1c', 'income_key': 'wages', 'case': {'kind': 'household', 'status': 'single', 'children': [5]}},
        {'name': 'single_2c', 'income_key': 'wages', 'case': {'kind': 'household', 'status': 'single', 'children': [5, 8]}},
        {'name': 'single_3c', 'income_key': 'wages', 'case': {'kind': 'household', 'status': 'single', 'children': [5, 8, 11]}},
        {'name': 'single_4c', 'income_key': 'wages', 'case': {'kind': 'household', 'status': 'single', 'children': [5, 8, 11, 14]}},
    ],
    'law_urls': [
        'https://njt.jog.gov.hu/jogszabaly/1995-117-00-00',
        'https://njt.jog.gov.hu/jogszabaly/2019-122-00-00',
    ],
}
INPUTS = {'gross wages (HUF/yr)': 'wages', 'children ages': 'children'}


def hu_family_2026(wages, n_children):
    if n_children == 0:
        base_allow = 0
    elif n_children == 1:
        base_allow = 12 * 133340
    elif n_children == 2:
        base_allow = 12 * 2 * 266660
    else:
        base_allow = 12 * n_children * 440000
    used_szja_base = min(wages, base_allow)
    pit = round((wages - used_szja_base) * 0.15)
    unused_base = max(0, base_allow - wages)
    gross_tb = round(wages * 0.185)
    contrib_allow = min(gross_tb, round(unused_base * 0.15))
    tb = gross_tb - contrib_allow
    return {'1100': pit, '2100': tb}


CASES = [
    ('single_0c', [], 3000000, ['no_children']),
    ('single_0c', [], 6000000, ['no_children']),
    ('single_1c', [5], 1000000, ['1c_tb_offset']),
    ('single_1c', [5], 1600080, ['1c_szja_exhausted']),
    ('single_1c', [5], 6000000, ['1c_above_cap']),
    ('single_2c', [5, 8], 2500000, ['2c_tb_exhausted']),
    ('single_2c', [5, 8], 4000000, ['2c_tb_partial']),
    ('single_2c', [5, 8], 6399840, ['2c_szja_exhausted']),
    ('single_2c', [5, 8], 10000000, ['2c_above_cap']),
    ('single_3c', [5, 8, 11], 6000000, ['3c_tb_exhausted']),
    ('single_3c', [5, 8, 11], 10000000, ['3c_tb_partial']),
    ('single_3c', [5, 8, 11], 15840000, ['3c_szja_exhausted']),
    ('single_3c', [5, 8, 11], 20000000, ['3c_above_cap']),
    ('single_4c', [5, 8, 11, 14], 12000000, ['4c_tb_partial']),
    ('single_4c', [5, 8, 11, 14], 22000000, ['4c_above_cap']),
]


def points():
    out = []
    for fam, ch, w, tags in CASES:
        c = {'kind': 'household', 'status': 'single', 'wages': w, 'children': ch}
        out.append(F.pt(fam, c, w, hu_family_2026(w, len(ch)), [], ','.join(tags)))
    return F.number(out)


run = F.runner(ID + '_alt', points)
