"""Angola: Administração Geral Tributária (AGT) — Simulador IRT (Grupo A, 2026).

Route 3 official-tables adapter replacing the capupa-service backend API
of https://quiosqueagt.minfin.gov.ao/simulador/irt.
Implements the statutory 2026 IRT Grupo A monthly schedule enacted by Lei n.º 14/25
de 30 de Dezembro (Orçamento Geral do Estado 2026), Art. 21.º n.º 3, Art. 43.º and
Anexo I (in force 1 Jan 2026), together with the 3% employee INSS social security
contribution under Decreto Presidencial n.º 227/18 art. 12.º (deductible before IRT).
Source held in raw/AO_flquiosqueag0/source.txt (from Diário da República I Série n.º 244,
Lei n.º 14/25 PDF SHA-256 881dd140b1cf986a673c2ff307da2d91b662a3e2b2556787d134fd2d8126932c).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AO_flquiosqueag0'

# Lei n.º 14/25 Anexo I — Tabela do IRT (monthly AOA, Grupo A, 2026):
# (upper_bound_or_None, lower_limit, fixed_parcel, marginal_rate)
ANEXO_I_2026 = [
    (150_000,   0,          0,         0.00),
    (200_000,   150_000,    12_500,    0.16),
    (300_000,   200_000,    31_250,    0.18),
    (500_000,   300_000,    49_250,    0.19),
    (1_000_000, 500_000,    87_250,    0.20),
    (1_500_000, 1_000_000,  187_250,   0.21),
    (2_000_000, 1_500_000,  292_250,   0.22),
    (2_500_000, 2_000_000,  402_250,   0.23),
    (5_000_000, 2_500_000,  517_250,   0.24),
    (10_000_000, 5_000_000, 1_117_250, 0.245),
    (None,      10_000_000, 2_342_250, 0.25),
]


def _monthly_inss_and_irt(monthly_gross):
    inss = math.floor(monthly_gross * 0.03)
    collectable = monthly_gross - inss
    irt = 0.0
    for upper, lower, fixed, rate in ANEXO_I_2026:
        if upper is None or collectable <= upper:
            irt = fixed + (collectable - lower) * rate
            break
    return round(inss * 12, 2), round(irt * 12, 2)


META = {
    'id': ID,
    'country': 'AO',
    'model_year': 2026,
    'tax_year': '2026',
    'tax': 'Imposto sobre o Rendimento do Trabalho (IRT Grupo A) e Segurança Social (INSS 3%)',
    'currency': 'AOA',
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 35}},
    ],
    'headings': {
        '1100': 'IRT Grupo A (Lei n.º 14/25 Anexo I, annual = 12 * mensal)',
        '2100': 'Segurança Social (INSS 3% trabalhador, annual = 12 * mensal)',
    },
    'url': 'https://quiosqueagt.minfin.gov.ao/simulador/irt',
    'secondary_source': {
        'route': 3,
        'url': 'https://files.lex.ao/assembleia-nacional/2025/lei-n-o-14-25-de-30-de-dezembro/download/lei-n-o-14-25-de-30-de-dezembro_assembleia-nacional_lex-ao.pdf',
        'snapshot': 'sha256:881dd140b1cf986a673c2ff307da2d91b662a3e2b2556787d134fd2d8126932c',
        'note': 'Lei n.º 14/25 (OGE 2026) Art. 21.º n.º 3, Art. 43.º & Anexo I (IRT Grupo A) + DP 227/18 art. 12.º (3% INSS).',
    },
}


def points():
    # Annual wages spanning all Anexo I brackets (monthly 50k to 12M AOA)
    monthly_amounts = [
        50_000, 100_000, 150_000, 180_000, 200_000, 250_000, 300_000,
        400_000, 500_000, 750_000, 1_000_000, 1_250_000, 1_500_000,
        1_800_000, 2_000_000, 2_300_000, 3_000_000, 5_000_000, 7_500_000, 12_000_000,
    ]
    edges = [m * 12 for m in [150_000, 200_000, 300_000, 500_000, 1_000_000, 1_500_000, 2_000_000, 2_500_000, 5_000_000, 10_000_000]]
    pts = []
    for m in monthly_amounts:
        w = m * 12
        inss_yr, irt_yr = _monthly_inss_and_irt(m)
        pts.append(F.pt('single', {'age': 35, 'wages': w}, w, {'1100': irt_yr, '2100': inss_yr}, edges=edges))
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
