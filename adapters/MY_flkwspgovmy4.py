"""Malaysia: KWSP / EPF mandatory employer monthly contribution (Act 452 Third Schedule Part A & Part E), 2026.
Kind: official-tables (Route 3 via held AGC Employees Provident Fund Act 1991 [Act 452] Third Schedule as at 1 October 2025,
corroborated by official page, copy of 2026-10-30 of kwsp.gov.my mandatory contribution page).
Headings: 2200:EPF (employer Part A) — dedicated employer EPF head emitted by the MY model."""

import os
import re
from decimal import Decimal, ROUND_CEILING

ID = 'MY_flkwspgovmy4'
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', ID)

META = {
    'id': ID,
    'country': 'MY',
    'tax': 'social security (EPF / retirement)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': 'https://www.kwsp.gov.my/en/employer/responsibilities/mandatory-contribution',
    'kind': 'official-tables',
    'currency': 'MYR',
    'headings': {
        '2200:EPF (employer Part A)': 'Annual employer EPF contribution (Act 452 Third Schedule Part A <60 / Part E >=60)',
    },
    'families': [
        {'name': 'citizen_under60', 'income_key': 'wages', 'case': {'age': 35, 'married': False, 'children': []}},
        {'name': 'citizen_60plus', 'income_key': 'wages', 'case': {'age': 62, 'married': False, 'children': []}},
    ],
    'range': [12000, 300000],
    'step': 4800,
    'edges': [120, 240, 59999, 60000, 60012, 75000, 240000, 240012],
    'law_urls': [
        'https://lom.agc.gov.my/ilims/upload/portal/akta/outputaktap/3465885_BI/Act%20452%20%28Online%202026%29.pdf',
        'https://www.kwsp.gov.my/en/employer/responsibilities/mandatory-contribution',
    ],
    'law_keywords': ['Third Schedule', 'Part A', 'Part E', '5,000', '20,000', '13%', '12%', '4%'],
    'secondary_source': {
        'route': 3,
        'url': 'https://lom.agc.gov.my/ilims/upload/portal/akta/outputaktap/3465885_BI/Act%20452%20%28Online%202026%29.pdf',
        'snapshot': '2026-10-30 / Act 452 as at 2025-10-01',
        'note': 'Held AGC Employees Provident Fund Act 1991 (Act 452) Third Schedule Part A (age <60: 13% <=RM5000/mo, 12% >RM5000/mo by wage-range table up to RM20000/mo, 12% ceil >RM20000/mo) and Part E (age >=60 Malaysian citizen: 4% employer / 0% employee), corroborated by official page, copy of 2026-10-30 of kwsp.gov.my.',
    },
}

INPUTS = {
    'wages': 'annual gross wages (MYR; divided by 12 for monthly wage bracket)',
    'age': 'employee age (<60 uses Part A; >=60 Malaysian citizen uses Part E)',
}

_TABLES = {}


def _load_table(filename):
    if filename in _TABLES:
        return _TABLES[filename]
    path = os.path.join(RAW_DIR, filename)
    rows = []
    with open(path, 'r', encoding='utf-8') as f:
        for line in f:
            m = re.match(
                r'^\s*From\s+([\d,]+\.\d{2})\s+to\s+([\d,]+\.\d{2})\s+([\d,]+\.\d{2}|NIL)\s+([\d,]+\.\d{2}|NIL)\s+([\d,]+\.\d{2}|NIL)\s*$',
                line,
            )
            if m:
                lo = Decimal(m.group(1).replace(',', ''))
                hi = Decimal(m.group(2).replace(',', ''))
                er = Decimal('0') if m.group(3) == 'NIL' else Decimal(m.group(3).replace(',', ''))
                rows.append((lo, hi, er))
    assert len(rows) == 401 and rows[0][0] == Decimal('0.01') and rows[-1][1] == Decimal('20000.00'), (
        f'Unexpected table in {filename}: {len(rows)} rows'
    )
    _TABLES[filename] = rows
    return rows


def _monthly_employer_epf(monthly_wage, age):
    w = Decimal(str(monthly_wage)).quantize(Decimal('0.01'))
    if w <= Decimal('0'):
        return Decimal('0')
    if age < 60:
        rows = _load_table('act452_part_a.txt')
        over_rate = Decimal('0.12')
    else:
        rows = _load_table('act452_part_e.txt')
        over_rate = Decimal('0.04')
    if w > Decimal('20000.00'):
        return (w * over_rate).to_integral_value(rounding=ROUND_CEILING)
    for lo, hi, er in rows:
        if lo <= w <= hi:
            return er
    raise ValueError(f'Wage {w} out of table bounds')


def run(case):
    wages = float(case.get('wages', 0) or 0)
    age = int(case.get('age', 35) or 35)
    monthly_w = Decimal(str(wages)) / Decimal('12')
    monthly_er = _monthly_employer_epf(monthly_w, age)
    annual_er = float(monthly_er * Decimal('12'))
    raw_file = 'raw/MY_flkwspgovmy4/act452_part_a.txt' if age < 60 else 'raw/MY_flkwspgovmy4/act452_part_e.txt'
    return {
        'outputs': {'2200:EPF (employer Part A)': round(annual_er, 2)},
        'raw_file': raw_file,
    }


def snap(x):
    return max(0, int(round(float(x))))
