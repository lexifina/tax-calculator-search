"""Chile: Superintendencia de Pensiones Simulador de Pensiones / 2026 Social Security Tables.
Route 3:
- DL 3500 Art. 17 & Art. 90 (held copy cl_bcn_dl3500_7147.xml, not in this repository,
  cl_suseso_dl3500_art17_adj4.html, cl_suseso_dl3500_art90_adj4.html): mandatory 10% AFP + 7% health.
  (Note: AFP commission ~0.49%-1.45% varies by AFP and is omitted in model; employeeSocial = 10% + 7% + 0.6% AFC.)
- Ley 19.728 Art. 2 & Art. 5 (held copy leychile_l19728_2026-11-01.json, not in this repository):
  AFC 0.6% employee + 2.4% employer up to AFC taxable cap.
- Ley 21.735 (held copy leychile_l21735_latest.json, not in this repository): employer
  contribution 1.0% Jan-Jul 2026 and 3.5% Aug-Dec 2026; SIS (DL 3500 Art. 59) 1.54% Jan-Jul 2026
  and 0% Aug-Dec 2026 (held copy sp_sis_9917_wb20261022223053.html, not in this repository).
- 2026 taxable caps: 89.9 UF (Jan 2026) / 90.0 UF (Feb-Dec 2026) for AFP/health/SIS/Ley 21.735;
  135.1 UF (Jan 2026) / 135.2 UF (Feb-Dec 2026) for AFC (held: sp_cotprev_topes.html, SP notices 16885/16921).
- 2026 monthly prior-month-end UF values: SII uf2025.htm / uf2026.htm (held copy cl_uf2026_adj37.html, not in this repository).
- Independent (honorarios, DL 3500 Art. 89-92 & Ley 21.133 / Ley 21.830 IMM CLP 553,553):
  floor = 5 * IMM = CLP 2,767,765; base = min(80% * gross, 12 * 90.0 UF at Dec 31 2026);
  7% health + 10% AFP.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CL_flspensiones0'
ORIG_URL = 'https://www.spensiones.cl/apps/simuladorPensiones/'
SOURCE_URL = 'https://www.suseso.cl/606/w3-propertyvalue-632.html'

# Prior-month-end UF in centavos for Jan..Dec 2026 (SII uf2025.htm / uf2026.htm)
UF_PREV_C = [
    3972796, 3970607, 3979063, 3984172, 4012020, 4061069,
    4082031, 4084479, 4087377, 4105720, 4124763, 4143989,
]
UF_DEC31_C = 4150194
TOPE_AFP_TENTHS = [899] + [900] * 11
TOPE_AFC_TENTHS = [1351] + [1352] * 11
IMM_2026 = 553553
HON_FLOOR = 5 * IMM_2026  # 2,767,765 CLP


def div_half_up(num, den):
    return (2 * num + den) // (2 * den)


def uf_cap(tenths, uf_c):
    return div_half_up(tenths * uf_c, 1000)


def month_of(annual, i):
    return annual * (i + 1) // 12 - annual * i // 12


HON_CAP_CLP = uf_cap(12 * 900, UF_DEC31_C)  # 44,822,095 CLP


META = {
    'id': ID,
    'country': 'CL',
    'tax': 'social_security',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'official-tables',
    'case_kind': 'household',
    'points': True,
    'currency': 'CLP',
    'url': ORIG_URL,
    'headings': {
        '2100:employeeSocial': 'Cotizaciones previsionales trabajador dependiente (10% AFP + 7% salud + 0.6% AFC)',
        '2200:Seguro de cesantia (aporte del empleador)': 'Seguro de cesantia empleador (2.4%)',
        '2200:Seguro de invalidez y sobrevivencia (SIS)': 'SIS empleador (1.54% ene-jul 2026)',
        '2200:Cotizacion del empleador (Ley 21.735)': 'Cotizacion empleador Ley 21.735 (1.0% ene-jul, 3.5% ago-dic 2026)',
        '2300:Cotizacion legal de salud (honorarios)': 'Cotizacion legal de salud honorarios (7% sobre 80%)',
        '2300:Cotizacion obligatoria a cuenta individual AFP (honorarios)': 'Cotizacion obligatoria AFP honorarios (10% sobre 80%)',
    },
    'families': [
        {'name': 'employee', 'income_key': 'wages', 'case': {'age': 35}},
        {'name': 'honorarios', 'income_key': 'selfEmployment', 'case': {'age': 35}},
    ],
    'ready': True,
    'secondary_source': {
        'route': 3,
        'url': SOURCE_URL,
        'snapshot': '2026-SII-UF-SP-16921-Ley21735',
        'note': 'Held official copies of DL 3500, Ley 19.728, Ley 21.735, SP notices 16885/16921, SIS 2026 schedule, and SII UF 2026.',
    },
}


def calc_employee(annual_wages):
    w = int(round(annual_wages))
    emp = afc_er = sis_er = ley_er = 0
    for i in range(12):
        g = month_of(w, i)
        cap_afp = uf_cap(TOPE_AFP_TENTHS[i], UF_PREV_C[i])
        cap_afc = uf_cap(TOPE_AFC_TENTHS[i], UF_PREV_C[i])
        b_afp = min(g, cap_afp)
        b_afc = min(g, cap_afc)
        afp = div_half_up(b_afp * 1000, 10000)
        salud = div_half_up(b_afp * 700, 10000)
        afc_ee = div_half_up(b_afc * 60, 10000)
        emp += afp + salud + afc_ee
        afc_er += div_half_up(b_afc * 240, 10000)
        sis_bp = 154 if i < 7 else 0
        ley_bp = 100 if i < 7 else 350
        sis_er += div_half_up(b_afp * sis_bp, 10000)
        ley_er += div_half_up(b_afp * ley_bp, 10000)
    return {
        '2100:employeeSocial': float(emp),
        '2200:Seguro de cesantia (aporte del empleador)': float(afc_er),
        '2200:Seguro de invalidez y sobrevivencia (SIS)': float(sis_er),
        '2200:Cotizacion del empleador (Ley 21.735)': float(ley_er),
    }


def calc_honorarios(annual_fees):
    f = int(round(annual_fees))
    if f < HON_FLOOR:
        salud = afp = 0
    else:
        basis_cents = min(f * 80, HON_CAP_CLP * 100)
        salud = div_half_up(basis_cents * 7, 10000)
        afp = div_half_up(basis_cents * 10, 10000)
    return {
        '2300:Cotizacion legal de salud (honorarios)': float(salud),
        '2300:Cotizacion obligatoria a cuenta individual AFP (honorarios)': float(afp),
    }


WAGE_EDGES = [
    12 * uf_cap(900, UF_PREV_C[5]),   # mid-year ~90 UF cap
    12 * uf_cap(1352, UF_PREV_C[5]),  # mid-year ~135.2 UF AFC cap
]
WAGE_AMOUNTS = [
    6_000_000, 9_000_000, 12_000_000, 18_000_000, 24_000_000, 30_000_000,
    36_000_000, 40_000_000, 44_000_000, 48_000_000, 54_000_000, 60_000_000,
    65_000_000, 72_000_000, 84_000_000,
]

HON_EDGES = [HON_FLOOR, round(HON_CAP_CLP / 0.8)]
HON_AMOUNTS = [
    2_000_000, 2_767_764, 2_767_765, 4_000_000, 6_258_780, 12_000_000,
    24_000_000, 36_000_000, 48_000_000, 56_027_619, 60_000_000, 75_000_000,
]


def points():
    out = []
    for w in WAGE_AMOUNTS:
        out.append(F.pt('employee', {'age': 35, 'wages': w}, w, calc_employee(w), WAGE_EDGES))
    for f in HON_AMOUNTS:
        out.append(F.pt('honorarios', {'age': 35, 'selfEmployment': f}, f, calc_honorarios(f), HON_EDGES))
    return F.number(out)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
