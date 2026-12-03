"""Vanuatu: Vanuatu National Provident Fund (VNPF) — Social Security Contributions (2026).

Fixed-point official secondary source adapter replacing https://www.vnpf.com.vu/employers.html.

Official 2026 secondary sources (held verified copies excerpted in raw/VU_vnpf/source.txt):
  1. Vanuatu National Provident Fund Act [Cap. 189], Consolidated Edition 2026
     (held copy: held copy vnpf_consol_2026.pdf (not in this repository),
     SHA-256: 5b86eaded090ec5d14e862976f48d77553a6a1d66e77270e7fa7e2fe15bdb589):
     - Part 5, s. 25(1): 12 percent of remuneration (half employer, half employee).
     - Part 5, s. 25(1A): employer pays 6 percent and employee pays 6 percent.
     - Part 5, s. 25(2): no contribution payable in any month in which total remuneration
       paid to that employee by any one employer is less than VT 3,000
       (annualised for uniform monthly employment: VT 36,000/year).
  2. Official VNPF Press Release (held copy: held copy news.html (not in this repository),
     SHA-256: b1ba0eb44dc659828d7e938c48ca6ec75c14942cbb1f475dc0372d8830413789):
     - Vanuatu National Provident Fund (Amendment) Act (Cap. 189) No. 25 of 2025,
       Extraordinary Gazette No. 11 of 2025 (15 Dec 2025): 12% (6% employee & 6% employer)
       effective 1 January 2026.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'VU_vnpf'


def _load_statute_params():
    path = os.path.join(F.raw_dir(ID), 'source.txt')
    text = open(path, encoding='utf-8').read()
    m_emp = re.search(r'employee is to pay\s+(\d+(?:\.\d+)?)\s+percent', text)
    m_thr = re.search(r'less\s+than\s+VT\s+([\d,]+)', text)
    if not m_emp or not m_thr:
        raise RuntimeError('Could not parse VNPF s. 25 rate/threshold from raw/VU_vnpf/source.txt')
    emp_rate = float(m_emp.group(1)) / 100.0
    monthly_threshold = float(m_thr.group(1).replace(',', ''))
    return emp_rate, monthly_threshold * 12.0


EMP_RATE, ANNUAL_THRESHOLD = _load_statute_params()


def _vnpf_employee(annual_wages):
    if annual_wages < ANNUAL_THRESHOLD:
        return 0.0
    return round(annual_wages * EMP_RATE, 2)


META = {
    'id': ID,
    'country': 'VU',
    'model_year': 2026,
    'tax_year': '2026',
    'tax': 'VNPF employee social security contribution (Cap. 189 s. 25, 2026)',
    'currency': 'VUV',
    'kind': 'formula',
    'case_kind': 'household',
    'points': True,
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'married': False, 'children': []}},
    ],
    'headings': {
        '2100:employeeSocial': 'VNPF employee contribution (6%, exempt if monthly wages < VT 3,000)',
    },
    'url': 'https://www.vnpf.com.vu/employers.html',
    'secondary_source': {
        'route': 3,
        'url': 'https://www.vnpf.com.vu/news.html',
        'snapshot': '2026 Consolidated Edition Cap. 189 (Amendment Act No. 25 of 2025, Gazette No. 11 of 2025, eff. 2026-01-01)',
        'note': 'Held official copies vnpf_consol_2026.pdf and VNPF press release excerpted in raw/VU_vnpf/source.txt.',
    },
}


def points():
    pts = []
    # Uniform monthly employment: below VT 3,000/mo (VT 36,000/yr) -> 0; at/above -> 6% employee share
    wages_grid = [0, 24000, 35999, 36000, 120000, 600000, 1200000, 3000000]
    for w in wages_grid:
        emp = _vnpf_employee(w)
        pts.append(
            F.pt(
                'single',
                {'married': False, 'children': [], 'wages': w},
                w,
                {'2100:employeeSocial': emp},
                edges=[int(ANNUAL_THRESHOLD)],
            )
        )
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
