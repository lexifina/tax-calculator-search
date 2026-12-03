"""United States (Vermont): Department of Taxes 2026 Percentage Method Withholding Tables.
URL: https://tax.vermont.gov/sites/tax/files/documents/TaxTables-2026.pdf
Fixed-point adapter. Sources saved in raw/US_taxtaxtables7/source.txt and w4vt.txt.
"""
from decimal import Decimal, ROUND_HALF_UP
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_taxtaxtables7'
URL = 'https://tax.vermont.gov/sites/tax/files/documents/TaxTables-2026.pdf'
RAW_FILE = os.path.join(F.raw_dir(ID), 'source.txt')

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Vermont income tax withholding (2026 Annual Percentage Method Table)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'Vermont income tax [1100]',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'usState': 'VT'}}},
        {'name': 'hoh_1c', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [8], 'household': {'usState': 'VT'}}},
        {'name': 'married_no_earner_2c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'VT'}}},
    ],
    'range': [5000, 400000],
    'step': 1000,
    'edges': [9325, 20125, 33375, 60075, 70875, 118075, 132175, 142975, 238125, 265625, 276425, 345425],
    'note': 'VT 2026 Annual Percentage Method Withholding Table (effective Jan 1, 2026) + Form W-4VT allowances ($5,400/allowance).',
}

INPUTS = {
    'wages': 'annual gross wages minus Form W-4VT allowances ($5,400 each)',
    'married': 'Single table (single, hoh_1c) vs Married table (married_no_earner_2c)',
    'children': 'dependents (+1 allowance each on W-4VT Line 3; +1 HOH allowance on Line 4 if unmarried with child)',
}

INCOMES = [
    5000, 9325, 15000, 20125, 33375, 50000, 60075, 70875,
    100000, 118075, 132175, 142975, 200000, 238125, 265625, 276425, 345425, 400000,
]

_CACHE = None


def _parse_money(s):
    return Decimal(s.replace('$', '').replace(',', '').strip())


def _load_annual_table():
    global _CACHE
    if _CACHE is not None:
        return _CACHE
    with open(RAW_FILE, 'r', encoding='utf-8') as f:
        text = f.read()
    m_sec = re.search(r'ANNUAL PAYROLLS(.*?)DAILY or MISCELLANEOUS PAYROLLS', text, re.S)
    assert m_sec, 'ANNUAL PAYROLLS section not found in VT TaxTables-2026 source.txt'
    sec = m_sec.group(1)
    m_allow = re.search(r'one withholding allowance equals \$([\d,]+\.\d+)', sec)
    assert m_allow, 'annual allowance not found'
    allowance = _parse_money(m_allow.group(1))

    # Each line in ANNUAL PAYROLLS has Single row on left, Married row on right.
    row_pat = re.compile(
        r'^\s*\$?([\d,]+)\s+\$?([\d,-]+)\s+\$?([\d,.]+)(?:\s*\+\s*([\d.]+)%\s+\$?([\d,]+)|\s+of amount over)?'
        r'\s+\$?([\d,]+)\s+\$?([\d,-]+)\s+\$?([\d,.]+)(?:\s*\+\s*([\d.]+)%\s+\$?([\d,]+)|\s+of amount over)?\s*$'
    )
    single_rows = []
    married_rows = []
    for line in sec.splitlines():
        m = row_pat.match(line)
        if not m:
            continue
        s_lo = _parse_money(m.group(1))
        s_hi = None if m.group(2) == '-' else _parse_money(m.group(2))
        s_base = _parse_money(m.group(3))
        s_rate = Decimal(m.group(4)) / Decimal('100') if m.group(4) else Decimal('0')
        s_over = _parse_money(m.group(5)) if m.group(5) else Decimal('0')
        single_rows.append((s_lo, s_hi, s_base, s_rate, s_over))

        m_lo = _parse_money(m.group(6))
        m_hi = None if m.group(7) == '-' else _parse_money(m.group(7))
        m_base = _parse_money(m.group(8))
        m_rate = Decimal(m.group(9)) / Decimal('100') if m.group(9) else Decimal('0')
        m_over = _parse_money(m.group(10)) if m.group(10) else Decimal('0')
        married_rows.append((m_lo, m_hi, m_base, m_rate, m_over))

    assert len(single_rows) == 5 and len(married_rows) == 5, (
        f'unexpected VT annual rows: single={len(single_rows)} married={len(married_rows)}'
    )
    _CACHE = (allowance, single_rows, married_rows)
    return _CACHE


def calc_vt_withholding(gross, family_name):
    allowance, single_rows, married_rows = _load_annual_table()
    if family_name == 'single':
        n_allow = 1
        rows = single_rows
    elif family_name == 'hoh_1c':
        n_allow = 3  # self (1) + 1 dependent (1) + HOH Line 4 (1)
        rows = single_rows
    elif family_name == 'married_no_earner_2c':
        n_allow = 4  # self (1) + non-working spouse Line 2 (1) + 2 dependents (2)
        rows = married_rows
    else:
        raise ValueError(f'unknown family: {family_name}')

    adj_wages = max(Decimal('0'), Decimal(str(gross)) - allowance * n_allow)
    tax = Decimal('0')
    for lo, hi, base, rate, over in rows:
        if adj_wages > lo and (hi is None or adj_wages <= hi):
            tax = base + rate * (adj_wages - over)
            break
    return float(tax.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def points():
    pts = []
    for fam in META['families']:
        fname = fam['name']
        for w in INCOMES:
            c = dict(fam['case'])
            c['wages'] = w
            t = calc_vt_withholding(w, fname)
            pts.append(F.pt(fname, c, w, {'1100:@state': t}, META['edges']))
    return F.number(pts)


_fixed_runner = F.runner(ID, points, raw_name='source.txt')


def run(case):
    return _fixed_runner(case)


def snap(x):
    return float(x)
