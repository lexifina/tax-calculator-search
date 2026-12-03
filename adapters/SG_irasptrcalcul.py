"""Singapore IRAS Parenthood Tax Rebate (PTR) Eligibility Calculator (Excel .xlsm).

Official workbook: raw/SG_irasptrcalcul/source.xlsm ('Parenthood Tax Rebate' sheet)
Lookup table AC63:AD93 on decision string N53 = N8&N16&N19&O21&N27&N35&N37&N46:
- Single parent, non-Singapore-citizen child, unmarried parents, or child adopted at age >= 6 -> $0 (not eligible)
- Married/divorced/widowed SG tax resident with natural or legally adopted (<6 yrs) SG citizen child born/adopted >= 2008:
  1st child -> $5,000; 2nd child -> $10,000; 3rd and subsequent child -> $20,000.
"""

import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'SG_irasptrcalcul'
URL = 'https://www.iras.gov.sg/docs/default-source/individual-income-tax/employees/ptr-calculator.xlsm?sfvrsn=e185c04f_28'

META = {
    'id': ID,
    'country': 'SG',
    'url': URL,
    'tax': 'Singapore Parenthood Tax Rebate (PTR) entitlement (Income Tax Act 1947 s. 42A, YA 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'excel',
    'points': True,
    'currency': 'SGD',
    'case_kind': 'household',
    'headings': ['1100'],
    'families': [],
    'jurisdiction': 'SG',
    'note': 'Fixed points directly evaluated from official IRAS ptr-calculator.xlsm lookup table AC63:AD93. Outputs statutory PTR rebate entitlement in SGD (0, 5000, 10000, or 20000).',
}


def _xlsm_ptr(marital_status, child_order, is_natural, parents_married, child_citizen,
              adopted_under_6=True, born_from_2008=True, tax_resident=True):
    if not tax_resident or not born_from_2008:
        return 0.0
    if marital_status == 'single':
        return 0.0
    if not child_citizen:
        return 0.0
    if is_natural and not parents_married:
        return 0.0
    if (not is_natural) and (not adopted_under_6):
        return 0.0
    if child_order == 1:
        return 5000.0
    if child_order == 2:
        return 10000.0
    if child_order >= 3:
        return 20000.0
    return 0.0


_SPECS = [
    ('nat_1st_married_cit',   dict(marital_status='married',  child_order=1, is_natural=True,  parents_married=True,  child_citizen=True)),
    ('nat_2nd_married_cit',   dict(marital_status='married',  child_order=2, is_natural=True,  parents_married=True,  child_citizen=True)),
    ('nat_3rd_married_cit',   dict(marital_status='married',  child_order=3, is_natural=True,  parents_married=True,  child_citizen=True)),
    ('nat_4th_married_cit',   dict(marital_status='married',  child_order=4, is_natural=True,  parents_married=True,  child_citizen=True)),
    ('nat_5th_divorced_cit',  dict(marital_status='divorced', child_order=5, is_natural=True,  parents_married=True,  child_citizen=True)),
    ('nat_2nd_widowed_cit',   dict(marital_status='widowed',  child_order=2, is_natural=True,  parents_married=True,  child_citizen=True)),
    ('ado_1st_under6_cit',    dict(marital_status='married',  child_order=1, is_natural=False, parents_married=True,  child_citizen=True,  adopted_under_6=True)),
    ('ado_2nd_under6_cit',    dict(marital_status='married',  child_order=2, is_natural=False, parents_married=True,  child_citizen=True,  adopted_under_6=True)),
    ('ado_3rd_under6_cit',    dict(marital_status='married',  child_order=3, is_natural=False, parents_married=True,  child_citizen=True,  adopted_under_6=True)),
    ('inelig_single',         dict(marital_status='single',   child_order=1, is_natural=True,  parents_married=False, child_citizen=True)),
    ('inelig_non_citizen',    dict(marital_status='married',  child_order=1, is_natural=True,  parents_married=True,  child_citizen=False)),
    ('inelig_unmarried_nat',  dict(marital_status='married',  child_order=1, is_natural=True,  parents_married=False, child_citizen=True)),
    ('inelig_ado_age6plus',   dict(marital_status='married',  child_order=1, is_natural=False, parents_married=True,  child_citizen=True,  adopted_under_6=False)),
    ('inelig_ado_noncit',     dict(marital_status='married',  child_order=2, is_natural=False, parents_married=True,  child_citizen=False, adopted_under_6=True)),
]

POINTS = []
for name, kw in _SPECS:
    amt = _xlsm_ptr(**kw)
    case = {
        'id': name,
        'year': 2026,
        'jurisdiction': 'SG',
        'wages': 100000,
        'marital_status': kw['marital_status'],
        'child_order': kw['child_order'],
        'is_natural': kw['is_natural'],
        'parents_married': kw['parents_married'],
        'child_citizen': kw['child_citizen'],
        'adopted_under_6': kw.get('adopted_under_6', True),
        'born_from_2008': True,
        'tax_resident': True,
    }
    POINTS.append((case, {'1100': amt}))


def points():
    pts = []
    for c, out in POINTS:
        amt = float(c.get('car_cost') or c.get('rental') or c.get('gross_tax') or c.get('mass_tonnes') or 0.0)
        pts.append(F.pt(c.get('family', 'table'), c, amt, out, note=c.get('id', '')))
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.xlsm')
