"""Andorra: Departament de Tributs i Fronteres / CASS — IRPF & Social Security (2026).

Route 3 official-tables adapter replacing https://www.impostos.ad/simulador-irpf
(redirects to Govern d'Andorra portal maintenance page).
Implements Llei 5/2014 (IRPF):
  - Art. 13(2): employee CASS deduction (6.5%) + 3% general expenses deduction capped at EUR 2,500
  - Art. 35(1): EUR 24,000 personal exempt minimum (EUR 40,000 if non-separated spouse has no general-base income)
  - Art. 35(2)(a): EUR 1,000 family reduction per qualifying child under 25
  - Art. 43: flat 10% tax rate on general liquidation base
  - Art. 45 & 46: 50% bonificació on tax on general base above EUR 24,000 (Art. 35(1) first para), capped at EUR 800; liquidation quota floored at 0
and CASS employee social security rates (https://www.cass.ad/cotitzacions-recarrecs-sancions):
  - Branca general 3% + Branca de jubilació 3.5% = 6.5% on gross wages.
Source excerpts held in raw/AD_flimpostosad0/ad_irpf_cass_2026.txt.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AD_flimpostosad0'

CASS_EMP_RATE = 0.065  # 3.0% branca general + 3.5% branca de jubilació


def _person_irpf(gross_wages, personal_min=24000.0, family_red=0.0):
    if gross_wages <= 0:
        return 0.0
    cass = gross_wages * CASS_EMP_RATE
    other_exp = min(gross_wages * 0.03, 2500.0)
    general_base = max(0.0, gross_wages - cass - other_exp)
    taxable = max(0.0, general_base - personal_min - family_red)
    quota_trib = taxable * 0.10
    bonif_base = max(0.0, general_base - 24000.0)
    bonif = min(800.0, 0.50 * (bonif_base * 0.10))
    return round(max(0.0, quota_trib - bonif), 2)


def _calc_ad(wages, married=False, spouse_wages=0.0, children=()):
    family_red = 1000.0 * sum(1 for a in children if a < 25)
    if not married:
        irpf = _person_irpf(wages, personal_min=24000.0, family_red=family_red)
        cass = round(wages * CASS_EMP_RATE, 2)
        return irpf, cass
    if spouse_wages <= 0:
        irpf = _person_irpf(wages, personal_min=40000.0, family_red=family_red)
        cass = round(wages * CASS_EMP_RATE, 2)
        return irpf, cass
    # Spouse with own general-base income: each gets EUR 24,000 (plus unused portion transfer up to EUR 40,000 combined)
    sp_net = max(0.0, spouse_wages - spouse_wages * CASS_EMP_RATE - min(spouse_wages * 0.03, 2500.0))
    sp_unused = max(0.0, 24000.0 - sp_net)
    main_min = min(40000.0, 24000.0 + sp_unused)
    irpf = _person_irpf(wages, personal_min=main_min, family_red=family_red) + _person_irpf(spouse_wages, personal_min=24000.0)
    cass = round((wages + spouse_wages) * CASS_EMP_RATE, 2)
    return round(irpf, 2), cass


META = {
    'id': ID,
    'country': 'AD',
    'model_year': 2026,
    'tax_year': '2026',
    'tax': 'IRPF & CASS employee social security (Llei 5/2014)',
    'currency': 'EUR',
    'kind': 'formula',
    'case_kind': 'household',
    'points': True,
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'married': False, 'children': []}},
        {'name': 'married_one_earner', 'income_key': 'wages', 'case': {'married': True, 'spouse': {'wages': 0}, 'children': []}},
        {'name': 'married_two_earner', 'income_key': 'wages', 'case': {'married': True, 'spouse': {'wages': 30000}, 'children': []}},
        {'name': 'single_2children', 'income_key': 'wages', 'case': {'married': False, 'children': [5, 10]}},
    ],
    'headings': {
        '1100:incomeTax': 'IRPF (Llei 5/2014)',
        '2100:employeeSocial': 'CASS employee contribution (6.5%)',
    },
    'url': 'https://www.impostos.ad/simulador-irpf',
    'secondary_source': {
        'route': 3,
        'url': 'https://www.cass.ad/cotitzacions-recarrecs-sancions',
        'snapshot': '2026-12-01 (Llei 5/2014 consolidated text + CASS 2026 rates)',
        'note': 'Llei 5/2014 IRPF Arts. 13, 35, 43-46 and CASS 6.5% employee contribution schedule held in raw/AD_flimpostosad0/ad_irpf_cass_2026.txt.',
    },
}


def points():
    pts = []
    # Single wages: test below threshold, partial bonificacio (24k < net < ~40k), capped bonificacio (800), high income
    for w in [15000, 24000, 28000, 30000, 35000, 40000, 50000, 75000, 100000]:
        irpf, cass = _calc_ad(w)
        pts.append(F.pt('single', {'married': False, 'children': [], 'wages': w}, w,
                        {'1100:incomeTax': irpf, '2100:employeeSocial': cass},
                        edges=[26519, 44199]))
    # Married one-earner: EUR 40,000 personal exempt minimum (Art. 35(1) para 2)
    for w in [30000, 40000, 50000, 60000, 80000]:
        irpf, cass = _calc_ad(w, married=True, spouse_wages=0)
        pts.append(F.pt('married_one_earner', {'married': True, 'spouse': {'wages': 0}, 'children': [], 'wages': w}, w,
                        {'1100:incomeTax': irpf, '2100:employeeSocial': cass},
                        edges=[44199]))
    # Married two-earner (spouse 30,000)
    for w in [30000, 40000, 50000, 75000]:
        irpf, cass = _calc_ad(w, married=True, spouse_wages=30000)
        pts.append(F.pt('married_two_earner', {'married': True, 'spouse': {'wages': 30000}, 'children': [], 'wages': w}, w,
                        {'1100:incomeTax': irpf, '2100:employeeSocial': cass}))
    # Single with 2 children (<25): EUR 2,000 family reduction (Art. 35(2)(a))
    for w in [30000, 40000, 50000, 75000]:
        irpf, cass = _calc_ad(w, children=[5, 10])
        pts.append(F.pt('single_2children', {'married': False, 'children': [5, 10], 'wages': w}, w,
                        {'1100:incomeTax': irpf, '2100:employeeSocial': cass}))
    return F.number(pts)


run = F.runner(ID, points, raw_name='ad_irpf_cass_2026.txt')
