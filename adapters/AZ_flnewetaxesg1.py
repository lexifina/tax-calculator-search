"""Azerbaijan 2026 payroll taxes calculator (Income Tax, MDSS, Unemployment, İTS).

Route 3 (official-tables): https://new.e-taxes.gov.az/etaxes/tax-calculator is not machine-readable. Formula derived from held official Azerbaijan statutes in
gitlaw/git/azerbaijan-law.git (commit 7a8578b47e18d746c527dde9ec5aa7374ef40bc4):
- Tax Code (2000, No. 46948) Art. 102.1.6: 200 AZN/month (2,400 AZN/year) exemption at main
  workplace when monthly income <= 2,500 AZN (annual <= 30,000 AZN).
- Tax Code Art. 101.1 (state/oil-gas): <= 2,500/mo 14%; > 2,500/mo 350 + 25% over 2,500.
- Tax Code Art. 101.1-1.1 (non-oil, non-state, 2026-01-01 to 2027-01-01, Law 297-VIIQD):
  <= 2,500/mo 3%; 2,500..8,000/mo 75 + 10% over 2,500; > 8,000/mo 625 + 14% over 8,000.
- Social Insurance Law 250-IQ Art. 14.3 (state/oil-gas): employer 22%, employee 3%.
- Social Insurance Law 250-IQ Art. 14.4 (non-oil, non-state):
  <= 200/mo: emp 3%, empr 22%; 200..8,000/mo: emp 6+10%, empr 44+15%; > 8,000/mo: emp 786+10%, empr 1214+11%.
- Unemployment Insurance Law 765-VQ Art. 9.0.1-9.0.2: employer 0.5%, employee 0.5%.
- Compulsory Medical Insurance Law 725-IQ Art. 15-10.1.2 (state/oil-gas, Law 297-VIIQD) &
  Art. 15-10.1.2-1 (non-oil, non-state): 2% up to 8,000/mo (state) or 2,500/mo (non-oil), 0.5% above.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AZ_flnewetaxesg1'
META = {
    'id': ID,
    'country': 'AZ',
    'tax': 'Income tax, social insurance contributions, unemployment ins',
    'model_year': 2026,
    'tax_year': '2026',
    'currency': 'AZN',
    'kind': 'table',
    'case_kind': 'household',
    'ready': True,
    'points': True,
    'families': [{'name': 'private'}, {'name': 'public'}],
    'headings': {
        '1100': 'Gəlir vergisi (PIT)',
        '2100': 'İşçinin sığorta haqları (MDSS + işsizlik + İTS)',
        '2200': 'İşəgötürənin sığorta haqları (MDSS + işsizlik + İTS)',
    },
    'secondary_source': {
        'route': 3,
        'url': 'https://e-qanun.az/framework/46948',
        'snapshot': 'gitlaw/azerbaijan-law.git@7a8578b47e18d746c527dde9ec5aa7374ef40bc4',
        'note': (
            'Official Azerbaijan Tax Code (Art. 101.1, 101.1-1.1, 102.1.6), Law 250-IQ Art. 14.3-14.4, '
            'Law 765-VQ Art. 9.0.1-9.0.2, Law 725-IQ Art. 15-10.1.2/15-10.1.2-1 (incl. Law 297-VIIQD 2026)'
        ),
    },
}


def _az_calc(annual_wages, sector):
    m = annual_wages / 12.0
    if m <= 0:
        return {'1100': 0.0, '2100': 0.0, '2200': 0.0}

    # Tax Code Art. 102.1.6: 200 AZN/mo exemption if monthly income <= 2500 AZN
    m_taxable = max(0.0, m - 200.0) if m <= 2500.0 else m

    if sector == 'private':
        if m_taxable <= 2500.0:
            pit_m = 0.03 * m_taxable
        elif m_taxable <= 8000.0:
            pit_m = 75.0 + 0.10 * (m_taxable - 2500.0)
        else:
            pit_m = 625.0 + 0.14 * (m_taxable - 8000.0)

        if m <= 200.0:
            mdss_emp_m = 0.03 * m
            mdss_empr_m = 0.22 * m
        elif m <= 8000.0:
            mdss_emp_m = 6.0 + 0.10 * (m - 200.0)
            mdss_empr_m = 44.0 + 0.15 * (m - 200.0)
        else:
            mdss_emp_m = 786.0 + 0.10 * (m - 8000.0)
            mdss_empr_m = 1214.0 + 0.11 * (m - 8000.0)

        its_m = 0.02 * min(m, 2500.0) + 0.005 * max(0.0, m - 2500.0)
    else:
        if m_taxable <= 2500.0:
            pit_m = 0.14 * m_taxable
        else:
            pit_m = 350.0 + 0.25 * (m_taxable - 2500.0)

        mdss_emp_m = 0.03 * m
        mdss_empr_m = 0.22 * m

        its_m = 0.02 * min(m, 8000.0) + 0.005 * max(0.0, m - 8000.0)

    unemp_m = 0.005 * m

    return {
        '1100': round(pit_m * 12.0, 2),
        '2100': round((mdss_emp_m + unemp_m + its_m) * 12.0, 2),
        '2200': round((mdss_empr_m + unemp_m + its_m) * 12.0, 2),
    }


def points():
    pts = []
    edges = [2400, 30000, 32400, 96000, 98400]
    wages_list = [1200, 2400, 6000, 12000, 30000, 32400, 48000, 96000, 98400, 120000]
    for sec in ('private', 'public'):
        for w in wages_list:
            pts.append(F.pt(
                sec,
                {'wages': w, 'household': {'sector': sec}},
                w,
                _az_calc(w, sec),
                edges=edges,
                note=f'AZ 2026 {sec} sector at wages={w}',
            ))
    return F.number(pts)


run = F.runner(ID, points, raw_name='statute_2026.txt')
