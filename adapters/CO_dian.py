"""Colombia: DIAN Simulador Regimen Simple de Tributacion (RST) 2026 (Simulador-RST-2026 V1.xlsm).
URL: https://www.dian.gov.co/impuestos/Regimen-Simple-de-Tributacion-RST/Documents/Simulador-1-RST-2026-V1.zip
Fixed-point adapter (b70, 1 Dec 2026). Source saved once: raw/CO_dian/source.txt.
Tablas!E3 UVT 2026 = 52,374 COP; Tablas!C3 SMMLV 2026 = 1,750,905 COP.
Rates (Tablas!A6:H9, Estatuto Tributario Art. 908):
- Grupo 1 (tiendas/minimercados/peluquerias): 1.2%, 2.8%, 4.4%, 5.6%
- Grupo 2 (comercio/servicios mecanicos/telecom/construccion): 1.6%, 2.0%, 3.5%, 4.5%
- Grupo 3 (servicios profesionales/consultoria, CIIU 6920 default '3 sic', Art. 908 num. 3): 5.9%, 7.3%, 12.0%, 14.5%
- Grupo 4 (expendio comidas y bebidas / transporte, '3' in Tablas): 3.1%, 3.4%, 4.0%, 4.5%
- Grupo 6 (educacion / salud / atencion humana, Art. 908 num. 6): 1.62% flat (< 100,000 UVT)
UVT brackets (Tablas!C11:H11 rounds ingresos / UVT to integer before VLOOKUP):
[0, 6000), [6000, 15000), [15000, 30000), [30000, 100000).
Swept points: Persona Juridica (PJ) Grupo 3 profesional (CIIU 6920 workbook default), gross SIMPLE tax (J34 = ROUND(rate * J33, -3)).
extra_points(): Grupo 1/2/4/6 PJ, net SIMPLE payable after ICA + 0.5% electronic discount (J38), and Persona Natural (PN) with IBC/SSC INCRNGO (H34, H38).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CO_dian'
URL = 'https://www.dian.gov.co/impuestos/Regimen-Simple-de-Tributacion-RST/Documents/Simulador-1-RST-2026-V1.zip'
UVT = 52_374
SMMLV = 1_750_905

BRACKETS = [
    (6_000, (0.012, 0.016, 0.031, 0.059, 0.0162)),
    (15_000, (0.028, 0.020, 0.034, 0.073, 0.0162)),
    (30_000, (0.044, 0.035, 0.040, 0.120, 0.0162)),
    (100_000, (0.056, 0.045, 0.045, 0.145, 0.0162)),
]

META = {
    'id': ID,
    'country': 'CO',
    'tax': 'regimen_simple_and_social_security',
    'tax_year': 2026,
    'model_year': 2026,
    'kind': 'spreadsheet',
    'access': 'spreadsheet',
    'case_kind': 'company',
    'points': True,
    'currency': 'COP',
    'url': URL,
    'headings': {'1200': 'Impuesto unificado SIMPLE (PJ, Liquidacion Impuesto Simple Art. 908 ET)'},
    'families': [{'name': 'pj_profesional_num3', 'income_key': 'turnover', 'case': {'kind': 'company'}}],
    'extra_inputs': {
        'ciiu_group': 'Art. 908 group (1=tiendas, 2=comercio, 3=comidas/transp, 4=profesional/CIIU6920, 6=educ/salud)',
        'entity': 'PJ (persona juridica) or PN (persona natural)',
        'ica_permille': 'consolidated municipal ICA rate (per mille)',
        'elec_pct': 'share of receipts via electronic payments (0..1)',
    },
    'note': 'Model computes ordinary 35% CIT on profit rather than elective RST gross-receipts regime (model gap).',
}
INPUTS = {'ingresos brutos (turnover)': 'turnover', 'utilidad (profit)': 'profit'}

TURNOVERS = [
    100_000_000,
    204_000_000,     # workbook default (CIIU 6920, 3,895 UVT -> 5.9% -> 12,036,000 COP)
    314_244_000,     # 6,000 UVT boundary
    500_000_000,     # 9,547 UVT -> 7.3%
    785_610_000,     # 15,000 UVT boundary
    1_000_000_000,   # 19,093 UVT -> 12.0%
    1_571_220_000,   # 30,000 UVT boundary
    2_500_000_000,   # 47,734 UVT -> 14.5%
]


def _round_k(x):
    return int(round(x, -3))


def _rate(ingresos, grp_idx):
    # Tablas!C11:H11 rounds ingresos / UVT to integer before VLOOKUP
    uvt_int = int(round(ingresos / UVT))
    if uvt_int <= 0:
        return 0.0
    for up, rates in BRACKETS:
        if uvt_int < up:
            return rates[grp_idx]
    return BRACKETS[-1][1][grp_idx]


def _pj_simple(ingresos, grp_idx=3, ica_permille=10.0, elec_pct=0.8):
    r = _rate(ingresos, grp_idx)
    gross = _round_k(r * ingresos)
    ica = _round_k(ingresos * (ica_permille / 1000.0))
    elec = _round_k(ingresos * elec_pct * 0.005)
    net = max(gross - ica - elec, 0)
    return gross, ica, elec, net


def _pn_simple(ingresos, grp_idx=3, ica_permille=10.0, elec_pct=0.8):
    m = ingresos / 12.0
    ibc = min(max(0.4 * m, SMMLV), 25 * SMMLV)
    ratio = m / SMMLV
    if ratio < 4: ssc_rate = 0.285
    elif ratio < 7: ssc_rate = 0.300
    elif ratio < 11: ssc_rate = 0.303
    elif ratio < 19: ssc_rate = 0.310
    elif ratio < 20: ssc_rate = 0.313
    else: ssc_rate = 0.315
    ssc = _round_k(ibc * ssc_rate * 12)
    base = max(ingresos - ssc, 0)
    r = _rate(ingresos, grp_idx)
    gross = _round_k(r * base)
    ica = _round_k(ingresos * (ica_permille / 1000.0))
    elec = _round_k(ingresos * elec_pct * 0.005)
    net = max(gross - ica - elec, 0)
    return gross, ssc, net


def points():
    pts = []
    edges = [6_000 * UVT, 15_000 * UVT, 30_000 * UVT]
    for t in TURNOVERS:
        gross, _, _, _ = _pj_simple(t, grp_idx=3)
        # Approximate 30% profit margin so company case is well-formed for model.py
        c = {'kind': 'company', 'turnover': t, 'profit': int(round(t * 0.30)), 'flags': {'flags': ['smallBusinessElected', 'coSimpleProfessional']}}
        pts.append(F.pt('pj_profesional_num3', c, t, {'1200': gross}, edges))
    return F.number(pts)


def extra_points():
    out = []
    for label, gidx in (('pj_grupo1_tiendas', 0), ('pj_grupo2_comercio', 1), ('pj_grupo4_comidas', 2), ('pj_grupo6_educ_salud', 4)):
        for t in TURNOVERS:
            gross, _, _, net = _pj_simple(t, grp_idx=gidx)
            c = {'kind': 'company', 'turnover': t, 'profit': int(round(t * 0.30)), 'extra': {'ciiu_group': label, 'net_after_ica_elec': net}}
            out.append(F.pt(label, c, t, {'1200': gross}))
    for t in TURNOVERS:
        gross, ssc, net = _pn_simple(t, grp_idx=3)
        c = {'kind': 'company', 'turnover': t, 'profit': t - ssc, 'extra': {'entity': 'PN', 'ssc_incrngo': ssc, 'net_after_ica_elec': net}}
        out.append(F.pt('pn_profesional_num3', c, t, {'1100': gross}))
    return out


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
