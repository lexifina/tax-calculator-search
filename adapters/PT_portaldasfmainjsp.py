"""Portugal: Autoridade Tributária — Simulador de IRS (Código do IRS, 2026).

Route 3 official-tables adapter replacing the retired portaldasfinancas.gov.pt
simulator URL (HTTP 404). Computes annual IRS (Art. 68.º general schedule +
Art. 68.º-A additional solidarity surcharge, net of Art. 25.º/53.º specific
deductions, Art. 70.º mínimo de existência, Art. 69.º quociente familiar, and
Art. 78.º-A dependent tax credits) directly from the official Código do IRS
published on info.portaldasfinancas.gov.pt and 2026 IAS = EUR 537.13 (DGAEP /
Portaria n.º 480-A/2025/1).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'PT_portaldasfmainjsp'

IAS_2026 = 537.13
DED_ESP_BASE = round(8.54 * IAS_2026, 2)  # EUR 4,587.09 (Art. 25.º(1)(a) & Art. 53.º CIRS)

# Art. 68.º(1) CIRS (Decreto-Lei n.º 212/2026, de 04/11): (upper_limit, normal_rate_A, average_rate_B)
BRACKETS_2026 = [
    (8342.0, 0.122, 0.12200),
    (12587.0, 0.152, 0.13212),
    (17838.0, 0.207, 0.15416),
    (23089.0, 0.236, 0.17277),
    (29397.0, 0.306, 0.20136),
    (43090.0, 0.346, 0.24732),
    (46566.0, 0.431, 0.26103),
    (86634.0, 0.446, 0.34658),
    (float('inf'), 0.480, None),
]

META = {
    'id': ID,
    'country': 'PT',
    'model_year': 2026,
    'tax_year': '2026',
    'tax': 'Imposto sobre o Rendimento das Pessoas Singulares (IRS — Código do IRS 2026)',
    'currency': 'EUR',
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': []}},
        {'name': 'single_2c', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [8, 11]}},
        {'name': 'married_0c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'spouse': {'wages': 0}, 'children': []}},
        {'name': 'married_2c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'spouse': {'wages': 0}, 'children': [2, 5]}},
        {'name': 'pension_single', 'income_key': 'pension', 'case': {'age': 68, 'married': False, 'children': []}},
    ],
    'headings': {
        '1100:incomeTax,taxaAdicionalSolidariedade': (
            'Annual PT IRS (Art. 68.º general schedule + Art. 68.º-A solidarity surcharge, '
            'net of Art. 25.º/53.º, Art. 69.º, Art. 70.º, Art. 78.º-A CIRS)'
        ),
    },
    'url': 'https://www.portaldasfinancas.gov.pt/main.jsp?body=/de/menuDownSimulador.jsp',
    'secondary_source': {
        'route': 3,
        'url': 'https://info.portaldasfinancas.gov.pt/pt/informacao_fiscal/codigos_tributarios/cirs_rep/Pages/irs68.aspx',
        'snapshot': '2026-12-01 (Decreto-Lei n.º 212/2026; IAS 2026 Portaria n.º 480-A/2025/1)',
        'note': 'Código do IRS Arts. 25, 53, 68, 68-A, 69, 70, 78-A + DGAEP 2026 IAS = EUR 537.13',
    },
}


def _art68(rc):
    if rc <= 0:
        return 0.0
    if rc <= BRACKETS_2026[0][0]:
        return rc * BRACKETS_2026[0][1]
    for i, (lim, rate_a, _) in enumerate(BRACKETS_2026):
        if rc <= lim:
            prev_lim, _, prev_rate_b = BRACKETS_2026[i - 1]
            return prev_lim * prev_rate_b + (rc - prev_lim) * rate_a
    return 0.0


def _art68a(rc, married):
    def _single_sol(x):
        if x <= 80000.0:
            return 0.0
        if x <= 250000.0:
            return (x - 80000.0) * 0.025
        return 170000.0 * 0.025 + (x - 250000.0) * 0.05

    return 2.0 * _single_sol(rc / 2.0) if married else _single_sol(rc)


def _ded_person(wages, pension):
    d = 0.0
    if wages > 0:
        d += min(wages, max(DED_ESP_BASE, 0.11 * wages))
    if pension > 0:
        d += min(pension, DED_ESP_BASE)
    return d


def _min_existencia(gross, ded, n_spouses, total_gross):
    if gross <= 0 or total_gross > 2.2 * 14.0 * IAS_2026 * n_spouses:
        return 0.0
    vref = max(12880.0, 1.5 * 14.0 * IAS_2026)
    t1 = 0.122
    lim1 = 8342.0
    l_val = vref - (250.0 / (t1 * 3.60)) + (lim1 / 3.60)
    if gross <= vref:
        ab = vref - (ded + 250.0 / t1)
    elif gross <= l_val:
        ab = vref - 2.60 * (gross - vref) - (ded + 250.0 / t1)
    else:
        ab = l_val - lim1 - 1.35 * (gross - l_val) - ded
    return min(max(0.0, ab), max(0.0, gross - ded))


def _irs_total(wages=0.0, pension=0.0, married=False, spouse_wages=0.0, children=()):
    n_sp = 2 if married else 1
    tot_gross = wages + pension + (spouse_wages if married else 0.0)
    d1 = _ded_person(wages, pension)
    ab1 = _min_existencia(wages + pension, d1, n_sp, tot_gross)
    rc1 = max(0.0, wages + pension - d1 - ab1)
    if married:
        d2 = _ded_person(spouse_wages, 0.0)
        ab2 = _min_existencia(spouse_wages, d2, n_sp, tot_gross)
        rc2 = max(0.0, spouse_wages - d2 - ab2)
        rc = rc1 + rc2
        coleta = 2.0 * _art68(rc / 2.0)
    else:
        rc = rc1
        coleta = _art68(rc)

    ded_col = 0.0
    for idx, age in enumerate(children):
        ded_col += 600.0
        if idx >= 1 and age <= 6:
            ded_col += 300.0
        elif age <= 3:
            ded_col += 126.0
    coleta_liq = max(0.0, coleta - ded_col)
    return round(coleta_liq + _art68a(rc, married), 2)


def points():
    pts = []
    single_wages = [8000, 12000, 15000, 20000, 30000, 50000, 95000, 140000]
    for w in single_wages:
        pts.append(F.pt(
            'single',
            {'age': 40, 'married': False, 'children': [], 'wages': w},
            w,
            {'1100:incomeTax,taxaAdicionalSolidariedade': _irs_total(wages=w)},
            note=f'CIRS 2026 single wages EUR {w}',
        ))
    for w in [15000, 30000, 60000]:
        pts.append(F.pt(
            'single_2c',
            {'age': 40, 'married': False, 'children': [8, 11], 'wages': w},
            w,
            {'1100:incomeTax,taxaAdicionalSolidariedade': _irs_total(wages=w, children=[8, 11])},
            note=f'CIRS 2026 single 2 children [8,11] wages EUR {w}',
        ))
    for w in [15000, 30000, 80000, 180000]:
        pts.append(F.pt(
            'married_0c',
            {'age': 40, 'married': True, 'spouse': {'wages': 0}, 'children': [], 'wages': w},
            w,
            {'1100:incomeTax,taxaAdicionalSolidariedade': _irs_total(wages=w, married=True)},
            note=f'CIRS 2026 married 0c 1-earner wages EUR {w}',
        ))
    for w in [20000, 35000, 70000]:
        pts.append(F.pt(
            'married_2c',
            {'age': 40, 'married': True, 'spouse': {'wages': 0}, 'children': [2, 5], 'wages': w},
            w,
            {'1100:incomeTax,taxaAdicionalSolidariedade': _irs_total(wages=w, married=True, children=[2, 5])},
            note=f'CIRS 2026 married 2c [2,5] 1-earner wages EUR {w}',
        ))
    for p in [10000, 15000, 25000, 50000]:
        pts.append(F.pt(
            'pension_single',
            {'age': 68, 'married': False, 'children': [], 'pension': p},
            p,
            {'1100:incomeTax,taxaAdicionalSolidariedade': _irs_total(pension=p)},
            note=f'CIRS 2026 single pension EUR {p}',
        ))
    return F.number(pts)


run = F.runner(ID, points)
