"""United States (New Jersey): Division of Taxation Supplemental NJ-WT Withholding Tables (Effective On and After Jan 1, 2018).
URL: https://www.nj.gov/treasury/taxation/pdf/current/njwtsp.pdf
Fixed-point adapter. Source saved in raw/US_njnjwtsppdf/source.txt.

Parses the official Monthly wage-bracket withholding tables:
  - Rate A Monthly (pages 9-10, wages $0 to $7,100/mo): Single, 1 personal exemption (col 1).
  - Rate B Monthly (pages 23-26, wages $0 to $13,400/mo): Married Filing Jointly (2 exemptions, col 2)
    and Head of Household with 1 dependent (2 exemptions, col 2).
Annualized at bracket midpoint * 12 and monthly withholding * 12.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_njnjwtsppdf'
URL = 'https://www.nj.gov/treasury/taxation/pdf/current/njwtsp.pdf'
RAW_FILE = os.path.join(F.raw_dir(ID), 'source.txt')
HEAD = '1100:@state'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'New Jersey NJ-WT Supplemental Withholding Tables (Monthly Rate A & B, current / 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        HEAD: 'New Jersey gross income tax withholding (Supplemental NJ-WT Monthly Rate A / Rate B, annualized)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'usState': 'NJ'}}},
        {'name': 'married_no_earner', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'NJ'}}},
        {'name': 'hoh_1c', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [8], 'household': {'usState': 'NJ'}}},
    ],
    'range': [12000, 159600],
    'step': 480,
    'edges': [20000, 35000, 40000, 50000, 70000, 75000, 80000, 150000],
    'note': 'NJ Supplemental NJ-WT Wage Bracket Withholding Tables (Effective Jan 1, 2018 and after, served under /pdf/current/njwtsp.pdf). Monthly Rate A (Single, 1 exemp) and Rate B (MFJ/HOH, 2 exemps), annualized by x12 at bracket midpoints.',
}

INPUTS = {
    'wages': 'Annualized gross wages = monthly bracket midpoint * 12 (USD)',
    'married': 'Rate A (Single, 1 exemption) vs Rate B (MFJ / HOH, 2 exemptions)',
}

_ROW_RE = re.compile(
    r'^\s*(\d{1,2}(?:,\d{3})*)\s+(\d{1,2}(?:,\d{3})*)\s+'
    r'(\d+\.\d{2}(?:\s+\d+\.\d{2}){5,})\s*$'
)


def _parse_monthly(text: str, rate: str) -> dict:
    """Return {at_least: (less_than, [col0, col1, ...])} for Monthly table of given rate ('A' or 'B')."""
    rows = {}
    for page in text.split('\x0c'):
        lines = [l for l in page.splitlines() if l.strip()]
        if not lines:
            continue
        hdr = lines[0]
        if f'Rate: {rate}' not in hdr or 'Withholding Table: Monthly' not in hdr or 'Semi' in hdr:
            continue
        for line in lines[1:]:
            m = _ROW_RE.match(line)
            if not m:
                continue
            lo = int(m.group(1).replace(',', ''))
            hi = int(m.group(2).replace(',', ''))
            cols = [float(x) for x in m.group(3).split()]
            rows[lo] = (hi, cols)
    return rows


def points():
    with open(RAW_FILE, 'r', encoding='utf-8') as f:
        text = f.read()
    rate_a = _parse_monthly(text, 'A')
    rate_b = _parse_monthly(text, 'B')
    assert rate_a and rate_b, f'Failed to parse NJ Monthly tables: A={len(rate_a)}, B={len(rate_b)}'

    pts = []
    # Rate A Monthly (Single, 1 exemption = col[1])
    sample_a = [1000, 1600, 2000, 2400, 3000, 3400, 4000, 4500, 5300, 6100, 6500, 6900]
    for lo in sample_a:
        hi, cols = rate_a[lo]
        mid_m = (lo + hi) / 2.0
        ann_wages = round(mid_m * 12.0, 2)
        ann_tax = round(cols[1] * 12.0, 2)
        pts.append(F.pt(
            'single',
            {'age': 40, 'married': False, 'children': [], 'wages': ann_wages, 'household': {'usState': 'NJ'}},
            ann_wages,
            {HEAD: ann_tax},
            note=f'Rate A Monthly ${lo}-${hi} (mid ${mid_m:.0f}/mo -> ${ann_wages:.0f}/yr), 1 exemp: ${cols[1]:.2f}/mo',
        ))

    # Rate B Monthly (Married joint, 2 exemptions = col[2])
    sample_b_mfj = [1200, 2000, 3000, 4000, 5000, 6000, 7000, 8000, 9600, 11000, 12400, 13200]
    for lo in sample_b_mfj:
        hi, cols = rate_b[lo]
        mid_m = (lo + hi) / 2.0
        ann_wages = round(mid_m * 12.0, 2)
        ann_tax = round(cols[2] * 12.0, 2)
        pts.append(F.pt(
            'married_no_earner',
            {'age': 40, 'married': True, 'children': [], 'wages': ann_wages, 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'NJ'}},
            ann_wages,
            {HEAD: ann_tax},
            note=f'Rate B Monthly ${lo}-${hi} (mid ${mid_m:.0f}/mo -> ${ann_wages:.0f}/yr), 2 exemps: ${cols[2]:.2f}/mo',
        ))

    # Rate B Monthly (Head of Household 1 child, 2 exemptions = col[2])
    sample_b_hoh = [2000, 4000, 6000, 8000, 10000, 12000]
    for lo in sample_b_hoh:
        hi, cols = rate_b[lo]
        mid_m = (lo + hi) / 2.0
        ann_wages = round(mid_m * 12.0, 2)
        ann_tax = round(cols[2] * 12.0, 2)
        pts.append(F.pt(
            'hoh_1c',
            {'age': 40, 'married': False, 'children': [8], 'wages': ann_wages, 'household': {'usState': 'NJ'}},
            ann_wages,
            {HEAD: ann_tax},
            note=f'Rate B Monthly HOH ${lo}-${hi} (mid ${mid_m:.0f}/mo -> ${ann_wages:.0f}/yr), 2 exemps: ${cols[2]:.2f}/mo',
        ))

    return F.number(pts)


run = F.runner(ID, points)
