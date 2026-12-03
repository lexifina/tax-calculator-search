"""Dominican Republic (DO): Tesoreria de la Seguridad Social (TSS) —
Seguro Familiar de Salud (SFS) & SVDS contribution rates and 2026 wage caps.

Official source:
  https://tss.gob.do/preguntas-frecuentes/ (FAQ Q13 & Q14, EFECTIVIDAD 01/02/2026;
  saved verbatim in raw/DO_77a2a/source.txt).
Original DGII host (dgii.gov.do) is not machine-readable; this adapter
uses the primary TSS authority FAQ for 2026 contribution rates and salary caps:
  - SFS: 3.04% employee / 7.09% employer, cap 10 SMN = RD$ 232,230.00/mo (RD$ 2,786,760.00/yr)
  - SVDS (AFP): 2.87% employee / 7.10% employer, cap 20 SMN = RD$ 464,460.00/mo (RD$ 5,573,520.00/yr)
Fixed-point adapter.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'DO_77a2a'
URL = 'https://tss.gob.do/preguntas-frecuentes/'
H_EMP_TOTAL = '2100'
H_ER_SFS = '2200:Seguro Familiar de Salud (empleador)'

ANNUAL_WAGES = [
    180000,
    360000,
    600000,
    1200000,
    1800000,
    2400000,
    2786760,   # exact 10 SMN annual SFS cap (RD$ 232,230/mo x 12, eff. 01/02/2026)
    3000000,
    4000000,
    5573520,   # exact 20 SMN annual SVDS cap (RD$ 464,460/mo x 12, eff. 01/02/2026)
    6000000,
    8000000,
]

META = {
    'id': ID,
    'country': 'DO',
    'tax': 'TSS Seguro Familiar de Salud (SFS) & employee SSC (eff. 01/02/2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'DOP',
    'url': URL,
    'headings': {
        H_ER_SFS: 'Seguro Familiar de Salud (empleador, 7.09%, cap 10 SMN = RD$ 2,786,760/yr)',
        H_EMP_TOTAL: 'Employee TSS (SFS 3.04% cap 10 SMN + SVDS 2.87% cap 20 SMN)',
    },
    'families': [
        {
            'name': 'single_employee_tss',
            'income_key': 'wages',
            'case': {'age': 35, 'married': False, 'children': []},
        },
    ],
    'edges': [2786760, 5573520],
    'note': (
        'TSS official FAQ Q13 & Q14 (EFECTIVIDAD 01/02/2026): SFS 3.04%/7.09% '
        'capped at 10 SMN (RD$ 232,230/mo); SVDS 2.87%/7.10% capped at 20 SMN '
        '(RD$ 464,460/mo). Annualized x 12.'
    ),
}


def _load_tss_params():
    text = open(os.path.join(F.raw_dir(ID), 'source.txt'), encoding='utf-8').read()
    m_tr = re.search(r'Trabajador\s+([\d.]+)%\s+([\d.]+)%', text)
    m_em = re.search(r'Empleador\s+([\d.]+)%\s+([\d.]+)%', text)
    m_sfs_cap = re.search(r'Seguro Familiar de Salud\s+10 SMN\s+RD\$\s*([\d,]+\.\d+)', text)
    m_svds_cap = re.search(r'Seguro de Vejez, Discapacidad y Sobrevivencia\s+20 SMN\s+RD\$\s*([\d,]+\.\d+)', text)
    if not all((m_tr, m_em, m_sfs_cap, m_svds_cap)):
        raise ValueError(f'Could not parse TSS 2026 FAQ Q13/Q14 from raw/{ID}/source.txt')
    return {
        'sfs_emp_rate': float(m_tr.group(1)) / 100.0,
        'svds_emp_rate': float(m_tr.group(2)) / 100.0,
        'sfs_er_rate': float(m_em.group(1)) / 100.0,
        'sfs_cap_yr': float(m_sfs_cap.group(1).replace(',', '')) * 12.0,
        'svds_cap_yr': float(m_svds_cap.group(1).replace(',', '')) * 12.0,
    }


def points():
    p = _load_tss_params()
    pts = []
    for w in ANNUAL_WAGES:
        sfs_base = min(float(w), p['sfs_cap_yr'])
        svds_base = min(float(w), p['svds_cap_yr'])
        er_sfs = round(sfs_base * p['sfs_er_rate'], 2)
        emp_total = round(sfs_base * p['sfs_emp_rate'] + svds_base * p['svds_emp_rate'], 2)
        case = {'age': 35, 'married': False, 'children': [], 'wages': w}
        pts.append(F.pt('single_employee_tss', case, w, {
            H_ER_SFS: er_sfs,
            H_EMP_TOTAL: emp_total,
        }, []))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
