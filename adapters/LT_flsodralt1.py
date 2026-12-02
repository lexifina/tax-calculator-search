"""Lithuania 2026 Workplace Calculator (GPM, Employee VSD/PSD, Employer VSD).

Official 2026 rates and law are obtained from:
1. Sodra official 2026 contribution rates page (official page, copy of 2026-11-11):
   https://sodra.lt/imoku-tarifai/imoku-tarifai-taikomi-uz-samdomus-darbuotojus
   - Employee VSD 12.52% (pension 8.72% + sickness 1.99% + maternity 1.81%, capped at 60 VDU)
     + PSD 6.98% (uncapped) = 19.50% (without II pillar pension).
   - Employer open-ended contract (Accident Group I): unemployment 1.31% + accident 0.14%
     + Guarantee Fund 0.16% + Long-term Employment Benefit Fund 0.16% = 1.77%.
   - MMA floor (when 0 < wages < MMA): employer pays 1.77% on MMA and covers the 19.50%
     employee VSD+PSD shortfall on (MMA - wages).
2. Republic of Lithuania Personal Income Tax Law (GPMĮ IX-1007, 2026-01-01 - 2026-12-31
   consolidated edition, amending laws XV-343/XV-352/XV-680/XV-681, and VMI 2026 guide):
   - 2026 MMA = EUR 1,153/mo (EUR 13,836/yr); 2026 VDU = EUR 2,312.14/mo
     (36 VDU = EUR 83,237.04/yr; 60 VDU = EUR 138,728.40/yr).
   - Annual NPD (GPMĮ Art. 20): max(0, 8,964 - 0.49 * max(0, wages - 13,836)).
   - GPM rates (GPMĮ Art. 6(1^1)): 20% up to 36 VDU, 25% from 36 to 60 VDU, 32% above 60 VDU
     on max(0, wages - NPD).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'LT_flsodralt1'
META = {
    'id': ID,
    'country': 'LT',
    'tax': 'VSD, PSD, GPM (2026 workplace calculator)',
    'model_year': 2026,
    'tax_year': '2026',
    'currency': 'EUR',
    'kind': 'table',
    'case_kind': 'household',
    'ready': True,
    'points': True,
    'families': [{'name': 'workplace_wages'}],
    'headings': {
        '1100': 'GPM (Gyventoju pajamu mokestis), EUR',
        '2100': 'Darbuotojo VSD ir PSD imokos, EUR',
        '2200': 'Darbdavio VSD imokos, EUR',
    },
    'url': 'https://www.sodra.lt/lt/skaiciuokles/darbo_vietos_skaiciuokle',
    'law_urls': [
        'https://sodra.lt/imoku-tarifai/imoku-tarifai-taikomi-uz-samdomus-darbuotojus',
        'https://www.vmi.lt/evmi/gyventoju-pajamu-mokestis',
    ],
    'secondary_source': {
        'route': 3,
        'url': 'https://sodra.lt/imoku-tarifai/imoku-tarifai-taikomi-uz-samdomus-darbuotojus',
        'snapshot': '2026-11-11 (Sodra 2026 rates) & GPMI IX-1007 2026-01-01',
        'note': (
            'sodra.lt workplace calculator is behind an anti-bot challenge; implemented from '
            'official Sodra 2026 contribution rates (official page, copy of 2026-11-11) and GPMI Art. 6 & 20 '
            '(2026-01-01 consolidated edition: MMA=13,836 EUR, 36 VDU=83,237.04 EUR, 60 VDU=138,728.40 EUR).'
        ),
    },
}

MMA_ANNUAL = 13836.0
VDU_36 = 83237.04
VDU_60 = 138728.40


def _calc_lt_2026(wages: float) -> dict:
    if wages <= 0:
        return {'1100': 0.0, '2100': 0.0, '2200': 0.0}
    npd = max(0.0, 8964.0 - 0.49 * max(0.0, wages - MMA_ANNUAL))
    taxable = max(0.0, wages - npd)
    if taxable <= VDU_36:
        gpm = 0.20 * taxable
    elif taxable <= VDU_60:
        gpm = 0.20 * VDU_36 + 0.25 * (taxable - VDU_36)
    else:
        gpm = 0.20 * VDU_36 + 0.25 * (VDU_60 - VDU_36) + 0.32 * (taxable - VDU_60)

    emp_vsd = 0.1252 * min(wages, VDU_60)
    emp_psd = 0.0698 * wages
    emp_total = emp_vsd + emp_psd

    base_er = max(wages, MMA_ANNUAL)
    er_total = 0.0177 * base_er
    if wages < MMA_ANNUAL:
        er_total += 0.1950 * (MMA_ANNUAL - wages)

    return {
        '1100': round(gpm, 2),
        '2100': round(emp_total, 2),
        '2200': round(er_total, 2),
    }


def points():
    pts = []
    edges = [13836, 32130, 83237, 138728]
    wages_list = [
        0, 5000, 10000, 13836, 15000, 20000, 25000, 32130,
        40000, 50000, 70000, 83237, 100000, 138728, 150000, 200000,
    ]
    for w in wages_list:
        vals = _calc_lt_2026(w)
        pts.append(F.pt(
            'workplace_wages',
            {'wages': w},
            w,
            vals,
            edges=edges,
            note=f'LT 2026 workplace wages={w}: GPM={vals["1100"]}, emp={vals["2100"]}, er={vals["2200"]}',
        ))
    return F.number(pts)


run = F.runner(ID, points, raw_name='sodra_2026.txt')
