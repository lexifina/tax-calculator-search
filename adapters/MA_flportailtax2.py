"""Morocco personal income tax (IR) barème, salary deductions, and family tax credits.

Route 3 (official-tables): portail.tax.gov.ma (DGI bareme-ir) is not machine-readable;
derived from held official Moroccan Code Général des Impôts 2025 (CGI Art. 59,
Art. 73-I, Art. 74 as amended by Loi de Finances n° 60-24 for 2025, effective
2025/2026) and CNSS official contribution table (cnss.ma held copy).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'MA_flportailtax2'
META = {
    'id': ID,
    'country': 'MA',
    'tax': 'Personal income tax (IR)',
    'model_year': 2026,
    'tax_year': '2026',
    'currency': 'MAD',
    'kind': 'table',
    'case_kind': 'household',
    'ready': True,
    'points': True,
    'families': [{'name': 'bareme_ir'}, {'name': 'wages_ir'}, {'name': 'wages_family_ir'}],
    'headings': {'1100:incomeTax': 'Impôt sur le revenu (IR)'},
    'url': 'https://portail.tax.gov.ma/wps/portal/dgi/fiscalite-marocaine/bareme-ir',
    'secondary_source': {
        'route': 3,
        'url': 'cgi2025fr.txt (official text, not in this repository)',
        'snapshot': 'sha256:8640e6da3c9405e171157dfc468139833a27455840b7f7db9cf64212cf976df2',
        'note': (
            'CGI 2025 (LF 60-24) Art. 73-I barème IR (0/10/20/30/34/37%), '
            'Art. 59-I-A frais professionnels (35% <=78k, 25% >78k max 35k), '
            'Art. 74 charges de famille (500 MAD/person max 3,000 MAD); '
            'CNSS employee 4.48% capped 72,000 MAD + AMO 2.26% uncapped '
            '(ma_cnss_paiement_cotisations_20250325.html sha256:a1e3a3f3).'
        ),
    },
    'notes': 'Compares 1100:incomeTax on selfEmployment (raw barème) and wages (net taxable after frais prof & CNSS/AMO, plus Art. 74 family reduction).',
}

_BRACKETS = [
    (40_000, 0.00),
    (60_000, 0.10),
    (80_000, 0.20),
    (100_000, 0.30),
    (180_000, 0.34),
    (float('inf'), 0.37),
]


def _bareme_ir(taxable: float) -> float:
    tax = 0.0
    prev = 0.0
    for cap, rate in _BRACKETS:
        if taxable <= prev:
            break
        slice_amt = min(taxable, cap) - prev
        tax += slice_amt * rate
        prev = cap
    return tax


def _cnss_amo_employee(wages: float) -> float:
    cnss = 0.0448 * min(wages, 72_000.0)
    amo = 0.0226 * wages
    return cnss + amo


def _frais_prof(wages: float) -> float:
    if wages <= 78_000.0:
        return 0.35 * wages
    return min(0.25 * wages, 35_000.0)


def _wages_ir(wages: float, married: bool = False, n_children: int = 0) -> float:
    taxable = max(0.0, wages - _frais_prof(wages) - _cnss_amo_employee(wages))
    gross_tax = _bareme_ir(taxable)
    deps = (1 if married else 0) + n_children
    reduction = min(500.0 * deps, 3_000.0)
    return max(0.0, round(gross_tax - reduction))


def points():
    pts = []
    edges_ir = [40_000, 60_000, 80_000, 100_000, 180_000]
    for amt in [30_000, 40_000, 50_000, 60_000, 70_000, 80_000, 90_000, 100_000, 140_000, 180_000, 250_000, 500_000]:
        pts.append(F.pt(
            'bareme_ir',
            {'selfEmployment': amt},
            amt,
            {'1100:incomeTax': round(_bareme_ir(amt))},
            edges=edges_ir,
            note=f'CGI Art. 73-I bareme at {amt}',
        ))

    edges_w = [72_000, 78_000, 140_000]
    for w in [50_000, 70_000, 78_000, 100_000, 140_000, 200_000, 500_000]:
        pts.append(F.pt(
            'wages_ir',
            {'wages': w},
            w,
            {'1100:incomeTax': _wages_ir(w)},
            edges=edges_w,
            note=f'Wages IR single at {w}',
        ))

    for w, married, kids in [
        (100_000, True, []),
        (100_000, True, [4, 8]),
        (200_000, True, [4, 8, 12]),
        (200_000, True, [2, 4, 6, 8, 10, 12]),
    ]:
        pts.append(F.pt(
            'wages_family_ir',
            {'wages': w, 'married': married, 'children': kids},
            w,
            {'1100:incomeTax': _wages_ir(w, married=married, n_children=len(kids))},
            edges=[78_000, 140_000],
            note=f'Family IR w={w} married={married} kids={len(kids)}',
        ))
    return F.number(pts)


run = F.runner(ID, points, raw_name='CGI 2025 Art. 73-I / 59-I-A / 74')
