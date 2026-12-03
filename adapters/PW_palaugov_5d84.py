"""Palau: Wages and Salary Tax (2026, 40 PNC §§ 1101 & 1104).

Fixed-point official secondary source adapter replacing
https://www.palaugov.pw/wp-content/uploads/Wages-and-Salaries-Tax-Withholding-Table-010923.pdf.

Official 2026 secondary source (held verified copy excerpted in raw/PW_palaugov_5d84/source.txt):
  Palau National Code (PNC) Title 40 — Revenue and Taxation, consolidated through RPPL 12-8,
  "Current as of 11/03/2026"
  (held copy: held copy palaulaw-title40-through-rppl-12-8.pdf (not in this repository),
   SHA-256: 096341be1f02578873d7ea2da9207677edd934094cb8973e8297c2fdc7ef70ad):
  - 40 PNC § 1101:
      6% upon the first $8,000;
      10% upon the amount over $8,000 but not over $40,000;
      12% upon the amount over $40,000.
  - 40 PNC § 1104 (as amended by RPPL 11-34 § 27):
      Citizen employee earning <= $15,000: full refund of § 1101 tax (net = $0).
      Citizen employee earning > $15,000 and <= $30,000: $480 refund.
      Citizen employee earning > $30,000 or non-citizen employee: $0 low-income refund.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'PW_palaugov_5d84'


def _load_params():
    path = os.path.join(F.raw_dir(ID), 'source.txt')
    text = re.sub(r'\s+', ' ', open(path, encoding='utf-8').read())
    m_r1 = re.search(r'six percent \((\d+)%\) upon the first eight thousand dollars \(\$([0-9,]+)\)', text)
    m_r2 = re.search(r'ten percent \((\d+)%\) upon the amount over the first eight thousand dollars \(\$8,000\) but not over forty thousand dollars \(\$([0-9,]+)\)', text)
    m_r3 = re.search(r'twelve percent \((\d+)%\) upon the amount over the first forty thousand dollars \(\$40,000\)', text)
    m_c1 = re.search(r'earned fifteen thousand dollars \(\$([0-9,]+)\) or less', text)
    m_c2 = re.search(r'earned more than fifteen thousand dollars \(\$15,000\) and not more than thirty thousand dollars \(\$([0-9,]+)\)', text)
    m_rf = re.search(r'amount of four hundred eighty dollars \(\$([0-9,]+)\)', text)
    if not all([m_r1, m_r2, m_r3, m_c1, m_c2, m_rf]):
        raise RuntimeError('Could not verify 40 PNC §§ 1101 & 1104 figures from raw/PW_palaugov_5d84/source.txt')
    return {
        'b1': float(m_r1.group(2).replace(',', '')),
        'r1': float(m_r1.group(1)) / 100.0,
        'b2': float(m_r2.group(2).replace(',', '')),
        'r2': float(m_r2.group(1)) / 100.0,
        'r3': float(m_r3.group(1)) / 100.0,
        'cit_full': float(m_c1.group(1).replace(',', '')),
        'cit_part': float(m_c2.group(1).replace(',', '')),
        'cit_refund': float(m_rf.group(1).replace(',', '')),
    }


P = _load_params()
TABLE = [(P['b1'], P['r1']), (P['b2'], P['r2']), (None, P['r3'])]


def _net_wage_tax(wages: int, citizen: bool) -> float:
    gross = F.brackets(wages, TABLE)
    if not citizen or wages <= 0:
        return round(gross, 2)
    if wages <= P['cit_full']:
        return 0.0
    if wages <= P['cit_part']:
        return round(max(0.0, gross - P['cit_refund']), 2)
    return round(gross, 2)


META = {
    'id': ID,
    'country': 'PW',
    'model_year': 2026,
    'tax_year': '2026',
    'tax': 'Wages and Salary Tax (40 PNC §§ 1101 & 1104, current as of 11/03/2026)',
    'currency': 'USD',
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'families': [
        {'name': 'non_citizen', 'income_key': 'wages', 'case': {'age': 45, 'household': {'citizen': False}}},
        {'name': 'citizen', 'income_key': 'wages', 'case': {'age': 45, 'household': {'citizen': True}}},
    ],
    'headings': {
        '1100': 'Net annual Wages and Salary Tax after 40 PNC § 1104 citizen low-income refund',
    },
    'url': 'https://www.palaugov.pw/wp-content/uploads/Wages-and-Salaries-Tax-Withholding-Table-010923.pdf',
    'secondary_source': {
        'route': 3,
        'url': 'https://www.palaugov.pw/',
        'snapshot': 'Palau National Code Title 40 through RPPL 12-8 (Current as of 11/03/2026), §§ 1101 & 1104',
        'note': 'Held official PNC Title 40 copy excerpted in raw/PW_palaugov_5d84/source.txt.',
    },
}

INPUTS = {
    'annual wages and salaries (USD)': 'wages',
    'citizen of the Republic (40 PNC § 1104)': 'household.citizen',
}


def points():
    pts = []
    nc_edges = [8000, 40000]
    for w in [0, 5000, 8000, 15000, 20000, 30000, 40000, 50000, 100000]:
        pts.append(
            F.pt(
                'non_citizen',
                {'wages': w, 'age': 45, 'household': {'citizen': False}},
                w,
                {'1100': _net_wage_tax(w, False)},
                edges=nc_edges,
                note=f'40 PNC § 1101 non-citizen wages USD {w}',
            )
        )
    cit_edges = [8000, 15000, 30000, 40000]
    for w in [5000, 8000, 15000, 15010, 20000, 30000, 30010, 40000, 50000, 100000]:
        pts.append(
            F.pt(
                'citizen',
                {'wages': w, 'age': 45, 'household': {'citizen': True}},
                w,
                {'1100': _net_wage_tax(w, True)},
                edges=cit_edges,
                note=f'40 PNC §§ 1101 & 1104 citizen wages USD {w}',
            )
        )
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
