"""Lithuania 2026 Individual Activity Calculator (VSD, PSD, GPM).

Route 3 (official-tables): https://www.sodra.lt/lt/skaiciuokles/individualios_veiklos_skaiciuokle
is not machine-readable. Official 2026 rules and rates are obtained from held VMI & Sodra
sources in raw/LT_flsodralt2/:
- pakeitimai_2026.txt (VMI 2026-01-15: VDU=2,312.15, 36 VDU=83,237.40, 43 VDU=99,422.45,
  60 VDU=138,729, MMA=13,836, MNPD, GPM 20/25/32% + individual activity credit).
- gpm_2026.txt (VMI 2026-01-01 guide) & sodra_ia_2026.txt (Sodra 2026 rates).

For individual activity (without II pillar pension):
- VSD 12.52% and PSD 6.98% on 90% of taxable individual activity income, capped at 43 VDU
  (EUR 99,422.45/yr).
- Annual MMA PSD floor: 6.98% * EUR 13,836 = EUR 965.75 when there is no employment
  coverage (wages == 0 and se > 0).
- When wages > 0, employee pays 12.52% VSD (capped at 60 VDU) + 6.98% PSD on wages, and
  12.52% + 6.98% on min(0.9 * se, 43 VDU) without duplicating the MMA floor.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'LT_flsodralt2'
META = {
    'id': ID,
    'country': 'LT',
    'tax': 'VSD, PSD, GPM (2026 individual activity calculator)',
    'model_year': 2026,
    'tax_year': '2026',
    'currency': 'EUR',
    'kind': 'table',
    'case_kind': 'household',
    'ready': True,
    'points': True,
    'families': [
        {'name': 'self_employment'},
        {'name': 'mixed'},
    ],
    'headings': {
        '1100': 'GPM (Gyventoju pajamu mokestis), EUR',
        '2100': 'VSD ir PSD imokos (individuali veikla ir darbo pajamos), EUR',
    },
    'url': 'https://www.sodra.lt/lt/skaiciuokles/individualios_veiklos_skaiciuokle',
    'law_urls': [
        'https://www.vmi.lt/evmi/documents/20142/391009/Mokes%C4%8Di%C5%B3+%C4%AFstatym%C5%B3+pakeitimai+nuo+2026-01-01.pdf',
    ],
    'secondary_source': {
        'route': 3,
        'url': 'https://www.vmi.lt/evmi/documents/20142/391009/Mokes%C4%8Di%C5%B3+%C4%AFstatym%C5%B3+pakeitimai+nuo+2026-01-01.pdf',
        'snapshot': 'VMI 2026-01-15 & Sodra 2026 rates (pakeitimai_2026.txt, sodra_ia_2026.txt)',
        'note': (
            'sodra.lt individual activity calculator returned HTTP 403; implemented from '
            'official 2026 VMI & Sodra rates: VSD 12.52% + PSD 6.98% on 90% of taxable '
            'self-employment income capped at 43 VDU (99,422.45 EUR), MMA PSD floor 965.75 EUR, '
            'and GPM 20%/25%/32% with individual activity credit.'
        ),
    },
}

MMA_ANNUAL = 13836.0
VDU_36 = 83237.40
VDU_43 = 99422.45
VDU_60 = 138729.00


def _prog_gpm(taxable: float) -> float:
    if taxable <= 0:
        return 0.0
    if taxable <= VDU_36:
        return 0.20 * taxable
    if taxable <= VDU_60:
        return 0.20 * VDU_36 + 0.25 * (taxable - VDU_36)
    return 0.20 * VDU_36 + 0.25 * (VDU_60 - VDU_36) + 0.32 * (taxable - VDU_60)


def _calc_ia_2026(wages: float, se: float) -> dict:
    gmp = wages + se
    npd = max(0.0, 8964.0 - 0.49 * max(0.0, gmp - MMA_ANNUAL))
    taxable_wages = max(0.0, wages - npd)
    prog = _prog_gpm(taxable_wages + se)
    if 0 < se <= 20000.0:
        credit = 0.15 * se
    elif 20000.0 < se <= 42500.0:
        credit = se * (0.15 - (2.0 / 300000.0) * (se - 20000.0))
    else:
        credit = 0.0
    gpm = max(0.0, prog - credit)

    emp_vsd = 0.1252 * min(wages, VDU_60)
    emp_psd = 0.0698 * wages

    se_base = min(0.90 * se, VDU_43)
    se_vsd = 0.1252 * se_base
    if se > 0 and wages == 0:
        se_psd = max(0.0698 * MMA_ANNUAL, 0.0698 * se_base)
    else:
        se_psd = 0.0698 * se_base

    return {
        '1100': round(gpm, 2),
        '2100': round(emp_vsd + emp_psd + se_vsd + se_psd, 2),
    }


def points():
    pts = []
    se_edges = [15373.33, 20000, 42500, 83237.40, 110469.39, 138729]
    for se in [0, 5000, 10000, 15000, 20000, 30000, 42500, 50000, 83237, 100000, 120000, 150000]:
        vals = _calc_ia_2026(0.0, se)
        pts.append(F.pt(
            'self_employment', {'selfEmployment': se}, se, vals,
            edges=se_edges,
            note=f'LT 2026 IA selfEmployment={se}: GPM={vals["1100"]}, VSD+PSD={vals["2100"]}',
        ))

    mixed_cases = [
        (5000, 5000),
        (10000, 10000),
        (20000, 5000),
        (20000, 15000),
        (35000, 25000),
        (70000, 30000),
        (100000, 50000),
    ]
    for w, se in mixed_cases:
        vals = _calc_ia_2026(w, se)
        pts.append(F.pt(
            'mixed', {'wages': w, 'selfEmployment': se}, w + se, vals,
            edges=se_edges,
            note=f'LT 2026 IA wages={w}, se={se}: GPM={vals["1100"]}, VSD+PSD={vals["2100"]}',
        ))
    return F.number(pts)


run = F.runner(ID, points, raw_name='pakeitimai_2026.txt')
