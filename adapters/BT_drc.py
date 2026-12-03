"""Bhutan (DRC): 2026 Personal Income Tax Withholding Table for Employers.

Official secondary source:
  https://www.drc.gov.bt/wp-content/uploads/2026/01/Withholding-tax-rates-for-employers.pdf
  (saved verbatim in raw/BT_drc/Withholding-tax-rates-for-employers.pdf and extracted text
  in raw/BT_drc/source.txt; original portal.drc.gov.bt is NXDOMAIN and ramis.drc.gov.bt
  requires taxpayer login).
Published January 2026 (ANNEXURE I: WITHHOLDING TAX RATES FOR EMPLOYERS).
Monthly salary after subtracting specific deduction (15%) is looked up in ANNEXURE I
for monthly taxable salary <= Nu. 323,100, and computed via the PDF's explicit formula
((m_taxable - 291,600) * 30% + 53,108) above Nu. 323,100; annualized as monthly TDS * 12.
Fixed-point adapter.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'BT_drc'
HEAD = '1100'
URL = 'https://www.drc.gov.bt/wp-content/uploads/2026/01/Withholding-tax-rates-for-employers.pdf'

META = {
    'id': ID,
    'country': 'BT',
    'tax': 'Personal Income Tax — DRC 2026 Employer Withholding Table (ANNEXURE I)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'BTN',
    'url': URL,
    'headings': {HEAD: 'Personal Income Tax — DRC 2026 monthly employer withholding x 12 (BTN)'},
    'families': [
        {
            'name': 'single_employee',
            'income_key': 'wages',
            'case': {'wages': 0},
        },
    ],
}

SAMPLE_WAGES = [
    240000,
    300000,
    360000,
    480000,
    600000,
    720000,
    840000,
    960000,
    1200000,
    1800000,
    2400000,
    3600000,
    4800000,
]


def _load_table():
    raw_path = os.path.join(F.raw_dir(ID), 'source.txt')
    with open(raw_path, encoding='utf-8') as f:
        text = f.read()

    rows = []
    # Each line in ANNEXURE I contains up to 3 columns of (From, To, TDS Slab)
    triplet_re = re.compile(r'(\d+)\s+(\d+)\s+(\d+)')
    for line in text.splitlines():
        if 'How to compute TDS' in line:
            break
        matches = triplet_re.findall(line)
        for lo_s, hi_s, tds_s in matches:
            lo, hi, tds = int(lo_s), int(hi_s), int(tds_s)
            if hi > lo and hi <= 323100:
                rows.append((lo, hi, tds))
    rows.sort()
    if not rows or rows[-1][1] != 323100:
        raise ValueError(f'Unexpected ANNEXURE I parse: {len(rows)} rows')

    # Parse over-323,100 formula parameters from the PDF tail
    m_ded = re.search(r'specific\s+.*?deduction\s*\((\d+)%\)', text, re.S)
    m_sub = re.search(r'\(\s*-\s*\)\s*Subtract\s+(\d+)', text)
    m_pct = re.search(r'Multiply A by \(%\)\s+(\d+)', text)
    m_add = re.search(r'Add to B\s+(\d+)', text)
    if not (m_ded and m_sub and m_pct and m_add):
        raise ValueError('Failed to parse over-323100 formula from DRC PDF')

    params = {
        'ded_rate': int(m_ded.group(1)) / 100.0,
        'sub': int(m_sub.group(1)),
        'rate': int(m_pct.group(1)) / 100.0,
        'add': int(m_add.group(1)),
        'max_table': rows[-1][1],
    }
    return rows, params


def _annual_tds(annual_wages, rows, params):
    m_taxable = round(annual_wages * (1.0 - params['ded_rate']) / 12.0)
    if m_taxable <= params['max_table']:
        for lo, hi, tds in rows:
            if lo <= m_taxable <= hi:
                return float(tds * 12)
        raise ValueError(f'Monthly taxable salary {m_taxable} not found in table')
    monthly_tds = round((m_taxable - params['sub']) * params['rate'] + params['add'])
    return float(monthly_tds * 12)


def points():
    rows, params = _load_table()
    pts = []
    for w in SAMPLE_WAGES:
        tax = _annual_tds(w, rows, params)
        # Annualized gross wage boundaries corresponding to DRC monthly slab/formula breakpoints
        edges = [352941, 470588, 764706, 1176471, 1764706, 4561412]
        pts.append(F.pt('single_employee', {'wages': w}, w, {HEAD: tax}, edges))
    return F.number(pts)


run = F.runner(ID, points)
