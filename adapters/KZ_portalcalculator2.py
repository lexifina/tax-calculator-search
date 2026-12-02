"""Kazakhstan 2026 Personal Income Tax (IIT / ИПН) & mandatory social deductions.

Derived from held official 2026 Kazakhstan statutes:
- Law on Republican Budget 2026-2028 No. 239-VIII Art. 7: MZP = 85,000 KZT, MRP = 4,325 KZT.
- Tax Code No. 214-VIII (effective 2026-01-01) Art. 363(1), 401-403:
  Deductions: (1) social payments (OPV + VOSMS), (2) basic deduction 30 MRP/month (360 MRP/yr = 1,557,000 KZT).
  Progressive PIT scale: 10% up to 8,500 MRP (36,762,500 KZT) inclusive; 15% above.
- Social Code K2300000224 Art. 249(1): OPV = 10%, monthly cap 50 MZP (51,000,000 KZT/yr).
- OSMS Law Z1500000405 Art. 28(1), 28(5-2) (Law 206-VIII effective 2026-01-01):
  VOSMS = 2%, monthly cap 20 MZP (20,400,000 KZT/yr).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'KZ_portalcalculator2'
META = {
    'id': ID,
    'country': 'KZ',
    'tax': 'personal income tax',
    'model_year': 2026,
    'tax_year': '2026',
    'currency': 'KZT',
    'kind': 'table',
    'case_kind': 'household',
    'ready': True,
    'points': True,
    'families': [{'name': 'wages_iit'}, {'name': 'wages_high_iit'}],
    'headings': {
        '1100:incomeTax': 'Individual Income Tax (ИПН)',
        '2100:employeeSocial': 'Employee Social Contributions (ОПВ + ВОСМС)',
    },
    'url': 'http://portal.kgd.gov.kz:443/pages/calculators/calculator',
    'secondary_source': {
        'route': 3,
        'url': 'https://old.adilet.zan.kz/rus/docs/K2500000214',
        'snapshot': '2026-01-01 (held tc2025.html.txt + budget2026.html.txt + OSMS_Z1500000405)',
        'note': (
            '2026 Budget Law No. 239-VIII Art. 7 (MRP=4,325 KZT, MZP=85,000 KZT); '
            'Tax Code No. 214-VIII Art. 363(1) (10% <=8,500 MRP / 15% >8,500 MRP), '
            'Art. 401-403 (social payments + 360 MRP basic deduction); '
            'Social Code Art. 249 (OPV 10% cap 50 MZP/mo); '
            'OSMS Law Art. 28(1),(5-2) (VOSMS 2% cap 20 MZP/mo from 2026-01-01).'
        ),
    },
    'notes': 'Annualized standard employee wages across basic deduction, VOSMS 20 MZP cap, 8,500 MRP bracket, and OPV 50 MZP cap.',
}

MRP = 4_325
MZP = 85_000
BASIC_DED_YR = 360 * MRP              # 1,557,000 KZT
BRACKET_1_YR = 8_500 * MRP            # 36,762,500 KZT
OPV_CAP_YR = 50 * MZP * 12            # 51,000,000 KZT
VOSMS_CAP_YR = 20 * MZP * 12          # 20,400,000 KZT (Law 206-VIII from 2026-01-01)


def _calc_kz(wages: int):
    opv = round(0.10 * min(wages, OPV_CAP_YR))
    vosms = round(0.02 * min(wages, VOSMS_CAP_YR))
    social = opv + vosms
    taxable = max(0, wages - social - BASIC_DED_YR)
    if taxable <= BRACKET_1_YR:
        iit = round(0.10 * taxable)
    else:
        iit = round(0.10 * BRACKET_1_YR + 0.15 * (taxable - BRACKET_1_YR))
    return iit, social


def points():
    pts = []
    edges_low = [1_769_318, 10_200_000, 20_400_000]
    for w in [0, 1_020_000, 1_500_000, 1_800_000, 3_000_000, 5_000_000, 10_200_000, 15_000_000, 20_400_000]:
        iit, soc = _calc_kz(w)
        pts.append(F.pt(
            'wages_iit',
            {'wages': w},
            w,
            {'1100:incomeTax': iit, '2100:employeeSocial': soc},
            edges=edges_low,
            note=f'KZ 2026 PIT + social at wages={w}',
        ))

    edges_high = [20_400_000, 42_023_500, 51_000_000]
    for w in [25_000_000, 35_000_000, 40_000_000, 45_000_000, 51_000_000, 60_000_000, 80_000_000]:
        iit, soc = _calc_kz(w)
        pts.append(F.pt(
            'wages_high_iit',
            {'wages': w},
            w,
            {'1100:incomeTax': iit, '2100:employeeSocial': soc},
            edges=edges_high,
            note=f'KZ 2026 high-wage PIT (15% bracket + OPV cap) at wages={w}',
        ))
    return F.number(pts)


run = F.runner(ID, points, raw_name='statute_2026.txt')
