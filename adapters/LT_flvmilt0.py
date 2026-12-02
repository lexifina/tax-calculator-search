"""Lithuania 2026 Personal Income Tax (GPM) Calculator.

Official 2026 statutory figures are obtained from VMI Mokesciu informacijos
departamentas publications held in raw/LT_flvmilt0/:
- pakeitimai_2026.txt ("Mokesciu istatymu pakeitimai nuo 2026-01-01", updated 2026-01-15)
- gpm_2026.txt ("Nuolatiniu Lietuvos gyventoju pajamu apmokestinimo tvarka nuo 2026 m. sausio 1 dienos")

Key 2026 parameters (GPMI IX-1007 as amended for 2026):
- 1 VDU = EUR 2,312.15/mo; 36 VDU = EUR 83,237.40/yr; 60 VDU = EUR 138,729.00/yr.
- MMA = EUR 1,153/mo (EUR 13,836/yr).
- Annual NPD (MNPD, GPMI Art. 20(1)): max(0, 8,964 - 0.49 * max(0, GMP - 13,836)),
  applicable against employment income (GMP includes wages + individual activity income).
- Progressive GPM (GPMI Art. 6(1^1)): 20% <= 36 VDU, 25% (36..60 VDU], 32% > 60 VDU.
- Individual activity credit (GPMI Art. 18^2): if 0 < se <= 42,500 EUR, credit is
  0.15 * se for se <= 20,000 (5% effective), phasing linearly via
  se * (0.15 - (2 / 300,000) * (se - 20,000)) for 20,000 < se <= 42,500; 0 above 42,500.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'LT_flvmilt0'
META = {
    'id': ID,
    'country': 'LT',
    'tax': 'Gyventoju pajamu mokestis (GPM, 2026)',
    'model_year': 2026,
    'tax_year': '2026',
    'currency': 'EUR',
    'kind': 'table',
    'case_kind': 'household',
    'ready': True,
    'points': True,
    'families': [
        {'name': 'wages'},
        {'name': 'self_employment'},
        {'name': 'mixed'},
    ],
    'headings': {
        '1100': 'GPM (Gyventoju pajamu mokestis), EUR',
    },
    'url': 'https://www.vmi.lt/evmi/gpm-skaiciuokle',
    'law_urls': [
        'https://www.vmi.lt/evmi/documents/20142/391009/Mokes%C4%8Di%C5%B3+%C4%AFstatym%C5%B3+pakeitimai+nuo+2026-01-01.pdf',
    ],
    'secondary_source': {
        'route': 3,
        'url': 'https://www.vmi.lt/evmi/documents/20142/391009/Mokes%C4%8Di%C5%B3+%C4%AFstatym%C5%B3+pakeitimai+nuo+2026-01-01.pdf',
        'snapshot': 'VMI Mokesciu informacijos departamentas 2026-01-15 (pakeitimai_2026.txt, gpm_2026.txt)',
        'note': (
            'Implemented from official VMI 2026'
            'statutory change guide (2026-01-15): MMA=13,836 EUR, MNPD=8,964-0.49*(GMP-13,836), '
            '36 VDU=83,237.40 EUR, 60 VDU=138,729 EUR, 20%/25%/32% GPM + individual activity credit.'
        ),
    },
}

MMA_ANNUAL = 13836.0
VDU_36 = 83237.40
VDU_60 = 138729.00


def _prog_gpm(taxable: float) -> float:
    if taxable <= 0:
        return 0.0
    if taxable <= VDU_36:
        return 0.20 * taxable
    if taxable <= VDU_60:
        return 0.20 * VDU_36 + 0.25 * (taxable - VDU_36)
    return 0.20 * VDU_36 + 0.25 * (VDU_60 - VDU_36) + 0.32 * (taxable - VDU_60)


def _calc_gpm_2026(wages: float, se: float) -> float:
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
    return round(max(0.0, prog - credit), 2)


def points():
    pts = []
    wages_edges = [13836, 32130, 83237.40, 138729]
    for w in [0, 5000, 10000, 13836, 15000, 20000, 32130, 50000, 70000, 83237, 100000, 138729, 150000]:
        gpm = _calc_gpm_2026(w, 0.0)
        pts.append(F.pt(
            'wages', {'wages': w}, w, {'1100': gpm},
            edges=wages_edges, note=f'LT 2026 wages={w}: GPM={gpm}',
        ))

    se_edges = [20000, 42500, 83237.40, 138729]
    for se in [0, 5000, 10000, 20000, 30000, 42500, 50000, 83237, 100000, 138729, 150000]:
        gpm = _calc_gpm_2026(0.0, se)
        pts.append(F.pt(
            'self_employment', {'selfEmployment': se}, se, {'1100': gpm},
            edges=se_edges, note=f'LT 2026 selfEmployment={se}: GPM={gpm}',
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
        gpm = _calc_gpm_2026(w, se)
        pts.append(F.pt(
            'mixed', {'wages': w, 'selfEmployment': se}, w + se, {'1100': gpm},
            edges=se_edges, note=f'LT 2026 wages={w}, se={se}: GPM={gpm}',
        ))
    return F.number(pts)


run = F.runner(ID, points, raw_name='pakeitimai_2026.txt')
